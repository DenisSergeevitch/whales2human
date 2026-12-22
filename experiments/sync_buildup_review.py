#!/usr/bin/env python3
"""After review of T-1002: one view per exchange, and two omissions repaired.

Written after the frozen run, in answer to the review by @siriusfreak on
PR #1002. Some eligible recordings are the same exchange heard on two tags
that day. The repository's rule is never to count two views as independent
evidence, and the frozen scorer counted both. This script finds those groups,
rescores every way of keeping one view per group with the frozen instrument,
and prints two things the first report left out: the result without the
largest exchange, and the effect of the role filter the scorer applied.
After the maintainer's review it also prints both corrections together:
one view per exchange with every role counted, as the plan is worded.

Plan and page: experiments/sync-buildup-plan.md, theories/failed/sync-buildup.md
"""
from __future__ import annotations

import argparse
import itertools
import math
import pathlib
import sys
from bisect import bisect_left
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sync_buildup as sb  # noqa: E402

TOLERANCE = 0.1     # seconds, after removing the pair's own clock offset
MIN_SHARE = 0.8     # share of the shorter view's onsets that must match


def tag(key: str) -> str:
    return key.split("_")[0][:-3]


def offset_and_matches(a, b):
    """Clock offset b - a that aligns most onsets, and how many align."""
    ta, tb = sorted(t for _, t in a), sorted(t for _, t in b)
    votes = Counter(round(y - x, 1) for x in ta for y in tb)
    guess = votes.most_common(1)[0][0]
    close = sorted(y - x for x in ta for y in tb if abs((y - x) - guess) <= 0.25)
    offset = close[len(close) // 2]
    hit = 0
    for x in ta:
        i = bisect_left(tb, x + offset)
        if any(0 <= j < len(tb) and abs(tb[j] - x - offset) <= TOLERANCE for j in (i - 1, i)):
            hit += 1
    return offset, hit


def duplicate_groups(exchanges, eligible):
    groups = []
    for a, b in itertools.combinations(sorted(eligible), 2):
        if exchanges[a][0] != exchanges[b][0] or tag(a) == tag(b):
            continue
        offset, hit = offset_and_matches(exchanges[a][1], exchanges[b][1])
        shorter = min(len(exchanges[a][1]), len(exchanges[b][1]))
        if hit / shorter >= MIN_SHARE:
            groups.append((a, b, offset, hit, shorter))
    return groups


def summary(rows, pooled, seed=sb.SEED):
    values = [r["d"] for r in rows]
    mean = sum(values) / len(values)
    p = sb.sign_flip(values, seed)
    halves = {}
    for name in ("early", "late"):
        obs, null = pooled[name]
        cutoff, over = sb.above_null(obs, null)
        halves[name] = (obs, cutoff, over)
    dates = sorted({r["date"] for r in rows})
    by_date = {d: [r["d"] for r in rows if r["date"] == d] for d in dates}
    negative = sum(sum(v) / len(v) < 0 for v in by_date.values())
    rest = [r["d"] for r in rows if r["date"] != sb.LARGEST_DATE]
    rest_mean = sum(rest) / len(rest)
    need = len(dates) if len(dates) < 6 else 5
    if p < 0.05 and mean < 0 and negative >= need and rest_mean < 0:
        reading = "decay"
    elif p < 0.05 and mean > 0:
        reading = "build-up or mixed"
    elif halves["early"][2] and halves["late"][2]:
        reading = "standing"
    else:
        reading = "other"
    return mean, p, halves, negative, len(dates), reading


def combined(exchanges, groups, seeds):
    """One view per exchange AND every role counted, as the plan is worded.
    Added after the maintainer's review of PR #1002."""
    keep = sb.keep_active
    sb.keep_active = sb.as_streams
    out = {}
    try:
        for seed in seeds:
            found = []
            for choice in itertools.product((0, 1), repeat=len(groups)):
                drop = {g[c] for g, c in zip(groups, choice)}
                kept = {k: v for k, v in exchanges.items() if k not in drop}
                rows, _, pooled = sb.score(kept, 0.5, seed)
                rest = [r["d"] for r in rows if r["date"] != sb.LARGEST_DATE]
                found.append(summary(rows, pooled, seed) + (len(rows), sum(rest) / len(rest)))
            out[seed] = found
    finally:
        sb.keep_active = keep
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dialogues", required=True, help="path to sperm-whale-dialogues.csv (S01)")
    args = ap.parse_args()
    exchanges = sb.load(pathlib.Path(args.dialogues), True)
    print("AFTER REVIEW. Written after the frozen run; the frozen numbers are unchanged.\n")

    rows, excluded, pooled = sb.score(exchanges, 0.5)
    eligible = [r["key"] for r in rows]
    mean, p, halves, negative, n_dates, reading = summary(rows, pooled)
    print(f"frozen run: {len(rows)} exchanges, mean D {mean:+.3f}, p {p:.4f}, "
          f"early {halves['early'][0]} late {halves['late'][0]}, reading {reading}")

    print("\n1. Eligible recordings that are two views of one exchange")
    groups = duplicate_groups(exchanges, eligible)
    d_of = {r["key"]: r["d"] for r in rows}
    for a, b, offset, hit, shorter in groups:
        print(f"   {a} and {b}: clock offset {offset:+.2f} s, {hit} of {shorter} onsets of the "
              f"shorter view within {TOLERANCE} s; D {d_of[a]:+.2f} and {d_of[b]:+.2f}")
    print(f"   {len(groups)} groups among {len(rows)} eligible recordings")

    print("\n2. Every way of keeping one view per group, frozen instrument")
    results = []
    for choice in itertools.product((0, 1), repeat=len(groups)):
        drop = {g[c] for g, c in zip(groups, choice)}
        kept = {k: v for k, v in exchanges.items() if k not in drop}
        r, _, pl = sb.score(kept, 0.5)
        results.append(summary(r, pl) + (len(r),))
    means = [x[0] for x in results]
    ps = [x[1] for x in results]
    print(f"   {len(results)} choices, {results[0][-1]} exchanges each")
    print(f"   mean D {min(means):+.3f} to {max(means):+.3f}; sign-flip p {min(ps):.4f} to {max(ps):.4f}; "
          f"p < 0.05 in {sum(x < 0.05 for x in ps)} of {len(ps)}")
    early = [x[2]["early"] for x in results]
    late = [x[2]["late"] for x in results]
    print(f"   early co-onsets {min(e[0] for e in early)}-{max(e[0] for e in early)} against a null 97.5% "
          f"value of {min(e[1] for e in early):.0f}-{max(e[1] for e in early):.0f}; "
          f"late {min(e[0] for e in late)}-{max(e[0] for e in late)} against "
          f"{min(e[1] for e in late):.0f}-{max(e[1] for e in late):.0f}")
    print("   dates with a negative mean: " + ", ".join(
        f"{k} of {results[0][4]} in {v}" for k, v in sorted(Counter(x[3] for x in results).items())))
    print("   readings: " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(x[5] for x in results).items())))

    print("\n3. Without the largest exchange (required by the plan, missing from the first report)")
    biggest = max(rows, key=lambda r: r["n"])
    rest = [r["d"] for r in rows if r is not biggest]
    share = (biggest["early"][0] + biggest["late"][0]) / (halves["early"][0] + halves["late"][0])
    print(f"   {biggest['key']}, {biggest['n']} codas, {share:.0%} of all co-onsets: "
          f"mean D {sum(rest) / len(rest):+.3f}, {sum(v < 0 for v in rest)} of {len(rest)} negative, "
          f"p {sb.sign_flip(rest):.4f}")

    print("\n4. The role filter the scorer applied and the plan did not state")
    keep = sb.keep_active
    sb.keep_active = sb.as_streams          # count every role, as the plan's wording says
    try:
        r2, _, p2 = sb.score(exchanges, 0.5)
    finally:
        sb.keep_active = keep
    m2, pv2, h2, neg2, _, reading2 = summary(r2, p2)
    print(f"   every role counted: early {h2['early'][0]} late {h2['late'][0]}, mean D {m2:+.3f}, "
          f"p {pv2:.4f}, {neg2} of {n_dates} dates negative, reading {reading2}")
    print(f"   as scored (roles with under {sb.MIN_ROLE_CODAS} codas in a half dropped): "
          f"early {halves['early'][0]} late {halves['late'][0]}, mean D {mean:+.3f}, p {p:.4f}")

    print("\n   Both corrections together: one view per exchange and every role counted")
    for seed, found in combined(exchanges, groups, (sb.SEED, sb.SEED + 1, sb.SEED + 2)).items():
        means, ps = [x[0] for x in found], [x[1] for x in found]
        early, late = [x[2]["early"] for x in found], [x[2]["late"] for x in found]
        rests = [x[7] for x in found]
        print(f"   seed {seed}: {found[0][6]} exchanges, early {min(e[0] for e in early)}-"
              f"{max(e[0] for e in early)} late {min(e[0] for e in late)}-{max(e[0] for e in late)}, "
              f"mean D {min(means):+.3f} to {max(means):+.3f}, p {min(ps):.4f} to {max(ps):.4f}, "
              f"without {sb.LARGEST_DATE} {min(rests):+.3f} to {max(rests):+.3f}")
        print("      dates with a negative mean: " + ", ".join(
            f"{k} of {found[0][4]} in {v}" for k, v in sorted(Counter(x[3] for x in found).items()))
            + "; readings: " + ", ".join(
            f"{k} {v}" for k, v in sorted(Counter(x[5] for x in found).items())))
    print("   The plan as worded (every role) reads decay; the scorer as run (sparse roles\n"
          "   dropped) reads standing. The early-late difference is unresolved.")

    print("\n5. Exclusion counts depend on the order of the two checks")
    def reasons(codas, sparse_first):
        early, late = sb.split(codas)
        found = [sb.ineligible(h) for h in (early, late)]
        found = [f for f in found if f]
        if not found:
            return None
        if sparse_first and any("lacks" in f for f in found):
            return "sparse"
        return "sparse" if "lacks" in found[0] else "short"
    for sparse_first in (False, True):
        tally = Counter(reasons(codas, sparse_first) for _, codas in exchanges.values()
                        if len({r for r, _ in codas}) >= 2)
        label = "sparse in either half first" if sparse_first else "as scored (early half first)"
        print(f"   {label}: {tally['sparse']} lack two roles with three codas, "
              f"{tally['short']} have a half under 20 s, {tally[None]} eligible")
    return 0


if __name__ == "__main__":
    sys.exit(main())
