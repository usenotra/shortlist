#!/usr/bin/env python3
"""Search Console regex filters for AI-search work: ready-to-open filter URLs, and a classifier that
turns a query export into buckets and prompt candidates.

Usage:
  python3 gsc_filters.py list
  python3 gsc_filters.py urls --property sc-domain:example.com --brand "Example" [--aliases "Example HQ,examplehq"] [--account 0]
  python3 gsc_filters.py classify Queries.csv --brand "Example" [--aliases ...] [--min-impressions 10] [--prompts-out geo/prompt-candidates.md]

Search Console keeps filters in the address: `query=~<regex>` matches, `query=_<regex>` doesn't
match, same for `page=`. Opening such a URL applies the filter. The generative AI report
(`/performance/search-analytics/ai`) only filters by page; a query filter there errors. Regex is RE2
and case-insensitive by default; `(?-i)` makes it case-sensitive. AI Overviews and AI Mode clicks and
impressions are inside the normal Performance report's "Web" search type, so these query filters
already include them.

`classify` reads a Search Console export (Queries.csv from the Performance report, or a JSON list of
rows with query/clicks/impressions, e.g. saved from Notra's get_geo_search_console). Filters come from
data/gsc_filters.json (Notra's GSC Saved Filters extension, MIT). Standard library only.
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import defaultdict
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ORIGIN = "https://search.google.com"
PROMPT_BUCKETS = ["Questions", "Conversational queries (8+ words)", "AI-style prompts (10+ words)", "Prompt phrasing",
                  "Comparisons and alternatives", "Recommendation asks", "Switching from a competitor",
                  "Commercial intent", "How-to and guides", "Troubleshooting", "Contains a question mark"]


def load_filters():
    with open(os.path.join(HERE, "data", "gsc_filters.json"), encoding="utf-8") as f:
        return json.load(f)["filters"]


def compile_re2(expr):
    flags = re.IGNORECASE
    if expr.startswith("(?-i)"):
        expr, flags = expr[5:], 0
    try:
        return re.compile(expr, flags)
    except re.error:
        return None


def brand_regex(brand, aliases):
    names = [brand] + [a.strip() for a in aliases.split(",") if a.strip()]
    parts = set()
    for n in names:
        words = re.split(r"[\s\-_.]+", n.strip().lower())
        words = [re.escape(w) for w in words if w]
        if words:
            parts.add(r"[\s\-_.]?".join(words))
    return "|".join(sorted(parts, key=len, reverse=True))


def report_url(prop, account, ai=False):
    acct = f"/u/{account}" if account is not None else ""
    path = "/search-console/performance/search-analytics" + ("/ai" if ai else "")
    return f"{ORIGIN}{acct}{path}?resource_id={quote(prop, safe='')}"


def filter_url(prop, account, dimension, expr, negate=False, ai=False):
    return report_url(prop, account, ai) + f"&{dimension}=" + quote(("_" if negate else "~") + expr, safe="")


def cmd_list(_):
    for f in load_filters():
        print(f"{f['dimension']:<6} {'NOT ' if f['negate'] else ''}{f['name']}\n       {f['expression']}")


def cmd_urls(args):
    acct = args.account
    print(f"# Search Console filter URLs for {args.property}\n")
    if args.brand:
        b = brand_regex(args.brand, args.aliases)
        print(f"Brand queries\n  {filter_url(args.property, acct, 'query', b)}")
        print(f"Non-brand queries\n  {filter_url(args.property, acct, 'query', b, negate=True)}\n")
    for f in load_filters():
        print(f"{f['name']} ({f['dimension']}{', not' if f['negate'] else ''})\n  {filter_url(args.property, acct, f['dimension'], f['expression'], f['negate'])}")
    print("\n# Generative AI report (page filters only)\n")
    print(f"All pages\n  {report_url(args.property, acct, ai=True)}")
    for f in load_filters():
        if f["dimension"] == "page":
            print(f"{f['name']}\n  {filter_url(args.property, acct, 'page', f['expression'], f['negate'], ai=True)}")
    if args.page_regex:
        print(f"Custom page regex\n  {filter_url(args.property, acct, 'page', args.page_regex, ai=True)}")


def num(v):
    try:
        return float(str(v).replace(",", "").replace("%", "") or 0)
    except ValueError:
        return 0.0


def load_queries(path):
    rows = []
    if path.endswith(".json"):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            data = data.get("structuredContent", data)
            for k in ("rows", "queries", "data", "results", "items"):
                if isinstance(data.get(k), list):
                    data = data[k]
                    break
        for r in data if isinstance(data, list) else []:
            q = r.get("query") or (r.get("keys") or [None])[0]
            if q:
                rows.append({"query": q, "clicks": num(r.get("clicks")), "impressions": num(r.get("impressions")),
                             "position": num(r.get("position"))})
        return rows
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = {c.lower(): c for c in reader.fieldnames or []}
        qcol = next((cols[c] for c in cols if "quer" in c or c in ("query", "keyword")), None)
        if not qcol:
            raise SystemExit(f"No query column in {path}: {reader.fieldnames}")
        ccol = next((cols[c] for c in cols if c.startswith("click")), None)
        icol = next((cols[c] for c in cols if c.startswith("impression")), None)
        pcol = next((cols[c] for c in cols if c.startswith("position")), None)
        for r in reader:
            rows.append({"query": r[qcol], "clicks": num(r.get(ccol)), "impressions": num(r.get(icol)),
                         "position": num(r.get(pcol))})
    return rows


def guess_type(q):
    if re.search(r"\b(alternatives?|instead of|similar to|like)\b", q, re.I):
        return "alternatives"
    if re.search(r"\b(vs|versus|compare|comparison|better than)\b", q, re.I):
        return "vs"
    if re.search(r"\b(pricing|price|cost|cheap|cheapest|free|budget)\b", q, re.I):
        return "price"
    if re.search(r"^(how|what('s| is) the (best )?way)\b|\b(how to|tutorial|guide|step by step)\b", q, re.I):
        return "howto"
    if re.search(r"\b(for (a|an|my|our|small|startups?|agenc|teams?|enterprise)|\d+ (person|people|employee))", q, re.I):
        return "persona"
    return "best"


def cmd_classify(args):
    rows = [r for r in load_queries(args.file) if r["impressions"] >= args.min_impressions]
    if not rows:
        raise SystemExit("No queries at or above --min-impressions.")
    filters = [(f, compile_re2(f["expression"])) for f in load_filters() if f["dimension"] == "query"]
    brand_re = compile_re2(brand_regex(args.brand, args.aliases)) if args.brand else None
    buckets = defaultdict(lambda: [0, 0.0, 0.0])
    candidates = []
    total = [len(rows), sum(r["clicks"] for r in rows), sum(r["impressions"] for r in rows)]
    for r in rows:
        q = r["query"]
        is_brand = bool(brand_re and brand_re.search(q))
        tags = []
        for f, rx in filters:
            if rx and bool(rx.search(q)) != f["negate"]:
                tags.append(f["name"])
        groups = tags + (["Brand"] if is_brand else ["Non-brand"] if brand_re else [])
        for t in groups:
            b = buckets[t]
            b[0] += 1
            b[1] += r["clicks"]
            b[2] += r["impressions"]
        head_to_head = "Comparisons and alternatives" in tags or "Switching from a competitor" in tags
        if not is_brand and any(t in PROMPT_BUCKETS for t in tags) and (head_to_head or len(q.split()) >= args.min_words):
            candidates.append((r, tags))
    print(f"{total[0]} queries, {total[1]:.0f} clicks, {total[2]:.0f} impressions (min impressions {args.min_impressions})\n")
    print(f"{'bucket':<38} {'queries':>8} {'clicks':>9} {'impr.':>10} {'share of impr.':>15}")
    for name, (n, c, i) in sorted(buckets.items(), key=lambda x: -x[1][2]):
        print(f"{name:<38} {n:>8} {c:>9.0f} {i:>10.0f} {i / total[2]:>14.0%}")
    candidates.sort(key=lambda x: -x[0]["impressions"])
    top = candidates[: args.top]
    print(f"\nPrompt candidates (non-brand, question/conversational/comparison-shaped, top {len(top)} by impressions):")
    for r, tags in top:
        print(f"  {r['impressions']:>7.0f} impr  pos {r['position']:>5.1f}  [{guess_type(r['query'])}]  {r['query']}")
    if args.prompts_out:
        with open(args.prompts_out, "w", encoding="utf-8") as f:
            f.write("<!-- From Search Console. Rewrite each as a person would ask an assistant, set words to category or buyer, then move the keepers into geo/prompts.md. -->\n\n")
            f.write("| id | prompt | type | words | impressions | position | source query |\n|---|---|---|---|---|---|---|\n")
            for i, (r, _) in enumerate(top, 1):
                q = r["query"].replace("|", " ")
                f.write(f"| c{i:02d} | {q} | {guess_type(q)} |  | {r['impressions']:.0f} | {r['position']:.1f} | {q} |\n")
        print(f"\nWrote {len(top)} candidates to {args.prompts_out}")
    print("\nSearch Console data mixes AI Overviews and AI Mode with ordinary results; it shows demand, not what AI answered.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    u = sub.add_parser("urls")
    u.add_argument("--property", required=True, help="sc-domain:example.com or https://www.example.com/")
    u.add_argument("--brand", default="")
    u.add_argument("--aliases", default="")
    u.add_argument("--account", type=int, help="Google account index for /u/<n>/ URLs")
    u.add_argument("--page-regex", help="extra page regex for the generative AI report")
    c = sub.add_parser("classify")
    c.add_argument("file")
    c.add_argument("--brand", default="")
    c.add_argument("--aliases", default="")
    c.add_argument("--min-impressions", type=float, default=0)
    c.add_argument("--min-words", type=int, default=4)
    c.add_argument("--top", type=int, default=40)
    c.add_argument("--prompts-out")
    args = ap.parse_args()
    {"list": cmd_list, "urls": cmd_urls, "classify": cmd_classify}[args.cmd](args)


if __name__ == "__main__":
    main()
