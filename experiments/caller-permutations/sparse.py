"""Plan-defined sparse search. Python 3.12 and NumPy, no input labels emitted."""
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import direct
import sample as s
import search


def trial(rows):
    evaluate, keys, encode = search.objective(rows)
    names = encode([v.name for v in rows])

    def swap(i, j):
        names[i], names[j] = names[j], names[i]

    def value(i, j):
        swap(i, j)
        z = evaluate(names)
        swap(i, j)
        return round(float(z), 10), i, j

    first = []
    pool = set()
    for block in s.groups(rows, False):
        rank = sorted(value(i, j) for i, j in combinations(block, 2) if names[i] != names[j])
        pool.update((i, j) for _, i, j in rank[:50])
        first.extend(rank)
    first.sort()
    pool.update((i, j) for _, i, j in first[:1500])
    print("first-step candidates, shortlist", len(first), len(pool), flush=True)
    best = round(float(evaluate(names)), 10)
    path = []
    for step in range(20):
        q, i, j = first[0] if step == 0 else min(value(i, j) for i, j in pool
                                                if names[i] != names[j])
        if q >= best-1e-10:
            break
        best = q
        swap(i, j)
        path.append(q)
        if q < 0:
            break
    print("steps", len(path), "gains", *path, flush=True)
    final = [keys[j] for j in names]
    actual = direct.check(rows, final, False)
    assert abs(float(actual)-best) < 1e-8
    return final


if __name__ == "__main__":
    for key, rows in s.inputs():
        print(key, flush=True)
        trial(rows)
