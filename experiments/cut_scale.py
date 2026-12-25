"""Post hoc scale sensitivity. Hold selection and the 100 ms outcome fixed."""
import runpy
import sys
from collections import defaultdict
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
from statistics import mean


def benefits(v, log=False):
    p, *s = v
    ratio = lambda a, b: max(a, b) / min(a, b)
    # Larger is better. The circular part of the variation is constant.
    for a, b in zip(s[-1:] + s, s):
        yield ((a/b, ratio(a,b)/ratio(p,b)) if log else
               (a-b, abs(a-b)-abs(p-b)))


def radius(v, rule):
    # Exact break-even ratio of largest to smallest adjacent scale slope.
    levels = sorted(set(v))
    parts = []
    for lo, hi in pairwise(levels):
        binary = [int(x >= hi) for x in v]
        score = [s[rule] for s in benefits(binary)]
        parts.append([(score[0]-c)*(hi-lo) for c in score[1:]])
    candidates = []
    for col in zip(*parts):
        win = sum(x for x in col if x > 0)
        loss = -sum(x for x in col if x < 0)
        if win <= loss:
            raise ValueError("Expected a unique winner on the original scale")
        if loss:
            candidates.append(win/loss)
    return min(candidates, default=None)


def check(v):
    p, *s = v
    low, high = min(s), max(s)
    edges = list(zip(s[-1:] + s, s))
    down = edges[0] == (high, low) and edges.count(edges[0]) == 1
    up = edges[0] == (low, high) and edges.count(edges[0]) == 1
    criterion = (down, (p <= low and down) or (p >= high and up))
    bounds = [radius(v, i) for i in (0, 1)]
    if tuple(r is None for r in bounds) != criterion:
        raise ValueError("Extremum and threshold calculations differ")
    return bounds


def report(label, rows, n):
    if len(rows) != n:
        raise ValueError("Wrong denominator")
    daily = defaultdict(list)
    radii = [[], []]
    print(label, n, "order within each pair: drop, smooth")
    for d, loc, v in rows:
        ranks = sorted(set(v))
        result = []
        for name, z, log in (("linear", v, False), ("log", v, True),
                             ("negative rate", [-1/x for x in v], False),
                             ("rank", [ranks.index(x) for x in v], False)):
            for j, seq in enumerate(zip(*benefits(z, log))):
                best = [i for i, x in enumerate(seq) if x == max(seq)]
                if best != [0]:
                    print("exception", d, loc, name, ("drop", "smooth")[j], best)
                result.append(int(best == [0]))
        for i, bound in enumerate(check(v)):
            result.append(int(bound is None))
            if bound is not None:
                radii[i].append((bound, d, loc))
        daily[d].append(result)
    print("linear, log, negative rate, rank, all increasing")
    print("unique", *map(sum, zip(*(x for a in daily.values() for x in a))))
    for i, limits in enumerate(radii):
        print(("drop", "smooth")[i], "minimum tie ratio, date, index", *min(limits),
              "can reverse at slope ratio <= 2", sum(b < 2 for b, _, _ in limits))
    means = [list(map(mean, zip(*a))) for a in daily.values()]
    print("equal dates", len(means), *("%.6f" % mean(c) for c in zip(*means)))
    for j in (8, 9):
        c = [a[j] for a in means]
        print("universal omit date", (sum(c)-max(c))/(len(c)-1),
              (sum(c)-min(c))/(len(c)-1))


def dominica(w, path):
    rows = []
    for i, (day, gaps, _) in enumerate(w.calls("dominica", path), 1):
        v = [Q(round(x*10**7), 10**7) for x in gaps[7:]]
        if v[0] < Q(1,10) and len(v) > 4 and 1 <= sum(x >= Q(1,10) for x in v[1:]) <= 3:
            rows.append((day, i, v))
    return rows


if __name__ == "__main__":
    s01, s02 = map(Path, sys.argv[1:])
    here = Path(__file__).parent
    w = runpy.run_path(str(here/"smooth_cut.py"))["load_w01"]()
    report("Dominica", dominica(w, s01), 70)
    w.DATES = {f"sw{number}{tag}": day for number, tags, day in [
        ("091", "ab", "2015-04-01"), ("097", "a", "2015-04-07"),
        ("100", "ab", "2015-04-10"), ("115", "b", "2016-04-24"),
        ("133", "ab", "2016-05-12"), ("134", "a", "2016-05-13")]
               for tag in tags}
    report("Later", dominica(w, s01), 16)
    pacific, _ = runpy.run_path(str(here/"pacific_cut.py"))["select"](s02)
    report("Pacific", [(row["date"], i, list(map(Q, gaps[7:])))
                       for i, row, gaps in pacific], 31)
