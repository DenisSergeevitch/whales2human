"""Recreate all latency assignments using per-minute intervals and QR probabilities.

An alternative to maximum closure. For each reachable correction interval
keep the greatest whole-prefix savings. No depth, speed or clock anchor.
"""

from fractions import Fraction as F
from math import ceil
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from independent import read_raw, find, independent_rows, refit, UNIT, ORIGIN, check


def upper(obs):
    # Clipping any clock to these outer thresholds preserves all one-sided tests.
    bound = max(abs(d) for t, d, vals in obs) + 400 * UNIT
    feasible = {(-bound, bound): 0}
    before = obs[0][0]
    for t, delta, (a, b) in obs:
        new = {}
        check(t >= before, "order on tag b")
        # Use units of 1/(20000 * UNIT) to keep even the drift exact.
        reach = t - before
        before = t
        for (lo, hi), cost in feasible.items():
            x = max(-bound, lo - reach)
            y = min(bound, hi + reach)
            for i, j, v in (
                (max(-delta - 400 * UNIT, x), y, a),
                (x, min(-delta + 400 * UNIT, y), b),
            ):
                if i <= j:
                    new[i, j] = max(new.get((i, j), 0), cost + v)
        feasible = new
    return max(feasible.values())


def run(root):
    times, z, series = read_raw(root)
    trains = find(times)
    rows = independent_rows(times, series)
    pred = refit(rows)
    costs = [ceil(10**9 * (F(p) - row.y) ** 2) for p, row in zip(pred, rows)]
    # Each candidate target minute is eligible on a left-open, right-closed
    # delay interval (t-m-60, t-m]. Enumerate cuts using both edges.
    choices = []
    cuts = {F(5), F(70)}
    anchors = []
    for key, stretch in enumerate(trains):
        i, j = stretch[0]
        anchors.append((times[1][j], 20000 * (times[1][j] - times[0][i])))
        a, b = stretch[11]
        mark = ORIGIN + F(max(times[0][a], times[1][b]), UNIT)
        for n, row in enumerate(rows):
            right = F(row.clock) - mark
            left = right - 60
            if right >= 5 and left < 70:
                choices.append((key, n, left, right))
                cuts.update(t for t in (left, right) if 5 <= t <= 70)
    seen = set()
    results = []
    for tick in sorted(cuts):
        who = tuple((i, j) for i, j, x, y in choices if x < tick <= y)
        if who in seen:
            continue
        seen.add(who)
        check(len(set(n for k, n in who)) == len(who), "overlapping scores")
        table = {}
        for key, n in who:
            table.setdefault(key, [0, 0])[1 - rows[n].tag] = costs[n]
        ordered = sorted((*anchors[k], p) for k, p in table.items())
        # Bound exceeds all threshold magnitudes even when a sign reverses.
        results.append(upper(ordered) / (len(rows) * 10**9))
    primary = json.loads((HERE / "expected/deadlines.json").read_text())["delay"]
    check(len(results) == primary["assignments"], "cells")
    check(
        max(abs(x - y) for x, y in zip((min(results), max(results)), primary["order"]["range"]))
        < 1e-8,
        "independent latency range",
    )
    return {
        "assignments": len(results),
        "endpoints": len(cuts),
        "min": min(results),
        "max": max(results),
        "passing": sum(x >= 0.005 for x in results),
    }


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), sort_keys=True, indent=2))
