"""Cross-check. Pair actual rows and project each mark forward to t."""

import cmath
import math
import runpy
import sys
from pathlib import Path

src = runpy.run_path(str(Path(__file__).with_name("check.py")))
data, marks = src["inputs"]()
a, b = src["PAIRS"]["241"]
data[b] = src["plot"](list(src["traces"](Path(sys.argv[1]), 197)), data[a])


def recalc(a, b, data, marks):
    one, two = data[a], data[b]
    possible = [(x, y) for x in one for y in two if abs(y - x) <= 30000]
    for x, y in possible:
        t = max(x, y)
        votes = [
            (lag, on, off)
            for on, off in marks[a]
            for lag in (30, 210)
            if off + lag * 1000 <= t < off + (lag + 60) * 1000
        ]
        if len({i for i, _, _ in votes}) != 1:
            continue
        if any(
            end <= t and max(abs(on - start), abs(off - end)) <= 1000
            for _, on, off in votes
            for start, end in marks[b]
        ):
            continue
        if any(
            (u <= t and not v.baseline) or (t - 3600000 <= u <= t and v.sonar)
            for rows in [one, two]
            for u, v in rows.items()
        ):
            continue
        try:
            seqs = [[d[u + 60000 * i] for i in range(-2, 3)] for d, u in [(one, x), (two, y)]]
        except KeyError:
            continue
        if any(abs(s[2].pitch) > 60 or s[2].depth < 100 for s in seqs):
            continue
        if any(r.sonar or not r.baseline for s in seqs for r in s[3:]):
            continue
        if any(not math.isfinite(s[i].heading + s[i].pitch) for s in seqs for i in (0, 1, 2, 4)):
            continue
        z, w = [[cmath.rect(1, math.radians(s[i].heading)) for i in (0, 2, 4)] for s in seqs]
        gap = [v / u for u, v in zip(z, w)]

        def sign(v):
            return (v.imag > 1.74533e-10) - (v.imag < -1.74533e-10)

        side = sign(gap[1])
        if not side:
            continue
        turns = [tuple(sign(h[i + 1] * h[i].conjugate()) * side for h in [w, gap]) for i in (0, 1)]
        yield a, t, ("recent" if votes[0][0] == 30 else "old"), tuple(turns)


for key, pair in src["PAIRS"].items():
    independent = sorted(list(recalc(*pair, data, marks)) + list(recalc(*pair[::-1], data, marks)))
    primary = sorted(
        (g.caller, g.time, g.arm, (g.before, g.after)) for g in src["sample"](pair, data, marks)[0]
    )
    assert primary == independent, (key, set(primary) ^ set(independent))
    print(key, len(independent), sum(v[1][0] != v[1][1] for _, _, _, v in independent))


def check_241(offset, data, marks):
    """Independently average the cases without a recent listed B end."""
    first, second = src["PAIRS"]["241"]
    by_arm = {"recent": [], "old": []}
    data = data | {first: {k + offset: r for k, r in data[first].items()}}
    marks = marks | {first: [(x + offset, y + offset) for x, y in marks[first]]}
    for caller, listener in [(first, second), (second, first)]:
        for _, t, arm, (past, future) in recalc(caller, listener, data, marks):
            if any(0 <= t - stop < 270000 for _, stop in marks[listener]):
                continue
            weight = 1
            for tag in (first, second):
                end = max(k for k in data[tag] if k <= t)
                for delta in (-120000, 0, 120000):
                    weight *= math.cos(math.radians(data[tag][end + delta].pitch))
            by_arm[arm].append((weight, future[0] - past[0], future[1] - past[1]))

    def average(arm, column):
        rows = by_arm[arm]
        return math.fsum(r[0] * r[column] for r in rows) / math.fsum(r[0] for r in rows)

    differences = [average("recent", i) - average("old", i) for i in (1, 2)]
    print(offset // 1000, *(len(rows) for rows in by_arm.values()), *(round(x, 4) for x in differences))


for shift in (-15000, 0, 15000):
    check_241(shift, data, marks)
