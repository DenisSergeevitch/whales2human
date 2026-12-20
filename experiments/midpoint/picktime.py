"""Upper limits when old and new marks can move. Run on the full replay's -cases.csv files."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from statistics import median

SETS = {"H": "test-array", "B": "test-buoy-40", "C": "test-second-40", "X": "extension-buoy-40"}


def entries(path):
    with path.open() as source:
        for row in csv.DictReader(source):
            target = int(row["next"]) if row["next"] else None
            marks = (*map(int, row["b"].split()), *map(int, row["a"].split()), target)
            yield row["day"], row["file"], marks, row["status"]


def read(path):
    return [(d, f, m) for d, f, m, status in entries(path) if status == "scored"]


def gain(b1, b2, b3, b4, a, y):
    """Return savings against repeating the last gap in twentieths of a sample."""
    p = median((b2 - b1, b3 - b2, b4 - b3))
    return 20 * abs(y - 2 * b4 + b3) - abs(20 * y - 18 * b4 - 19 * p - 2 * a)


def upper(b1, b2, b3, b4, a, y, r):
    """Independent continuous row maximum in fortieths of a sample, including half-tick medians."""
    bound = []
    for s in (1, -1):
        x, z, w = b3 + s * r, b4 - s * r, y + s * r
        periods = []
        for t in (b1 - r, b1 + r):
            # 2*b2 at either endpoint or where the first two gaps coincide.
            lo, hi = 2 * (b2 - r), 2 * (b2 + r)
            for u in (lo, hi, min(hi, max(lo, x + t))):
                periods.append(median((u - 2 * t, 2 * x - u, 2 * (z - x))))
        left = 36 * z + 19 * min(periods) + 4 * (a - r)
        right = 36 * z + 19 * max(periods) + 4 * (a + r)
        bound.append(40 * s * (w - 2 * z + x) - max(0, left - 40 * w, 40 * w - right))
    return max(bound)


def median_upper(b1, b2, b3, b4, a, y, r):
    """Same upper gain in fortieths of a sample, against the uncorrected median."""
    candidates = []
    for sign in (1, -1):
        # Orient the clock so the signed comparator residual is Y minus forecast.
        i, j, k, z, u, w = (sign * t for t in (b1, b2, b3, b4, a, y))
        z -= r
        w += r
        # Minimum of each gap, then minimum possible max for each pair (doubled).
        g1, g2, g3 = j - i - 2 * r, k - j - 2 * r, z - k - r
        p2 = min(
            max(2 * g1, 2 * g2, k - i - 2 * r),
            max(2 * g2, 2 * g3, z - j - r),
            max(2 * g1, 2 * g3),
        )
        center = 36 * z + 19 * p2 + 4 * u
        candidates.append(40 * (w - z) - 20 * p2 - max(0, abs(40 * w - center) - 4 * r))
    return max(candidates)


def average(rows):
    days = defaultdict(list)
    for day, value in rows:
        days[day].append(value)
    return sum(Fraction(sum(values), len(values)) for values in days.values()) / len(days)


def stress(rows, rate):
    selected = [(day, (*p[:4], *p[7:])) for day, _, p in rows]
    measured = average((d, gain(*p)) for d, p in selected) / (20 * rate)
    assert all(upper(*p, 0) == 2 * gain(*p) for _, p in selected)

    def maximum(r, unit=1):
        return average((d, upper(*(x * unit for x in p), r * rate)) for d, p in selected) / (40 * rate * unit)

    limits = [(d, upper(*p, 3 * rate)) for d, p in selected]
    high = maximum(3)
    assert high == average(limits) / (40 * rate)
    print("pooled upper", round(sum(g for _, g in limits) / (len(limits) * 40 * rate), 8))
    print("observed / upper at 3 ms", *(round(float(x), 8) for x in [measured, high]))
    against_median = [(d, median_upper(*p, 3 * rate)) for d, p in selected]
    print(
        "upper over median / pooled",
        round(float(average(against_median) / (40 * rate)), 8),
        round(sum(g for _, g in against_median) / (len(selected) * 40 * rate), 8),
    )
    if measured < 0 <= high:
        print("day, count, observed, upper")
        for day in sorted(set(d for d, _ in selected)):
            cases = [p for d, p in selected if d == day]
            before = sum(gain(*p) for p in cases) / (20 * len(cases) * rate)
            largest = sum(g for d, g in limits if d == day) / (40 * len(cases) * rate)
            print(day, len(cases), round(before, 8), round(largest, 8))
        unit = 10**6
        lo, hi = 0, 3 * unit
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if maximum(mid, unit) < 0:
                lo = mid
            else:
                hi = mid
        assert maximum(lo, unit) < 0 <= maximum(hi, unit)
        print("relaxed tie radius in ms", lo / unit, hi / unit)


def feasible(b1, b2, b3, b4, a1, a2, a3, a4, y, rate):
    """Check timing filters on these assigned histories. Features and rival pools are frozen."""
    b, a = (b1, b2, b3, b4), (a1, a2, a3, a4)
    for seq in (a, b):
        gaps = [v - u for u, v in zip(seq, seq[1:])]
        if seq[0] < 0 or sum(gaps) > 4100 * rate:
            return False
        p = median(gaps)
        if not 350 * rate <= p <= 1200 * rate or any(abs(g - p) * 25 > 3 * p for g in gaps):
            return False
    if not p <= 4 * (a4 - b4) <= 3 * p or not 3 * p + 200 * rate < 4 * (y - b4) <= 6 * p:
        return False
    for v, w in ((a, b), (a, b[1:]), (a[1:], b)):
        lags = [i - j for i, j in zip(v, w)]
        if max(lags) - min(lags) <= 15 * rate:
            return False
    return True


def changes(marksets, rate=100):
    """One deliberately outcome-aware pass, updating a time everywhere it occurs."""
    involved = defaultdict(list)
    for marks in marksets:
        assert feasible(*marks, rate)
        for m in set(marks):
            involved[m].append(marks)
    times = sorted(involved)
    new = {m: m for m in times}

    def score(key, value):
        total = 0
        for marks in involved[key]:
            q = tuple(value if k == key else new[k] for k in marks)
            if not feasible(*q, rate):
                return None
            total += gain(*q[:4], *q[7:])
        return total

    for j, m in enumerate(times):
        left = new[times[j - 1]] if j else -1
        right = times[j + 1] if j + 1 < len(times) else 180000 * rate
        best = score(m, m)
        for delta in (-3, 3, -2, 2, -1, 1):
            trial = m + rate * delta
            if left < trial < right:
                value = score(m, trial)
                if value is not None and value > best:
                    best = value
                    new[m] = trial
    return new


def assignments(rec):
    import predict

    entries = {}
    for c in next(predict.evaluate(rec))[1]:
        stamps = tuple(x.locator for x in c.b.marks + c.a.marks)
        key = (*stamps, c.target.locator if c.target else None, c.status)
        assert key not in entries
        entries[key] = c
    return entries


# Deliberately chosen using the known outcome. See the last section of the plan.
DAY = "2023-12-01"
JOINT = (0, 3, 1, -3, 0, 0, 0, -3, 3)


def shifted(rec, mapping):
    marks = [m._replace(time=mapping.get(m.locator, m.locator) / 100000) for m in rec.marks]
    assert all(a.time < b.time for a, b in zip(marks, marks[1:]))
    assert not marks or 0 <= marks[0].time <= marks[-1].time <= rec.end
    return assignments(replace(rec, marks=marks))


def recheck(rec, reference, counts):
    """Retain original sample labels as identifiers. All decisions use the updated times."""
    before = assignments(rec)
    assert Counter(before.keys()) == Counter(reference)
    trials = [x[:-1] for x in reference if x[-1] == "scored"]
    mapping = changes(trials)
    counts.update(
        windows=1,
        marks=len(rec.marks),
        cases=len(before),
        used=len(mapping),
        first_moved=sum(k != v for k, v in mapping.items()),
    )
    for attempt in range(len(mapping) + 1):
        after = shifted(rec, mapping)
        diff = before.keys() ^ after.keys()
        if not diff:
            assert all((before[k].issue <= rec.end) == (after[k].issue <= rec.end) for k in before)
            break
        if attempt == 0:
            counts.update(
                affected=1, lost=len(before.keys() - after.keys()), added=len(after.keys() - before.keys())
            )
        involved = {t for k in diff for t in k[:-1] if t is not None}
        reset = {t for t in involved if mapping.get(t, t) != t}
        assert reset, "A conflict cannot be resolved by restoring its own timestamps"
        for t in reset:
            mapping[t] = t
    assert not diff and all(abs(k - v) <= 300 for k, v in mapping.items())
    counts.update(restored_run_moved=sum(k != v for k, v in mapping.items()))
    for case in after.values():
        if case.status != "scored":
            continue
        m = [mapping[k.locator] for k in case.b.marks + case.a.marks + (case.target,)]
        assert feasible(*m, 100)
        g = abs(case.outcome - case.b.gaps[-1]) - abs(case.outcome - case.b.period - case.correction)
        assert abs(g * 2_000_000 - gain(*m[:4], *m[7:])) < 1e-6
    joint = mapping
    if rec.day == DAY and trials:
        (sole,) = trials
        joint = {t: t + 100 * delta for t, delta in zip(sole, JOINT, strict=True)}
        assert len(joint) == 9 and max(map(abs, JOINT)) <= 3
        check = shifted(rec, joint)
        assert check.keys() == before.keys()
        assert all((before[k].issue <= rec.end) == (check[k].issue <= rec.end) for k in before)
        assert feasible(*(joint[k] for k in sole), 100)
    counts.update(joint_moved=sum(k != v for k, v in joint.items()))
    return mapping


def contrasts(rows, shifts, joint):
    def fmt(x):
        return round(float(x / 2000), 8)

    data = []
    for d, f, t in rows:
        q = [shifts[d, f][k] for k in t]
        if joint and d == DAY:
            q = [k + 100 * delta for k, delta in zip(t, JOINT, strict=True)]
        y = q[8] - q[3]
        p = median([q[j + 1] - q[j] for j in range(3)])
        delta20 = 2 * (q[7] - q[3]) - p
        err = abs(20 * (y - p) - delta20)
        data.append((d, 20 * abs(y - p) - err, gain(*q[:4], *q[7:])))
    for i, name in enumerate(("P", "L"), 1):
        values = [(r[0], r[i]) for r in data]
        print(
            "joint" if joint else "restored",
            name,
            "by day / pooled",
            fmt(average(values)),
            fmt(Fraction(sum(g for _, g in values), len(values))),
        )
        print("day, count, gain, gain omitting this day")
        for day in sorted({d for d, _ in values}):
            scores = [g for d, g in values if d == day]
            other = average((d, g) for d, g in values if d != day)
            print(day, len(scores), fmt(Fraction(sum(scores), len(scores))), fmt(other))


def witness(folder, path_cases):
    import tetra

    byfile = defaultdict(list)
    for day, name, stamps, status in entries(path_cases):
        byfile[day, name].append((*stamps, status))
    shifts = {}
    counts = Counter()
    for path, day, encounter in tetra.slices(folder, "test"):
        rec = tetra.read(path, day, encounter, 0.4)
        shifts[day, path.name] = recheck(rec, byfile.pop((day, path.name), []), counts)
    assert not byfile
    print(dict(sorted(counts.items())))
    rows = read(path_cases)
    assert sum(d == DAY for d, _, _ in rows) == 1
    for joint in (False, True):
        contrasts(rows, shifts, joint)
    return shifts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--s09", type=Path, help="Also re-extract Rec-B to check all competing marks.")
    args = parser.parse_args()
    for view, name in SETS.items():
        file = args.results / (name + "-cases.csv")
        samples = read(file)
        print(view, len(samples), "scored")
        stress(samples, 500 if view == "H" else 100)
        if view == "B" and args.s09:
            witness(args.s09, file)
