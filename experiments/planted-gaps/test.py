"""T-4506. Independent first steps and an invisible failure of transport."""
from fractions import Fraction as F
from itertools import product, permutations
from math import prod
import numpy as np
from fit import make, shift, expose, contrast, fit, same, swap, determinant, I, one, inv


def first_steps(model, assigned=None):
    f, d, a, p = model
    if assigned is None:
        assigned = a
    # Unconditional mass in retained events by true stationary flux.
    P = f+d.sum(axis=0)
    prior = np.array([P[1, 0], P[0, 1]])
    left = prior@d
    left /= left.sum()

    def until(start, k, hidden=None, fail=False):
        # Propagate to next retained start. If hidden is given,
        # retain that mark as an internal planted start and continue.
        def visit(active, k, miss):
            u, v = active
            x, y, z, w = miss.flatten()
            # Expected total visits before absorption from a start row.
            q = (u+v*z/(1-w))/(1-x-y*z/(1-w))
            r = (v+q*y)/(1-w)
            return np.array([q, r])
        weight = f*(1-a[k]) if fail else f
        row = visit(start, k, weight)
        if hidden is not None:
            row = row@(d[hidden]*(1-assigned[k]) if fail else d[hidden])
            row = visit(row, k, weight)
        return np.array([sum(row@dx) for dx in d])

    def dist(k, x=None, quiet=False):
        result = np.array([until(v, k, x, quiet) for v in left])
        return result*(1-p[k] if quiet else 1)
    g = dist(0)
    h = np.array([dist(0, x) for x in range(2)])
    n = np.array([dist(k, quiet=True) for k in range(2)])
    y = np.array([[dist(k, x, True) for x in range(2)] for k in range(2)])
    return g, h, n, y


def one(model, k, assignment):
    f, d, a, p = model
    quiet = inv(I-f*(1-a[k]))
    last = (1-p[k])*quiet@d
    inside = quiet@(d*(1-assignment[k]))
    all_words = []
    for n in range(4):
        for path in product(range(2), repeat=n):
            t = I
            for x in path:
                t = t@inside[x]
            all_words.extend(t@last)
    return np.array(all_words)


def controls():
    total = 0
    for name in ('primary', 'double', 'boundary'):
        for noise in ((True,) if name == 'boundary' else (False, True)):
            for delta in ((F(-1, 1000), F(0), F(1, 1000)) if name == 'boundary' else (F(0),)):
                f, d, a, p = shift(make(name, noise), delta)
                for order in permutations(range(3), 2):
                    mod = f, d, a[list(order)], p[list(order)]
                    data = first_steps(mod)
                    assert same(data, expose(mod))
                    out = fit(data)
                    assert same(mod, out) or same(swap(mod), out)
                    total += 1
    print('independent flux and first-step checks', total)


def stress():
    ref = make('boundary')
    x, y = [(f, d, a[:2], p[:2]) for f, d, a, p in
            (shift(ref, F(i, 1000)) for i in (-1, 1))]
    obs = first_steps(x)
    other = first_steps(y)
    assert same(obs[:3], other[:3])
    assert np.array_equal(obs[3][0], other[3][0])
    assert not np.array_equal(obs[3][1], other[3][1])
    miss = y[2].copy()
    miss[1] = x[2][1]
    assert same(first_steps(y, miss), obs)
    assert same(expose(y, miss), obs)
    out = fit(first_steps(y, miss))
    assert same(out, x) or same(out, swap(x))
    assert np.array_equal(one(x, 0, x[2]), one(y, 0, y[2]))
    assert np.array_equal(one(x, 1, x[2]), one(y, 1, miss))
    print('one search, identical hidden-label operators through length three', len(one(x, 0, x[2])))
    print('B, difference in planted silence under transport', float(other[3][1].sum()-obs[3][1].sum()))
    print('B, planted minus natural sensitivities when transport fails')
    print(*(str(q) for q in (miss[1]-y[2][1]).flatten()))
    print('A and B, failed transport gives same data and opposite truth')
    for f, d, a, p in (x, y):
        P = f+d.sum(axis=0)
        print('det P', determinant(P), 'excess for n=3..6',
              *(format(float(contrast(P, n)), '+.9f') for n in range(3, 7)))


if __name__ == '__main__':
    controls()
    stress()
