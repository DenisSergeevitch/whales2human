#!/usr/bin/env python3
"""The longest row of the plan, point 5, counted three ways on 400 made-up series of pulses: summer.py, the second program, and a plain search through all rows. Then, from the published tables, how often the programs and the first count differ on a night recording.

  row_check.py > results/row-check.txt"""
import csv
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "second")]
import recount  # noqa: E402
import summer  # noqa: E402

RULE = *summer.STEP, summer.EVEN


def plain(t, low, high, even):
    best = 0

    def go(i, before, halved, n):
        nonlocal best
        best = max(best, n)
        for j in range(i + 1, len(t)):
            if t[j] - t[i] > 2 * high: break
            for m in (1, 2):
                step = (t[j] - t[i]) / m
                if low <= step <= high and not (m == 2 and halved) and (before is None or abs(step - before) <= even * before): go(j, step, m == 2, n + 1)

    for i in range(len(t)): go(i, None, False, 1)
    return best if best > 1 else 0


rng = np.random.default_rng(1); series = [np.sort(rng.uniform(0, n, n)) for n in rng.integers(5, 26, 400)]
now = [summer.row_by_plan(t, *RULE)[0] for t in series]; second = [len(recount.longest_row(t, *RULE)[0]) for t in series]; first = [summer.rows(t, *RULE)[0] for t in series]
alike = lambda a, b: sum((x if x > 1 else 0) == (y if y > 1 else 0) for x, y in zip(a, b))
print(f"400 made-up series of 5 to 25 pulses, one a second. row_by_plan gives the length of the second program in {alike(now, second)}, of the plain search in {alike(now, [plain(t, *RULE) for t in series])}")
print(f"the first rule gives a longer row in {sum(a > b for a, b in zip(first, now))} and a shorter one in {sum(a < b for a, b in zip(first, now))}")
has = lambda path: {r["recording"]: int(r["row"]) >= summer.ROW for r in csv.DictReader(open(HERE / path)) if r["recorder"] == "VAC2018-506"}; ours, other, old = has("results/night.csv"), has("second/night.csv"), has("results/either-step/night.csv")
print(f"{len(ours)} night recordings of the summer of 2018: the two programs differ on a row in {sum(ours[k] != other[k] for k in ours)}. Against the first count {sum(old[k] and not ours[k] for k in ours)} lost their row and {sum(ours[k] and not old[k] for k in ours)} got one")
