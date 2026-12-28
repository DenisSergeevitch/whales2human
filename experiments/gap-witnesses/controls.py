"""Two role-specific channels or a calibrated overlap from several channels."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gaps import (R, add, cells, effect, eye, inv, mat, mul, require,
                  scale, sub)
from examples import (I, Z, chain, each, heterogeneity, observable, ones,
                      params, sym)


def one_role(pair, skip, na, nb, nu, role):
    """A depends only on the indicated true role, B may vary arbitrarily."""
    g, j, na, nb, nu = map(mat, (pair, skip, na, nb, nu))
    i = eye(len(g))
    la, lb, lu = [sub(mul(inv(t), g), i) for t in (na, nb, nu)]
    both = sub(add(la, lb), lu)
    require(role in ('new', 'old'), 'supply role design')
    h = (mul(la, inv(both), lb) if role == 'new'
         else mul(lb, inv(both), la))
    return h, mul(inv(g), j)


def subsets(mask):
    t = mask
    while t:
        yield t
        t = (t-1) & mask


def intersection(g, tables):
    """All nonempty intersection operators by inclusion-exclusion."""
    i = eye(len(g))
    union = {s: sub(mul(inv(t), g), i) for s, t in tables.items()}
    return {s: add(*(scale((-1)**(t.bit_count()+1), union[t])
                     for t in subsets(s))) for s in union}


def independent_columns(vectors):
    basis = {}
    keep = []
    for mask, a in sorted(vectors.items()):
        v = list(cells(a))
        for j, b in basis.items():
            v = [x-v[j]*y for x, y in zip(v, b)]
        if any(v):
            pivot = next(j for j, x in enumerate(v) if x)
            basis[pivot] = tuple(x/v[pivot] for x in v)
            keep.append(mask)
    return keep


def several(pair, skip, no_find):
    """Use bit 0 (mask 1) as reference. Supply every nonempty subset."""
    g, j = mat(pair), mat(skip)
    n = len(g)
    require(no_find and set(no_find) == set(range(1, 2**max(no_find).bit_length())),
            'need all nonempty subsets')
    c = intersection(g, {s: mat(t) for s, t in no_find.items()})
    basis = independent_columns({s: t for s, t in c.items() if not (s & 1)})
    require(len(basis) == n*n, f'rank {len(basis)} below {n*n}')
    # Build columns for the unpaired and reference-augmented subsets.
    b = mat(zip(*(cells(c[s]) for s in basis)))
    d = mat(zip(*(cells(c[s | 1]) for s in basis)))
    r = mul(b, inv(d))

    def remove(a):
        v = cells(a)
        y = [sum(x*z for x, z in zip(row, v)) for row in r]
        return mat([y[j:j+n] for j in range(0, n*n, n)])

    for s in c:
        if not (s & 1):
            require(remove(c[s | 1]) == c[s], 'inconsistent intersection')
    h = remove(c[1])
    q = mul(inv(g), j)
    return h, q, basis


def make_tables(model, probs):
    """Generate no-find tables by solving the path sums for each subset."""
    f, d0, d1 = model[:3]
    (g, j, *two), adj, true, (m, _, w) = observable(model)
    u = mat([[sum(w[i]*t[i][k] for i in range(2)) for k in range(2)] for t in m])
    v = mat([list(map(sum, row)) for row in zip(*m)])
    tables = {}
    for mask in range(1, 2**len(probs)):
        ff = f
        for bit, prob in enumerate(probs):
            if (mask >> bit) & 1:
                ff = each(ff, sub(ones, prob))
        tables[mask] = mul(u, inv(sub(I, ff)), sub(I, f), v)
    assert two == [tables[s] for s in [1, 2, 3]]
    return g, j, tables, adj, true


def test_one_role():
    p = mat([['2/5', '3/5'], ['1/2', '1/2']])
    f = mat([['1/10', '1/5'], ['1/8', '1/10']])
    plus = mat([['1/5', '4/5'], ['1/4', '2/3']])
    a = mat([['1/3', '3/4'], ['1/3', '3/4']])
    for role, aa in (('new', a), ('old', mat(zip(*a)))):
        for b in (mat([['1/5', '3/4'], [0, '1/2']]), mat([['1/2', 0], [0, 0]])):
            vals, adj, true, _ = observable(params(p, f, plus, aa, b))
            try:
                h, q = one_role(*vals, role)
            except ValueError:
                assert b[1][1] == 0
                print(role, 'singular, abstain')
                continue
            assert b[1][1] and effect(h, q) == true
            assert mul(vals[0], inv(add(I, h))) == adj
            other, _ = one_role(*vals, 'old' if role == 'new' else 'new')
            print(role, 'correct', true, 'wrong orientation', effect(other, q))


def test_several():
    def probabilities(found, f):
        v = [x/y for x, y in zip(cells(found), cells(f))]
        return mat([v[:2], v[2:]])
    samples = []
    for model in heterogeneity():
        a, b = [probabilities(t, model[0]) for t in model[3:5]]
        probs = (a, b, scale(R(1, 5), mat([[1, 2], [3, 4]])),
                 scale(R(1, 5), mat([[4, 1], [2, 3]])))
        g, j, tabs, adj, true = make_tables(model, probs)
        samples.append(tabs)
        h, q, basis = several(g, j, tabs)
        assert mul(g, inv(add(I, h))) == adj and effect(h, q) == true
        print('four channels, basis', basis, 'correct', true)
        bad = make_tables(model, (a, b, b, b))[2]
        try:
            several(g, j, bad)
        except ValueError as exc:
            print('equal non-reference channels:', exc)
        else:
            raise AssertionError('rank should fail')
    different = [k for k in samples[0] if samples[0][k] != samples[1][k]]
    assert different and min(different) >= 4
    print('different no-find tables', different)


if __name__ == '__main__':
    test_one_role()
    test_several()
