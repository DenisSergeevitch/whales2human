"""Recount via Simpson's rule on a fixed grid and piecewise-linear roots."""
from math import exp, expm1, fsum
from itertools import product
import sys
import csv

T = 30
EPS = 1e-10

def arm(rates, outsiders, m, n):
    h = T/n
    terms = [[], [], [], []]
    for r, u in zip(rates, outsiders):
        for j in range(n + 1):
            t = j*h
            weight = 1 if j in (0, n) else 4 if j%2 else 2
            listener = weight * exp(-r*t)
            alive = listener * exp(-u*t)
            terms[0].append(r * alive)
            terms[1].append(u * alive)
            terms[2].append(u * alive * -expm1(-m*r*(T-t)))
            terms[3].append(r * listener)
    f, i, a, g = (fsum(xs)*h/6 for xs in terms)
    y = f + a
    assert 0 <= f <= y <= f+i <= 1 and 0 <= a <= i and f-EPS <= g <= f+i+EPS
    if m == 1:
        assert abs(g-y) < EPS
    if m == 0:
        assert f == y
    oracle = abs(y-g)/i if i else 0
    assert 0 <= oracle <= 1+EPS
    if abs(y-g) < 1e-14:
        oracle = 0.
    def bounds(d):
        return f + max(0, a-d*i), f + min(i, a+d*i)
    assert bounds(1.) == (f, f+i)
    return f, i, y, g, a, i-a, oracle, bounds

def first_zero(contrast, breaks):
    x = 0.
    y = contrast(x)[0]
    if y <= 1e-14:
        return x
    for z in sorted(set(breaks) | {1.}):
        w = contrast(z)[0]
        if w <= 1e-14:
            return z if w >= 0 else x + (z-x)*y/(y-w)
        x, y = z, w
    return 'none'

def score(law, b, m, n):
    u = (.012, .090) if law == 'high' else (.090, .012)
    f, i, y, g, a, _, d1, cue = arm((.008*b, .060*b), u, m, n)
    c, j, v, k, _, q, d0, control = arm((.008, .060), (.010, .010), m, n)
    oracle = max(d0, d1)
    def contrast(d):
        l, h = cue(d)
        s, t = control(d)
        return l-t, h-s
    lo, hi = contrast(oracle)
    assert lo-EPS <= g-k <= hi+EPS
    assert contrast(0) == (y-v, y-v)
    tip = first_zero(contrast, (a/i, q/j))
    if tip != 'none':
        assert 0 <= tip <= 1 and contrast(tip)[0] <= EPS
        if tip:
            assert abs(contrast(tip)[0]) < EPS
    else:
        assert contrast(1)[0] > 0
    return [law, b, m, f-c, i+j, y-v, g-k, oracle, lo, hi, tip, *contrast(1)]

if __name__ == "__main__":
    # Compare against the analytical CSV on stdin, with no writes.
    reader = csv.reader(sys.stdin)
    assert next(reader) == 'law,b,m,F,I,Y,G,oracle,lo,hi,tip,Clo,Chi'.split(',')
    delta = error = 0.
    for config in product(('high','low'), (1,2), (0,.5,1,2)):
        coarse, fine = (score(*config, n) for n in (2048, 4096))
        row = next(reader)
        assert len(row) == len(fine) and row[0] == fine[0]
        for x, y, z in zip(coarse[1:], fine[1:], row[1:]):
            if isinstance(x, str) or isinstance(y, str):
                assert x == y == z
            else:
                delta = max(delta, abs(x-y))
                error = max(error, abs(float(z)-y))
    assert next(reader, None) is None
    assert max(delta, error) < EPS
    print(f"16 laws agree. Max grid change {delta:.3g}, max CSV error {error:.3g}.")
