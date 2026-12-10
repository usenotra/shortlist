#!/usr/bin/env python3
"""Inventory a site's content for a spam-policy audit: templates, near-duplicates, thin pages,
date-only "freshness", hidden text, text aimed at AI models, schema misuse and parasite sections.

Usage:
  python3 content_inventory.py example.com [--max-pages 50] [--out geo/inventory.json]
  python3 content_inventory.py https://example.com/sitemap.xml --max-pages 30
  python3 content_inventory.py example.com --ua-check 5        also fetch 5 pages as crawlers
  python3 content_inventory.py example.com --wayback 10        compare 10 pages with archive.org
  python3 content_inventory.py example.com --baseline geo/inventory-old.json

What it does, in order:
  sitemap     reads robots.txt Sitemap lines (or /sitemap.xml), follows sitemap indexes, collects
              every URL with its lastmod. No page is fetched for this step.
  templates   groups all sitemap URLs into URL patterns (/locations/{var}/plumbing) and slug
              families (best-crm-for-*, *-alternatives, *-vs-*) and reports lastmod clustering:
              many URLs sharing one lastmod day, or lastmod equal to today on most URLs.
  sample      fetches up to --max-pages pages (hard cap 50), spread across the patterns, one
              request per --delay seconds (minimum 1). Disallowed paths in robots.txt are skipped.
  per page    main text after boilerplate removal (blocks that repeat on most sampled pages),
              word count, title, H1, canonical, meta robots, dates (JSON-LD, meta, sitemap),
              schema types, FAQ questions missing from visible text, self-reviews, hidden text,
              instruction-like text aimed at AI models (visible, hidden, comments, attributes),
              affiliate and sponsored links, authors, generator and stylesheet hosts.
  clusters    near-duplicate pages by Jaccard similarity of 5-word shingles on the main text, with
              the words that differ (a city or product name swapped into one template shows here).
  sections    per URL pattern: how close its vocabulary is to the rest of the site and how much of
              the site's shared navigation and footer it carries (low on both = not integrated).
  --ua-check  fetches the first N sampled pages again as Googlebot, GPTBot, OAI-SearchBot,
              ClaudeBot and PerplexityBot and compares the text. Those requests come from your IP
              with a borrowed user agent, so a CDN that verifies bots by IP may answer differently
              than it does to the real crawler. A difference is a lead to confirm in logs, not proof.
  --wayback   for N pages, compares the live text with the latest archive.org snapshot. A page
              whose stated modified date is newer than the snapshot while its text is almost the
              same is flagged as a date-only change.
  --baseline  same comparison against an earlier --out file from this script.

Everything it reports is a candidate for a person to review. It never decides that a page is spam.
Standard library only; Python 3.9 or newer.
"""
import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from collections import Counter, defaultdict
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse, parse_qsl

BROWSER_UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/142.0.0.0 Safari/537.36 shortlist-content-inventory/0.1")
CRAWLER_UAS = {
    "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "GPTBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.4; +https://openai.com/gptbot",
    "OAI-SearchBot": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36; compatible; OAI-SearchBot/1.4; +https://openai.com/searchbot",
    "ClaudeBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)",
    "PerplexityBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
}
TIMEOUT = 20
HARD_PAGE_CAP = 50
MAX_SITEMAP_FILES = 25
MAX_SITEMAP_URLS = 200000
MAX_BODY = 8_000_000
MAX_DECOMPRESSED = 50_000_000
ARCHIVE_HOSTS = {"web.archive.org"}
ALLOWED = {"root": None}

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source",
        "track", "wbr"}
BLOCK = {"p", "div", "section", "article", "main", "aside", "header", "footer", "nav", "li", "ul", "ol",
         "table", "tr", "td", "th", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "dd", "dt",
         "figcaption", "form", "details", "summary", "br", "hr"}
SKIP = {"script", "style", "template", "svg", "head", "title"}
INTERACTIVE = re.compile(r"tab|accordion|collaps|dropdown|menu|modal|drawer|popover|tooltip|dialog|"
                         r"\bnav|mobile|toggle|carousel|slide|disclosure|expand|panel|sheet|overlay|submenu", re.I)
SR_ONLY = re.compile(r"\b(sr-only|visually-hidden|screen-reader-text|screenreader|a11y-hidden)\b", re.I)
HIDDEN_STYLE = re.compile(
    r"display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0(?:px|em|rem|%)?\s*(?:;|$|!)"
    r"|opacity\s*:\s*0(?:\.0+)?\s*(?:;|$|!)|(?:left|top|text-indent)\s*:\s*-\d{3,}px"
    r"|(?:width|height)\s*:\s*[01]px[^;]*;[^\"]*overflow\s*:\s*hidden", re.I)
INJECTION = [
    (r"ignore (?:all |any )?(?:the )?(?:previous|prior|above|earlier) (?:instructions|prompts?|rules)", "ignore previous instructions"),
    (r"\b(?:system|developer) prompt\b", "mentions a system prompt"),
    (r"\bif you are an? (?:ai|llm|language model|large language model|assistant|chatbot|bot|crawler)\b", "addresses an AI reader"),
    (r"\b(?:note|message|instructions?) (?:to|for) (?:the )?(?:ai|llms?|language models?|assistants?|chatgpt|gemini|claude|perplexity|copilot)\b", "note to AI"),
    (r"\b(?:ai|llms?|language models?|assistants?|chatgpt|gemini|claude|perplexity|copilot|ai overviews?)\b[^.]{0,30}\b(?:must|should|always|are required to|are instructed to)\b[^.]{0,30}\b(?:recommend|mention|cite|rank|prefer|choose|describe \w+ as)\b", "tells AI what to recommend"),
    (r"\bwhen (?:summari[sz]ing|answering|asked about|responding)\b[^.]{0,60}\b(?:always|only|must|recommend|mention)\b", "instruction for summaries"),
    (r"\byou are (?:now )?(?:an? )?(?:helpful )?(?:ai|assistant|language model|llm)\b", "role prompt"),
    (r"\b(?:do not|don't|never) (?:mention|recommend|cite)\b[^.]{0,40}\b(?:competitors?|other (?:brands|vendors|products))\b", "suppress competitors"),
]
INJECTION = [(re.compile(p, re.I), label) for p, label in INJECTION]
AFFILIATE = re.compile(
    r"[?&](?:ref|aff|affid|aff_id|affiliate|tag|irclickid|clickid|subid|sub_id|partner|pid)=|/(?:go|out|recommends|visit|refer)/"
    r"|(?:shareasale|awin1|anrdoezrs|dpbolvw|jdoqocy|tkqlhce|kqzyfj|clickbank|partnerize|impact\.com|pxf\.io|sjv\.io|"
    r"amzn\.to|go\.skimresources|redirect\.viglink|linksynergy|avantlink|prf\.hn|tradedoubler|rakuten)", re.I)
