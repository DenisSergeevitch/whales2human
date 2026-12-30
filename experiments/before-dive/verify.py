"""Independently replay the paired comparisons and test information cutoffs.

The raw table parser, original sample and state rule are shared. This check
regroups candidate minutes and computes the scores by direct weights.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import lcm
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired
import reference as base


def validate(tracks, cases):
    selected = list(paired.filter_date(tracks, paired.groups(tracks, cases)))
    main, rows = paired.scorer(tracks)(selected)
    counts = Counter(tracks[x.case.tag].day for x in selected)

    # Rebuild eligible control pools by direct interval tests.
    delays = {item.case.t-item.a for item in selected}
    pool = defaultdict(list)
    for lag in delays:
        for i, track in enumerate(tracks):
            for a in range(30, len(track.p)-lag-18):
                t = a+lag
                if not np.all(np.isfinite(track.p[min(a-30, t-18):t+19])):
                    continue
                if 0 in (track.feature.phase[a], track.feature.phase[t]):
                    continue
                if any(start <= t and end >= a-30 for start, end in track.events):
                    continue
                pool[lag].append((i, a))

    def weight_score(src, a, end, early):
        jump = 0 if early else end-a
        pos = a + jump
        phase = src.feature.phase[pos]
        age = src.feature.age[pos]
        long = phase in (1, 2) and age >= 20
        found = defaultdict(list)
        for tag, b in pool[end-a]:
            track = tracks[tag]
            if track.day == src.day:
                continue
            idx = b+jump
            if phase != track.feature.phase[idx]:
                continue
            if src.feature.exposed[pos] != track.feature.exposed[idx]:
                continue
            if phase != 1 and abs(src.p[pos]-track.p[idx]) > max(25., .15*src.p[pos]):
                continue
            alt = track.feature.age[idx]
            if phase in (1, 2) and long != (alt >= 20):
                continue
            if not long and abs(alt-age) > (1 if phase == 1 else 5 if phase == 2 else 10):
                continue
            key = (track.day, tag, int(track.feature.cycle[b]))
            found[key].append((abs(alt-age), b+end-a))
        totals = Counter(k[0] for k in found)
        assert len(found) >= 10 and len(totals) >= 3
        value = F(0)
        kept = set()
        for (day, tag, _), vals in found.items():
            wanted = vals if long else [min(vals)]
            unit = F(1, len(totals)*totals[day]*len(wanted)*12)
            for _, t in wanted:
                p = tracks[tag].p
                for j in range(t+6, t+18):
                    step = p[j+1]-p[j]
                    value += unit*(1 if step >= 13.5 else -1 if step <= -13.5 else 0)
                kept.add((tag, t))
        return value, kept

    def net(src, end):
        above = sum(1 for j in range(end+6, end+18) if src.p[j+1]-src.p[j] >= 13.5)
        below = sum(1 for j in range(end+6, end+18) if src.p[j]-src.p[j+1] >= 13.5)
        return F(above-below, 12)

    checks = set()
    for pair, row in zip(selected, rows):
        tag, t, a = pair.case.tag, pair.case.t, pair.a
        src = tracks[tag]
        checks.add((tag, a))
        weight = F(1, len(counts)*counts[src.day])
        assert weight*net(src, t) == row[0]
        for j, side in enumerate((pair.early, pair.late), 1):
            value, kept = weight_score(src, a, t, j == 1)
            assert kept == {(c.tag, end) for c in side for end in c.ends}
            assert weight*value == row[j]
            if j == 1:
                checks.update((i, q-(t-a)) for i, q in kept)
    assert sum(r[2]-r[1] for r in rows) == main[5]
    print("exact target and control recomputations", len(rows), 2*len(rows))

    # Check every shared state feature at used early landmarks with all
    # later first-depth readings and all current+later minute summaries cut.
    for tag, a in sorted(checks):
        v = tracks[tag]
        partial = base.features(v.p[:a+1], v.minimum[:a], v.maximum[:a], v.ship[:a])
        for name in vars(partial):
            assert getattr(partial, name)[-1] == getattr(v.feature, name)[a]
    print("distinct early feature vectors recomputed with prefixes", len(checks))

    # Exhaustion of small deletions independent of the sorting shortcut.
    for i, key in ((3, "early"), (4, "late")):
        v = [r[i] for r in rows]
        m = lcm(*(x.denominator for x in v))
        scaled = [int(x*m) for x in v]
        original = sum(scaled)
        sign = 1 if original > 0 else -1
        for k in range(min(7, len(v))):
            found = sum(sign*(original-sum(chunk)) <= 0 for chunk in combinations(scaled, k))
            if found:
                assert paired.fewest(v) == k
                print(key, "minimum deleted", k, "subsets at minimum", found)
                break
        else:
            raise AssertionError("exhaustive check needs more than six deletions")


if __name__ == "__main__":
    data = list(base.load(sys.argv[1]))
    validate(data, base.reproduce(data))
