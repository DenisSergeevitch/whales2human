#!/usr/bin/env python3
"""After review of T-1027: each exchange counted once.

Written after the frozen run. Review of T-1002 by @siriusfreak showed that
some eligible recordings on these dates are the same exchange heard on two
tags. The repository's rule is never to count two views as independent
evidence, and the frozen T-1027 scorer counted both. This script finds those
groups among the eligible exchanges and rescores every way of keeping one
view per group with the frozen instrument.

Page: theories/current/voice-dependence.md
"""
from __future__ import annotations

import argparse
import itertools
import pathlib
import sys
import random
from bisect import bisect_left
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import voice_dependence as vd  # noqa: E402
import voice_dependence_posthoc as post  # noqa: E402

TOLERANCE = 0.1
MIN_SHARE = 0.8


def tag(key: str) -> str:
    return key.split("_")[0][:-3]


def onsets(exchange):
    return sorted(c[0] for codas in exchange[1].values() for c in codas)


def offset_and_matches(ta, tb):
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


def duplicate_groups(exchanges):
    groups = []
    for a, b in itertools.combinations(sorted(exchanges), 2):
        if exchanges[a][0] != exchanges[b][0] or tag(a) == tag(b):
            continue
        ta, tb = onsets(exchanges[a]), onsets(exchanges[b])
        offset, hit = offset_and_matches(ta, tb)
        if hit / min(len(ta), len(tb)) >= MIN_SHARE:
            groups.append((a, b, offset, hit, min(len(ta), len(tb))))
    return groups


def run(exchanges):
    out = {}
    dates = sorted({d for d, _ in exchanges.values()})
    for name, bounds in vd.SHIFTS.items():
        z, real_sum, twin_sum = vd.family(exchanges, bounds, vd.TWINS, vd.SEED)
        for group in ("control", "primary", "timing", "marks"):
            scores = vd.held_out_scores(z, exchanges, vd.GROUPS[group])
            values = list(scores.values())
            out[name, group] = (sum(v > 0 for v in values), len(values), vd.p_upper(values))
            if group == "primary":
                means = [sum(s for k, s in scores.items() if exchanges[k][0] == d) /
                         sum(1 for k in scores if exchanges[k][0] == d) for d in dates]
                out[name, "dates"] = (sum(m > 0 for m in means), len(dates))
                out[name, "not positive"] = [d for d, m in zip(dates, means) if m <= 0]
                out[name, "per date"] = {d: sum(1 for k in scores if exchanges[k][0] == d) for d in dates}
        out[name, "ratios"] = [real_sum[f] / twin_sum[f] for f in range(vd.COUNTS)]
    return out


SHADOW_RATES = (0.2, 0.4)   # the two columns of the page's shadow table
SHADOW_COPIES = 10


