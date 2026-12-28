"""An exact interval check on two-by-two population tables.

The output is conditional on the original sampling and channel assumptions.
It bounds error in inputs, not departures from the model. Standard library.
"""
from fractions import Fraction as R
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import examples as ex
from gaps import effect, mat, mul, add, sub, scale, inv, trace


class Undecided(Exception):
    pass


class Box:
    def __init__(self, lo, hi=None):
        self.lo = R(lo)
        self.hi = R(hi) if hi is not None else self.lo
        if self.lo > self.hi:
            raise Undecided('inconsistent tables')

    def __add__(self, other):
        return Box(self.lo+other.lo, self.hi+other.hi)

    def __neg__(self):
        return Box(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        z = [a*b for a in (self.lo, self.hi) for b in (other.lo, other.hi)]
        return Box(min(z), max(z))

    def __truediv__(self, other):
        if 0 in other:
            raise Undecided('denominator may vanish')
        return self * Box(1/other.hi, 1/other.lo)

    def __contains__(self, x):
        return self.lo <= x <= self.hi

    def restrict(self, other):
        return Box(max(self.lo, other.lo), min(self.hi, other.hi))


def lift(a, e):
    if len(a) != 2 or any(len(row) != 2 for row in a):
        raise ValueError('use two marks')
    return [[Box(max(0, x-e), min(1, x+e)) for x in row] for row in a]


def op(a, b, fun):
    return [[fun(x, y) for x, y in zip(l, r)] for l, r in zip(a, b)]


def product(a, b):
    return [[r[0]*c[0]+r[1]*c[1] for c in zip(*b)] for r in a]


def det(a):
    return a[0][0]*a[1][1] - a[0][1]*a[1][0]


def inverse(a):
    (p, q), (r, s) = a
    z = det(a)
    return [[s/z, -q/z], [-r/z, p/z]]


def times(a, x):
    return [[t*x for t in r] for r in a]


def bound(tables, error):
    """Enclose λ if the inputs are within error of admissible tables."""
    e = R(error)
    if e < 0:
        raise ValueError('negative error')
    plus, minus = Box.__add__, Box.__sub__
    g, j, na, nb, nu = [lift(a, e) for a in tables]
    i = lift(ex.I, 0)
    q = product(inverse(g), j)
    la, lb, lu = [op(product(inverse(t), g), i, minus) for t in (na, nb, nu)]
    c = op(op(la, lb, plus), lu, minus)
    a = Box(0, 1)
    for x, y in zip(c, lb):
        for cx, by in zip(x, y):
            if 0 not in by:
                a = a.restrict(cx/by)
            else:
                cx.restrict(a*by)
    if 0 in a:
        raise Undecided('sensitivity may vanish')
    # det(H+Q) / det(H+I), after cancelling the common factor 1/a.
    v = det(op(la, times(q, a), plus)) / det(op(la, times(i, a), plus))
    # Multiply both matrices on the left by N_A for a second enclosure.
    r = op(g, na, minus)
    w = det(op(r, times(product(na, q), a), plus)) / det(op(r, times(na, a), plus))
    return v.restrict(w).restrict(Box(-1, 1))


def evaluate(pair, skip, na, nb, neither, error):
    try:
        box = bound((pair, skip, na, nb, neither), error)
    except Undecided:
        return 'abstain'
    return 'changes' if box.hi < 0 else 'repeats' if box.lo > 0 else 'abstain'


def check_perturbations(tables, width, enclosure):
    """Perturb one centre at a time, keeping the original truth inside.
    """
    ok = 0
    for pos in range(20):
        for direction in (-1, 1):
            t = [list(ex.cells(x)) for x in tables]
            z, j = divmod(pos, 4)
            t[z][j] += direction*width
            if not 0 <= t[z][j] <= 1:
                continue
            g, s, n, b, u = [mat([x[:2], x[2:]]) for x in t]
            # Each changed input ball centred at the altered value must
            # enclose the unaltered solution, with the original error width.
            test = (g, s, n, b, u)
            try:
                shifted = bound(test, width)
            except Undecided:
                continue
            assert enclosure.lo in shifted and enclosure.hi in shifted
            ok += 1
    return ok


def report(label, model, **kwargs):
    true, fit, u, _, vals, _ = ex.run(model, **kwargs)
    exact = bound(vals, 0)
    assert exact.lo == exact.hi == fit
    assert trace(u['P'])-1 == fit == effect(u['H'], u['Q'])
    for j in range(1, 13):
        e = R(1, 10**j)
        try:
            box = bound(vals, e)
        except Undecided:
            continue
        assert fit in box
        if 0 not in box:
            n = 7*10**(2*j)//2
            checks = check_perturbations(vals, e, exact)
            print(label, 'true', true, 'fit', fit, 'j', j,
                  'N', n, 'perturbations', checks)
            return
    print(label, 'true', true, 'fit', fit, 'abstain through 12')


def examples():
    p = mat([['2/5', '3/5'], ['1/2', '1/2']])
    f = mat([['1/10', '1/5'], ['1/8', '1/10']])
    plus = mat([['1/5', '4/5'], ['1/4', '2/3']])
    a = scale(R(2, 5), ex.ones)
    for label, b in [('asymmetric', mat([['1/5', '3/4'], [0, '1/2']])),
                     ('rank one', mat([['1/2', 0], [0, 0]]))]:
        report(label, ex.params(p, f, plus, a, b))
    for k in (R(-1, 10), R(1, 10)):
        a = scale(R(1, 5), ex.ones)
        report('balanced', ex.params(ex.chain(k), scale(R(1, 4), ex.I),
                                     ex.current, a, a))
    for base in (ex.I, ex.sym(1, R(1, 10))):
        for t in (R(1, 3), R(2, 3)):
            f = sub(ex.I, inv(add(ex.I, scale(t, base))))
            p = add(f, mul(sub(ex.I, f), ex.chain(R(-1, 2))))
            a = scale(1/(6*t), ex.ones)
            y = ex.params(p, f, ex.current, a, a, scale(1/(18*t), ex.ones))
            report('dependent '+str(base[0][1]), y, independent=False)
    assert evaluate(*([scale(R(1, 4), ex.ones)]*5), error=0) == 'abstain'


if __name__ == '__main__':
    examples()
