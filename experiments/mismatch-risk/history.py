"""Whole-excerpt forecast at A3. Inputs as in history-plan.md."""
import argparse
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import fmean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import DEV, contested, read
from transfer import LATER, may


def gaps(xs):
    return math.log(xs[1]-xs[0]), math.log(xs[2]-xs[1])


def reference(history):
    center = tuple(map(median, zip(*history)))
    spread = tuple(median(abs(v-m) for v in col)
                   for col, m in zip(zip(*history), center))
    return center, spread


def departure(pair, ref):
    center, spread = ref
    changes = [v-m for v, m, d in zip(pair, center, spread)
               if abs(v-m) >= max(math.log(1.25), 2*d) - 1e-12]
    delta = max(changes, key=abs, default=0)
    return (delta > 0) - (delta < 0)


@dataclass
class Turn:
    day: str
    key: tuple
    lines: tuple
    features: tuple
    warning: int
    before: int | None
    outcome: int
    shift: bool = False
    fraction: float = 0.


def forecast(rows, starts, marks, j):
    if not j:
        return "first"
    (h, b, p), (i, a, x) = rows[j-1:j+1]
    if a == b or min(a, b) <= 0:
        return "roles"
    if len(x) < 3 or len(p) < 3 or p[2] > x[2]:
        return "short"
    if x[0]-p[0] > 5000 or x[0]-p[2] < 100:
        return "spacing"
    end = x[2]
    if bisect_right(starts, end) != j+1:
        return "other_start"

    def clean(line, times):
        for t in times[:3]:
            lo = bisect_left(marks, (t-2,))
            hi = bisect_right(marks, (min(end, t+2), math.inf))
            if any(k != line for _, k in marks[lo:hi]):
                return False
        return True  # includes exact start ties

    if not clean(h, p) or not clean(i, x):
        return "collision"
    histories = {a: [], b: []}
    for k, role, times in rows[:j]:
        if (role in histories and len(times) >= 3 and times[2] < x[0]
                and clean(k, times)):
            histories[role].append(gaps(times))
    ca, cb = histories[a], histories[b]
    if min(len(ca), len(cb)) < 3:
        return "history"
    ra, rb = reference(ca), reference(cb)
    residuals = [v-m for v, m in zip(cb[-1], rb[0])]
    activity = j+1-bisect_left(starts, x[0]-10000)
    features = (*ra[0], *rb[0], *ra[1], *rb[1], *residuals,
                math.log(x[0]-p[0]), math.log(activity))
    before = departure(cb[-1], reference(cb[:-1])) if len(cb) >= 4 else None
    return features, departure(gaps(x), ra), before, rb, len(ca), len(cb)


def follow(rows, j):
    if j+1 == len(rows):
        return "end"
    _, b, _ = rows[j-1]
    _, _, x = rows[j]
    k, role, y = rows[j+1]
    if y[0]-x[0] > 5000:
        return "late"
    if y[0]-x[2] < 100:
        return "early"
    if role != b:
        return "different"
    if len(y) < 3 or y[2]-y[0] > 1000:
        return "incomplete"
    if contested(rows, k, y[:3], y[2]):
        return "contested"
    return y


def extract(records, details, may_panel=False):
    groups = defaultdict(list)
    reject, followup = Counter(), Counter()
    days = Counter()
    for rec, calls in records.items():
        day = rec[2:5] if may_panel else rec[2:6]
        days[day] += len(calls)
        rows = sorted(calls, key=lambda r: r[2][0])
        starts = [xs[0] for _, _, xs in rows]
        marks = sorted((t, k) for k, _, times in rows for t in times)
        for j, (i, a, xs) in enumerate(rows):
            result = forecast(rows, starts, marks, j)
            if details and len(xs) >= 3:
                end = xs[2]
                prefix = [(k, r, tuple(t for t in times if t <= end))
                          for k, r, times in rows if times[0] <= end]
                visible = [m for m in marks if m[0] <= end]
                assert result == forecast(prefix, starts[:len(prefix)], visible, j)
            if isinstance(result, str):
                reject[result] += 1
                continue
            features, warning, before, rb, na, nb = result
            h, b, _ = rows[j-1]
            target = follow(rows, j)
            status = target if isinstance(target, str) else "scored"
            followup[bool(warning), status] += 1
            if details:
                print("issue", rec, h, i, na, nb, warning, status)
            if status != "scored":
                continue
            key = (rec, a, b)
            lines = (h, i, rows[j+1][0])
            outcome = departure(gaps(target), rb)
            groups[key].append(Turn(day, key, lines, features, warning, before, outcome))
            if details:
                print("turn", rec, *lines, warning, outcome, before, a, b,
                      *[round(math.exp(v), 3) for v in
                        (*features[:4], *gaps(xs), *gaps(target))])
    print("input", dict(days), len(records), "excerpts", sum(days.values()), "rows",
          sum(len(x) for r in records.values() for _, _, x in r), "marks")
    print("skip", dict(reject), "follow", dict(followup))
    assert sum(reject.values())+sum(followup.values()) == sum(days.values())
    print("groups", len(groups), "singletons", sum(len(g)==1 for g in groups.values()),
          "scored excerpts", len({k[0] for k in groups}))
    for group in groups.values():
        rate = fmean(bool(t.warning) for t in group)
        for j, t in enumerate(group):
            t.shift = bool(group[j-1].warning)
            t.fraction = rate
    return [t for g in groups.values() for t in g]


