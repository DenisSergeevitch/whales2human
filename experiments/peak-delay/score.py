"""Run from the root with the data directory as the sole argument. Times in samples."""

import csv
import hashlib
import itertools
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

VIEWS = {"sw14_119a": (697, 33363), "sw15_085a": (0, 34153)}
MANIFEST = Path(__file__).resolve().parents[1] / "coda-in-progress/inputs.tsv"


def verified(root, name):
    with MANIFEST.open() as f:
        row = next(r for r in csv.DictReader(f, delimiter="\t") if r["path"] == name)
    path = root / name
    with path.open("rb") as f:
        if (
            path.stat().st_size != int(row["bytes"])
            or hashlib.file_digest(f, "sha256").hexdigest() != row["sha256"]
        ):
            raise ValueError(name)
    return path


def peaks(x):
    windows = np.lib.stride_tricks.sliding_window_view(x, 21)
    p = windows[:, 15]
    ok = (p > windows[:, 10:15].max(axis=1)) & (p >= windows[:, 16:].max(axis=1))
    return (np.flatnonzero(ok & (p - windows[:, :15].min(axis=1) >= 0.5)) + 15).tolist()


class History(NamedTuple):
    t: float
    last: int
    period: int
    phase: float
    depth: float
    change: float
    calls: int


def history(t, at, marks, depth, times):
    j = bisect_left(marks, t - 5)
    past = marks[max(0, j - 4) : j]
    if len(past) < 4 or past[0] < t - 300:
        return "short"
    gaps = [b - a for a, b in itertools.pairwise(past)]
    p = median(gaps)
    if any(d < 30 or d > 80 or abs(p - d) * 5 > p for d in gaps):
        return "irregular"
    age = t - past[-1]
    if age < p / 5 or age > 4 * p / 5:
        return "phase"
    i = math.ceil(t) - 1
    n = bisect_left(times, at) - bisect_left(times, at - 100)
    return History(
        t, past[-1], p, age / p, depth[i], depth[i] - depth[i - 50], min(2, n)
    )


def future(h, marks):
    return marks[bisect_left(marks, h.t) : bisect_right(marks, h.t + 200)]


def residuals(h, xs):
    return tuple(
        (x - h.last) / h.period - i for i, x in enumerate(xs[:2], 1) if x <= h.t + 200
    )


def alarms(rs):
    first = bool(rs) and 0.125 <= rs[0] <= 0.375
    return first, first and len(rs) == 2 and 0.125 <= rs[1] <= 0.375


def trials(h, xs):
    delayed = [x + h.period / 4 for x in xs]
    extra = sorted(xs + [h.last + 1.25 * h.period])
    cases = (xs, delayed, xs[1:], extra, [x + h.period / 8 for x in xs], delayed[1:])
    flags = [alarms(residuals(h, c)) for c in cases]
    flags.append(tuple(b and not a for a, b in zip(*flags[:2])))
    return np.array(flags, dtype=int)


def bound(h, marks):
    xs = [x + h.period / 4 for x in future(h, marks)[:2]]
    r = residuals(h, xs)
    if len(r) < 2:
        return "missing", False, False
    first, both = alarms(r)
    why = "hit" if both else "second" if first else "first"
    lower = max((x - h.last) / (k + 0.375) for k, x in enumerate(xs, 1))
    upper = min((x - h.last) / (k + 0.125) for k, x in enumerate(xs, 1))
    j = bisect_left(marks, h.t - 5)
    gaps = [b - a for a, b in itertools.pairwise(marks[j - 4 : j])]
    possible = (
        max(lower, 30, max(gaps) / 1.2, (h.t - h.last) / 0.8)
        <= min(upper, 80, min(gaps) / 0.8, (h.t - h.last) / 0.2) + 1e-12
    )
    return why, lower <= upper, possible


def match(h, controls):
    def distance(c):
        delta = (
            abs(c.phase - h.phase),
            abs(c.period - h.period),
            abs(c.depth - h.depth),
            abs(c.change - h.change),
        )
        scaled = [d / cap for d, cap in zip(delta, (0.15, 10, 30, 5))]
        return sum(scaled) if max(scaled) <= 1 + 1e-12 else math.inf

    candidates = [
        (distance(c), c.t, c)
        for c in controls
        if 100 <= abs(c.t - h.t) <= 6000 and h.calls == c.calls
    ]
    if candidates and min(candidates)[0] < math.inf:
        return min(candidates)[2]


def saving(rs):
    return min(1, abs(rs[0])) - min(1, abs(rs[0] - 0.25)) if rs else 0


def describe(rows, marks):
    rs = [residuals(h, future(h, marks)) for h in rows]
    pending = sum(bisect_left(marks, h.t) > bisect_left(marks, h.t - 5) for h in rows)
    first = [r[0] for r in rs if r]
    print(
        "  n/pending/missing1/missing2",
        len(rows),
        pending,
        len(rows) - len(first),
        sum(len(r) < 2 for r in rs),
        "median",
        round(median(first), 5) if first else "-",
        "alarms",
        np.sum([alarms(r) for r in rs], axis=0).tolist() if rows else [0, 0],
    )
    return rs


