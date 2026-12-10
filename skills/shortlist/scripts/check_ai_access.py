#!/usr/bin/env python3
"""Can AI crawlers reach and read these pages? One block per URL.

Usage:
  python3 check_ai_access.py https://example.com/ https://example.com/pricing [--json]

For each URL:
  robots   allowed or blocked for each crawler token, from the site's robots.txt (matching from
           check_robots.py: RFC 9309 groups, longest path, Allow wins ties, * and $ wildcards)
  fetch    the status the page returns to each crawler's user agent next to a browser's; "!" marks a
           crawler refused (403, 429, 503 or a challenge page) while the browser got through
  meta     noindex and nosnippet from the meta robots tags and the X-Robots-Tag header, the title
           and the canonical
  text     visible words in the raw HTML before any JavaScript runs, and the number of script tags;
           few words with many scripts means the page most likely renders on the client

Fetches come from your IP with a borrowed user agent. CDNs that verify bots by IP can refuse that
request and still let the real crawler in, so confirm a block in the CDN's bot settings or logs.
Only the URLs given and their robots.txt are requested. Standard library only.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_robots import allowed, parse_robots, pick_group

BROWSER_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36"
TIMEOUT = 15
READ_LIMIT = 5_000_000
THIN_WORDS = 150
MANY_SCRIPTS = 5
CHALLENGE_WINDOW = 20_000
REFUSED_STATUSES = {401, 403, 429, 503}
CHALLENGE = re.compile(
    r"cf-chl|challenge-platform|just a moment\.\.\.|attention required|captcha|access denied|verify you are human",
    re.IGNORECASE,
)


def ua_for(token, version, info):
    return f"Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; {token}/{version}; +{info})"


CRAWLERS = [
    {"token": "Googlebot", "costs": "Google Search, AI Overviews and AI Mode",
     "ua": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"},
    {"token": "Bingbot", "costs": "Bing and Copilot",
     "ua": ua_for("bingbot", "2.0", "http://www.bing.com/bingbot.htm")},
    {"token": "OAI-SearchBot", "costs": "ChatGPT search", "ua": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36; compatible; OAI-SearchBot/1.4; +https://openai.com/searchbot"},
    {"token": "ChatGPT-User", "costs": "ChatGPT fetching a page for a user", "ua": ua_for("ChatGPT-User", "1.0", "https://openai.com/bot")},
    {"token": "GPTBot", "costs": "OpenAI model training", "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.4; +https://openai.com/gptbot"},
    {"token": "Claude-SearchBot", "costs": "Claude search", "ua": ua_for("Claude-SearchBot", "1.0", "https://www.anthropic.com")},
    {"token": "Claude-User", "costs": "Claude fetching a page for a user", "ua": ua_for("Claude-User", "1.0", "https://www.anthropic.com")},
    {"token": "ClaudeBot", "costs": "Anthropic model training", "ua": ua_for("ClaudeBot", "1.0", "claudebot@anthropic.com")},
    {"token": "PerplexityBot", "costs": "Perplexity's index", "ua": ua_for("PerplexityBot", "1.0", "https://perplexity.ai/perplexitybot")},
    {"token": "Perplexity-User", "costs": "Perplexity fetching a page for a user",
     "ua": ua_for("Perplexity-User", "1.0", "https://perplexity.ai/perplexity-user")},
    {"token": "Google-Extended", "costs": "Gemini training and grounding in the Gemini app and Vertex AI", "ua": None},
    {"token": "Applebot", "costs": "Siri and Spotlight",
     "ua": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/13.1.1 Safari/605.1.15 (Applebot/0.1; +http://www.apple.com/go/applebot)"},
    {"token": "Applebot-Extended", "costs": "Apple model training", "ua": None},
    {"token": "Meta-ExternalAgent", "costs": "Meta AI training and product indexing", "ua": "meta-externalagent/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler)"},
    {"token": "Amazonbot", "costs": "Amazon training and product use (search answers use Amzn-SearchBot)", "ua": ua_for("Amazonbot", "0.1", "https://developer.amazon.com/support/amazonbot")},
    {"token": "DuckAssistBot", "costs": "DuckDuckGo AI answers", "ua": "DuckAssistBot/1.2; (+http://duckduckgo.com/duckassistbot.html)"},
    {"token": "CCBot", "costs": "Common Crawl, used in many training sets", "ua": "CCBot/2.0 (https://commoncrawl.org/faq/)"},
]


def get(url, ua):
    """(status, headers, text, error). error is set only when no HTTP response came back."""
    req = urllib.request.Request(url, headers={
        "User-Agent": ua,
        "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9,*/*;q=0.8",
        "Accept-Language": "en",
    })
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            charset = r.headers.get_content_charset() or "utf-8"
            return r.status, r.headers, r.read(READ_LIMIT).decode(charset, "replace"), None
    except urllib.error.HTTPError as e:
        charset = (e.headers.get_content_charset() if e.headers else None) or "utf-8"
        body = e.read(READ_LIMIT) if e.fp else b""
        return e.code, e.headers, body.decode(charset, "replace"), None
    except Exception as e:
        return None, None, "", f"{type(e).__name__}: {e}"


class RobotsCache:
    """One robots.txt fetch per origin, kept as parsed groups (None when the file couldn't be judged)."""

    def __init__(self):
        self.seen = {}

    def lookup(self, origin):
        if origin not in self.seen:
            self.seen[origin] = self._load(origin)
        return self.seen[origin]

    @staticmethod
    def _load(origin):
        status, _, body, error = get(origin + "/robots.txt", BROWSER_UA)
        if error:
            return {"status": None, "note": f"unreachable ({error})", "groups": None}
        if status >= 500:
            return {"status": status, "note": "server error; Google treats this as disallowing the whole site", "groups": None}
        if status >= 400:
            return {"status": status, "note": "no robots.txt, so every crawler is allowed", "groups": []}
        return {"status": status, "note": "ok", "groups": parse_robots(body)[0]}


class RawHtml(HTMLParser):
    """What a crawler that doesn't run JavaScript gets out of the page."""

    INVISIBLE = {"script", "style", "noscript", "template", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.invisible = 0
        self.inside_title = False
        self.title_parts = []
        self.words = 0
        self.scripts = 0
        self.robots_meta = []
        self.canonical = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "script":
            self.scripts += 1
        if tag in self.INVISIBLE:
            self.invisible += 1
        elif tag == "title":
            self.inside_title = True
        elif tag == "meta" and a.get("name", "").lower() in ("robots", "googlebot", "bingbot"):
            self.robots_meta.append(a.get("content", "").lower())
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split() and self.canonical is None:
            self.canonical = a.get("href") or None

    def handle_endtag(self, tag):
        if tag in self.INVISIBLE:
            self.invisible = max(0, self.invisible - 1)
        elif tag == "title":
            self.inside_title = False

    def handle_data(self, data):
        if self.inside_title:
            self.title_parts.append(data)
        elif not self.invisible:
            self.words += len(data.split())


def read_html(text):
    page = RawHtml()
    try:
        page.feed(text)
        page.close()
    except Exception:
        pass
    return page


def snippet_controls(page, headers):
    values = list(page.robots_meta)
    if headers is not None:
        values += [v.lower() for v in (headers.get_all("X-Robots-Tag") or [])]
    words = set(re.split(r"[\s,:]+", ",".join(values)))
    return {"noindex": "noindex" in words or "none" in words, "nosnippet": "nosnippet" in words, "raw": values}


def refused(status, text):
    return status is None or status in REFUSED_STATUSES or bool(CHALLENGE.search(text[:CHALLENGE_WINDOW]))


def path_of(url):
    parts = urlsplit(url)
    return (parts.path or "/") + (f"?{parts.query}" if parts.query else "")


def inspect(url, robots_cache):
    parts = urlsplit(url)
    robots = robots_cache.lookup(f"{parts.scheme}://{parts.netloc}")
    status, headers, text, error = get(url, BROWSER_UA)
    page = read_html(text)
    browser_refused = refused(status, text)
    result = {
        "url": url,
        "browser_status": status,
        "browser_error": error,
        "title": re.sub(r"\s+", " ", "".join(page.title_parts)).strip()[:120],
        "canonical": page.canonical,
        "visible_words_raw_html": page.words,
        "script_tags": page.scripts,
        "likely_client_rendered": page.words < THIN_WORDS and page.scripts >= MANY_SCRIPTS,
    }
    result.update(snippet_controls(page, headers))
    result["robots_txt"] = {"status": robots["status"], "note": robots["note"]}
    result["crawlers"] = []
    target = path_of(url)
    for crawler in CRAWLERS:
        if robots["groups"] is None:
            verdict = None
        else:
            verdict = allowed(pick_group(robots["groups"], crawler["token"]), target)[0]
        row = {"crawler": crawler["token"], "purpose": crawler["costs"], "robots": verdict}
        if crawler["ua"]:
            c_status, _, c_text, c_error = get(url, crawler["ua"])
            row["status"] = c_error or c_status
            row["firewall_suspect"] = refused(c_status, c_text) and not browser_refused
        result["crawlers"].append(row)
    return result


def show(result):
    print(f"\n{result['url']}")
    if result["browser_error"]:
        print(f"  browser fetch failed: {result['browser_error']}")
    else:
        print(f"  browser: {result['browser_status']}, title: {result['title'] or '(none)'}")
    print(f"  robots.txt: {result['robots_txt']['note']}")
    print(f"  raw HTML: {result['visible_words_raw_html']} visible words, {result['script_tags']} script tags")
    if result["canonical"]:
        print(f"  canonical: {result['canonical']}")
    if result["noindex"]:
        print("  ! noindex: search engines and AI search won't show this page")
    if result["nosnippet"]:
        print("  ! nosnippet: Google won't quote it in AI Overviews or AI Mode")
    if result["likely_client_rendered"]:
        print("  ! likely client-rendered: little text in the raw HTML and many scripts")
    print(f"  {'crawler':<20}{'robots.txt':<12}{'fetch':<10}blocking it costs")
    labels = {True: "allowed", False: "BLOCKED", None: "unknown"}
    for row in result["crawlers"]:
        if "status" not in row:
            fetched = "token"
        else:
            fetched = f"{row['status']}{'!' if row['firewall_suspect'] else ''}"
        print(f"  {row['crawler']:<20}{labels[row['robots']]:<12}{fetched:<10}{row['purpose']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="+", help="pages to check; a bare host gets https://")
    ap.add_argument("--json", action="store_true", help="print JSON instead of the table")
    args = ap.parse_args()

    cache = RobotsCache()
    results = [inspect(u if re.match(r"^https?://", u, re.IGNORECASE) else "https://" + u, cache) for u in args.urls]

    if args.json:
        print(json.dumps(results, indent=2))
        return 0
    for result in results:
        show(result)
    print("\n'token' means a robots.txt control token with no crawler of its own, so there is nothing to fetch.")
    print("'!' means the crawler's user agent was refused while a browser was not. That is a firewall rule or")
    print("bot verification turning away a borrowed user agent; confirm in CDN settings or logs before acting.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
