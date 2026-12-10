#!/usr/bin/env python3
"""Check whether a site's robots.txt (and CDN) lets AI crawlers, search bots and assistants in.

Usage:
  python3 check_robots.py example.com [--paths / /pricing /blog/ /docs/] [--fetch] [--json] [--out geo/robots.json]
  python3 check_robots.py example.com --robots-file ./robots.txt      test a draft before shipping it

Agent list: Notra's AI agent registry (data/notra_ai_agents.json, from @usenotra/sdk) plus the
search bots and control tokens that decide AI visibility (data/extra_agents.json, cross-checked
against Promptwatch's bot directory). Matching follows RFC 9309: the most specific user-agent group
wins (a bot named in its own group ignores `*`), the longest matching path wins, Allow wins ties,
`*` and `$` wildcards. Also reports Cloudflare-style Content-Signal lines, sitemaps, and how the
robots.txt itself responds (a 5xx makes Google treat the whole site as disallowed).

--fetch requests the homepage as a browser and as each crawler's user agent to spot CDN or firewall
blocks. The requests come from your IP with a spoofed user agent, so a 403 can mean the CDN verifies
real bots by IP. Confirm in the CDN's bot settings or logs before changing anything.
Standard library only.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
BROWSER_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36"
NO_ROBOTS = {
    "ChatGPT-User": "OpenAI says robots.txt may not apply to user-initiated fetches",
    "Perplexity-User": "Perplexity says it generally ignores robots.txt for user requests",
}
RETIRED = {"claude-web", "anthropic-ai"}
ORDER = {"search-index": 0, "assistant-browse": 1, "control-token": 2, "training-crawler": 3, "retired": 4}
IMPACT = {
    "search-index": "CRITICAL: the engine can't index these pages, so it can't cite them",
    "assistant-browse": "HIGH: assistants can't read these pages live while answering",
    "control-token": "CHECK: see notes for what this token controls",
    "training-crawler": "CHOICE: training only; doesn't remove the site from AI answers",
    "retired": "NONE: the vendor retired this token, so rules naming it have no effect",
}


class _Redirect(urllib.request.HTTPRedirectHandler):
    def http_error_308(self, req, fp, code, msg, headers):
        return self.http_error_301(req, fp, 301, msg, headers)


OPENER = urllib.request.build_opener(_Redirect)


def get(url, ua=BROWSER_UA, limit=600_000):
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "text/html,*/*"})
    try:
        with OPENER.open(req, timeout=20) as r:
            return r.status, r.read(limit), r.geturl()
    except urllib.error.HTTPError as e:
        try:
            body = e.read(20000)
        except Exception:
            body = b""
        return e.code, body, url
    except Exception as e:
        return None, str(e).encode(), url


def robots_token(ua):
    t = ua.strip().rstrip("/")
    if not t or " " in t or "(" in t or ";" in t or t.lower().startswith("mozilla"):
        return None
    return t


def load_agents():
    agents = []
    with open(os.path.join(HERE, "data", "notra_ai_agents.json"), encoding="utf-8") as f:
        for a in json.load(f)["agents"]:
            tokens = [t for t in (robots_token(u) for u in a.get("userAgents", [])) if t]
            if a.get("match") == "exact" and a.get("agent") in ("Gemini",):
                tokens = []
            category = "retired" if a["agent"].lower() in RETIRED else a.get("category", "")
            agents.append({"agent": a["agent"], "vendor": a.get("vendor", ""), "category": category,
                           "tokens": tokens, "confidence": a.get("confidence", ""), "source": a.get("source", "")})
    with open(os.path.join(HERE, "data", "extra_agents.json"), encoding="utf-8") as f:
        known = {a["agent"].lower() for a in agents}
        for a in json.load(f)["agents"]:
            if a["agent"].lower() in known:
                continue
            agents.append({"agent": a["agent"], "vendor": a.get("vendor", ""), "category": a.get("category", ""),
                           "tokens": a.get("robotsTokens", []), "feeds": a.get("feeds", ""),
                           "verifiedByIp": a.get("verifiedByIp", False), "source": a.get("source", "")})
    return agents


def parse_robots(text):
    groups, signals, sitemaps = [], [], []
    current, last_was_agent = None, False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = line.split(":", 1)
        key, val = key.strip().lower(), val.strip()
        if key == "user-agent":
            if current is None or not last_was_agent:
                current = {"agents": [], "rules": []}
                groups.append(current)
            current["agents"].append(val.lower())
            last_was_agent = True
            continue
        last_was_agent = False
        if key in ("allow", "disallow") and current is not None:
            current["rules"].append((key, val))
        elif key == "sitemap":
            sitemaps.append(val)
        elif key == "content-signal":
            signals.append(val)
    return groups, signals, sitemaps


def pick_group(groups, token):
    t = token.lower()
    named = [g for g in groups if t in g["agents"]]
    if not named:
        named = [g for g in groups if any(a != "*" and a in t for a in g["agents"])]
    if named:
        merged = {"agents": sorted({a for g in named for a in g["agents"]}), "rules": [r for g in named for r in g["rules"]], "named": True}
        return merged
    star = [g for g in groups if "*" in g["agents"]]
    if star:
        return {"agents": ["*"], "rules": [r for g in star for r in g["rules"]], "named": False}
    return None


def rule_regex(path):
    anchored = path.endswith("$")
    body = re.escape(path[:-1] if anchored else path).replace(r"\*", ".*")
    return re.compile("^" + body + ("$" if anchored else ""))


def allowed(group, path):
    if group is None:
        return True, None
    best = None
    for kind, rule in group["rules"]:
        if kind == "disallow" and rule == "":
            continue
        if rule_regex(rule).match(path):
            length = len(rule.rstrip("$"))
            if best is None or length > best[0] or (length == best[0] and kind == "allow"):
                best = (length, kind, rule)
    if best is None:
        return True, None
    return best[1] == "allow", f"{best[1].capitalize()}: {best[2]}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site")
    ap.add_argument("--paths", nargs="*", default=["/", "/pricing", "/blog/", "/docs/"])
    ap.add_argument("--robots-file", help="test a local robots.txt instead of the live one")
    ap.add_argument("--fetch", action="store_true", help="also fetch the homepage as each crawler")
    ap.add_argument("--all", action="store_true", help="list every agent, not only blocked ones")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out")
    args = ap.parse_args()

    site = args.site if "://" in args.site else "https://" + args.site
    origin = f"{urlparse(site).scheme}://{urlparse(site).netloc}"
    report = {"site": origin, "paths": args.paths, "agents": [], "issues": []}

    if args.robots_file:
        text, status = open(args.robots_file, encoding="utf-8").read(), "local file"
    else:
        status, body, final = get(origin + "/robots.txt", ua="Mozilla/5.0 (compatible; shortlist-robots-check)")
        text = body.decode("utf-8", "ignore") if status == 200 else ""
        report["robots_final_url"] = final
    report["robots_status"] = status
    if status not in (200, "local file"):
        if isinstance(status, int) and status >= 500:
            report["issues"].append(f"robots.txt returns {status}: Google treats that as 'don't crawl the site'. Fix it first.")
        elif status in (401, 403):
            report["issues"].append(f"robots.txt returns {status}: crawlers may treat the site as fully allowed or fully blocked depending on the bot.")
        else:
            report["issues"].append(f"robots.txt returns {status}: every crawler is allowed by default.")

    groups, signals, sitemaps = parse_robots(text)
    report["content_signals"] = signals
    report["sitemaps"] = sitemaps
    if not sitemaps and text:
        report["issues"].append("No Sitemap: line in robots.txt.")
    for s in signals:
        if re.search(r"search\s*=\s*no", s, re.I):
            report["issues"].append(f"Content-Signal '{s}' opts out of search use. Check this is intended (often a CDN-managed robots.txt).")
    if re.search(r"(?im)^#.*(cloudflare|managed)", text) or any("ai-train" in s for s in signals):
        report["managed_hint"] = "This robots.txt looks CDN-managed (Cloudflare). Rules may be prepended outside your codebase."

    homepage_status = None
    if args.fetch:
        homepage_status, _, _ = get(origin + "/")
        report["browser_homepage_status"] = homepage_status

    for a in sorted(load_agents(), key=lambda x: (ORDER.get(x["category"], 9), x["vendor"], x["agent"])):
        entry = {k: a.get(k) for k in ("agent", "vendor", "category", "tokens", "feeds", "source") if a.get(k)}
        if not a["tokens"]:
            entry["robots"] = "n/a (identified by full user agent; doesn't use a robots.txt token)"
            report["agents"].append(entry)
            continue
        per_path = {}
        for token in a["tokens"]:
            group = pick_group(groups, token)
            entry["group"] = "named" if group and group.get("named") else ("*" if group else "none")
            for p in args.paths:
                ok, rule = allowed(group, p)
                if p not in per_path or not ok:
                    per_path[p] = {"allowed": ok, "rule": rule}
        entry["paths"] = per_path
        blocked = [p for p, v in per_path.items() if not v["allowed"]]
        entry["blocked_paths"] = blocked
        if a["agent"] in NO_ROBOTS:
            entry["note"] = NO_ROBOTS[a["agent"]]
        if blocked:
            entry["impact"] = IMPACT.get(a["category"], "")
            if a["agent"] in NO_ROBOTS:
                entry["impact"] = "LOW: user-initiated fetches may ignore robots.txt, so this rule may do nothing; it doesn't control search inclusion"
            if a["agent"] == "Google-Extended":
                entry["impact"] = "CHECK: blocks Gemini training AND grounding in the Gemini app and Vertex AI; AI Overviews are unaffected"
            elif a["agent"] == "Applebot-Extended":
                entry["impact"] = "CHOICE: Apple training only; doesn't remove pages from Apple search"
        if args.fetch and not a.get("verifiedByIp") and homepage_status:
            ua = f"Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; {a['tokens'][0]}/1.0)"
            st, body, _ = get(origin + "/", ua=ua, limit=40000)
            challenge = bool(re.search(rb"cf-chl|challenge-platform|captcha|Just a moment", body or b"", re.I))
            entry["fetch_status"] = st
            if st != homepage_status or challenge:
                entry["fetch_note"] = f"homepage {st} for this user agent vs {homepage_status} for a browser" + (" (challenge page)" if challenge else "")
        report["agents"].append(entry)

    crit = [e for e in report["agents"] if e.get("blocked_paths") and e["category"] in ("search-index", "assistant-browse") and e["agent"] not in NO_ROBOTS]
    for e in crit:
        report["issues"].append(f"{e['agent']} ({e['vendor']}, {e['category']}) blocked on {', '.join(e['blocked_paths'])} by {e['paths'][e['blocked_paths'][0]]['rule']} [{e.get('group')} group]")
    fetch_blocks = [e for e in report["agents"] if e.get("fetch_note")]
    for e in fetch_blocks:
        report["issues"].append(f"{e['agent']}: {e['fetch_note']}. Possible CDN/firewall block or IP verification; confirm in CDN logs.")

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
    if args.json:
        print(json.dumps(report, indent=2))
        return

    print(f"AI crawler access for {origin} (robots.txt: {status}; {len(groups)} user-agent groups; paths {' '.join(args.paths)})\n")
    current = None
    for e in report["agents"]:
        if "paths" not in e:
            continue
        if not args.all and not e.get("blocked_paths") and not e.get("fetch_note"):
            continue
        if e["category"] != current:
            current = e["category"]
            print(f"[{current}]")
        state = "blocked " + ",".join(e["blocked_paths"]) if e.get("blocked_paths") else "allowed"
        line = f"  {e['agent']:<28} {e['vendor']:<14} {state}"
        if e.get("impact"):
            line += f"  · {e['impact']}"
        if e.get("note"):
            line += f"  · {e['note']}"
        if e.get("fetch_note"):
            line += f"  · {e['fetch_note']}"
        print(line)
    counted = [e for e in report["agents"] if "paths" in e]
    blocked_n = sum(1 for e in counted if e.get("blocked_paths"))
    print(f"\n{len(counted)} agents with robots tokens checked; {blocked_n} blocked on at least one path."
          + ("" if args.all else " Use --all to list every agent."))
    if signals:
        print(f"Content-Signal: {' | '.join(signals)}")
    if report.get("managed_hint"):
        print(report["managed_hint"])
    print(f"Sitemaps: {', '.join(sitemaps) or 'none listed'}")
    print("\nIssues:" if report["issues"] else "\nNo blocking issues for search or assistant bots.")
    for i in report["issues"]:
        print(f"- {i}")


if __name__ == "__main__":
    main()
