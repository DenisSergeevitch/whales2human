"""Exact unordered-pair weights for quadratic bends. Python 3.10+, stdlib."""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def residual(x, directions):
    """Remove the row span by rational Gram-Schmidt, skipping dependent rows."""
    basis = []

    def remove(vector):
        v = list(map(Fraction, vector))
        for row in basis:
            scale = dot(v, row) / dot(row, row)
            v = [a - scale * b for a, b in zip(v, row)]
        return v

    for vector in directions:
        v = remove(vector)
        if any(v):
            basis.append(v)
    return remove(x), len(basis)


def determinant(matrix):
    a = [list(map(Fraction, r)) for r in matrix]
    out = 1
    for i in range(len(a)):
        k = next(k for k in range(i, len(a)) if a[k][i])
        a[i], a[k] = a[k], a[i]
        out *= (-1 if i != k else 1)*a[i][i]
        for j in range(i+1, len(a)):
            s = a[j][i] / a[i][i]
            a[j] = [v - s*u for u, v in zip(a[i], a[j])]
    return out


@lru_cache(None)
def weights(m):
    """Integer keys are zero-based GAP positions. Each unordered pair occurs once."""
    pairs = [(i, j) for i, j in combinations(range(m), 2) if j > i + 1]
    rows = []
    for k in range(m):
        rows.append([int(k in (i, j)) for i, j in pairs])
        rows.append([(i + j - k) if k in (i, j) else 0 for i, j in pairs])
    if m == 6:
        assert determinant(rows[:10]) == -60
    if m == 7:
        minor = [[v for pair, v in zip(pairs, row) if pair not in {(2, 6), (4, 6)}]
                 for row in rows[:13]]
        assert determinant(minor) == 12
    q = [i * (i - 1) // 2 for i in range(m)]
    signal = [q[i] * q[j] for i, j in pairs]
    v, rank = residual(signal, rows)
    dim = len(pairs) - rank
    if not dim:
        return dim, {}
    assert all(dot(v, row) == 0 for row in rows)
    normalizer = dot(v, signal)
    assert normalizer == dot(v, v) > 0
    return dim, {pair: weight / normalizer for pair, weight in zip(pairs, v)}


def ends(m):
    """Product of the first and last second differences on separate clicks."""
    assert m >= 7
    a = (1, -2, 1)
    return {(i, m-3+j): a[i]*a[j] for i, j in product(range(3), repeat=2)}


def score(w, x):
    return sum(c * x[i] * x[j] for (i, j), c in w.items())


def errors(m):
    # Independent gap errors and all m+1 independent mark errors, endpoints too.
    for i in range(m):
        yield [int(i == j) for j in range(m)]
    for i in range(m+1):
        yield [int(i == j+1) - int(i == j) for j in range(m)]


def check_alias():
    # First six are gaps. Next seven are clicks from first to last.
    vectors = list(errors(6))
    vectors.append([i*(i-1)//2 for i in range(6)])
    null = [60, 0, 0, 0, 0, 60, 0, 0, 4, 0, 4, 0, 0, 0]
    bent = [0, 0, 0, 0, 0, 0, 0, 10, 0, 3, 0, 10, 0, 3]

    def covariance(variances):
        # Subtract the line through the first two positions in each loading.
        a = [[v[i] - v[0] - i*(v[1]-v[0]) for i in range(6)] for v in vectors]
        return [[sum(s*v[i]*v[j] for s, v in zip(variances, a))
                 for j in range(6)] for i in range(6)]
    assert covariance(null) == covariance(bent)
    print("same full covariance, 6 gaps, bend variance 0 vs 3")


def tests():
    print("gaps dimensions separate_products white_noise_variance fraction_of_ends")
    for m in range(2, 13):
        dim, w = weights(m)
        if m < 7:
            assert dim == 0 and not w
            print(m, dim, 0, "-", "-")
            continue
        assert dim == (m - 1)*(m - 2)//2 - (2*m - 1)
        q = [i*(i-1)//2 for i in range(m)]
        for contrast in (w, ends(m)):
            assert score(contrast, q) == 1
            for e in errors(m):
                # Intercept and slope may move with the same disturbance.
                assert score(contrast, e) == 0
                assert score(contrast, [x + 3 - 2*i for i, x in enumerate(e)]) == 0
        norm = sum(x*x for x in w.values())
        print(m, dim, (m-6)*(m-5)//2, f"{float(norm):.9g}", f"{float(norm/36):.9g}")

    check_alias()
    w = weights(7)[1]
    # Independent fair signs on the first and last gap. Selection can couple them.
    grid = list(product((-1, 1), repeat=2))
    z = {(s, t): score(w, [s, 0, 0, 0, 0, 0, t]) for s, t in grid}
    assert sum(z.values()) == 0 and z[1, 1] == -z[1, -1] > 0
    print("equal, opposite signs", z[1, 1], z[1, -1])
    # Two templates that are just scaled copies generate a unit score.
    template = [200 + 10*i*(i-1)//2 for i in range(7)]
    assert score(w, template) / 100 == 1
    print("scale 0.9 or 1.1, population score 1")


if __name__ == "__main__":
    tests()