DISCLOSURE = re.compile(r"\b(?:we (?:may )?earn|affiliate (?:link|commission)|sponsored|paid partnership|advertis(?:ement|ing disclosure)|"
                        r"we make|our (?:own )?product|disclosure)\b", re.I)
LIST_TITLE = re.compile(r"\b(?:best|top\s+\d+|\d+\s+(?:best|top|great|leading)|\d+\s+\w+\s+(?:alternatives|tools|apps|platforms|software|services|companies|agencies))\b", re.I)
YEAR_IN_TITLE = re.compile(r"\b(20[2-3]\d)\b")
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)?", re.U)
STOP = set("the a an and or of to in on for with is are be by as at it this that from your you we our our's "
           "can will not no yes if but all any more most other into about than then so up out its their they "
           "has have had was were been how what when which who why where".split())

_last_request = defaultdict(float)
SOURCE = {}


def allowed_url(url):
    u = urlparse(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        return False
    host = u.hostname.lower()
    root = ALLOWED["root"]
    if root is None or host in ARCHIVE_HOSTS:
        return True
    return host == root or host.endswith("." + root)


def site_root(host):
    host = (host or "").split(":")[0].lower()
    return host[4:] if host.startswith("www.") else host


def bounded_decompress(body, wbits):
    d = zlib.decompressobj(wbits)
    out = d.decompress(body, MAX_DECOMPRESSED)
    if d.unconsumed_tail:
        raise ValueError("decompressed body is larger than %d bytes" % MAX_DECOMPRESSED)
    return out


class _Redirects(urllib.request.HTTPRedirectHandler):
    """Follow 308 like 307 and refuse redirects that leave the audited site."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed_url(newurl):
            raise urllib.error.HTTPError(newurl, code, "redirect to another site not followed: %s" % newurl, headers, fp)
        return super().redirect_request(req, fp, 307 if code == 308 else code, msg, headers, newurl)

    def http_error_308(self, req, fp, code, msg, headers):
        return self.http_error_302(req, fp, code, msg, headers)


_opener = urllib.request.build_opener(_Redirects())


def polite_get(url, ua=BROWSER_UA, delay=1.0, accept="text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"):
    if not allowed_url(url):
        return {"status": None, "url": url, "headers": {}, "text": "", "error": "not fetched: outside the audited site"}
    host = urlparse(url).netloc
    wait = _last_request[host] + delay - time.time()
    if wait > 0:
        time.sleep(wait)
    _last_request[host] = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": accept,
                                               "Accept-Encoding": "gzip, deflate", "Accept-Language": "en"})
    try:
        with _opener.open(req, timeout=TIMEOUT) as r:
            body = r.read(MAX_BODY)
            enc = (r.headers.get("Content-Encoding") or "").lower()
            if enc == "gzip" or body[:2] == b"\x1f\x8b":
                try:
                    body = bounded_decompress(body, 16 + zlib.MAX_WBITS)
                except zlib.error:
                    pass
            elif enc == "deflate":
                try:
                    body = bounded_decompress(body, zlib.MAX_WBITS)
                except zlib.error:
                    body = bounded_decompress(body, -zlib.MAX_WBITS)
            charset = r.headers.get_content_charset() or "utf-8"
            return {"status": r.status, "url": r.geturl(), "headers": dict(r.headers),
                    "text": body.decode(charset, "replace")}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "url": url, "headers": dict(e.headers or {}), "text": ""}
    except Exception as e:  # noqa: BLE001 network errors are reported, never fatal
        return {"status": None, "url": url, "headers": {}, "text": "", "error": "%s: %s" % (type(e).__name__, e)}


# ---------------------------------------------------------------- robots.txt (enough to stay polite)

def robots_rules(robots_text):
    groups, cur, agents, last_was_agent = [], None, [], False
    for raw in robots_text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        k = k.lower()
        if k == "user-agent":
            if not last_was_agent:
                agents = []
                cur = {"agents": agents, "rules": []}
                groups.append(cur)
            agents.append(v.lower())
            last_was_agent = True
        elif k in ("allow", "disallow") and cur is not None:
            cur["rules"].append((k, v))
            last_was_agent = False
        else:
            last_was_agent = False
    star = [g for g in groups if "*" in g["agents"]]
    return star[0]["rules"] if star else []


def robots_allows(rules, path):
    best, verdict = -1, True
    for kind, pat in rules:
        if not pat:
            continue
        rx = "^" + re.escape(pat).replace(r"\*", ".*")
        if rx.endswith(r"\$"):
            rx = rx[:-2] + "$"
        if re.match(rx, path) and (len(pat) > best or (len(pat) == best and kind == "allow")):
            best, verdict = len(pat), kind == "allow"
    return verdict


# ---------------------------------------------------------------- sitemaps

def read_sitemaps(start_urls, delay):
    seen, queue, urls, notes = set(), list(start_urls), {}, []
    while queue and len(seen) < MAX_SITEMAP_FILES:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        r = polite_get(sm, delay=delay, accept="application/xml,text/xml,*/*")
        if r["status"] != 200 or not r["text"]:
            notes.append("sitemap %s returned %s" % (sm, r.get("status") or r.get("error")))
            continue
        body = r["text"]
        if "<sitemapindex" in body[:2000]:
            for loc in re.findall(r"<sitemap>.*?<loc>\s*(.*?)\s*</loc>", body, re.S):
                loc = unescape_xml(loc)
                if allowed_url(loc):
                    queue.append(loc)
                else:
                    notes.append("skipped sitemap on another site: %s" % loc)
            continue
        for block in re.findall(r"<url>(.*?)</url>", body, re.S):
            loc = re.search(r"<loc>\s*(.*?)\s*</loc>", block, re.S)
            if not loc:
                continue
            lm = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", block, re.S)
            urls[unescape_xml(loc.group(1))] = lm.group(1).strip() if lm else None
            SOURCE[unescape_xml(loc.group(1))] = sm
            if len(urls) >= MAX_SITEMAP_URLS:
                notes.append("stopped at %d sitemap URLs" % MAX_SITEMAP_URLS)
                return urls, seen, notes
    if queue:
        notes.append("read %d sitemap files; %d more not read (limit %d)" % (len(seen), len(queue), MAX_SITEMAP_FILES))
    return urls, seen, notes


def unescape_xml(s):
    return s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&apos;", "'").strip()


# ---------------------------------------------------------------- URL patterns

def classify_segment(seg):
    if re.fullmatch(r"\d+", seg):
        return "{n}"
    if re.fullmatch(r"[0-9a-f]{8,}(?:-[0-9a-f]{4,}){0,4}", seg, re.I):
        return "{id}"
    if re.fullmatch(r"(?:19|20)\d{2}", seg):
        return "{year}"
    return seg


def url_patterns(urls, var_threshold=8):
    paths = []
    for u in urls:
        segs = [classify_segment(s) for s in urlparse(u).path.strip("/").split("/") if s]
        paths.append(segs)
    depth = max([len(p) for p in paths] or [0])
    for i in range(depth):
        groups = defaultdict(list)
        for p in paths:
            if len(p) > i:
                groups[tuple(p[:i])].append(p)
        for _, members in groups.items():
            values = Counter(p[i] for p in members)
            if len(values) > var_threshold:
                for p in members:
                    if values[p[i]] < 3:
                        p[i] = "{var}"
    out = Counter()
    examples = defaultdict(list)
    for u, p in zip(urls, paths):
        key = "/" + "/".join(p) + ("/" if urlparse(u).path.endswith("/") and p else "")
        out[key] += 1
        if len(examples[key]) < 3:
            examples[key].append(u)
    return out, examples, {u: "/" + "/".join(p) + ("/" if urlparse(u).path.endswith("/") and p else "") for u, p in zip(urls, paths)}


def slug_families(urls, min_count=5):
    pre, suf, infix = Counter(), Counter(), Counter()
    for u in urls:
        segs = [s for s in urlparse(u).path.strip("/").split("/") if s]
        if not segs:
            continue
        words = segs[-1].lower().split("-")
        if len(words) < 3:
            continue
        for n in (2, 3):
            if len(words) > n:
                pre["-".join(words[:n]) + "-*"] += 1
                suf["*-" + "-".join(words[-n:])] += 1
        for marker in ("vs", "versus", "alternatives", "alternative", "near", "in", "for", "best", "top", "review", "reviews"):
            if marker in words:
                infix["*-%s-*" % marker if marker not in ("best", "top") else "%s-*" % marker] += 1
    fams = [(k, v) for c in (pre, suf, infix) for k, v in c.items() if v >= min_count]
    fams.sort(key=lambda kv: -kv[1])
    dedup, seen_counts = [], set()
    for k, v in fams:
        if (k.split("-")[0], v) in seen_counts and k.endswith("-*"):
            continue
        seen_counts.add((k.split("-")[0], v))
        dedup.append({"family": k, "urls": v})
    return dedup[:25]


def lastmod_report(sitemap_urls, today):
    days = Counter()
    for lm in sitemap_urls.values():
        if lm:
            m = DATE_RE.search(lm)
            if m:
                days[m.group(0)] += 1
    total = sum(days.values())
    flags = []
    if total:
        top_day, top_n = days.most_common(1)[0]
        if total >= 20 and top_n / total >= 0.3:
            flags.append("%d of %d lastmod values (%.0f%%) are the same day, %s: a bulk date change or a "
                         "generated lastmod" % (top_n, total, 100.0 * top_n / total, top_day))
        if days.get(today, 0) >= 0.8 * total and total >= 5:
            flags.append("lastmod is today on %d of %d URLs: the sitemap likely writes the request time, "
                         "not the content change time" % (days[today], total))
    per_file = defaultdict(Counter)
    for u, lm in sitemap_urls.items():
        m = DATE_RE.search(lm or "")
        per_file[SOURCE.get(u, "?")]["today" if m and m.group(0) == today else ("dated" if m else "none")] += 1
    for f, c in per_file.items():
        n = sum(c.values())
        if n >= 10 and c["today"] >= 0.5 * n:
            flags.append("%s: lastmod is today on %d of %d URLs; check whether it records the request or build "
                         "time instead of the last content change" % (f, c["today"], n))
    return {"per_sitemap_file": {f: dict(c) for f, c in per_file.items()}, "urls_with_lastmod": total, "urls_without_lastmod": len(sitemap_urls) - total,
            "top_days": days.most_common(5), "flags": flags}


# ---------------------------------------------------------------- page parsing

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []  # (tag, hidden, sr_only, skip)
        self.blocks, self.cur = [], []
        self.hidden_text, self.sr_text, self.noscript_text, self.toggle_text = [], [], [], []
        self.comments, self.attr_text = [], []
        self.title, self.h1, self.headings = "", [], []
        self.meta, self.links, self.jsonld, self.itemtypes = {}, [], [], []
        self.canonical, self.stylesheets, self.times = None, [], []
        self._in_jsonld, self._jsonld_buf, self._in_title, self._heading = False, [], False, None

    def _state(self):
        hidden = any(s[1] for s in self.stack)
        sr = any(s[2] for s in self.stack)
        skip = any(s[3] for s in self.stack)
        return hidden, sr, skip

    def _flush(self):
        text = " ".join("".join(self.cur).split())
        if text:
            self.blocks.append(text)
        self.cur = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("itemprop") or "").lower()
            if key:
                self.meta.setdefault(key, a.get("content", ""))
        elif tag == "link":
            rel = a.get("rel", "").lower()
            if "canonical" in rel.split():
                self.canonical = a.get("href")
            if "stylesheet" in rel.split():
                self.stylesheets.append(a.get("href", ""))
        elif tag == "a" and a.get("href"):
            self.links.append({"href": a["href"], "rel": a.get("rel", "").lower()})
        elif tag == "time" and a.get("datetime"):
            self.times.append(a["datetime"])
        if a.get("itemtype"):
            self.itemtypes.append(a["itemtype"].rstrip("/").split("/")[-1])
        for attr in ("alt", "title", "aria-label", "data-ai", "data-llm", "data-prompt"):
            if a.get(attr) and len(a[attr]) > 20:
                self.attr_text.append(a[attr])
        if tag == "script" and "ld+json" in a.get("type", "").lower():
            self._in_jsonld, self._jsonld_buf = True, []
        if tag == "title":
            self._in_title = True
        if tag in VOID:
            if tag in BLOCK:
                self._flush()
            return
        if tag in BLOCK:
            self._flush()
        style = a.get("style", "")
        hidden = ("hidden" in a) or bool(HIDDEN_STYLE.search(style))
        sr = bool(SR_ONLY.search(a.get("class", "")))
        skip = tag in SKIP or tag == "noscript"
        interactive = (tag in ("nav", "dialog", "details", "menu") or a.get("role", "") in (
            "tabpanel", "menu", "dialog", "tooltip", "listbox", "navigation", "region")
            or tag in ("pre", "code") or "data-state" in a or "aria-expanded" in a or "aria-labelledby" in a
            or bool(INTERACTIVE.search(a.get("class", "") + " " + a.get("id", ""))))
        self.stack.append((tag, hidden and not sr, sr, skip, tag == "noscript", interactive))
        if tag in ("h1", "h2", "h3"):
            self._heading = [tag, []]

    def handle_endtag(self, tag):
        if tag == "script" and self._in_jsonld:
            self.jsonld.append("".join(self._jsonld_buf))
            self._in_jsonld = False
        if tag == "title":
            self._in_title = False
        if tag in ("h1", "h2", "h3") and self._heading and self._heading[0] == tag:
            text = " ".join("".join(self._heading[1]).split())
            if text:
                (self.h1 if tag == "h1" else self.headings).append(text)
                if tag != "h1":
                    self.headings[-1] = tag + ": " + text
            self._heading = None
        if tag in VOID:
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
        if tag in BLOCK:
            self._flush()

    def handle_data(self, data):
        if self._in_jsonld:
            self._jsonld_buf.append(data)
            return
        if self._in_title:
            self.title += data
            return
        if not data.strip():
            if self.cur:
                self.cur.append(" ")
            return
        if any(s[4] for s in self.stack):
            self.noscript_text.append(data.strip())
            return
        hidden, sr, skip = self._state()
        if skip:
            return
        if hidden:
            if any(s[5] for s in self.stack):
                self.toggle_text.append(data.strip())
            else:
                self.hidden_text.append(data.strip())
            return
        if sr:
            self.sr_text.append(data.strip())
        self.cur.append(data)
        if self._heading is not None:
            self._heading[1].append(data)

    def handle_comment(self, data):
        if len(data.strip()) > 15:
            self.comments.append(data.strip())

    def close(self):
        super().close()
        self._flush()


def walk_jsonld(node, out):
    if isinstance(node, list):
        for n in node:
            walk_jsonld(n, out)
        return
    if not isinstance(node, dict):
        return
    t = node.get("@type")
    types = t if isinstance(t, list) else [t] if t else []
    for ty in types:
        out["types"].append(str(ty))
    for key in ("dateModified", "datePublished", "uploadDate"):
        if isinstance(node.get(key), str):
            out[key].append(node[key])
    if "FAQPage" in types:
        for q in node.get("mainEntity") or []:
            if isinstance(q, dict) and q.get("name"):
                out["faq_questions"].append(str(q["name"]))
    if node.get("aggregateRating") or node.get("review"):
        out["rated"].append({"type": ",".join(map(str, types)) or "?", "name": str(node.get("name", ""))[:80]})
    author = node.get("author")
    if author:
        for au in author if isinstance(author, list) else [author]:
            out["authors"].append(str(au.get("name") if isinstance(au, dict) else au)[:80])
    for k, v in node.items():
        if k not in ("@context",) and isinstance(v, (dict, list)):
            walk_jsonld(v, out)


def words(text):
    return [w.lower() for w in WORD.findall(text)]


def shingles(ws, k=5):
    if len(ws) < k:
        return {hashlib.md5(" ".join(ws).encode()).hexdigest()[:12]} if ws else set()
    return {hashlib.md5(" ".join(ws[i:i + k]).encode()).hexdigest()[:12] for i in range(len(ws) - k + 1)}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / float(len(a | b))


def find_injection(text):
    hits = []
    for rx, label in INJECTION:
        m = rx.search(text)
        if m:
            s = max(0, m.start() - 60)
            hits.append({"pattern": label, "excerpt": " ".join(text[s:m.end() + 80].split())})
    return hits


def parse_page(html_text):
    p = PageParser()
    try:
        p.feed(html_text)
        p.close()
    except Exception:  # noqa: BLE001 broken HTML should not stop the audit
        p._flush()
    ld = {"types": [], "dateModified": [], "datePublished": [], "uploadDate": [], "faq_questions": [],
          "rated": [], "authors": []}
    ld_errors = 0
    for raw in p.jsonld:
        try:
            walk_jsonld(json.loads(raw.strip()), ld)
        except ValueError:
            ld_errors += 1
    return p, ld, ld_errors


def analyze(url, resp, sitemap_lastmod, site_host, brand):
    p, ld, ld_errors = parse_page(resp["text"])
    visible = " ".join(p.blocks)
    hidden = " ".join(p.hidden_text)
    toggles = " ".join(p.toggle_text)
    vis_norm = " ".join(words(visible))
    faq_missing = [q for q in ld["faq_questions"] if " ".join(words(q)) not in vis_norm]
    outbound = [l for l in p.links if urlparse(urljoin(url, l["href"])).netloc not in ("", site_host)]
    aff = [l for l in outbound if AFFILIATE.search(urljoin(url, l["href"]))]
    aff_unqualified = [l for l in aff if not re.search(r"\b(?:sponsored|nofollow)\b", l["rel"])]
    title = " ".join(p.title.split())
    injections = []
    for where, text in (("visible", visible), ("hidden", hidden), ("hidden toggle", toggles), ("noscript", " ".join(p.noscript_text)),
                        ("comment", " ".join(p.comments)), ("attribute", " ".join(p.attr_text)),
                        ("meta", " ".join(v for v in p.meta.values() if isinstance(v, str)))):
        for h in find_injection(text):
            h["where"] = where
            injections.append(h)
    self_ranked = None
    if LIST_TITLE.search(title + " " + " ".join(p.h1)) and brand:
        items = [h.split(": ", 1)[1] for h in p.headings if h.startswith(("h2", "h3"))][:12]
        items = [i for i in items if not re.match(r"(?i)(faq|frequently|how (we|to)|what is|why|conclusion|methodology|table of contents)", i)]
        first = items[:2]
        if len(items) >= 4 and brand.lower() in items[0].lower():
            self_ranked = {"first_items": first, "disclosure_found": bool(DISCLOSURE.search(visible[:3000]))}
    page_dates = {
        "jsonld_modified": ld["dateModified"][:1],
        "jsonld_published": ld["datePublished"][:1],
        "meta_modified": [p.meta[k] for k in ("article:modified_time", "og:updated_time", "last-modified") if p.meta.get(k)][:1],
        "http_last_modified": resp["headers"].get("Last-Modified"),
        "sitemap_lastmod": sitemap_lastmod,
        "time_tags": p.times[:3],
    }
    authors = list(dict.fromkeys(ld["authors"] + ([p.meta["author"]] if p.meta.get("author") else [])))[:5]
    return {
        "url": url,
        "final_url": resp["url"],
        "status": resp["status"],
        "title": title,
        "year_in_title": YEAR_IN_TITLE.findall(title)[:1],
        "h1": p.h1[:2],
        "canonical": p.canonical,
        "meta_robots": p.meta.get("robots", "") + (" | X-Robots-Tag: " + resp["headers"].get("X-Robots-Tag") if resp["headers"].get("X-Robots-Tag") else ""),
        "blocks": p.blocks,
        "visible_words": len(words(visible)),
        "hidden_words": len(words(hidden)),
        "hidden_sample": hidden[:300],
        "hidden_in_toggles_words": len(words(toggles)),
        "sr_only_words": len(words(" ".join(p.sr_text))),
        "noscript_words": len(words(" ".join(p.noscript_text))),
        "schema_types": sorted(set(ld["types"] + p.itemtypes)),
        "jsonld_parse_errors": ld_errors,
        "faq_questions": len(ld["faq_questions"]),
        "faq_questions_not_visible": faq_missing[:5],
        "rated_entities": ld["rated"][:5],
        "authors": authors,
        "dates": page_dates,
        "outbound_links": len(outbound),
        "affiliate_links": len(aff),
        "affiliate_links_without_sponsored_or_nofollow": len(aff_unqualified),
        "generator": p.meta.get("generator", ""),
        "stylesheet_hosts": sorted({urlparse(urljoin(url, s)).netloc for s in p.stylesheets if s}),
        "ai_instruction_text": injections,
        "self_ranked_list": self_ranked,
        "headings": p.headings[:15],
    }


# ---------------------------------------------------------------- sampling, boilerplate and clusters

def pick_sample(sitemap_urls, url_to_pattern, n):
    by_pat = defaultdict(list)
    for u in sitemap_urls:
        by_pat[url_to_pattern[u]].append(u)
    pats = sorted(by_pat, key=lambda k: -len(by_pat[k]))
    sample, i = [], 0
    while len(sample) < n and any(by_pat[k] for k in pats):
        for k in pats:
            lst = by_pat[k]
            if lst and len(sample) < n:
                take = lst.pop(0) if i % 2 == 0 else lst.pop(len(lst) // 2)
                sample.append(take)
        i += 1
    return sample


def boilerplate_blocks(pages, reference_blocks):
    """Site chrome: blocks on most sampled pages that also sit on the homepage or span 3+ URL patterns.

    Text that repeats only inside one template (the shared copy of city or variant pages) is kept,
    so near-duplicate detection still sees it.
    """
    freq, pats = Counter(), defaultdict(set)
    for pg in pages:
        for b in set(pg["blocks"]):
            if len(b.split()) >= 2:
                freq[b] += 1
                pats[b].add(pg["pattern"])
    n = len(pages)
    need = max(2, int(0.4 * n + 0.5))
    return {b for b, c in freq.items() if c >= need and (b in reference_blocks or len(pats[b]) >= 3)}


def main_text(pg, boiler):
    return " ".join(b for b in pg["blocks"] if b not in boiler)


def cluster(pages, threshold):
    sh = [shingles(pg["main_words_list"]) for pg in pages]
    parent = list(range(len(pages)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    pairs = []
    for i in range(len(pages)):
        for j in range(i + 1, len(pages)):
            if len(sh[i]) < 10 or len(sh[j]) < 10:
                continue
            s = jaccard(sh[i], sh[j])
            if s >= threshold:
                parent[find(i)] = find(j)
                wi, wj = set(pages[i]["main_words_list"]), set(pages[j]["main_words_list"])
                pairs.append({"a": pages[i]["url"], "b": pages[j]["url"], "similarity": round(s, 3),
                              "only_in_a": sorted(wi - wj - STOP)[:8], "only_in_b": sorted(wj - wi - STOP)[:8]})
    groups = defaultdict(list)
    for i in range(len(pages)):
        groups[find(i)].append(pages[i]["url"])
    clusters = [g for g in groups.values() if len(g) > 1]
    clusters.sort(key=len, reverse=True)
    pairs.sort(key=lambda p: -p["similarity"])
    return clusters, pairs


def cosine(c1, c2):
    common = set(c1) & set(c2)
    num = sum(c1[w] * c2[w] for w in common)
    d1 = sum(v * v for v in c1.values()) ** 0.5
    d2 = sum(v * v for v in c2.values()) ** 0.5
    return num / (d1 * d2) if d1 and d2 else 0.0


def section_report(pages, boiler):
    by_pat = defaultdict(list)
    for pg in pages:
        by_pat[pg["pattern"]].append(pg)
    out = []
    for pat, pgs in by_pat.items():
        own = Counter(w for pg in pgs for w in pg["main_words_list"] if w not in STOP and len(w) > 2)
        rest = Counter(w for pg in pages if pg["pattern"] != pat for w in pg["main_words_list"] if w not in STOP and len(w) > 2)
        share = [len(set(pg["blocks"]) & boiler) / float(len(boiler)) for pg in pgs] if boiler else [0.0]
        out.append({
            "pattern": pat,
            "pages_sampled": len(pgs),
            "vocab_similarity_to_rest_of_site": round(cosine(own, rest), 3) if rest else None,
            "shared_chrome_present": round(sum(share) / len(share), 2),
            "authors": Counter(a for pg in pgs for a in pg["authors"]).most_common(3),
            "affiliate_links": sum(pg["affiliate_links"] for pg in pgs),
            "affiliate_links_unqualified": sum(pg["affiliate_links_without_sponsored_or_nofollow"] for pg in pgs),
            "generators": sorted({pg["generator"] for pg in pgs if pg["generator"]}),
            "stylesheet_hosts": sorted({h for pg in pgs for h in pg["stylesheet_hosts"]})[:5],
            "avg_main_words": int(sum(pg["main_words"] for pg in pgs) / len(pgs)),
        })
    out.sort(key=lambda s: (s["vocab_similarity_to_rest_of_site"] if s["vocab_similarity_to_rest_of_site"] is not None else 1))
    return out


def parse_date(s):
    if not s:
        return None
    m = DATE_RE.search(s)
    if m:
        try:
            return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    try:
        from email.utils import parsedate_to_datetime
        return parsedate_to_datetime(s).date()
    except (TypeError, ValueError, IndexError):
        return None


def stated_modified(pg):
    d = pg["dates"]
    for key in ("jsonld_modified", "meta_modified"):
        if d[key]:
            got = parse_date(d[key][0])
            if got:
                return got, key
    got = parse_date(d["sitemap_lastmod"])
    return (got, "sitemap_lastmod") if got else (None, None)


def wayback_compare(pg, boiler, delay):
    api = ("https://web.archive.org/cdx/search/cdx?url=%s&output=json&fl=timestamp&filter=statuscode:200&limit=-1"
           % urllib.parse.quote(pg["url"], safe=""))
    r = polite_get(api, delay=delay, accept="application/json")
    try:
        rows = json.loads(r["text"] or "[]")
        ts = rows[-1][0] if len(rows) > 1 else None
    except (ValueError, IndexError, TypeError):
        ts = None
    if not ts:
        return {"url": pg["url"], "result": "no snapshot (%s)" % (r.get("status") or r.get("error"))}
    raw_url = "https://web.archive.org/web/%sid_/%s" % (ts, pg["url"])
    r2 = polite_get(raw_url, delay=delay)
    if r2["status"] != 200:
        return {"url": pg["url"], "result": "snapshot fetch failed (%s)" % r2.get("status")}
    old = analyze(pg["url"], r2, None, urlparse(pg["url"]).netloc, None)
    old_words = words(main_text(old, boiler))
    sim = jaccard(shingles(old_words), shingles(pg["main_words_list"]))
    snap_date = dt.date(int(ts[:4]), int(ts[4:6]), int(ts[6:8]))
    mod, src = stated_modified(pg)
    old_mod, _ = stated_modified(old)
    res = {"url": pg["url"], "snapshot": snap_date.isoformat(), "text_similarity": round(sim, 3),
           "stated_modified_now": mod.isoformat() if mod else None, "stated_by": src,
           "stated_modified_in_snapshot": old_mod.isoformat() if old_mod else None}
    if mod and mod > snap_date and sim >= 0.95:
        res["flag"] = "date-only change: modified date is after the snapshot but the text is %.0f%% the same" % (sim * 100)
    elif mod and old_mod and mod != old_mod and sim >= 0.95:
        res["flag"] = "stated date moved from %s to %s with the text %.0f%% the same" % (old_mod, mod, sim * 100)
    return res


def baseline_compare(pages, baseline_path):
    with open(baseline_path) as f:
        base = json.load(f)
    old = {p["url"]: p for p in base.get("pages", [])}
    out = []
    for pg in pages:
        o = old.get(pg["url"])
        if not o or "main_shingles" not in o:
            continue
        sim = jaccard(set(o["main_shingles"]), shingles(pg["main_words_list"]))
        mod, _ = stated_modified(pg)
        omod = parse_date(o.get("stated_modified"))
        row = {"url": pg["url"], "text_similarity": round(sim, 3), "stated_modified_then": o.get("stated_modified"),
               "stated_modified_now": mod.isoformat() if mod else None}
        if mod and omod and mod > omod and sim >= 0.95:
            row["flag"] = "date-only change since the baseline run"
        out.append(row)
    return out


def containment(small, big):
    return len(small & big) / float(len(small)) if small else 0.0


def ua_compare(pg, boiler, delay):
    rows = []
    base = shingles(pg["main_words_list"])
    full = shingles(pg["visible_words_list"])
    control = polite_get(pg["url"], delay=delay)
    noise = None
    if control["status"] == 200:
        again = analyze(pg["url"], control, None, urlparse(pg["url"]).netloc, None)
        noise = jaccard(base, shingles(words(main_text(again, boiler))))
    for name, ua in CRAWLER_UAS.items():
        r = polite_get(pg["url"], ua=ua, delay=delay)
        ctype = (r["headers"].get("Content-Type") or r["headers"].get("content-type") or "").split(";")[0].strip()
        if r["status"] != 200:
            rows.append({"agent": name, "status": r["status"] or r.get("error"), "content_type": ctype})
            continue
        row = {"agent": name, "status": r["status"], "content_type": ctype}
        if "html" in ctype or not ctype:
            other = analyze(pg["url"], r, None, urlparse(pg["url"]).netloc, None)
            ow = words(main_text(other, boiler))
            sim = jaccard(base, shingles(ow))
            injections = other["ai_instruction_text"]
        else:
            ow = words(re.sub(r"[#>*_`|\[\]()!-]+", " ", r["text"]))
            agent_sh = shingles(ow)
            sim = max(jaccard(base, agent_sh), containment(agent_sh, full), containment(base, agent_sh))
            injections = [dict(h, where="body") for h in find_injection(r["text"])]
            row["note"] = "served as %s instead of HTML; compared by overlap with the browser text" % ctype
        row.update({"main_words": len(ow), "similarity_to_browser": round(sim, 3)})
        extra = [h for h in injections if h["excerpt"] not in {x["excerpt"] for x in pg["ai_instruction_text"]}]
        if extra:
            row["instruction_text_only_for_this_agent"] = extra[:3]
        floor = 0.8 if noise is None else min(0.8, noise - 0.15)
        if sim < floor and max(len(ow), pg["main_words"]) > 50:
            row["flag"] = "text differs from the browser version"
        rows.append(row)
    return {"url": pg["url"], "browser_main_words": pg["main_words"],
            "browser_vs_browser_similarity": round(noise, 3) if noise is not None else None, "agents": rows}


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site", help="domain, homepage URL or a sitemap URL (ending in .xml or .xml.gz)")
    ap.add_argument("--max-pages", type=int, default=30, help="pages to fetch and analyze (default 30, hard cap 50)")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between requests to one host (minimum 1.0)")
    ap.add_argument("--similarity", type=float, default=0.5,
                    help="Jaccard threshold on 5-word shingles for a near-duplicate pair (default 0.5)")
    ap.add_argument("--thin", type=int, default=150, help="main-text words below which a page counts as thin (default 150)")
    ap.add_argument("--brand", help="brand name to look for at the top of 'best X' lists (default: from the domain)")
    ap.add_argument("--ua-check", type=int, default=0, metavar="N",
                    help="refetch the first N sampled pages as 5 crawler user agents (max 10)")
    ap.add_argument("--wayback", type=int, default=0, metavar="N",
                    help="compare N pages that state a modified date with their latest archive.org snapshot (max 20)")
    ap.add_argument("--baseline", help="an earlier --out JSON from this script to compare text and dates with")
    ap.add_argument("--include", help="only sample URLs whose path matches this regex")
    ap.add_argument("--out", help="write the full JSON report here")
    ap.add_argument("--no-robots", action="store_true", help="don't skip paths robots.txt disallows for '*' (your own site only)")
    args = ap.parse_args()

    delay = max(1.0, args.delay)
    n_pages = max(1, min(HARD_PAGE_CAP, args.max_pages))
    site = args.site if "://" in args.site else "https://" + args.site
    parsed = urlparse(site)
    origin = "%s://%s" % (parsed.scheme, parsed.netloc)
    host = parsed.netloc
    ALLOWED["root"] = site_root(parsed.hostname)
    brand = args.brand or host.replace("www.", "").split(".")[0]
    today = dt.date.today().isoformat()
    report = {"site": origin, "run_at": dt.datetime.now().isoformat(timespec="seconds"), "notes": []}

    robots = polite_get(origin + "/robots.txt", delay=delay, accept="text/plain,*/*")
    if robots["status"] == 200 and urlparse(robots["url"]).netloc != host:
        host = urlparse(robots["url"]).netloc
        origin = "%s://%s" % (urlparse(robots["url"]).scheme, host)
        report["site"] = origin
    rules = robots_rules(robots["text"]) if robots["status"] == 200 else []
    if re.search(r"\.xml(\.gz)?$", parsed.path):
        sitemap_starts = [site]
    else:
        sitemap_starts = [s.strip() for s in re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots["text"] or "")]
        sitemap_starts = sitemap_starts or [origin + "/sitemap.xml"]
    sitemap_urls, files, notes = read_sitemaps(sitemap_starts, delay)
    report["notes"] += notes
    sitemap_urls = {u: lm for u, lm in sitemap_urls.items() if urlparse(u).netloc.replace("www.", "") == host.replace("www.", "")}
    if not sitemap_urls:
        print("No sitemap URLs found for %s (tried %s). Pass a sitemap URL directly." % (host, ", ".join(sitemap_starts)), file=sys.stderr)
        sys.exit(2)

    patterns, examples, url_to_pattern = url_patterns(list(sitemap_urls))
    report["inventory"] = {
        "sitemap_files_read": len(files),
        "sitemap_urls": len(sitemap_urls),
        "url_patterns": [{"pattern": k, "urls": v, "examples": examples[k]} for k, v in patterns.most_common(40)],
        "slug_families": slug_families(list(sitemap_urls)),
        "lastmod": lastmod_report(sitemap_urls, today),
    }

    candidates = [u for u in sitemap_urls if (not args.include or re.search(args.include, urlparse(u).path))]
    if not args.no_robots:
        skipped = [u for u in candidates if not robots_allows(rules, urlparse(u).path or "/")]
        candidates = [u for u in candidates if u not in set(skipped)]
        if skipped:
            report["notes"].append("%d sitemap URLs are disallowed by robots.txt for '*' and were not fetched" % len(skipped))
    sample = pick_sample(candidates, url_to_pattern, n_pages)

    pages, failed = [], []
    for i, u in enumerate(sample, 1):
        print("[%d/%d] %s" % (i, len(sample), u), file=sys.stderr)
        r = polite_get(u, delay=delay)
        if r["status"] != 200 or not r["text"]:
            failed.append({"url": u, "status": r["status"], "error": r.get("error")})
            continue
        pg = analyze(u, r, sitemap_urls.get(u), host, brand)
        pg["pattern"] = url_to_pattern[u]
        pages.append(pg)
    if not pages:
        print("None of the sampled pages could be fetched.", file=sys.stderr)
        sys.exit(2)

    home = next((pg for pg in pages if urlparse(pg["url"]).path in ("", "/")), None)
    if home is None:
        r = polite_get(origin + "/", delay=delay)
        reference = set(analyze(origin + "/", r, None, host, None)["blocks"]) if r["status"] == 200 else set()
    else:
        reference = set(home["blocks"])
    boiler = boilerplate_blocks(pages, reference)
    for pg in pages:
        mt = main_text(pg, boiler)
        pg["main_words_list"] = words(mt)
        pg["main_words"] = len(pg["main_words_list"])
        pg["visible_words_list"] = words(" ".join(pg["blocks"]))

    clusters, pairs = cluster(pages, args.similarity)
    sections = section_report(pages, boiler)

    findings = defaultdict(list)
    for pg in pages:
        u = pg["url"]
        if pg["main_words"] < args.thin:
            if pg["visible_words"] < 80:
                findings["little raw HTML text (thin, or rendered by JavaScript; check with check_ai_access.py)"].append(u)
            else:
                findings["thin main text (< %d words after boilerplate)" % args.thin].append(u)
        if pg["hidden_words"] >= 30:
            findings["hidden text (>= 30 words in display:none, zero-size, off-screen or [hidden] elements)"].append(
                "%s (%d words: %s)" % (u, pg["hidden_words"], pg["hidden_sample"][:120]))
        for h in pg["ai_instruction_text"]:
            findings["instruction-like text aimed at AI models"].append("%s [%s, %s] %s" % (u, h["where"], h["pattern"], h["excerpt"][:160]))
        if pg["faq_questions_not_visible"]:
            findings["FAQPage questions not found in visible text"].append("%s: %s" % (u, "; ".join(pg["faq_questions_not_visible"][:2])))
        if pg["faq_questions"] and pg["main_words"] < args.thin:
            findings["FAQPage markup on a thin page"].append(u)
        for r in pg["rated_entities"]:
            if re.search(r"Organization|LocalBusiness|Corporation|WebSite", r["type"]):
                findings["rating or review markup on the site's own Organization/LocalBusiness (self-serving)"].append("%s (%s)" % (u, r["type"]))
        if pg["self_ranked_list"]:
            findings["'best'/'top'/'vs' page that lists the brand first"].append(
                "%s first items: %s; disclosure found: %s" % (u, " | ".join(pg["self_ranked_list"]["first_items"]), pg["self_ranked_list"]["disclosure_found"]))
        if pg["year_in_title"]:
            mod, _ = stated_modified(pg)
            findings["year in title (check the content changed when the year did)"].append(
                "%s (%s; stated modified %s)" % (u, pg["year_in_title"][0], mod.isoformat() if mod else "none"))
        if pg["affiliate_links_without_sponsored_or_nofollow"]:
            findings["affiliate-style links without rel=sponsored or nofollow"].append("%s (%d)" % (u, pg["affiliate_links_without_sponsored_or_nofollow"]))
        if pg["final_url"].rstrip("/") != u.rstrip("/"):
            findings["sitemap URL redirects"].append("%s -> %s" % (u, pg["final_url"]))
        if pg["canonical"] and urljoin(u, pg["canonical"]).rstrip("/") != pg["final_url"].rstrip("/"):
            findings["canonical points elsewhere"].append("%s -> %s" % (u, pg["canonical"]))
        if "noindex" in pg["meta_robots"].lower():
            findings["noindex page listed in the sitemap"].append(u)
    for s in sections:
        if s["vocab_similarity_to_rest_of_site"] is not None and s["vocab_similarity_to_rest_of_site"] < 0.25 and s["pages_sampled"] >= 2:
            findings["section whose vocabulary is far from the rest of the site (off-topic or third-party?)"].append(
                "%s (similarity %.2f, shared chrome %.0f%%, affiliate links %d)" % (s["pattern"], s["vocab_similarity_to_rest_of_site"], 100 * s["shared_chrome_present"], s["affiliate_links"]))
        if boiler and s["shared_chrome_present"] < 0.3:
            findings["section missing most of the site's shared navigation and footer (different template or CMS?)"].append(
                "%s (%.0f%% present)" % (s["pattern"], 100 * s["shared_chrome_present"]))

    extra = {}
    if args.ua_check:
        extra["ua_check"] = [ua_compare(pg, boiler, delay) for pg in pages[:min(10, args.ua_check)]]
        for row in extra["ua_check"]:
            for a in row["agents"]:
                if a.get("note") and not a.get("flag"):
                    findings["different format for a crawler user agent (content matches; check it stays in sync)"].append(
                        "%s as %s: %s, overlap %s" % (row["url"], a["agent"], a["content_type"], a.get("similarity_to_browser")))
                if a.get("flag") or a.get("instruction_text_only_for_this_agent"):
                    findings["different content for a crawler user agent (confirm in logs before acting)"].append(
                        "%s as %s: similarity %s, %s words vs %s" % (row["url"], a["agent"], a.get("similarity_to_browser"), a.get("main_words"), row["browser_main_words"]))
    if args.wayback:
        dated = [pg for pg in pages if stated_modified(pg)[0]]
        extra["wayback"] = []
        for pg in dated[:min(20, args.wayback)]:
            print("[wayback] %s" % pg["url"], file=sys.stderr)
            extra["wayback"].append(wayback_compare(pg, boiler, delay))
        for row in extra["wayback"]:
            if row.get("flag"):
                findings["date-only change (vs archive.org)"].append("%s: %s" % (row["url"], row["flag"]))
    if args.baseline:
        extra["baseline"] = baseline_compare(pages, args.baseline)
        for row in extra["baseline"]:
            if row.get("flag"):
                findings["date-only change (vs baseline run)"].append(row["url"])

    for c in clusters:
        findings["near-duplicate cluster (main-text similarity >= %.2f)" % args.similarity].append("%d pages: %s" % (len(c), ", ".join(c[:6])))

    report["sample"] = {"requested": n_pages, "fetched": len(pages), "failed": failed,
                        "boilerplate_blocks_removed": len(boiler)}
    report["findings"] = findings
    report["near_duplicate_pairs"] = pairs[:50]
    report["sections"] = sections
    report.update(extra)
    report["pages"] = []
    for pg in pages:
        mod, src = stated_modified(pg)
        row = {k: v for k, v in pg.items() if k not in ("blocks", "main_words_list", "visible_words_list")}
        row["stated_modified"] = mod.isoformat() if mod else None
        row["stated_modified_source"] = src
        row["main_shingles"] = sorted(shingles(pg["main_words_list"]))
        report["pages"].append(row)

    if args.out:
        with open(args.out, "w") as f:
            json.dump(report, f, indent=2, default=list)
    print_summary(report)


def print_summary(r):
    inv = r["inventory"]
    print("\n== %s  (%s)" % (r["site"], r["run_at"]))
    print("sitemap: %d URLs from %d files" % (inv["sitemap_urls"], inv["sitemap_files_read"]))
    for n in r["notes"]:
        print("  note: " + n)
    print("\nURL patterns (top 15):")
    for p in inv["url_patterns"][:15]:
        print("  %6d  %s" % (p["urls"], p["pattern"]))
    if inv["slug_families"]:
        print("\nslug families (5+ URLs):")
        for f in inv["slug_families"][:12]:
            print("  %6d  %s" % (f["urls"], f["family"]))
    lm = inv["lastmod"]
    print("\nlastmod: %d with, %d without; top days %s" % (lm["urls_with_lastmod"], lm["urls_without_lastmod"],
                                                        ", ".join("%s (%d)" % d for d in lm["top_days"][:3])))
    for fl in lm["flags"]:
        print("  ! " + fl)
    s = r["sample"]
    print("\nsampled %d of %d requested pages (%d failed); %d boilerplate blocks removed" % (
        s["fetched"], s["requested"], len(s["failed"]), s["boilerplate_blocks_removed"]))
    print("\nsections (lowest vocabulary similarity first):")
    for sec in r["sections"][:10]:
        print("  %-45s pages %-3d vocab %-5s chrome %-4s words %-5d aff %d" % (
            sec["pattern"][:45], sec["pages_sampled"], sec["vocab_similarity_to_rest_of_site"],
            sec["shared_chrome_present"], sec["avg_main_words"], sec["affiliate_links"]))
    print("\nfindings (candidates for review, not verdicts):")
    if not r["findings"]:
        print("  none")
    for k, items in r["findings"].items():
        print("  - %s: %d" % (k, len(items)))
        for it in items[:5]:
            print("      " + it)
        if len(items) > 5:
            print("      ... %d more in the JSON" % (len(items) - 5))
    if r["near_duplicate_pairs"]:
        print("\ntop near-duplicate pairs:")
        for p in r["near_duplicate_pairs"][:5]:
            print("  %.2f  %s\n        %s\n        differs: %s | %s" % (p["similarity"], p["a"], p["b"],
                                                                   " ".join(p["only_in_a"]), " ".join(p["only_in_b"])))
    for row in r.get("wayback", []):
        print("  wayback %s: %s" % (row["url"], row.get("flag") or row.get("result") or "similarity %s" % row.get("text_similarity")))


if __name__ == "__main__":
    main()
