#!/usr/bin/env python3
"""What could this repository's listener tests have detected?

For each failed listener test that publishes a two-group proportion comparison,
compute the minimum detectable risk ratio: holding the comparison group exactly
as published, the smallest cue-group rate that reaches p < 0.05 by a two-sided
Fisher exact test, as a ratio to the comparison group's published rate.

Reads experiments/listener-power-rows.csv, which carries one line per page in
theories/failed/ with its disposition and, where published, the two-group counts
and the sentence they were taken from.

Plan: experiments/listener-power-plan.md
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import statistics
import sys
from collections import Counter
from math import comb

ALPHA = 0.05
MIN_EXTRACTED = 10  # below this the plan abstains on the median


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p for the table [[a, b], [c, d]]."""
    n = a + b + c + d
    row1, col1 = a + b, a + c
    total = comb(n, col1)

    def prob(x: int) -> float:
        return comb(row1, x) * comb(n - row1, col1 - x) / total

    lo = max(0, col1 - (n - row1))
    hi = min(col1, row1)
    observed = prob(a)
    # Sum every table at least as extreme, with a tolerance for float equality.
    return min(1.0, sum(prob(x) for x in range(lo, hi + 1) if prob(x) <= observed * (1 + 1e-9)))


def minimum_detectable(cue_n: int, cmp_k: int, cmp_n: int) -> tuple[int, float] | None:
    """Smallest cue-group success count reaching p < ALPHA above the comparison rate."""
    base = cmp_k / cmp_n
    for k in range(cue_n + 1):
        if k / cue_n <= base:
            continue
        if fisher_two_sided(k, cue_n - k, cmp_k, cmp_n - cmp_k) < ALPHA:
            return k, k / cue_n
    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--rows", default="experiments/listener-power-rows.csv")
    parser.add_argument(
        "--without",
        default="fast-listener.md",
        help="page seen before the plan was frozen; results are shown with and without it",
    )
    args = parser.parse_args()

    rows = list(csv.DictReader(pathlib.Path(args.rows).open(encoding="utf-8", newline="")))
    counts = Counter(r["disposition"] for r in rows)
    print(f"pages in theories/failed/: {len(rows)}")
    for name, n in counts.most_common():
        print(f"  {name:<24} {n:3d}")
    in_scope = counts["listener-2x2"] + counts["listener-no-two-group"]
    print()
    print(f"in-scope listener tests: {in_scope}")
    print(f"  publishing a two-group comparison: {counts['listener-2x2']}")
    print(f"  publishing none:                   {counts['listener-no-two-group']}"
          f"  ({counts['listener-no-two-group'] / in_scope:.0%})")
    print(f"pages whose summary is a byline, no result stated: {counts['no-summary']}")
    print()

    results, undefined = [], []
    for row in rows:
        if row["disposition"] != "listener-2x2":
            continue
        cue_k, cue_n = int(row["cue_k"]), int(row["cue_n"])
        cmp_k, cmp_n = int(row["cmp_k"]), int(row["cmp_n"])
        base = cmp_k / cmp_n
        observed = cue_k / cue_n
        if base == 0:
            undefined.append((row["page"], "comparison-group rate is zero"))
            print(f"{row['page']:<22} cue {cue_k}/{cue_n}  comparison {cmp_k}/{cmp_n}"
                  f"  MDRR undefined (comparison rate 0)")
            continue
        found = minimum_detectable(cue_n, cmp_k, cmp_n)
        if found is None:
            undefined.append((row["page"], "no cue-group count reaches p < 0.05"))
            print(f"{row['page']:<22} cue {cue_k}/{cue_n}  comparison {cmp_k}/{cmp_n}"
                  f"  MDRR unreachable: even {cue_n}/{cue_n} does not reach p < {ALPHA}")
            continue
        k, rate = found
        mdrr = rate / base
        results.append((row["page"], mdrr))
        print(f"{row['page']:<22} cue {cue_k}/{cue_n} ({observed:.0%})  comparison {cmp_k}/{cmp_n}"
              f" ({base:.0%})  needs {k}/{cue_n} ({rate:.0%})  MDRR {mdrr:.2f}x")

    print()
    print(f"MDRR computed for {len(results)} of {counts['listener-2x2']} two-group tests;"
          f" {len(undefined)} undefined")
    for page, why in undefined:
        print(f"  undefined: {page} — {why}")
    print()

    if counts["listener-2x2"] < MIN_EXTRACTED:
        print(f"EXTRACTED {counts['listener-2x2']} < {MIN_EXTRACTED}: the plan abstains.")
        print("No median is claimed. The per-test figures above stand on their own.")
    else:
        print(f"median MDRR: {statistics.median(m for _, m in results):.2f}x")

    kept = [(p, m) for p, m in results if p != args.without]
    if kept and len(kept) != len(results):
        print(f"\nfor reference, excluding {args.without} (seen before the plan was frozen):"
              f" {len(kept)} tests, range {min(m for _, m in kept):.2f}x–{max(m for _, m in kept):.2f}x")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
