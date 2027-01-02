"""T-4496. Two overlapping pairs. Exact laws, positive paths and words."""
from fractions import Fraction as F
from itertools import product
from math import prod
import numpy as np

one = np.array([F(1), F(1)], object)
I = np.diag(one)


def matrix(values, d):
    return np.array([F(q, d) for q in values], object).reshape(2, 2)


def determinant(q):
    return q[0, 0]*q[1, 1]-q[0, 1]*q[1, 0]


def inv(q):
    return np.array([[q[1, 1], -q[0, 1]], [-q[1, 0], q[0, 0]]])/determinant(q)


def pi(p):
    return np.array([p[1, 0], p[0, 1]])/(p[0, 1]+p[1, 0])


def make(name, noise=True):
    assert name in ('primary', 'double', 'boundary')
    f = matrix([8, 36, 33, 36], 200)
    P = matrix([8, 12, 11, 9], 20)
    label = matrix([8, 2, 7, 3], 10)
    if name == 'boundary':
        P = matrix([1]*4, 2)
    if name == 'double':
        f = matrix([736, 10, 10, 736], 1000)
        P = matrix([8, 2, 2, 8], 10)
        label = matrix([9, 5, 5, 1], 10)
    a = np.array([matrix(w, 10) for w in
                  ((2, 3, 4, 7), (4, 8, 2, 5), (8, 6, 3, 2))])
    p = np.array([F(int(noise), b) for b in (10, 5, 4)])
    return f, np.array([(P-f)*k for k in (label, 1-label)]), a, p


def shift(model, delta):
    f, d, a, p = model
    b = 1/(1-p)
    b2 = b.copy()
    b2[0] += delta
    e = b[:, None, None]*(1-a)
    f2, d2 = f.copy(), d.copy()
    for i in range(2):
        v = f[i, i]
        m = (b-v*e[:, i, i])/(1-v)
        w = v*(m[0]-b2[0])/(m[0]-b[0])
        L = (1-w)/(1-v)
        f2[i, i], f2[i, 1-i] = w, L*f[i, 1-i]
        d2[:, i] *= L
        e[:, i, i] = m-(m-b2)/w
    return f2, d2, 1-e/b2[:, None, None], 1-1/b2


def same(x, y):
    return all(np.array_equal(u, v) for u, v in zip(x, y, strict=True))


def swap(model):
    f, d, a, p = model
    return f[::-1, ::-1], d[:, ::-1, ::-1], a[:, ::-1, ::-1], p


def op(model):
    f, d, a, p = model
    assert min(f.min(), d.min(), a.min()) > 0
    assert a.max() < 1 and 0 <= p.min() <= p.max() < 1
    assert np.array_equal((f+d.sum(axis=0))@one, one)
    quiet = []
    for s in range(8):
        which = [k for k in range(3) if s & (1 << k)]
        no = prod(1-p[k] for k in which)
        hold = f*prod(1-a[k] for k in which)
        quiet.append(no*inv(I-hold)@d)
    total = quiet[0]
    first = pi(total.sum(axis=0))@total
    assert first.sum() == 1
    return first, np.array(quiet)


def tables(model):
    first, quiet = op(model)
    m = quiet[0]
    n = first@(quiet@one).transpose(0, 2, 1)
    h = first@m@(m@one).T
    exact = np.array([sum((-1)**(s & y).bit_count()*quiet[s]
                          for s in range(8) if s | y == 7) for y in range(8)])
    assert exact.min() > 0 and np.array_equal(exact.sum(axis=0), m)
    return n, h, exact


def flags(rate, y):
    return prod(q if y & 1 << i else 1-q for i, q in enumerate(rate))


def positive(model):
    """Solve first steps, accumulating finds, with a true-step stationary start."""
    f, d, a, p = model
    first = pi(f+d.sum(axis=0))@d
    first /= first.sum()
    step = [f*flags(a, m) for m in range(8)]
    hit = {}
    for mask in range(7, -1, -1):
        hold = np.zeros((2, 2), object)
        rhs = np.zeros((2, 8, 2, 2), object)
        rhs[:, mask] = d.transpose(1, 0, 2)
        for m, q in enumerate(step):
            if m | mask == mask:
                hold += q
            else:
                rhs += (q@hit[m | mask].reshape(2, -1)).reshape(rhs.shape)
        hit[mask] = (inv(I-hold)@rhs.reshape(2, -1)).reshape(rhs.shape)
        assert all(t == 1 for t in hit[mask].sum(axis=(1, 2, 3)))
    start = sum(flags(p, m)*v for m, v in hit.items())
    return first, start.transpose(1, 2, 0, 3)


def marginal(exact, pair):
    return [sum(v for y, v in enumerate(exact) if y & pair == z)
            for z in range(8) if z | pair == pair]


def words(first, exact):
    """Stationary start, then assignment-major, flags-major, label-minor."""
    kernel = np.array([k for pair in (3, 5) for r in marginal(exact, pair) for k in r])
    states = first
    for g in range(1, 4):
        states = (states[:, None, None, :]@kernel).reshape(-1, 2)
        mass = states@one
        assert len(mass) == 2*16**g and sum(mass) == 2**g and min(mass) > 0
        yield mass


def contrast(P, n):
    w = pi(P)
    difference = F(0)
    for x in product(range(2), repeat=n):
        prob = w[x[0]]*prod(P[i, j] for i, j in zip(x, x[1:]))
        changes = sum(i != j for i, j in zip(x, x[1:]))
        shuffled = F(2*sum(x)*(n-sum(x)), n)
        difference += prob*(changes-shuffled)
    assert difference*determinant(P) < 0 or difference == determinant(P) == 0
    return difference


def demo():
    ref = make('boundary')
    rows = []
    for delta in (F(-1, 1000), F(0), F(1, 1000)):
        model = shift(ref, delta)
        f, d, a, p = model
        P = f+d.sum(axis=0)
        first, quiet = op(model)
        n, h, exact = tables(model)
        assert same(positive(model), (first, exact))
        assert same(model, ref) == (delta == 0)
        assert 0 < p.min()
        Q = quiet[0].sum(axis=0)
        print('delta', delta, 'p_A', p[0], 'F diagonals', *f.diagonal())
        print('  determinants P Q G', determinant(P), determinant(Q), determinant(n[0]))
        print('  min component', min(f.min(), d.min(), a.min(), 1-a.max(), p.min(), 1-p.max()))
        print('  BC quiet', n[6].sum(), '%.9f' % float(n[6].sum()))
        print('  true excess n=3..6', *(format(float(contrast(P, k)), '+.9f')
                                        for k in range(3, 7)))
        assert determinant(P)*delta < 0 or delta == determinant(P) == 0
        rows.append((first, quiet[:6], *words(first, exact)))
        if len(rows) > 1:
            assert (n[6] > last).all()
            assert same(rows[0], rows[-1])
        last = n[6]
    print('AB or AC, words identical at each gap length', *(len(x) for x in rows[0][2:]))


if __name__ == '__main__':
    demo()
