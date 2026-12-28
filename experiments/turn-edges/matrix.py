"""Directional support under unrestricted within-role permutations. T-4402."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import turns


def components(matrix):
    m, n = len(matrix), len(matrix[0])
    assert min(m, n) >= 2 and all(len(r) == n for r in matrix)
    overall = Q(sum(map(sum, matrix)), m*n)
    row = [Q(sum(r), n)-overall for r in matrix]
    col = [Q(sum(c), m)-overall for c in zip(*matrix, strict=True)]
    residual = sum((x-overall-row[i]-col[j])**2
                   for i, r in enumerate(matrix) for j, x in enumerate(r))
    return overall, sum(v*v for v in row), sum(v*v for v in col), residual


def variance(weights, scores):
    """Mean and three contributions to variance. All arithmetic is rational."""
    m, n = len(weights), len(weights[0])
    assert (len(scores), len(scores[0])) == (m, n)
    x, r, s, h = components(weights)
    y, u, v, w = components(scores)
    return (m*n*x*y, n*n*r*u/(m-1), m*m*s*v/(n-1), h*w/((m-1)*(n-1)))


def check(weights, scores):
    expected, *parts = variance(weights, scores)
    m, n = len(weights), len(weights[0])
    nonzero = [(i, j, v) for i, r in enumerate(weights) for j, v in enumerate(r) if v]
    total = square = ways = 0
    values = set()
    for a, b in product(permutations(range(m)), permutations(range(n))):
        x = sum(v*scores[a[i]][b[j]] for i, j, v in nonzero)
        ways += 1
        total += x
        square += x*x
        values.add(x)
    assert Q(total, ways) == expected
    assert Q(square, ways)-expected**2 == sum(parts)
    assert (sum(parts) > 0) == (len(values) > 1)
    return expected, parts


def toys():
    checks = 0
    for m, n in product([2, 3], repeat=2):
        matrices = []
        for k in (1, 2):
            for positions in combinations(range(m*n), k):
                matrices.append([[int(i*n+j in positions) for j in range(n)] for i in range(m)])
        for c, b in product(matrices, repeat=2):
            check(c, b)
            checks += 1
    print("Matrix pairs", checks)
    # A two by two checkerboard contrast and a match column. Every
    # row or column permutation scores zero despite a mix of entries.
    assert check([[1, -1], [-1, 1]], [[0, 1], [0, 1]]) == (0, [0, 0, 0])


def matrices(run):
    rows = [i for i, x in enumerate(run) if x.role == 0]
    cols = [i for i, x in enumerate(run) if x.role == 1]
    matches = [[int(run[i].n == run[j].n) for j in cols] for i in rows]
    order = Counter(x.role for x in run[2:-1])
    scale = order[0]*order[1]
    weights = []
    for i in rows:
        row = []
        for j in cols:
            internal = 0 < min(i, j) and max(i, j) < len(run)-1 and abs(i-j) == 1
            row.append((order[0] if j > i else -order[1]) if internal else 0)
        weights.append(row)
    assert sum(map(sum, weights)) == 0
    observed = sum(w*b for x, y in zip(weights, matches, strict=True)
                   for w, b in zip(x, y, strict=True))
    assert Q(observed, scale) == turns.interior(run)
    return weights, matches


def report(sample, variant):
    counts = Counter()
    for run in sample.chains(variant)[0]:
        if len(run) < 5:
            continue
        w, b = matrices(run)
        expectation, parts = check(w, b)
        assert not expectation
        counts["chains"] += 1
        counts["any_match"] += int(any(map(any, b)))
        for k, role in enumerate(["O", "W"]):
            counts["mixed_"+role] += len({x.n for x in run if x.role == k}) > 1
        counts["either_mixed"] += any(len({x.n for x in run if x.role == k}) > 1
                                       for k in (0, 1))
        counts["variable"] += sum(parts) > 0
        for name, value in zip(["rows", "columns", "interaction"], parts, strict=True):
            counts[name] += value > 0
    print(variant, *(f"{k}={v}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser()
    parser.add_argument("s19a", type=Path)
    panel = turns.Sample(parser.parse_args().s19a)
    toys()
    for name in turns.VARIANTS:
        report(panel, name)