def shadow(exchanges, groups) -> None:
    """The post hoc shadow comparison, repeated with one view per exchange.

    Same construction and seed as voice_dependence_posthoc.py: roles displaced
    by 20-60 s, then phase resets, ten copies per reset rate, conventional
    twins. Run for every way of keeping one view per duplicate group.
    """
    choices = list(itertools.product((0, 1), repeat=len(groups)))
    real, low, high, outside = [], {q: [] for q in SHADOW_RATES}, {q: [] for q in SHADOW_RATES}, \
        {q: [0] * vd.COUNTS for q in SHADOW_RATES}
    for choice in choices:
        drop = {g[c] for g, c in zip(groups, choice)}
        kept = {k: v for k, v in exchanges.items() if k not in drop}
        rng = random.Random(vd.SEED + 11)
        mine = post.ratios(kept)
        real.append(mine)
        for q in SHADOW_RATES:
            got = [post.ratios(post.reset_phases(vd.plant(kept, "reply", 0.0, rng), q, rng))
                   for _ in range(SHADOW_COPIES)]
            lo = [min(g[f] for g in got) for f in range(vd.COUNTS)]
            hi = [max(g[f] for g in got) for f in range(vd.COUNTS)]
            low[q].append(lo)
            high[q].append(hi)
            for f in range(vd.COUNTS):
                outside[q][f] += not lo[f] <= mine[f] <= hi[f]
    n = len(exchanges) - len(groups)
    print(f"\n3. Post hoc shadow comparison with one view per exchange: {len(choices)} choices, "
          f"{n} exchanges each, {SHADOW_COPIES} shadow copies per reset rate")
    for q in SHADOW_RATES:
        print(f"   reset rate {q:.1f}")
        for f in range(vd.COUNTS):
            r = [x[f] for x in real]
            lo = [x[f] for x in low[q]]
            hi = [x[f] for x in high[q]]
            print(f"     {vd.NAMES[f]:<24} S01 {min(r):.2f}-{max(r):.2f}   shadow low {min(lo):.2f}-{max(lo):.2f}, "
                  f"high {min(hi):.2f}-{max(hi):.2f}   S01 outside the shadow range in "
                  f"{outside[q][f]} of {len(choices)} choices")

    # the fifteen-setting sweep, on the choice that keeps the larger view of each pair
    size = lambda k: sum(len(c) for c in exchanges[k][1].values())
    drop = {min(g[:2], key=lambda k: (size(k), k)) for g in groups}
    kept = {k: v for k, v in exchanges.items() if k not in drop}
    rng = random.Random(vd.SEED + 12)
    mine = post.ratios(kept)
    print(f"\n4. Looser synchrony, keeping the larger view of each pair ({len(kept)} exchanges): "
          f"bins of S01 outside the range of {SHADOW_COPIES} shadow copies")
    fewest = None
    for jitter in (0.2, 0.5, 1.0):
        for q in (0.1, 0.15, 0.2, 0.3, 0.4):
            got = [post.ratios(post.reset_phases(vd.plant(kept, "reply", 0.0, rng), q, rng, jitter))
                   for _ in range(SHADOW_COPIES)]
            out = [f for f in range(vd.COUNTS)
                   if not min(g[f] for g in got) <= mine[f] <= max(g[f] for g in got)]
            print(f"   starts within {jitter:.1f} s, reset rate {q:.2f}: co-onset ratio "
                  f"{min(g[0] for g in got):.2f}-{max(g[0] for g in got):.2f} (S01 {mine[0]:.2f}), "
                  f"{len(out)} of {vd.COUNTS} bins outside")
            fewest = len(out) if fewest is None else min(fewest, len(out))
    print(f"   fewest bins outside over the fifteen settings: {fewest} of {vd.COUNTS}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dialogues", required=True, help="path to sperm-whale-dialogues.csv (S01)")
    ap.add_argument("--shadow", action="store_true",
                    help="only repeat the post hoc shadow comparison with one view per exchange")
    args = ap.parse_args()
    exchanges, _, _ = vd.load(pathlib.Path(args.dialogues), True)
    if args.shadow:
        print("AFTER REVIEW. Written after the frozen run; the frozen numbers are unchanged.")
        shadow(exchanges, duplicate_groups(exchanges))
        return 0
    print("AFTER REVIEW. Written after the frozen run; the frozen numbers are unchanged.\n")
    groups = duplicate_groups(exchanges)
    print(f"1. Eligible recordings that are two views of one exchange ({len(exchanges)} eligible)")
    for a, b, offset, hit, shorter in groups:
        print(f"   {a} and {b}: clock offset {offset:+.2f} s, "
              f"{hit} of {shorter} onsets of the shorter view within {TOLERANCE} s")
    print(f"   {len(groups)} groups")

    print("\n2. Every way of keeping one view per group, frozen instrument")
    results = []
    for choice in itertools.product((0, 1), repeat=len(groups)):
        drop = {g[c] for g, c in zip(groups, choice)}
        results.append(run({k: v for k, v in exchanges.items() if k not in drop}))
    n = results[0]["tight", "primary"][1]
    print(f"   {len(results)} choices, {n} exchanges each")
    for name in vd.SHIFTS:
        for group in ("control", "primary", "timing", "marks"):
            pos = [r[name, group][0] for r in results]
            ps = [r[name, group][2] for r in results]
            print(f"   {name:<12} {group:<8} positive {min(pos)}-{max(pos)} of {n}; "
                  f"p {min(ps):.4f} to {max(ps):.4f}")
        d = [r[name, "dates"][0] for r in results]
        print(f"   {name:<12} dates with a positive primary mean: {min(d)}-{max(d)} of {results[0][name, 'dates'][1]}")
        flips = {}
        for r in results:
            for day in r[name, "not positive"]:
                flips[day] = flips.get(day, 0) + 1
        for day, k in sorted(flips.items()):
            print(f"   {name:<12} {day}: not positive in {k} of {len(results)} choices; "
                  f"{results[0][name, 'per date'][day]} scored exchange(s) on that date")
        for f in range(vd.COUNTS):
            vals = [r[name, "ratios"][f] for r in results]
            print(f"   {name:<12} {vd.NAMES[f]:<24} ratio {min(vals):.2f} to {max(vals):.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
