#!/usr/bin/env python3
"""After review: the T-978 ceiling with each exchange counted once.

Written after the frozen run. Review of T-1002 by @siriusfreak showed that
some recordings on the development dates are the same exchange heard on two
tags. The T-978 census counted the cue-listener pairs of both views. This
script finds those recordings and recounts the pairs and the pooled minimum
detectable risk ratio with one view per exchange.

A second review, by the maintainer, found three more things, added here as
sections 3 to 5: the deployment-to-date map of the frozen script is wrong for
every deployment outside the development dates; the composition figures first
reported beside the development pairs were counted over the whole file; and
"all seven dates must agree" is a property of the sign test, not of the
recording-date unit.

Page: experiments/listener-ceiling.md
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
import listener_ceiling as lc  # noqa: E402

TOLERANCE = 0.1
MIN_SHARE = 0.8
MIN_CODAS = 5      # shorter recordings cannot be matched reliably and are left alone
PRIOR, HORIZON = 2, 10.0

# Deployment to recording date for every deployment in S01. The dates of the
# 22 deployments are those of the Date column of the retagged table S19A.
# The frozen script's map names sw103a, sw104a, sw105a and sw109a, which are
# not in S01, omits sw115b, sw133a, sw133b and sw134a, and misdates sw097a,
# sw100a and sw100b. The thirteen development deployments are the same in both.
CORRECT_DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
    "sw091a": "2015-04-01", "sw091b": "2015-04-01",
    "sw097a": "2015-04-07",
    "sw100a": "2015-04-10", "sw100b": "2015-04-10",
    "sw115b": "2016-04-24",
    "sw133a": "2016-05-12", "sw133b": "2016-05-12",
    "sw134a": "2016-05-13",
}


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


def pairs(recs):
    opps, _ = lc.census(recs, PRIOR, HORIZON)
    return [o for o in opps if o[0] in lc.DEVELOPMENT]


def composition(recs):
    """Pairs, distinct cue onsets, recordings and exclusions of one set of recordings."""
    opps, tally = lc.census(recs, PRIOR, HORIZON)
    return len(opps), tally


def signed_rank_tail(n, w):
    """Exact one-sided p of a signed-rank test: P(sum of negative ranks <= w)."""
    ways = [1] + [0] * (n * (n + 1) // 2)
    for r in range(1, n + 1):
        for t in range(len(ways) - 1, r - 1, -1):
            ways[t] += ways[t - r]
    return sum(ways[: w + 1]) / 2 ** n


def corrections(recs, first_map):
    lc.DATES = CORRECT_DATES
    tags = {v[0]["tag"] for v in recs.values()}
    print("\n3. The deployment-to-date map, corrected")
    print(f"   deployments in S01: {len(tags)}; in the frozen map and not in S01: "
          f"{', '.join(sorted(set(first_map) - tags))}")
    missing = sorted(tags - set(first_map))
    print(f"   in S01 and not in the frozen map: {', '.join(missing)} "
          f"({sum(len(v) for v in recs.values() if v[0]['tag'] in missing)} codas)")
    moved = sorted(t for t in tags & set(first_map) if first_map[t] != CORRECT_DATES[t])
    print("   dated differently: " + ", ".join(f"{t} {first_map[t]} -> {CORRECT_DATES[t]}" for t in moved))
    assert all(first_map[t] == CORRECT_DATES[t] for t in tags if CORRECT_DATES[t] in lc.DEVELOPMENT)
    opps, _ = lc.census(recs, PRIOR, HORIZON)
    per = Counter(d for d, _ in opps)
    hits = Counter(d for d, r in opps if r)
    print(f"   all {len(per)} dates, one line per date (pairs, listener started within {HORIZON:.0f} s)")
    for d in sorted(per):
        mark = "development" if d in lc.DEVELOPMENT else "already scored"
        print(f"     {d}  {per[d]:5d}  {hits[d]:5d}  {mark}")
    dev_n = sum(n for d, n in per.items() if d in lc.DEVELOPMENT)
    print(f"   development {dev_n} pairs on {sum(d in lc.DEVELOPMENT for d in per)} dates; "
          f"already scored {len(opps) - dev_n} pairs on {sum(d not in lc.DEVELOPMENT for d in per)} dates; "
          f"all dates {len(opps)}")

    print("\n4. What the development pairs are made of")
    dev = {k: v for k, v in recs.items() if CORRECT_DATES[v[0]["tag"]] in lc.DEVELOPMENT}
    for label, part in (("all 13 dates, corrected map (the first report gave whole-file figures under the frozen map)", recs),
                        ("seven development dates only", dev)):
        n, tally = composition(part)
        print(f"   {label}: {n} pairs")
        print(f"     distinct cue onsets {tally['#distinct cue codas']}, recordings carrying a pair "
              f"{tally['#recordings carrying an opportunity']}, largest recording {tally['#largest recording']} "
              f"pairs ({tally['#largest recording'] / n:.0%})")
        print("     rejected: " + "; ".join(
            f"{tally[k]} {k}" for k in ("listener's prior pace not observable",
                                        "listener was already calling at the cue",
                                        "follow-up window runs past the recording",
                                        "single-role recording")))

    print("\n5. Seven date-level differences: which tests can reach one-sided p < 0.05")
    n = 7
    for k in (7, 6, 5):
        tail = sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n
        print(f"   sign test, {k} of {n} dates in the predicted direction: p = {tail:.4f}")
    for ranks in ((1,), (2,), (3,), (4,), (1, 2), (1, 3)):
        w = sum(ranks)
        where = " and ".join(str(r) for r in ranks)
        print(f"   signed-rank test, negative date{'s' if len(ranks) > 1 else ''} at rank {where} "
              f"of {n} by size: p = {signed_rank_tail(n, w):.4f}")
    print("   The sign test needs all seven dates. A test that uses the size of each date's")
    print("   difference can reach p < 0.05 with one opposing date, if that date's difference")
    print("   is among the three smallest, or with two, if they are the two smallest.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dialogues", required=True, help="path to sperm-whale-dialogues.csv (S01)")
    args = ap.parse_args()
    recs = lc.load(pathlib.Path(args.dialogues), True)
    first_map = dict(lc.DATES)
    print("AFTER REVIEW. Written after the frozen run; the frozen numbers are unchanged.\n")
    dev = {k: v for k, v in recs.items()
           if lc.DATES.get(v[0]["tag"]) in lc.DEVELOPMENT and len({c["role"] for c in v}) >= 2}
    own = {k: len(pairs({k: v})) for k, v in dev.items()}
    carrying = sorted(k for k, n in own.items() if n and len(dev[k]) >= MIN_CODAS)
    groups = []
    for a, b in itertools.combinations(carrying, 2):
        if lc.DATES[dev[a][0]["tag"]] != lc.DATES[dev[b][0]["tag"]] or dev[a][0]["tag"] == dev[b][0]["tag"]:
            continue
        ta, tb = [c["start"] for c in dev[a]], [c["start"] for c in dev[b]]
        offset, hit = offset_and_matches(ta, tb)
        if hit / min(len(ta), len(tb)) >= MIN_SHARE:
            groups.append((a, b, offset, hit, min(len(ta), len(tb))))
    print("1. Recordings carrying cue-listener pairs that are two views of one exchange")
    for a, b, offset, hit, shorter in groups:
        print(f"   {a} ({own[a]} pairs) and {b} ({own[b]} pairs): offset {offset:+.2f} s, "
              f"{hit} of {shorter} onsets within {TOLERANCE} s")
    total = len(pairs(recs))
    low = total - sum(max(own[a], own[b]) for a, b, *_ in groups)
    high = total - sum(min(own[a], own[b]) for a, b, *_ in groups)
    print(f"   {len(groups)} groups")

    base = lc.baseline(recs, HORIZON)
    hit = sum(h for d, (h, n) in base.items() if d in lc.DEVELOPMENT)
    n = sum(n for d, (h, n) in base.items() if d in lc.DEVELOPMENT)
    rate = hit / n
    print("\n2. Pooled ceiling, primary setting (2 prior codas, 10 s), frozen baseline")
    print(f"   first report: {total} pairs, baseline {rate:.1%}, "
          f"minimum detectable risk ratio {lc.minimum_detectable(total, rate):.2f}x")
    for label, count in (("keeping the richer view", high), ("keeping the poorer view", low)):
        print(f"   one view per exchange, {label}: {count} pairs, "
              f"{lc.minimum_detectable(count, rate):.2f}x; at a 5% baseline "
              f"{lc.minimum_detectable(count, 0.05):.2f}x")
    by_date = Counter(lc.DATES[dev[a][0]["tag"]] for a, *_ in groups)
    print("   groups by date: " + ", ".join(f"{d} {k}" for d, k in sorted(by_date.items())))
    per = Counter(d for d, _ in pairs(recs))
    for d in sorted(by_date):
        mine = [(a, b) for a, b, *_ in groups if lc.DATES[dev[a][0]["tag"]] == d]
        print(f"   {d}: first report {per[d]} pairs; one view per exchange "
              f"{per[d] - sum(max(own[a], own[b]) for a, b in mine)} to "
              f"{per[d] - sum(min(own[a], own[b]) for a, b in mine)}")
    corrections(recs, first_map)
    return 0


if __name__ == "__main__":
    sys.exit(main())
