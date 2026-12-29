"""T-4501. Compare repeated and single credit in two timing diagnostics."""
from collections import Counter
from functools import cache
from math import fsum, sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import credit
import readings


@cache
def regions(raw, mobile, times):
    return credit.cells(raw, mobile, times)


@cache
def local(raw, mobile, times, weights):
    counts, cells, units = regions(raw, mobile, times)
    scores = [credit.scores(cells, weights, mode) for mode in range(2)]
    return counts, units, scores


def score(runs):
    n = Counter((g, d) for *_, centers in runs for _, g, d in centers)
    size = {}
    for g, _ in n:
        u, v = n[g, True], n[g, False]
        if min(u, v) >= 5:
            size[g] = sqrt(u*v/(u+v))
    assert size
    scale = fsum(size.values())
    counts = [[0, 0, 0], [0, 0, 0]]
    pieces = []
    active = Counter()
    for tag, day, raw, mobile, candidates in runs:
        t = tuple(t for t, g, _ in candidates if g in size)
        if not t or not mobile:
            continue
        # One scored group per active stretch in every reported panel.
        owner, = {g for _, g, _ in candidates if g in size}
        u, v = n[owner, True], n[owner, False]
        w = tuple(v if d else -u for _, g, d in candidates if g in size)
        observed, units, estimates = local(raw, mobile, t, w)
        pieces.append((estimates, units, size[owner]/(u*v)))
        active[day] += 1
        for k in (0, 1):
            for j in range(3):
                counts[k][j] += observed[k][j]
    result = []
    for mode in range(2):
        result.append([tuple(fsum(v[mode][i][k]*a/q[mode] for v, q, a in pieces)/scale
                             for k in (0, 1)) for i in range(len(credit.LABELS))])
    included = [sum(n[g, d] for g in size) for d in (True, False)]
    return [len(size), *included, len(active), len(pieces)], counts, result


def display(panel, result, detail=False):
    totals, counts, scores = result
    print(panel, "groups D C active dates and stretches", *totals)
    for k in (0, 1):
        print("AB"[k], "credited starts / credits / shared starts", *counts[k])
    for i, label in enumerate(credit.LABELS):
        if not detail and i in (1, 2, 3):
            continue
        print(label, *(f"{a:+.9f}" for v in scores for a in v[i]))


def main(csv_path, folder):
    table = readings.read(csv_path, folder)
    stats, runs = readings.panel(table)
    print("Source dates, deployments", len({v[0] for v in table.values()}), len(table))
    print("Screen", dict(stats))
    assert [stats[k] for k in ("copies", "collapsed", "centers", "sinking")] == [23, 2, 1288, 506]
    full = score(runs)
    assert full[0][0] == 12
    before = [x for panel in full[2] for x in panel[0]]
    print("All pairs", *(f"{a:+.9f}" for a in before))
    assert all(abs(a-b) < .0001 for a, b in zip(before,
        (-.022925, .173399, .028933, .038910), strict=True))
    print("Columns original A, B and fixed ends A, B")
    display("Main", full, True)
    days = sorted({v[0] for v in table.values()})
    keep = set()
    leave = []
    print("Omit date rank, groups, D, C, active dates, stretches, min/max A and B per law")
    for j, day in enumerate(days, 1):
        by_tag = Counter()
        for tag, d, *_, c in runs:
            if d == day:
                by_tag[tag] += len(c)
        if by_tag:
            keep.add(min(by_tag, key=lambda x: (-by_tag[x], x)))
        totals, _, scores = score([r for r in runs if r[1] != day])
        row = tuple(v[i][(i-4)//2] for v in scores for i in range(4, 8))
        leave.append(row)
        print(j, *totals, *(f"{a:+.6f}" for a in row))
    for fn in (min, max):
        print(fn.__name__, *(f"{fn(z):+.6f}" for z in zip(*leave)))
    display("One view", score([r for r in runs if r[0] in keep]))
    for late, clock in [(True, False), (False, True), (True, True)]:
        stats, runs = readings.panel(table, late, clock)
        print("Screen", dict(stats))
        display("Restricted", score(runs))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(*map(Path, sys.argv[1:]))
