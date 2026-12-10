#!/usr/bin/env python3
"""Site-wide technical checks for AI search: can engines read the pages, the prices and the sitemap?

Usage:
  python3 site_check.py example.com [--pricing /pricing] [--crawl 40] [--out geo/site-check.json]
  python3 site_check.py http://localhost:3000 --crawl 10       a local or staging build over plain HTTP

Checks, in order:
  homepage      text in the raw HTML (what crawlers that don't run JavaScript see), JSON-LD types, canonical
  robots.txt    whether search and assistant crawlers are blocked from /, /blog/, /docs/ and the pricing page,
                plus the same check on docs.* and blog.* subdomains found in links or the sitemap
  crawler fetch the homepage requested with each crawler's user agent, to spot CDN or firewall blocks
  llms.txt      present or not (optional; reported, never counted as a problem)
  pricing       whether prices appear as text in the raw HTML of the pricing page
  sitemap       sitemaps from robots.txt or /sitemap.xml, URL count and lastmod dates
  --crawl N     up to N sitemap pages (homepage and pricing first, then key pages such as docs, blog,
                comparisons and product pages, boilerplate last) for errors, noindex, canonicals and
                near-empty raw HTML

Robots matching uses check_robots.py (RFC 9309). The crawler fetch test sends each user agent from your
own IP, so a CDN that verifies bots by IP can answer differently than it would to the real crawler.
Requests that fail (DNS, TLS, timeout) are listed under could_not_fetch and never reported as site
problems. Exit code 2 when the homepage can't be reached at all. Standard library only.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
import zlib
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_robots import allowed, parse_robots, pick_group

BROWSER_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36"
TIMEOUT = 20
READ_LIMIT = 5_000_000
MAX_SITEMAP_FILES = 8
THIN_HOMEPAGE_CHARS = 500
THIN_PAGE_CHARS = 200

SEARCH, GROUNDING, TRAINING = "search", "grounding", "training"
ROBOTS_TOKENS = [
    ("Googlebot", SEARCH), ("Bingbot", SEARCH), ("OAI-SearchBot", SEARCH), ("ChatGPT-User", SEARCH),
    ("PerplexityBot", SEARCH), ("Perplexity-User", SEARCH), ("Claude-SearchBot", SEARCH), ("Claude-User", SEARCH),
    ("DuckAssistBot", SEARCH), ("MistralAI-User", SEARCH), ("Google-Extended", GROUNDING),
    ("GPTBot", TRAINING), ("ClaudeBot", TRAINING), ("Meta-ExternalAgent", TRAINING), ("Amazonbot", TRAINING),
    ("Applebot-Extended", TRAINING),
]
FETCH_AS = [
    ("Googlebot", "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"),
    ("Bingbot", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm) Chrome/116.0.1938.76 Safari/537.36"),
    ("OAI-SearchBot", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36; compatible; OAI-SearchBot/1.4; +https://openai.com/searchbot"),
    ("ChatGPT-User", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot"),
    ("GPTBot", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.4; +https://openai.com/gptbot"),
    ("PerplexityBot", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)"),
    ("Perplexity-User", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Perplexity-User/1.0; +https://perplexity.ai/perplexity-user)"),
    ("Claude-User", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-User/1.0; +Claude-User@anthropic.com)"),
    ("ClaudeBot", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)"),
    ("DuckAssistBot", "DuckAssistBot/1.2; (+http://duckduckgo.com/duckassistbot.html)"),
    ("Meta-ExternalAgent", "meta-externalagent/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler)"),
    ("Amazonbot", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Amazonbot/0.1; +https://developer.amazon.com/support/amazonbot) Chrome/119.0.6045.214 Safari/537.36"),
]
CDN_CAVEAT = ("The crawler fetch test sends each crawler's user agent from your IP address. CDNs such as Cloudflare "
              "check real bots by IP, so the result can be wrong in either direction: the fake bot may be refused "
              "while the real one gets in (typical for Googlebot and Bingbot), or the reverse. Check the CDN's bot "
              "settings or server logs before changing anything.")
CHALLENGE = re.compile(r"just a moment|attention required|verify you are human|captcha|cf-chl", re.IGNORECASE)
PRICE = re.compile(r"[$€£¥₹₩₺₽₪₫฿₱₴₦]\s?\d[\d,.]*|\d[\d,.]*\s?[€£¥₹₩₺₽₪₫฿₱₴₦]|\b(?:USD|EUR|GBP|CAD|AUD|NZD|CHF|SEK|NOK|DKK|PLN|JPY|INR|BRL|MXN|SGD|HKD|CNY|KRW|ZAR)\s?\d[\d,.]*|\d[\d,.]*\s?(?:USD|EUR|GBP|CAD|AUD|NZD|CHF|SEK|NOK|DKK|PLN|JPY|INR|BRL|MXN|SGD|HKD|CNY|KRW|ZAR)\b")

PRIORITY_SECTIONS = re.compile(
    r"/(pricing|plans?|blogs?|articles|resources|learn|docs?|documentation|guides?|compare|comparisons?|vs|"
    r"alternatives?|products?|features?|solutions?|platform|integrations?|use-cases?|customers?)(/|-|$)|-vs-|-alternatives?(/|$)"
)
LOW_PRIORITY_SECTIONS = re.compile(
    r"/(terms|tos|privacy|legal|cookies?|careers|jobs|security|trust|team|our-team|about|about-us|company|imprint|"
    r"impressum|gdpr|dpa|accessibility|press|brand|contact)(/|-|\.|$)"
)


class Response:
    def __init__(self, url, status=None, headers=None, body="", final_url=None, error=None):
        self.url = url
        self.status = status
        self.headers = {k.lower(): v for k, v in (headers or {}).items()}
        self.body = body
        self.final_url = final_url or url
        self.error = error

    @property
    def ok(self):
        return self.status == 200

    @property
    def reached(self):
        return self.error is None


def _gunzip(raw):
    try:
        return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(raw)
    except zlib.error:
        return raw


def request(url, ua=BROWSER_UA, limit=READ_LIMIT, attempts=2):
    """GET with one retry on network errors. HTTP errors come back as a Response with their status."""
    last = None
    for _ in range(attempts):
        req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "*/*", "Accept-Encoding": "gzip"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                raw = r.read(limit)
                if r.headers.get("Content-Encoding", "").lower() == "gzip" or raw[:2] == b"\x1f\x8b":
                    raw = _gunzip(raw)
                return Response(url, r.status, dict(r.headers), raw.decode("utf-8", "replace"), r.geturl())
        except urllib.error.HTTPError as e:
            raw = e.read(200_000) if e.fp else b""
            return Response(url, e.code, dict(e.headers or {}), raw.decode("utf-8", "replace"))
        except Exception as e:
            last = Response(url, error=f"{type(e).__name__}: {e}")
    return last


class PageScan(HTMLParser):
    """Visible text, JSON-LD blocks, canonical and robots meta from raw HTML."""

    HIDDEN = {"script", "style", "noscript", "svg", "template"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden_depth = 0
        self.chunks = []
        self.jsonld = []
        self.capturing_jsonld = False
        self.canonical = None
        self.robots_meta = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag in self.HIDDEN:
            self.hidden_depth += 1
            if tag == "script" and a.get("type", "").lower() == "application/ld+json":
                self.capturing_jsonld = True
                self.jsonld.append("")
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonical = self.canonical or a.get("href") or None
        elif tag == "meta" and a.get("name", "").lower() in ("robots", "googlebot"):
            self.robots_meta.append(a.get("content", "").lower())
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])

    def handle_endtag(self, tag):
        if tag in self.HIDDEN and self.hidden_depth:
            self.hidden_depth -= 1
            if tag == "script":
                self.capturing_jsonld = False

    def handle_data(self, data):
        if self.capturing_jsonld:
            self.jsonld[-1] += data
        elif not self.hidden_depth:
            self.chunks.append(data)

    @property
    def text(self):
        return re.sub(r"\s+", " ", " ".join(self.chunks)).strip()

    def schema_types(self):
        found = set()

        def walk(node):
            if isinstance(node, list):
                for item in node:
                    walk(item)
            elif isinstance(node, dict):
                kind = node.get("@type")
                for k in kind if isinstance(kind, list) else [kind]:
                    if k:
                        found.add(str(k))
                for value in node.values():
                    walk(value)

        for blob in self.jsonld:
            try:
                walk(json.loads(blob))
            except ValueError:
                continue
        return sorted(found)


def scan(html):
    page = PageScan()
    try:
        page.feed(html)
        page.close()
    except Exception:
        pass
    return page


def comparable(url):
    url = (url or "").split("#")[0].split("?")[0].rstrip("/").lower()
    return re.sub(r"^https?://(www\.)?", "", url)


class Audit:
    def __init__(self, domain, pricing_path, scheme="https"):
        self.domain = domain
        self.root_domain = domain.split(":")[0]
        self.root_domain = self.root_domain[4:] if self.root_domain.startswith("www.") else self.root_domain
        self.scheme = scheme
        self.base = f"{scheme}://{domain}"
        self.pricing_path = pricing_path
        self.report = {"domain": domain}
        self.problems = []
        self.unreachable = []

    def on_site(self, url):
        host = (urlparse(url).hostname or "").lower()
        return host == self.root_domain or host.endswith("." + self.root_domain)

    def failed(self, response, label=None):
        self.unreachable.append(f"{label or response.url}: {response.error}")

    def homepage(self, response):
        page = scan(response.body) if response.ok else PageScan()
        text = page.text
        self.report["homepage"] = {
            "status": response.status, "final_url": response.final_url, "raw_html_text_chars": len(text),
            "schema_types": page.schema_types(), "canonical": page.canonical,
        }
        if not response.ok:
            self.problems.append(f"Homepage returned {response.status} to a normal browser request.")
            return []
        if len(text) < THIN_HOMEPAGE_CHARS:
            self.problems.append(f"Homepage raw HTML holds only {len(text)} characters of text. Crawlers that don't "
                                 "run JavaScript see a nearly empty page.")
        if not self.report["homepage"]["schema_types"]:
            self.problems.append("Homepage has no JSON-LD schema (Organization or SoftwareApplication, for example).")
        if not page.canonical:
            self.problems.append("Homepage has no canonical tag.")
        return [urljoin(response.final_url, href) for href in page.links]

    def robots_blocks(self, text, paths):
        groups = parse_robots(text)[0]
        blocks = {}
        for token, _ in ROBOTS_TOKENS:
            group = pick_group(groups, token)
            denied = [p for p in paths if not allowed(group, p)[0]]
            if denied:
                blocks[token] = denied
        return blocks

    def robots_findings(self, where, blocks):
        kinds = dict(ROBOTS_TOKENS)
        for token, paths in blocks.items():
            shown = ", ".join(paths)
            if kinds[token] == SEARCH:
                self.problems.append(f"{where} robots.txt blocks {token} on {shown}. {token} fetches pages for answers "
                                     "or builds the index they come from, so that engine can't read those pages.")
            elif kinds[token] == GROUNDING:
                self.problems.append(f"{where} robots.txt blocks Google-Extended on {shown}. That keeps those pages out "
                                     "of grounding in the Gemini app and Vertex AI, not only out of Gemini training.")

    def robots(self):
        response = request(self.base + "/robots.txt")
        if not response.reached:
            self.failed(response)
        text = response.body if response.ok else ""
        paths = list(dict.fromkeys(["/", "/blog/", "/docs/", self.pricing_path]))
        blocks = self.robots_blocks(text, paths)
        self.report["robots_txt"] = {"status": response.status, "paths_checked": paths, "blocked_paths": blocks}
        self.robots_findings("The site's", blocks)
        return text

    def crawler_fetch(self, browser_ok):
        results = {}
        for name, ua in FETCH_AS:
            response = request(self.base + "/", ua=ua)
            if not response.reached:
                results[name] = {"status": None, "error": response.error}
                self.failed(response, f"homepage as {name}")
                continue
            challenged = (response.status in (403, 429, 503) or "cf-mitigated" in response.headers
                          or bool(CHALLENGE.search(response.body[:5000])))
            results[name] = {"status": response.status, "challenged": challenged}
            if browser_ok and challenged:
                got = f"status {response.status}" if response.status != 200 else "a challenge page"
                self.problems.append(f"Homepage loads for a browser, but {name} gets {got}. A CDN or firewall rule may block it even though robots.txt allows it "
                                     "(see the caveat).")
        self.report["crawler_fetch"] = results
        self.report["crawler_fetch_caveat"] = CDN_CAVEAT

    def llms_txt(self):
        response = request(self.base + "/llms.txt", limit=500_000)
        head = response.body.lstrip()[:200].lower()
        present = response.ok and not head.startswith(("<!doctype", "<html"))
        self.report["llms_txt"] = {"status": response.status, "present": present,
                                   "lines": len(response.body.splitlines()) if present else 0}

    def pricing(self):
        response = request(self.base + self.pricing_path)
        text = scan(response.body).text if response.ok else ""
        prices = PRICE.findall(text)
        self.report["pricing_page"] = {"url": response.final_url, "status": response.status,
                                       "raw_html_text_chars": len(text), "prices_in_raw_html": prices[:12]}
        if not response.reached:
            self.failed(response)
        elif not response.ok:
            self.problems.append(f"{self.pricing_path} returned {response.status}. If pricing lives at another path, "
                                 "rerun with --pricing <path>.")
        elif not prices:
            self.problems.append(f"No prices in the raw HTML of {self.pricing_path}. If the page shows prices, they "
                                 "come from images or JavaScript, and AI answers can't quote them.")

    def sitemap(self, robots_text):
        queue = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots_text) or [self.base + "/sitemap.xml"]
        visited, found, errors, page_urls, lastmods = set(), [], [], [], []
        while queue and len(visited) < MAX_SITEMAP_FILES:
            url = queue.pop(0)
            if url in visited:
                continue
            visited.add(url)
            response = request(url)
            if not response.reached:
                errors.append(f"{url}: {response.error}")
                continue
            if not response.ok:
                continue
            found.append(url)
            body = response.body
            if re.search(r"<sitemapindex[\s>]", body):
                queue.extend(re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", body))
                continue
            for entry in re.findall(r"<url>(.*?)</url>", body, re.DOTALL):
                loc = re.search(r"<loc>\s*([^<\s]+)", entry)
                if loc:
                    page_urls.append(loc.group(1))
                modified = re.search(r"<lastmod>\s*([^<\s]+)", entry)
                if modified:
                    lastmods.append(modified.group(1)[:10])
        info = {
            "sitemaps_found": found, "fetch_errors": errors, "urls_counted": len(page_urls),
            "urls_with_lastmod": len(lastmods), "newest_lastmod": max(lastmods) if lastmods else None,
            "distinct_lastmod_dates": len(set(lastmods)),
            "note": f"counted from up to {MAX_SITEMAP_FILES} sitemap files" if len(visited) >= MAX_SITEMAP_FILES else "",
        }
        self.report["sitemap"] = info
        self.unreachable.extend(errors)
        if not page_urls and not (errors and not found):
            self.problems.append("No sitemap found (looked at robots.txt and /sitemap.xml).")
        elif page_urls and not lastmods:
            self.problems.append("The sitemap has no lastmod dates.")
        elif page_urls and len(set(lastmods)) == 1 and len(page_urls) > 20:
            self.problems.append("Every sitemap URL carries the same lastmod date, so the dates say nothing.")
        return page_urls

    def subdomains(self, urls):
        hosts = sorted({
            urlparse(u).netloc.lower() for u in urls
            if self.on_site(u) and (urlparse(u).hostname or "").lower().startswith(("docs.", "blog."))
        })
        results = {}
        for host in hosts:
            response = request(f"{self.scheme}://{host}/robots.txt")
            if not response.reached:
                self.failed(response)
                continue
            blocks = self.robots_blocks(response.body if response.ok else "", ["/"])
            results[host] = {"status": response.status, "blocked_paths": blocks}
            self.robots_findings(host, blocks)
        self.report["subdomain_robots_txt"] = results

    def crawl(self, sitemap_urls, limit):
        fixed = [self.base + "/", self.base + self.pricing_path]
        seen = {comparable(u) for u in fixed}
        rest = []
        for u in sitemap_urls:
            key = comparable(u)
            if key in seen or not self.on_site(u):
                continue
            seen.add(key)
            rest.append(u)
        rows = []
        for url in (fixed + crawl_order(rest))[:limit]:
            response = request(url)
            if not response.reached:
                rows.append({"url": url, "status": None, "error": response.error})
                self.failed(response)
                continue
            page = scan(response.body) if response.ok else PageScan()
            header_robots = response.headers.get("x-robots-tag", "").lower()
            noindex = any("noindex" in m for m in page.robots_meta) or "noindex" in header_robots
            chars = len(page.text)
            rows.append({"url": url, "status": response.status, "text_chars": chars,
                         "canonical": page.canonical, "noindex": noindex})
            if not response.ok:
                self.problems.append(f"{url} returned {response.status}.")
                continue
            if noindex:
                self.problems.append(f"{url} is marked noindex, so search engines and AI search won't show it.")
            if not page.canonical:
                self.problems.append(f"{url} has no canonical tag.")
            elif comparable(urljoin(response.final_url, page.canonical)) != comparable(response.final_url):
                self.problems.append(f"{url} has a canonical pointing to another page ({page.canonical}).")
            if chars < THIN_PAGE_CHARS:
                self.problems.append(f"{url} has only {chars} characters of text in its raw HTML, so it needs "
                                     "JavaScript to show its content.")
        self.report["crawl"] = rows


def crawl_order(urls):
    """Priority sections first, ordinary pages next, legal and company pages last. Inside each band the
    sections take turns, shallow pages first, so one big blog can't fill the whole sample."""
    bands = {0: [], 1: [], 2: []}
    for url in sorted(urls, key=lambda u: (urlparse(u).path.rstrip("/").count("/"), len(u))):
        path = urlparse(url).path.lower()
        band = 2 if LOW_PRIORITY_SECTIONS.search(path) else 0 if PRIORITY_SECTIONS.search(path) else 1
        bands[band].append(url)
    ordered = []
    for band in (0, 1, 2):
        by_section = {}
        for url in bands[band]:
            section = urlparse(url).path.strip("/").split("/")[0]
            by_section.setdefault(section, []).append(url)
        lanes = list(by_section.values())
        depth = 0
        while any(depth < len(lane) for lane in lanes):
            ordered.extend(lane[depth] for lane in lanes if depth < len(lane))
            depth += 1
    return ordered


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("domain", help="the site, e.g. example.com")
    ap.add_argument("--pricing", default="/pricing", help="path of the pricing page (default /pricing)")
    ap.add_argument("--crawl", type=int, default=0, metavar="N", help="also check up to N pages from the sitemap")
    ap.add_argument("--out", help="write the JSON report here instead of printing it")
    args = ap.parse_args()

    target = args.domain.strip()
    scheme = "http" if target.lower().startswith("http://") else "https"
    domain = re.sub(r"^https?://", "", target, flags=re.IGNORECASE).split("/")[0].lower()
    pricing = args.pricing if args.pricing.startswith("/") else "/" + args.pricing
    audit = Audit(domain, pricing, scheme)

    home = request(audit.base + "/")
    if not home.reached:
        print(f"Couldn't reach {audit.base}: {home.error}")
        print("Check the domain and the network. Nothing was checked, so this says nothing about the site.")
        return 2
    links = audit.homepage(home)
    robots_text = audit.robots()
    audit.crawler_fetch(home.ok)
    audit.llms_txt()
    audit.pricing()
    sitemap_urls = audit.sitemap(robots_text)
    audit.subdomains(sitemap_urls + links)
    if args.crawl > 0:
        audit.crawl(sitemap_urls, args.crawl)

    report = audit.report
    report["problems"] = audit.problems
    report["could_not_fetch"] = audit.unreachable
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
            f.write("\n")
        print(f"Saved {args.out}")
    else:
        print(json.dumps(report, indent=2))

    print("\nProblems found:" if audit.problems else "\nThe automatic checks found no problems.")
    for p in audit.problems:
        print(f"- {p}")
    print(f"\nCaveat: {CDN_CAVEAT}")
    if audit.unreachable:
        print("\nCouldn't fetch these (network errors or timeouts, not site problems; retry or check with curl):")
        for u in audit.unreachable:
            print(f"- {u}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
