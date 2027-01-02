"""Forward checks from binary role paths, independent of the moment formulas."""
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from family import ACCURACIES, ALTERNATIVES, HALF, TIE, half_width, moments, rho, truth
from rule import decide, eligible, polynomial, select, sign


def matrices(z):
    if z is None:
        p = [F(3, 4), F(1, 4), HALF, HALF]
        keep = [F(i, 4) for i in (1, 3, 2, 3)]
        d = [x*y for x, y in zip(p, keep)]
        f = [x-y for x, y in zip(p, d)]
    else:
        f = [F(1, 4)+s*(1-z)/2 for s in (1, -1, -1, 1)]
        d = [F(1, 4)-s*z/8 for s in (1, -1, -1, 1)]
    assert min(f+d) > 0
    # Solve (I-F)Q=D one destination at a time.
    det = (1-f[0])*(1-f[3])-f[1]*f[2]
    q = [((1-f[3])*d[j]+f[1]*d[2+j])/det for j in (0, 1)]
    q += [(f[2]*d[j]+(1-f[0])*d[2+j])/det for j in (0, 1)]
    assert sum(q[:2]) == sum(q[2:]) == 1
    return q, d, 1-f[1]-d[1]-f[2]-d[2]


def triples(p, z):
    q, d, lam = matrices(z)
    w = [q[2]/(q[1]+q[2]), q[1]/(q[1]+q[2])]
    status = (F(1, 4), F(1, 4), HALF)
    cells = {}
    for reports in product((0, 1), repeat=3):
        mass = hit = F(0)
        for a, b, c in product((0, 1), repeat=3):
            chance = prod(p if role == mark else 1-p
                          for role, mark in zip((a, b, c), reports))
            common = w[a]*q[2*b+c]*chance
            mass += common*q[2*a+b]
            hit += common*d[2*a+b]
        for pattern in product(range(3), repeat=3):
            scale = prod(status[j] for j in pattern)
            cells[reports, pattern] = (scale*mass, scale*hit)
    assert len(cells) == 216 and sum(m for m, h in cells.values()) == 1
    return cells, lam


def examine(p, z):
    cells, lam = triples(p, z)
    t = 2*p-1
    for j in range(4):
        rows = []
        for (reports, pattern), (mass, hit) in cells.items():
            features = reports if not j else tuple(s == j-1 for s in pattern)
            x, y, later = (2*b-1 for b in features)
            rows.append((x, y, later, mass, hit))
        u, v, s1, s2 = means = tuple(sum(m*(x, y, x*y, x*r)[k]
                                          for x, y, r, m, a in rows) for k in range(4))
        g = s1-u*v
        h = 1-u*u-v*v+u*v*s1
        # Probability of the two opposite references from separate units.
        accept = score = raw = d = F(0)
        px = {a: sum(m for x, y, r, m, hit in rows if x != a) for a in (-1, 1)}
        py = {a: sum(m for x, y, r, m, hit in rows if y != a) for a in (-1, 1)}
        for x, y, later, m, hit in rows:
            keep = px[x]*py[y]
            accept += keep*m
            score += keep*x*y*(2*hit-m)
            raw += x*y*(2*hit-m)
            d += (x-u)*(y-v)*hit
        assert h == 4*accept and 2*d == g+h*score/accept
        assert 2*lam*g*g == 2*g*g-(s1-s2)*(g+h*score/accept)
        if z is not None:
            assert means == moments(t)[j] and truth(z) == lam
            if j == 0:
                assert accept == F(1, 4) and score/accept == rho(t, z)
        elif j == 0:
            alternative = polynomial(means, raw)
            print("asymmetric u v s1 s2", *means, "accepted", accept,
                  "rho", score/accept, "unweighted", raw)
            print("true lambda", lam, "unweighted substitution",
                  alternative.lo/(2*g*g), "declared sign", sign(alternative))
    return {key: pair[0] for key, pair in cells.items()}


def histories(p, z, verify=None):
    """Integer counts. Detector status cancels from each conditional ratio."""
    q, d, _ = matrices(z)
    transitions = [q, d, [x-y for x, y in zip(q, d)]]
    assert all((80*x).denominator == 1 for m in transitions for x in m)
    trans = [[int(80*x) for x in m] for m in transitions]
    width = half_width(2*p-1, z)
    good, bad = p.numerator, p.denominator-p.numerator
    count = 0
    for n in range(2, 6):
        paths = list(product((0, 1), repeat=n))
        edges = [[2*x+y for x, y in zip(path, path[1:])] for path in paths]
        likelihoods = [[prod(good if x == y else bad for x, y in zip(obs, path))
                        for path in paths] for obs in paths]
        for j in range(n-1):
            for given in product((0, 1, 2), repeat=n-2):
                # Codes 0,1,2 correspond to unqueried, adjacent, nonadjacent.
                other, yes = [], []
                for path in edges:
                    factor = prod(trans[s][v] for s, v in
                                  zip(given, path[:j]+path[j+1:]))
                    other.append(factor*trans[0][path[j]])
                    yes.append(factor*trans[1][path[j]])
                for reports, observed in zip(paths, likelihoods):
                    den = sum(x*y for x, y in zip(observed, other))
                    num = sum(x*y for x, y in zip(observed, yes))
                    assert den > 0 and abs(F(num, den)-HALF) <= width
                    if verify:
                        verify(j, reports, given, F(num, den))
                    count += 1
    return count


def test_rule():
    """Construct exact count examples for either sign, a tie and refusal."""
    n = 4_800_000
    sums = [tuple(int(x*n) for x in row) for row in moments(HALF)]
    assert select([sums[0]]*4, n) == 0
    assert select(sums[1:]+sums[:1], n) == 3
    assert select([(n, n, -n, n)], n) is None
    assert eligible(-1, 1, 1, -1) and not eligible(-1, 1, 1, 1)
    for k in (1, 4):
        rows = sums[:k]
        assert select(rows, n) == 0
        for positive, expected in ((2_370_000, 1), (2_310_000, 0), (2_220_000, -1)):
            assert decide(rows, n, 0, n, 4*n, n, positive) == expected
        assert decide(rows, n, 0, n, 8*n+1, n, 2_370_000) == 0
        assert decide(rows, n, 0, n, 8*n, n-1, 2_370_000) == 0
        assert decide(rows, n, 0, n, 4*n, n, None) == 0
        assert decide(rows, n, 1, n, 4*n, n, 2_370_000) == 0
    assert decide([(0, 0, 0, 0)], n, 0, n, 4*n, n, 2_370_000) == 0


def main():
    count = 0
    for p in ACCURACIES:
        reference = examine(p, TIE)
        count += histories(p, TIE)
        for z in ALTERNATIVES:
            assert examine(p, z) == reference
            count += histories(p, z)
    print("history probabilities checked", count, "mismatches 0")
    examine(F(3, 4), None)
    test_rule()


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions for the replay.")
    main()
