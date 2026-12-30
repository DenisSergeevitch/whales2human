"""Follow-up checks of role error and of an expert using nearby marks."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from algebra import add, column, diag, inverse, mm, sub
from check import Law, current, witness
from recover import Tables, flows, weights


def norm(v):
    return max(map(abs, v))


def dot(v, w):
    return sum(x*y for x, y in zip(v, w, strict=True))


def three_weights(t):
    """Three marks, two roles, nonsingular leading pair block."""
    def block(a):
        return [row[:2] for row in a[:2]]

    g = t.pairs
    reduced = Tables(t.first[:2], [t.next[0][:2]], block(g),
                     block(t.adjacent), block(t.lag_two))
    f = weights(reduced)[0]+[F(0)]
    a, b = mm([g[2][:2]], inverse(block(g)))[0]
    direction = [-a, -b, F(1)]
    assert mm([direction], g) == [[0, 0, 0]]
    lines = [(s*x, s*d) for x, d in zip(f, direction, strict=True) for s in (-1, 1)]
    crossings = [(v-u)/(c-d) for (u, c), (v, d) in combinations(lines, 2) if c != d]
    best = min(([f[i]+h*direction[i] for i in range(3)] for h in crossings), key=norm)
    assert mm([f], g) == mm([best], g)

    # A vector in the column space with unit L1 norm certifies a lower
    # bound on the largest absolute weight of every equivalent row.
    versions = []
    cols = [row[:2] for row in g]
    for x, y in cols:
        values = [v for v, in mm(cols, column([y, -x]))]
        total = sum(map(abs, values))
        for s in (-1, 1):
            versions.append([s*v/total for v in values])
    shift = max(versions, key=lambda v: dot(f, v))
    assert dot(f, shift) == dot(best, shift) == norm(best)
    return f, best, shift


def more_marks():
    p = [[F(3, 4), F(1, 4)], [F(1, 2), F(1, 2)]]
    r = [F(1, 3), F(2, 3)]
    mark = [(2, 1), (1, 2), (1, 1)]
    steps = [mm(p, diag([r[i]*pair[i]/4 for i in range(2)])) for pair in mark]
    law = Law(sub(p, add(*steps)), steps)
    first, best, shift = three_weights(law.tables)
    print("padded", *first, "best", *best, "unit shift", *shift)
    observed = [b for a, b in law.joint]
    eps = F(1, 100)
    for s in (-1, 1):
        split = [[a-s*eps*d, b+s*eps*d] for (a, b), d in zip(law.joint, shift, strict=True)]
        pi, changes = witness(law, observed, split, eps)
        assert pi == law.pi[0][1]+s*eps*norm(best)
        print("error", eps, "role", pi, "changes", changes)


def context():
    p = [[F(x, 10) for x in row] for row in ((6, 3, 1), (1, 6, 3), (2, 2, 6))]
    law = current(p, [F(1, 2)]*3, F(1, 2))
    a, b, _ = law.pi[0]
    s = [[1-b/20, b/20, 0], [a/20, 1-a/20, 0], [0, 0, 1]]
    other = law.transform(s)
    c = [F(1, 4), F(1, 2), F(3, 4)]
    target = law.anchored(c)
    diff = sub(target, other.anchored(c))
    mass = other.anchored([1, 0, 0])
    assert min(map(min, mass)) > 0
    adjust = [[d/m for d, m in zip(u, v, strict=True)] for u, v in zip(diff, mass, strict=True)]
    maximum = max(map(norm, adjust))
    rates = [[x+c[0] for x in row] for row in adjust]
    print("largest response correction", maximum, "range", min(map(min, rates)),
          max(map(max, rates)))
    if min(map(min, rates)) < 0 or max(map(max, rates)) > 1:
        print("invalid response, proposed ambiguity not established")
        return

    # Rebuild the table and role-specific means directly from the response rule.
    output = [[F(0)]*3 for _ in range(3)]
    totals, yes = [F(0)]*3, [F(0)]*3
    for x, row in enumerate(other.joint):
        for y, event in enumerate(other.steps[1:]):
            for i, weight in enumerate(row):
                prob = weight*sum(event[i])
                chosen = rates[x][y] if i == 0 else c[i]
                totals[i] += prob
                yes[i] += prob*chosen
                output[x][y] += prob*chosen
    assert output == target and [x/y for x, y in zip(yes, totals, strict=True)] == c
    assert other.pi == law.pi and other.w == law.w
    fitted = flows(other.tables, output)
    predicted = sum(v for (i, j), v in fitted.items() if i != j)
    print("calibrated answers", *c, "same observed table, recovered", predicted,
          "actual", other.changes)
    assert predicted == law.changes


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions for the replay.")
    more_marks()
    context()
