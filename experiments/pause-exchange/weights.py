"""Follow-up. Invert exact conditional upper and lower tails."""

from collections import Counter
from fractions import Fraction as Q

from exchange import assess, convolve


def tilt(hist, obs, w):
    lo, hi = min(hist), max(hist)
    counts = {n: c*w.numerator**(n-lo)*w.denominator**(hi-n)
              for n, c in hist.items()}
    z = sum(counts.values())
    return (Q(sum(n*v for n, v in counts.items()), z),
            Q(sum(v for n, v in counts.items() if n >= obs), z),
            Q(sum(v for n, v in counts.items() if n <= obs), z))


def root(hist, obs, test):
    def passes(v):
        return test(*tilt(hist, obs, v))
    a, b = Q(0), Q(1)
    if passes(a):
        return '0'
    while not passes(b):
        b *= 2
    while b-a > Q(1, 100000):
        mid = (a+b)/2
        if passes(mid):
            b = mid
        else:
            a = mid
    assert (2**17*a).denominator == (2**17*b).denominator == 1
    return f'[{float(a):.17f}, {float(b):.17f}]'


def interval(hist, obs):
    low = root(hist, obs, lambda m, u, l: 40*u >= 1)
    fit = root(hist, obs, lambda m, u, l: m >= obs) if obs < max(hist) else 'infinity'
    high = root(hist, obs, lambda m, u, l: 40*l <= 1) if obs < max(hist) else 'infinity'
    return low, fit, high


def follow(parts, law):
    counts = [lambda n, t: n, lambda n, t: t-n, lambda n, t: t]
    for label, fn in zip(('inner', 'outer', 'all'), counts):
        observed = sum(fn(n, t) for n, t, hits in (b.observed for b in parts))
        h = convolve(Counter(fn(n, t) for n, t, hits in b.outcomes) for b in parts)
        m, p, *_ = assess(h, observed)
        shifted_mean = sum(fn(b.expected, b.wide) for b in parts)
        print(label, observed, 'shift', f'{float(shifted_mean):.6f}',
              'local', f'{float(m):.6f}', 'upper tail', f'{float(p):.8g}')
    N = sum(b.observed[0] for b in parts)
    print('Conditional factor lower, fitted, upper', *interval(law, N))
    print('At factor two, probability N <= observed',
          f'{float(tilt(law, N, Q(2))[2]):.8g}')
