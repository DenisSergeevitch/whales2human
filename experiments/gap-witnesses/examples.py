"""Generate and cross-check examples in both plans with rational arithmetic."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gaps import (R, add, cells, effect, eye, inside, inv, mat, mul,
                  robust_sign, scale, solve, sub, trace)


I = eye(2)
Z = scale(0, I)
ones = mat([[1, 1], [1, 1]])
current = mat([[0, 1], [0, 1]])


def sym(d, o):
    return mat([[d, o], [o, d]])


def chain(k):
    return sym((1+k)/R(2), (1-k)/R(2))


def each(a, b):
    return mat([[x*y for x, y in zip(l, r)] for l, r in zip(a, b)])


def params(p, f, plus, a, b, joint=None):
    if joint is None:
        joint = each(a, b)
    d = sub(p, f)
    d1 = each(d, plus)
    return (f, sub(d, d1), d1, each(f, a), each(f, b), each(f, joint))


def observable(model, false=0, reverse=False, independent=True):
    """Make exact observables and operators for no restrictions, A, B, union."""
    f, d0, d1, ea, eb, both = model
    p = add(f, d0, d1)
    assert [sum(r) for r in p] == [1, 1] and p[0][1] * p[1][0] > 0
    assert inside(d0, d1, both, sub(ea, both), sub(eb, both),
                  add(f, both, scale(-1, ea), scale(-1, eb)))
    assert 0 <= false < 1 and max(map(sum, f)) < 1
    if independent:
        assert each(f, both) == each(ea, eb)
    r = sub(I, f)
    d = (d1, d0) if reverse else (d0, d1)
    m = tuple(mul(inv(r), t) for t in d)
    q = add(*m)
    den = q[0][1] + q[1][0]
    w = q[1][0]/den, q[0][1]/den
    u = mat([[sum(w[i]*t[i][j] for i in range(2)) for j in range(2)] for t in m])
    v = mat([list(map(sum, row)) for row in zip(*m)])
    g = mul(u, v)
    j = mul(u, q, v)
    adj = mul(u, r, v)
    ops, tables = [], []
    for e, keep in ((Z, 1), (ea, 1-false), (eb, 1),
                    (sub(add(ea, eb), both), 1-false)):
        op = scale(keep, mul(inv(add(r, e)), r))
        ops.append(op)
        tables.append(mul(u, op, v))
    assert tables[0] == g and sum(cells(g)) == 1
    return (g, j, *tables[1:]), adj, trace(p)-1, (m, tuple(ops), w)


def run(model, false=0, independent=True):
    vals, adj, k, ops = observable(model, false, independent=independent)
    u = solve(*vals)
    khat = trace(u['P'])-1
    assert khat == effect(u['H'], u['Q'])
    return k, khat, u, ops, vals, adj


def positive():
    p = mat([['2/5', '3/5'], ['1/2', '1/2']])
    f = mat([['1/10', '1/5'], ['1/8', '1/10']])
    plus = mat([['1/5', '4/5'], ['1/4', '2/3']])
    a = scale(R(2, 5), ones)
    for b in (mat([['1/5', '3/4'], [0, '1/2']]), mat([['1/2', 0], [0, 0]])):
        model = params(p, f, plus, a, b)
        for reverse in (False, True):
            vals, adj, k, _ = observable(model, reverse=reverse)
            res = solve(*vals)
            assert res['adjacent'] == adj and res['a'] == R(2, 5)
            assert trace(res['P']) - 1 == k == R(-1, 10)
            assert inv(vals[0])
            if not b[1][1]:
                lb = res['B']
                assert lb[0][0]*lb[1][1] == lb[0][1]*lb[1][0]
        print('asymmetric' if b[1][1] else 'rank-one B',
              'both orders, a', res['a'], 'true and inferred', k)
    return model


def naive():
    for k in [R(-1, 10), R(1, 10)]:
        a = scale(R(1, 5), ones)
        model = params(chain(k), scale(R(1, 4), I), current, a, a)
        true, khat, u, _, vals, adj = run(model)
        assert k == true == khat and adj == u['adjacent']
        naive_value = effect(u['U'], u['Q'])
        bound = robust_sign(u['Q'], u['A'], u['B'], u['U'])
        print('true and calibrated', k, 'treat neither as adjacent', naive_value,
              'under dependence', bound[-1], *map(str, bound[1]))


def equal_marginals():
    # Keep (I-F)^-1 F proportional along the whole ray.
    q = chain(R(-1, 2))
    for base in (I, sym(1, R(1, 10))):
        laws = []
        for t in (R(1, 3), R(2, 3)):
            f = sub(I, inv(add(I, scale(t, base))))
            p = add(f, mul(sub(I, f), q))
            a = scale(1/(6*t), ones)
            model = params(p, f, current, a, a, scale(1/(18*t), ones))
            true, khat, u, ops, vals, adj = run(model, independent=False)
            laws.append(ops)
            assert robust_sign(u['Q'], u['A'], u['B'], u['U'])[-1] == 'abstain'
            print('shared misses, off/diag', base[0][1], 't', t, 'true', true,
                  'assuming independence', khat)
            assert (true < 0) == (t < R(1, 2))
            if base[0][1]:
                assert min(cells(f)) > 0
            # Enforce independent finds, compare all one-channel operators.
            single = observable(params(p, f, current, a, a))[-1]
            assert single[0] == ops[0] and single[1][:3] == ops[1][:3]
            assert single[2] == ops[2] and single[1][3] != ops[1][3]
        assert laws[0] == laws[1]


def false_finds():
    q = chain(R(-1, 2))
    all_ops = []
    for t in (R(1, 3), R(2, 3), R(1)):
        f = scale(t/(1+t), I)
        p = add(f, mul(sub(I, f), q))
        z = R(1, 2) + 1/(1+t)
        a = scale(1-1/(2*z), ones)
        b = scale(1/(6*t), ones)
        k, khat, u, ops, vals, adj = run(params(p, f, current, a, b), 1-1/z)
        all_ops.append(ops)
        g, j, na, nb, nu = vals
        corrected = solve(g, j, scale(z, na), nb, scale(z, nu))
        assert trace(corrected['P'])-1 == k and corrected['adjacent'] == adj
        print('spurious A', 1-1/z, 'true', k, 'assuming clean', khat)
    assert all_ops[0] == all_ops[1] == all_ops[2]


def heterogeneity():
    q = chain(R(-1, 2))
    f = sym(R(2, 5), R(1, 10))
    p = add(f, mul(sub(I, f), q))
    plus = add(scale(R(1, 10), ones), scale(R(4, 5), current))
    a, b = sym(R(4, 5), R(1, 10)), sym(R(3, 4), R(1, 8))
    model = params(p, f, plus, a, b)
    _, d0, d1, ea, eb, c = model
    delta = (f[0][0]*f[0][1]*(a[0][0]-a[0][1])*(b[0][0]-b[0][1])
             - c[0][1]) / c[0][0]
    s = sym(1, delta)
    diag = lambda x: mul(s, x)[0][0]
    z = 1/(1 - diag(f) + diag(ea)*diag(eb)/diag(c))
    t = scale(z, s)
    new = (sub(I, mul(t, sub(I, f))), *(mul(t, x) for x in model[1:]))
    for candidate in (model, new):
        ff, dm, dp, aa, bb, cc = candidate
        assert min(cells(t)) > 0 and min(cells(dm) + cells(dp)) > 0
        for obs in (cc, sub(aa, cc), sub(bb, cc),
                    sub(add(ff, cc), add(aa, bb))):
            assert min(cells(obs)) > 0
        pp = add(ff, dm, dp)
        assert pp[0][1] == pp[1][0]
    v1, _, k1, law1 = observable(model)
    v2, _, k2, law2 = observable(new)
    assert law1 == law2 and v1 == v2 and k1 < 0 < k2
    print('positive heterogeneous, delta', delta, 'scale', z, 'true', k1, k2)
    try:
        solve(*v1)
    except ValueError as exc:
        print('heterogeneous calibration rejected:', exc)
    else:
        print('heterogeneous calibration did not reject')
    return model, new


if __name__ == '__main__':
    positive()
    naive()
    equal_marginals()
    false_finds()
    heterogeneity()
