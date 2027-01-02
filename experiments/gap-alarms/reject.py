"""One fixed-sample test of the necessary rank condition, using exact bounds."""
from itertools import combinations
from math import isqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import I, R, B, mm, minors, coeff, det, times, add, sub, kernel
from replay import mat, observe


def deviations(no, eps):
    """Bound each coefficient error on tables within eps in sup norm."""
    zz, err = [I], [R(0)]
    for a in no[1:]:
        d = det(a)
        delta = sum(map(abs, a))*eps+2*eps*eps
        if abs(d) <= delta:
            return None
        adj = (a[3], -a[1], -a[2], a[0])
        z = times(1/d, mm(adj, no[0]))
        # Any numerator is a signed sum of two two-factor products.
        ua = max(map(abs, a))
        ug = max(map(abs, no[0]))
        num = 2*eps*(ua+ug+eps)
        err.append((num+max(map(abs, z))*delta)/(abs(d)-delta))
        zz.append(z)

    def bound(i, j):
        # Entrywise polynomial coefficient majorants for both error terms.
        ei, ej = [err[i]]*4, [err[j]]*4
        return add(add(coeff(ei, list(map(abs, zz[j]))),
                       coeff(list(map(abs, zz[i])), ej)), coeff(ei, ej))

    bounds = [add(bound(i, j+k), bound(j, i+k))
              for k in B for i, j in combinations([u for u in range(8) if not u & k], 2)]
    return minors(zz), bounds


def certificate(no, eps):
    """Return True only if rank at least eight is forced on the box."""
    result = deviations(no, eps)
    if result is None:
        return False
    rows, bounds = result
    # Greedy row basis, then pivot columns. Apply the same row operations
    # to the identity to obtain the exact inverse of this square minor.
    ids = []
    for i, r in enumerate(rows):
        if 9-len(kernel([rows[j] for j in ids]+[r])) > len(ids):
            ids.append(i)
        if len(ids) == 8:
            break
    if len(ids) < 8:
        return False
    a = [list(rows[i])+[R(i == j) for j in ids] for i in ids]
    cols = []
    for j in range(9):
        r = len(cols)
        i = next((i for i in range(r, 8) if a[i][j]), None)
        if i is None:
            continue
        a[i], a[r] = a[r], a[i]
        a[r] = times(1/a[r][j], a[r])
        for k in range(8):
            if k != r:
                a[k] = sub(a[k], times(a[k][j], a[r]))
        cols.append(j)
    assert len(cols) == 8
    margins = [sum(bounds[i][j] for j in cols) for i in ids]
    return all(sum(abs(x)*y for x, y in zip(v[9:], margins)) < 1 for v in a)


def reject(counts):
    """counts[0] counts all pairs. counts[s] counts pairs with no find in s."""
    assert len(counts) == 8 and all(len(row) == 4 for row in counts)
    n = sum(counts[0])
    assert n > 0 and all(type(x) is int and 0 <= x <= n for row in counts for x in row)
    table = [times(R(1, n), a) for a in counts]
    return certificate(table, R(1+isqrt(4*n-1), n))


if __name__ == "__main__":
    f = mat([8, 36, 33, 36], 200)
    d = sub(mat([8, 12, 11, 9], 20), f)
    d0 = tuple(x*y for x, y in zip(d, mat([8, 2, 7, 3])))
    q = tuple(mat(x) for x in [(2, 3, 4, 7), (4, 8, 2, 5), (8, 6, 3, 2)])
    model = f, (d0, sub(d, d0)), q, mat([1]*3)
    for common in (False, True):
        no = observe(model, common=common)[2]
        assert certificate(no, 0) == common
        # Construct a consistent integer panel by rounding down 31 joint
        # categories of endpoints and exact answer patterns, assigning the
        # remainder to the last. This is a deterministic stress test.
        exact = {}
        for gap in reversed(range(8)):
            exact[gap] = list(no[gap])
            for t, w in exact.items():
                if t != gap and t & gap == gap:
                    exact[gap] = sub(exact[gap], w)
        assert all(min(w) > 0 for w in exact.values())
        first = None
        for j in range(1, 25):
            n = 10**(2*j)
            y = {g: [int(x*n) for x in w] for g, w in exact.items()}
            y[0][3] += n-sum(map(sum, y.values()))
            counts = [[sum(w[i] for t, w in y.items() if t & g == g)
                       for i in range(4)] for g in range(8)]
            if reject(counts):
                assert common
                first = 2*j
                break
        assert common == (first is not None)
        print("common", common, "first rejection on rounded panels, exponent", first)