def run(root, tag, grid_only):
    calls = verified(root, "S01/sperm-whale-dialogues.csv")
    f = verified(root, f"S06/{tag}prh10.mat")
    m = loadmat(f, variable_names=("pitch", "p", "fs"), squeeze_me=True)
    assert m["fs"] == 10
    x, depth = np.degrees(m["pitch"]), m["p"]
    start, stop = VIEWS[tag]
    lo, hi = 10 * (start + 65), 10 * (stop - 51)
    for a in (x, depth):
        assert len(a) > hi + 210 and np.isfinite(a[lo - 350 : hi + 211]).all()
    marks = peaks(x)
    print(tag)
    grid = []
    flow = Counter()
    for t in range(0, len(x), 100):
        h = history(t, t, marks, depth, []) if lo <= t <= hi else "wear"
        if isinstance(h, str):
            flow[h] += 1
        else:
            grid.append(t)
    print("grid", dict(flow), len(grid))
    if grid_only:
        diagnostic = []
        switches = np.zeros((3, 4), dtype=int)
        totals = np.zeros((7, 2), dtype=int)
        for t in grid:
            h = history(t, t, marks, depth, [])
            diagnostic.append(bound(h, marks))
            panel = trials(h, future(h, marks))
            totals += panel
            for j, (one, two) in enumerate(panel[1:4] * (1 - panel[0])):
                switches[j, one + 2 * two] += 1
        print(
            "unchanged, quarter, deleted, inserted, eighth, quarter+deleted, switches"
        )
        print(totals.T.tolist())
        print(
            "new alarms (neither, first only, two only, both) for quarter, deletion, insertion",
            switches.tolist(),
        )
        print(
            "quarter",
            dict(Counter(d[0] for d in diagnostic)),
            "any Q, compatible Q",
            sum(d[1] for d in diagnostic),
            sum(d[2] for d in diagnostic),
        )
        return
    with calls.open() as stream:
        rows = [
            (i, round(float(r["TsTo"]) * 10, 7), int(r["Whale"]))
            for i, r in enumerate(csv.DictReader(stream), 2)
            if r["REC"].startswith("sw" + tag[-4:])
        ]
    times = sorted(t for _, t, _ in rows)
    controls = [
        history(t, t, marks, depth, times)
        for t in grid
        if bisect_left(times, t - 10) == bisect_right(times, t)
    ]
    print("rows, controls", len(rows), len(controls))
    for shift in (0, -5, 5, -200):
        eligible, pairs, flow = [], [], Counter()
        for line, at, role in rows:
            if role <= 1:
                flow["role"] += 1
                continue
            t = at + shift
            if not lo <= t <= hi:
                flow["wear"] += 1
                continue
            h = history(t, at, marks, depth, times)
            # Replace every future sample and mark on its respective clock.
            i = math.ceil(t)
            masked = np.r_[x[i - 350 : i], np.full(21, 1000.0)]
            seen = [j + i - 350 for j in peaks(masked)]
            prefix = np.r_[depth[i - 51 : i], 1000.0]
            assert (
                history(
                    t,
                    at,
                    seen,
                    dict(enumerate(prefix, i - 51)),
                    times[: bisect_left(times, at)] + [at],
                )
                == h
            )
            if isinstance(h, str):
                flow[h] += 1
                continue
            eligible.append(h)
            if (c := match(h, controls)) is not None:
                pairs.append((line, h, c))
        print(
            "offset_s",
            shift / 10,
            dict(flow),
            "eligible, matched, distinct",
            len(eligible),
            len(pairs),
            len({c.t for _, _, c in pairs}),
        )
        describe(eligible, marks)
        if shift == 0:
            print(
                "  eligible lines and residuals",
                [
                    (i, residuals(h, future(h, marks)))
                    for i, t, role in rows
                    for h in eligible
                    if role > 1 and h.t == t
                ],
            )
        a = describe([h for _, h, _ in pairs], marks)
        b = describe([c for _, _, c in pairs], marks)
        if pairs:
            print(
                "  alarm pairs",
                dict(
                    Counter(
                        (int(alarms(r)[1]), int(alarms(s)[1])) for r, s in zip(a, b)
                    )
                ),
            )
            print(
                "  savings cue/control/difference",
                *(
                    round(z, 6)
                    for z in (
                        mean(map(saving, a)),
                        mean(map(saving, b)),
                        mean(saving(r) - saving(s) for r, s in zip(a, b)),
                    )
                ),
            )
            print(
                "  line, grid_s, r1, r2",
                [
                    (line, c.t // 10, [round(k, 4) for k in r])
                    for (line, _, c), r in zip(pairs, a)
                ],
            )


if __name__ == "__main__":
    ideal = History(25, 0, 50, 0.5, 10, 0, 0)
    assert trials(ideal, [50, 100, 150, 200]).T.tolist() == [[0, 1, 0, 0, 1, 0, 1]] * 2
    for view in VIEWS:
        run(Path(sys.argv[1]), view, "--grid" in sys.argv)