def losses(t, train):
    def distance(u):
        return (sum(abs(x-y) for x, y in zip(t.features, u.features)), u.lines[1])
    neighbors = sorted((u for u in train if u.day != t.day), key=distance)[:25]
    assert len(neighbors) == 25
    p = (1+sum(bool(u.outcome) for u in neighbors))/27
    y = bool(t.outcome)

    def loss(flag):
        return (.9*p+.1*flag-y)**2
    return ((p-y)**2, loss(bool(t.warning)), loss(t.shift),
            t.fraction*loss(1)+(1-t.fraction)*loss(0))


def counts(turns):
    parts = []
    for flag in (True, False):
        group = [t for t in turns if bool(t.warning) == flag]
        earlier = [t for t in group if t.before is not None]
        parts.append(f"{sum(bool(t.outcome) for t in group)}/{len(group)}"
                     f" prior {sum(bool(t.before) for t in earlier)}/{len(earlier)}")
    return " | ".join(parts)


def ordinary(test):
    groups = defaultdict(list)
    rows = [t for t in test if t.before == 0]
    for t in rows:
        groups[t.key].append(t)
    same = movable = expected = 0
    for group in groups.values():
        signs = Counter(t.warning for t in group)
        for t in group:
            if t.outcome:
                expected += signs[t.outcome]/len(group)
                if t.warning == t.outcome:
                    same += 1
                    movable += len(signs) > 1
    print("ordinary P", counts(rows), "same", same, "movable", movable,
          "expected", round(expected, 4))


def report(test, train, verbose=True):
    dates = sorted({t.day for t in test})
    scores = []
    for day in dates:
        rows = [t for t in test if t.day == day]
        values = tuple(map(fmean, zip(*(losses(t, train) for t in rows))))
        if verbose:
            print(day, counts(rows), *(f"{v:.6f}" for v in values))
        scores.append(values)
    if not scores:
        return
    base, update, shift, offsets = map(fmean, zip(*scores))
    if verbose:
        print("prior same", sum(t.warning == t.outcome == t.before != 0 for t in test))
        ordinary(test)
        print("all", counts(test), "same", sum(t.warning*t.outcome > 0 for t in test),
              "opposite", sum(t.warning*t.outcome < 0 for t in test))
        print("loss", *(f"{v:.6f}" for v in (base, update, shift, offsets, base-update)))
    return base-update


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("s01", "s19", "root"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    s01 = "S01/sperm-whale-dialogues.csv"
    dev = extract(read(args.s01, DEV, s01), args.rows)
    report(dev, dev)
    print("excluding March 2")
    ordinary([t for t in dev if t.day != "061b"])
    for day in DEV:
        rest = [t for t in dev if t.day != day]
        print("omit", day, f"{report(rest, rest, False):+.6f}")
    print("later")
    report(extract(read(args.s01, LATER, s01), args.rows), dev)
    print("sw103a")
    other = read(args.s19, ["103a"], "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    report(extract(other, args.rows), dev)
    print("May")
    sheets = extract(may(args.root), args.rows, True)
    report(sheets, dev)
    print("focal B")
    report([t for t in sheets if t.key[-1] == 1], dev)


if __name__ == "__main__":
    main()
