#!/usr/bin/env python3
"""Is a rate, or the change between two rates, bigger than the noise?

Usage:
  python3 rate_compare.py 34/120                 one rate with its 95% interval
  python3 rate_compare.py 0.28:150               same, as rate:n
  python3 rate_compare.py 34/120 21/118          two-proportion z-test from raw counts (k/n each):
                                                 before vs after, or brand vs competitor
  python3 rate_compare.py --csv rows.csv --by engine --flag mentioned
                                                 rate per group from a CSV with a 0/1 or true/false column

Uses the Wilson score interval for each rate and a two-proportion z-test for the difference,
so it behaves at small n and near 0% or 100%. Standard library only.
"""
import argparse
import csv
import math
import sys
from collections import defaultdict

Z = 1.96


def parse(spec):
    if "/" in spec:
        k, n = spec.split("/", 1)
        k, n = int(k), int(n)
    elif ":" in spec:
        p, n = spec.split(":", 1)
        n = int(n)
        p = float(p.rstrip("%"))
        p = p / 100 if p > 1 else p
        k = round(p * n)
    else:
        raise SystemExit(f"Can't read {spec!r}; use k/n or rate:n")
    if n <= 0 or k < 0 or k > n:
        raise SystemExit(f"Bad counts in {spec!r}")
    return k, n


def wilson(k, n):
    p = k / n
    denom = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denom
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def describe(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {k / n:.1%} (95% interval {lo:.1%} to {hi:.1%}, ±{(hi - lo) / 2 * 100:.0f} pts)"


def compare(a, b):
    (k1, n1), (k2, n2) = a, b
    p1, p2 = k1 / n1, k2 / n2
    pooled = (k1 + k2) / (n1 + n2)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2)) if 0 < pooled < 1 else 0
    z = (p2 - p1) / se if se else 0.0
    pval = math.erfc(abs(z) / math.sqrt(2)) if se else 1.0
    diff = (p2 - p1) * 100
    se_diff = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    lo, hi = diff - Z * se_diff * 100, diff + Z * se_diff * 100
    if pval < 0.05:
        verdict = "a real difference (p < 0.05)"
    elif pval < 0.2:
        verdict = "suggestive, not confirmed; collect more checks"
    else:
        verdict = "no detectable change at this sample size"
    return diff, lo, hi, z, pval, verdict


def truthy(v):
    return str(v).strip().lower() in {"1", "true", "yes", "y", "t", "recommended"}


def from_csv(path, by, flag):
    groups = defaultdict(lambda: [0, 0])
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if flag not in row:
                raise SystemExit(f"No column {flag!r} in {path}")
            key = row.get(by, "") if by else "all"
            groups[key][1] += 1
            groups[key][0] += truthy(row[flag])
    width = max(len(k) for k in groups) if groups else 3
    for key, (k, n) in sorted(groups.items(), key=lambda x: -x[1][1]):
        print(f"{key:<{width}}  {describe(k, n)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rates", nargs="*")
    ap.add_argument("--csv")
    ap.add_argument("--by")
    ap.add_argument("--flag")
    args = ap.parse_args()
    if args.csv:
        if not args.flag:
            raise SystemExit("--csv needs --flag <column>")
        from_csv(args.csv, args.by, args.flag)
        return
    if len(args.rates) == 1:
        print(describe(*parse(args.rates[0])))
    elif len(args.rates) == 2:
        a, b = parse(args.rates[0]), parse(args.rates[1])
        diff, lo, hi, z, pval, verdict = compare(a, b)
        print(f"A: {describe(*a)}")
        print(f"B: {describe(*b)}")
        print(f"B − A: {diff:+.1f} pts (95% interval {lo:+.1f} to {hi:+.1f})")
        print(f"Two-proportion z-test: z = {z:+.2f}, p = {pval:.3f} (two-sided): {verdict}")
    else:
        ap.print_help()
        sys.exit(2)


if __name__ == "__main__":
    main()
