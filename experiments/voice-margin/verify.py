"""Enumerate assignments, disjoint edge sets and timing corners directly."""

from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import margin as m


def direct(calls, q, roles, ds=None):
    if ds is None:
        ds = [(F(0), F(0))]*len(calls)
    times = [(x+dx)-q*(y+dy) for (x, y, _), (dx, dy) in zip(calls, ds, strict=True)]
    score, edges = 0, []
    for i, a in enumerate(roles):
        if not a:
            continue
        for j, b in enumerate(roles):
            if b or abs(calls[i][0]-calls[j][0]) > 30:
                continue
            plus = int(times[j] > times[i]+F(1, 10000))
            minus = int(times[i] > times[j]+F(1, 10000))
            score += plus-minus
            if plus or minus:
                edges.append((i, j, plus-minus))
    return score, edges


def subsets(edges):
    all_sets = []
    for k in range(len(edges)+1):
        for chosen in combinations(edges, k):
            if len({v for i, j, _ in chosen for v in (i, j)}) == 2*k:
                all_sets.append((k, sum(w for _, _, w in chosen)))
    n = max(k for k, _ in all_sets)
    scores = [s for k, s in all_sets if k == n]
    return n, min(scores), max(scores)


def compare(calls, q):
    roles = tuple(z for _, _, z in calls)
    n = len(roles)
    _, edges = direct(calls, q, roles)
    assert m.matching(calls, q) == subsets(edges)
    good = [e for e in edges if e[-1] > 0]
    assert m.matching(calls, q, True) == subsets(good)
    full = []
    for alternative in product((0, 1), repeat=n):
        edits = sum(a != b for a, b in zip(roles, alternative))
        keep = sum(alternative) == sum(roles)
        score, _ = direct(calls, q, alternative)
        full.append((edits, keep, score))
    free, fixed = m.margins([calls], q)
    for k in range(n+1):
        assert min(s for e, _, s in full if e <= k) == free[k]
        assert min(s for e, b, s in full if e <= k and b) == fixed[k]


def corners(calls, q, d):
    choices = list(product((d, -d), repeat=2))
    roles = [z for _, _, z in calls]
    values = [direct(calls, q, roles, shifts)[0]
              for shifts in product(choices, repeat=len(calls))]
    assert min(values) == m.moved([calls], q, -d)
    assert max(values) == m.moved([calls], q, d)



def coverage_checks():
    from coverage import additions, capacity, deletions
    # Deliberately include openings in different 30-second neighborhoods.
    # A finite set of interior positions gives a separate lower witness here.
    t = [(F(z), F(z)-F(i, 1000), i % 2) for i, z in enumerate((0, 29, 60, 78))]
    points = [F(k)+F(j, 10) for k in (0, 28, 29, 30, 47, 48, 58, 59, 77)
              for j in (1, 2, 3, 7, 8, 9)]
    for h in range(3):
        best = 0
        for calls in combinations(points, h):
            if any(abs(x-y) == 30 for x, y in combinations(calls, 2)):
                continue
            for names in product((0, 1), repeat=h):
                new = list(zip(calls, names))
                old = [(x, f) for x, _, f in t]
                score = sum(abs(x-y) < 30 and f != g
                            for (x, f), (y, g) in product(new, old))
                score += sum(abs(x-y) < 30 and f != g
                             for (x, f), (y, g) in combinations(new, 2))
                best = max(best, score)
        assert best == capacity(t, h)
    t = [(F(i), F(i)-F(i, 1000), int(i < 2)) for i in range(4)]
    g = {(1, 1, 1): t, (1, 2, 2): t}
    assert deletions(g, True) == (4, None)
    assert additions(g, 8) == 3
    print("Insertion widths checked 0 to 2, two-excerpt totals checked")

def run():
    marks = [(0, 0), (12, 118), (300000, 300001), (300001, 300000), (600000, 600010)]
    checks = corners_n = 0
    for i in range(2, 6):
        for roles in product((0, 1), repeat=i):
            calls = [(F(x, 10000), F(y, 10000), z) for (x, y), z in zip(marks, roles)]
            for q in (m.LOW, F(1), m.HIGH):
                compare(calls, q)
                checks += 1
                if i < 5:
                    for d in (F(1, 20000), F(1, 2000)):
                        corners(calls, q, d)
                        corners_n += 1
    print("Fixed calls and rates with all edit budgets and matchings", checks)
    print("Timing settings with all corners", corners_n)


if __name__ == "__main__":
    run()
    coverage_checks()
