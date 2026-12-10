#!/usr/bin/env python3
"""Check whether a site serves Markdown twins to AI agents.

For each URL it asks for the page four ways and reports what came back:

  html     a normal browser request (is there a Link header pointing at a twin?)
  accept   the same URL with `Accept: text/markdown` (what Claude Code and other
           coding agents send)
  suffix   the URL with `.md` appended
  agent    the same URL with an AI agent user agent (default ChatGPT-User).
           Some CDNs verify bots by IP, so a spoofed user agent can get a
           different answer than the real agent would.

It also looks for /llms.txt and /llms-full.txt on each host, and compares the
size of the HTML page with its Markdown twin.

Usage:
  python3 check_markdown.py https://example.com/docs https://example.com/pricing
  python3 check_markdown.py example.com --agent Claude-User --json
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BROWSER_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
AGENT_UAS = {
    "ChatGPT-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot",
    "Claude-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-User/1.0; +Claude-User@anthropic.com)",
    "Perplexity-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Perplexity-User/1.0; +https://perplexity.ai/perplexity-user)",
}
MAX_BYTES = 2_000_000


class _Redirect308(urllib.request.HTTPRedirectHandler):
    def http_error_308(self, req, fp, code, msg, headers):
        return self.http_error_301(req, fp, code, msg, headers)


_OPENER = urllib.request.build_opener(_Redirect308())


def fetch(url, headers, timeout):
    req = urllib.request.Request(url, headers=headers)
    started = time.time()
    try:
        with _OPENER.open(req, timeout=timeout) as resp:
            body = resp.read(MAX_BYTES)
            return {
                "status": resp.status,
                "final_url": resp.geturl(),
                "headers": {k.lower(): v for k, v in resp.headers.items()},
                "body": body.decode("utf-8", "replace"),
                "ms": int((time.time() - started) * 1000),
            }
    except urllib.error.HTTPError as err:
        return {
            "status": err.code,
            "final_url": url,
            "headers": {k.lower(): v for k, v in (err.headers or {}).items()},
            "body": "",
            "ms": int((time.time() - started) * 1000),
        }
    except Exception as err:  # noqa: BLE001
        return {"status": None, "error": str(err), "final_url": url, "headers": {}, "body": "", "ms": None}


def looks_like_markdown(resp):
    ctype = resp["headers"].get("content-type", "").lower()
    body = resp["body"].lstrip()[:2000].lower()
    if resp.get("status") != 200:
        return False
    if "text/markdown" in ctype or "text/x-markdown" in ctype:
        return True
    if "text/plain" in ctype and not body.startswith("<"):
        return body.startswith("#") or "\n#" in body or body.startswith(">")
    return False


def twin_link(headers):
    link = headers.get("link", "")
    for part in link.split(","):
        part = part.strip()
        low = part.lower()
        if "text/markdown" in low or (".md>" in low and "alternate" in low):
            return part.split(";")[0].strip("<> ")
    return None


def normalize(url):
    if "://" not in url:
        url = "https://" + url
    return url


def suffix_url(url):
    parts = urllib.parse.urlsplit(url)
    path = parts.path or "/"
    if path.endswith("/"):
        path = path.rstrip("/") or "/index"
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, path + ".md", parts.query, ""))


def check_url(url, agent, timeout):
    base = {"User-Agent": BROWSER_UA, "Accept": "text/html,application/xhtml+xml"}
    html = fetch(url, base, timeout)
    accept = fetch(url, {"User-Agent": BROWSER_UA, "Accept": "text/markdown, text/html;q=0.5"}, timeout)
    suffix = fetch(suffix_url(url), {"User-Agent": BROWSER_UA, "Accept": "*/*"}, timeout)
    agent_resp = fetch(url, {"User-Agent": AGENT_UAS[agent], "Accept": "*/*"}, timeout)

    md_resp = next((r for r in (accept, suffix, agent_resp) if looks_like_markdown(r)), None)
    vary = accept["headers"].get("vary", "").lower()
    result = {
        "url": url,
        "html_status": html.get("status"),
        "html_bytes": len(html["body"].encode("utf-8")),
        "link_to_twin": twin_link(html["headers"]),
        "accept_markdown": looks_like_markdown(accept),
        "suffix_markdown": looks_like_markdown(suffix),
        "agent_markdown": looks_like_markdown(agent_resp),
        "agent": agent,
        "agent_status": agent_resp.get("status"),
        "vary_accept": "accept" in vary,
        "md_bytes": len(md_resp["body"].encode("utf-8")) if md_resp else None,
        "md_noindex": bool(md_resp and "noindex" in md_resp["headers"].get("x-robots-tag", "").lower()),
        "problems": [],
    }
    if html.get("status") != 200:
        result["problems"].append("page returned %s to a browser" % html.get("status"))
    if not md_resp:
        result["problems"].append("no Markdown twin by Accept header, .md suffix or agent user agent")
    else:
        if result["accept_markdown"] and not result["vary_accept"]:
            result["problems"].append("Markdown served on Accept but no `Vary: Accept`, so a CDN can cache the wrong version")
        if not result["accept_markdown"]:
            result["problems"].append("`Accept: text/markdown` still gets HTML (coding agents send this header)")
        if not result["link_to_twin"]:
            result["problems"].append("HTML has no `Link: <...md>; rel=\"alternate\"` header pointing at the twin")
    if agent_resp.get("status") in (401, 403, 429, 503):
        result["problems"].append("%s user agent got %s (check CDN bot rules; spoofed agents can be refused on purpose)" % (agent, agent_resp.get("status")))
    return result


def check_host(url, timeout):
    parts = urllib.parse.urlsplit(url)
    root = "%s://%s" % (parts.scheme, parts.netloc)
    out = {}
    for name in ("llms.txt", "llms-full.txt"):
        resp = fetch("%s/%s" % (root, name), {"User-Agent": BROWSER_UA, "Accept": "*/*"}, timeout)
        ok = resp.get("status") == 200 and not resp["body"].lstrip().startswith("<")
        out[name] = {"status": resp.get("status"), "found": ok, "bytes": len(resp["body"].encode("utf-8")) if ok else 0}
    return root, out


def main():
    ap = argparse.ArgumentParser(description="Check whether pages serve Markdown twins to AI agents.")
    ap.add_argument("urls", nargs="+", help="page URLs or bare domains")
    ap.add_argument("--agent", default="ChatGPT-User", choices=sorted(AGENT_UAS), help="agent user agent to try")
    ap.add_argument("--timeout", type=float, default=15.0)
    ap.add_argument("--json", action="store_true", help="print JSON instead of a table")
    args = ap.parse_args()

    urls = [normalize(u) for u in args.urls]
    pages = [check_url(u, args.agent, args.timeout) for u in urls]
    hosts = {}
    for u in urls:
        root, info = check_host(u, args.timeout)
        hosts.setdefault(root, info)

    if args.json:
        print(json.dumps({"pages": pages, "hosts": hosts}, indent=2))
        return 0

    def yn(v):
        return "yes" if v else "no"

    for p in pages:
        print(p["url"])
        print("  HTML %s, %d bytes" % (p["html_status"], p["html_bytes"]))
        print("  Accept: text/markdown -> %s   .md suffix -> %s   %s -> %s"
              % (yn(p["accept_markdown"]), yn(p["suffix_markdown"]), p["agent"], yn(p["agent_markdown"])))
        print("  Link header to twin: %s   Vary: Accept: %s" % (p["link_to_twin"] or "none", yn(p["vary_accept"])))
        if p["md_bytes"] and p["html_bytes"]:
            print("  Markdown is %d bytes, %.0f%% smaller than the HTML" % (p["md_bytes"], 100 - 100.0 * p["md_bytes"] / p["html_bytes"]))
        for prob in p["problems"]:
            print("  ! " + prob)
    for root, info in hosts.items():
        print("%s  llms.txt: %s  llms-full.txt: %s" % (root, yn(info["llms.txt"]["found"]), yn(info["llms-full.txt"]["found"])))
    return 0 if all(not p["problems"] for p in pages) else 1


if __name__ == "__main__":
    sys.exit(main())
