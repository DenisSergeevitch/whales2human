"""Nine-click follow-up, not an independent test."""
import math
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import cells, eligible, estimates, units
from weights import ends, score, weights


def omit_one(src, path):
    _, rows = eligible(path, src)
    rows = [r for r in rows if r[3] == 9]
    _, table = cells(src, rows, "main")
    groups = defaultdict(list)
    for d, g, t, n, x in rows:
        if (d, g, t, n) in table:
            groups[d, g, t, n].append(tuple(1000*v for v in x))
    initial = fmean(units(src, table, 1).values())
    w = {k: float(v) for k, v in weights(8)[1].items()}
    trials = []
    for key, group in groups.items():
        n, original, _ = table[key]
        mu = list(map(fmean, zip(*group)))
        for i, x in enumerate(group):
            modified = table.copy()
            if n == 2:
                del modified[key]
            else:
                z = [a-b for a, b in zip(x, mu)]
                # Removing x reduces the scatter by n/(n-1) times z z'.
                new = ((n-1)*original - n/(n-1)*score(w, z))/(n-2)
                modified[key] = (n-1, new, None)
            trials.append((fmean(units(src, modified, 1).values()), key, i))
    for extreme, key, i in (min(trials), max(trials)):
        remaining = groups[key][:i] + groups[key][i+1:]
        modified = table.copy()
        if len(remaining) == 1:
            del modified[key]
        else:
            modified[key] = (len(remaining), *estimates(remaining))
        assert abs(extreme - fmean(units(src, modified, 1).values())) < 1e-8
    print(src, len(trials), "original, min, max",
          *(f"{a:.6f}" for a in (initial, min(trials)[0], max(trials)[0])))
    return initial


def population(w, missed, p):
    # One-based interior click numbers in the original ten-click sequence.
    clean = [200*i for i in range(10)]
    calls = [clean[:-1]] + [clean[:k-1] + clean[k:] for k in missed]
    x = [[b-a for a, b in zip(row, row[1:])] for row in calls]
    prob = [1-p] + [p/len(missed)] * len(missed)
    means = [sum(a*b for a, b in zip(prob, col)) for col in zip(*x)]
    return sum(r * score(w, [v-u for v, u in zip(row, means)]) for r, row in zip(prob, x))


def run(pacific, dominica):
    targets = [omit_one("S02", pacific), omit_one("S01", dominica)]
    for name, w in (("min", weights(8)[1]), ("ends", ends(8))):
        all_clicks = list(range(2, 10))
        cases = []
        for i, j in combinations(all_clicks, 2):
            value = -10000*w.get((i-2, j-2), 0)
            for p in [Fraction(1), Fraction(1, 3)]:
                assert population(w, [i, j], p) == value*p*p
            cases.append((value, i, j))
        assert population(w, all_clicks, Fraction(1)) == 0
        print(name, "p=1 extrema", min(cases), max(cases), "uniform 0")
        if name == "min":
            value, i, j = min(cases)
            for observed in targets:
                if value <= observed <= 0:
                    p = math.sqrt(observed/value)
                    assert abs(population(w, [i, j], p) - observed) < 1e-8
                    print("p", f"{p:.6f}", "clicks", i, j)
                else:
                    print("outside negative range")


if __name__ == "__main__":
    run(*sys.argv[1:])
