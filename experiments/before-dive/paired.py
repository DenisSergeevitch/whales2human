"""Two matching clocks. Targets and endpoints held fixed within each comparison."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from math import ceil, floor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reference as base

WINDOWS = ((6, 18), (-18, -6), (0, 6))


@dataclass(frozen=True)
class Cycle:
    tag: int
    ends: tuple


@dataclass(frozen=True)
class Pair:
    case: base.Case
    a: int
    early: tuple
    late: tuple


def covered(track, a, end):
    bad = np.r_[0, np.cumsum(~np.isfinite(track.p))]
    return bad[end+19] == bad[np.minimum(a-30, end-18)]


def targets(track, case, a):
    """Previous 30 minutes at a and through onset free of another marked coda."""
    if a < 30 or case.t < 18 or not covered(track, a, case.t):
        return False
    if not track.feature.phase[a]:
        return False
    return all(i == case.event or start > case.start or end < a-30
               for i, (start, end) in enumerate(track.events))


def pool(track, delay):
    a = np.arange(30, len(track.p)-18-delay)
    t = a+delay
    ok = covered(track, a, t)
    ok &= (track.feature.phase[a] > 0) & (track.feature.phase[t] > 0)
    for start, end in track.events:
        ok &= (start > t) | (end < a-30)
    return a[ok]


def groups(tracks, cases, near=False, trend=False):
    """Select all moments before looking up the three outcome windows."""
    @lru_cache(maxsize=None)
    def candidates(tag, delay):
        return pool(tracks[tag], delay)

    for case in cases:
        target = tracks[case.tag]
        a = (ceil(case.start) if near else floor(case.start))-1
        if not targets(target, case, a):
            continue
        delay = case.t-a
        sides = ([], [])
        for j, other in enumerate(tracks):
            if other.day == target.day:
                continue
            b = candidates(j, delay)
            for out, shift in zip(sides, (0, delay)):
                idx = b+shift
                valid, old = base.match(target, a+shift, other, idx, trend and shift == 0)
                age = target.feature.age[a+shift]
                for qs in base.choose(other, idx[valid], age, old, shift):
                    ends = tuple(q+delay-shift for q in qs)
                    out.append(Cycle(j, ends))
        yield Pair(case, a, *(tuple(side) for side in sides))


def filter_date(tracks, pairs, drop=None):
    """Reapply both the original and the paired support rule."""
    for pair in pairs:
        if tracks[pair.case.tag].day == drop:
            continue
        if sum(n for day, n in pair.case.available if day != drop) < 10:
            continue
        left = tuple(c for c in pair.early if tracks[c.tag].day != drop)
        right = tuple(c for c in pair.late if tracks[c.tag].day != drop)
        if all(len(side) >= 10 and len({tracks[c.tag].day for c in side}) >= 3
               for side in (left, right)):
            yield Pair(pair.case, pair.a, left, right)


def scorer(tracks):
    @lru_cache(maxsize=None)
    def by_cycle(c, window):
        return base.average(tracks[c.tag].net(t, *window) for t in c.ends)

    def predict(side, window, equal):
        if equal:
            return base.average(by_cycle(c, window) for c in side)
        days = defaultdict(list)
        for c in side:
            days[tracks[c.tag].day].append(by_cycle(c, window))
        return base.average(base.average(group) for group in days.values())

    def score(pairs, window=WINDOWS[0], equal=False):
        if not pairs:
            return None
        counts = Counter(tracks[x.case.tag].day for x in pairs)
        rows = []
        for pair in pairs:
            src = tracks[pair.case.tag]
            observed = src.net(pair.case.t, *window)
            early = predict(pair.early, window, equal)
            late = predict(pair.late, window, equal)
            weight = F(1, len(counts)*counts[src.day])
            rows.append(tuple(weight*v for v in (observed, early, late,
                                                  observed-early, observed-late, late-early)))
        return tuple(map(sum, zip(*rows))), rows

    return score


def fmt(x):
    return f"{float(x):+.6f}"


def fewest(contributions):
    """Remove whole weighted targets. The remaining normalization is positive."""
    residual = sum(contributions)
    if not residual:
        return 0
    direction = 1 if residual > 0 else -1
    for i, value in enumerate(sorted(contributions, reverse=direction > 0), 1):
        residual -= value
        if direction*residual <= 0:
            return i if i < len(contributions) else "all needed"
    raise AssertionError


def stats(tracks, pairs):
    return len(pairs), len({tracks[p.case.tag].day for p in pairs})


def evaluate(tracks, cases):
    score = scorer(tracks)
    all_pairs = list(groups(tracks, cases))
    paired = list(filter_date(tracks, all_pairs))
    print("counts before paired support", len(all_pairs))
    print("row: codas days actual early late early_gap late_gap contrast")

    def row(label, sample, **options):
        result = score(sample, **options)
        print(label, *stats(tracks, sample),
              *([fmt(x) for x in result[0]] if result else ["unavailable"]))
        return result

    main = row("primary", paired)
    if main is None:
        print("prediction failed: no support")
        return
    row("previous", paired, window=WINDOWS[1])
    row("immediate", paired, window=WINDOWS[2])
    row("equal cycles", paired, equal=True)
    for key in ["trend", "near"]:
        kept = list(filter_date(tracks, groups(tracks, cases, **{key: True})))
        row(key, kept)
    changed = sum(tracks[p.case.tag].feature.phase[p.a]
                  != tracks[p.case.tag].feature.phase[p.case.t] for p in paired)
    print("phase changes", changed, "of", len(paired))
    for label, attr in (("early", "early"), ("late", "late")):
        support = [getattr(p, attr) for p in paired]
        sizes = list(map(len, support))
        days = [len({tracks[c.tag].day for c in side}) for side in support]
        print(label, "cycles", min(sizes), max(sizes), "days", min(days), max(days))
    print("fewest reassignments erasing early and late signs",
          *(fewest([r[i] for r in main[1]]) for i in (3, 4)))

    deleted = []
    paired_sizes = []
    for day in sorted({track.day for track in tracks}):
        reduced = list(filter_date(tracks, all_pairs, day))
        paired_sizes.append(stats(tracks, reduced))
        result = score(reduced)
        if result is not None:
            deleted.append(result[0])
    print("whole days removed", len(paired_sizes), "comparisons possible", len(deleted))
    print("ranges of remaining calls, days", *(f"{min(v)}-{max(v)}" for v in zip(*paired_sizes)))
    for i, name in [(3, "early"), (4, "late"), (5, "contrast")]:
        values = [r[i] for r in deleted]
        if values:
            print("omission", name, fmt(min(values)), fmt(max(values)))
    success = (stats(tracks, paired)[1] >= 8 and main[0][5] >= F(8, 100)
               and len(deleted) == len(paired_sizes) and all(t[5] > 0 for t in deleted))
    print("prediction", "passed" if success else "failed")


if __name__ == "__main__":
    data = list(base.load(sys.argv[1]))
    evaluate(data, base.reproduce(data))
