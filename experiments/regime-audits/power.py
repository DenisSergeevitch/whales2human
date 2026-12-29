"""Two fixed synthetic laws. Finite tests, no simulation."""
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from math import isqrt
from pathlib import Path

spec = spec_from_file_location("budget", Path(__file__).with_name("budget.py"))
bd = module_from_spec(spec)
spec.loader.exec_module(bd)
ex = bd.ex
scale = 10**48


def first(low, high, factor, num, den):
    # First n such that rho^(factor n) <= num / den.
    def above(n):
        return den * bd.power(low, n*factor, scale, False) > num*scale
    a, b = 0, 1
    while above(b):
        b *= 2
    while b-a > 1:
        m = (a+b)//2
        if above(m):
            a = m
        else:
            b = m
    assert above(a)
    assert den * bd.power(high, b*factor, scale, True) <= num*scale
    return b


def check():
    delta = abs(sum(w*F(t, 32)**3 for t, w in ex.A)
                - sum(w*F(t, 32)**3 for t, w in ex.B))
    bound = delta / 512
    eps = bound**2 * F(13, 2)**3 / 8
    print("third raw difference", delta, "conditional bound", bound, "loss bound", eps)
    lo = int((1-eps)*scale)
    need = first(lo, lo+1, 2, 19, 100)
    print("necessary under any design", need)
    words = ex.mixture(ex.A, 6, ())
    floor, ceil, largest = F(1), F(0), F(0)
    count = 0
    for gaps in combinations(range(1, 6), 3):
        a, b = [ex.mixture(g, 6, gaps) for g in (ex.A, ex.B)]
        for (x, y), z in a.items():
            den = words[x, ()]
            diff = abs(z - b[x, y]) / den
            largest = max(largest, diff)
            assert diff <= bound
            for prob in (a, b):
                assert prob[x, y] / den >= F(1, 5)**y.count(0)*F(2, 3)**y.count(1)
                for i in range(3):
                    other = y[:i] + (1-y[i],) + y[i+1:]
                    p, q = prob[x, y], prob[x, other]
                    u = (q if y[i] else p) / (p+q)
                    assert F(1, 5) <= u <= F(1, 3)
                    floor, ceil = min(floor, u), max(ceil, u)
            count += 1
        if gaps == (1, 3, 5):
            lower = sum(isqrt(int(v*b[key]*scale**2)) for key, v in a.items())
            upper = lower + len(a)
            assert lower >= lo
            sufficient = first(lower, upper, 1, 1, 20)
            print("chosen gaps loss %.13g" % ((scale-lower)/scale))
            print("necessary for chosen gaps", first(lower, upper, 2, 19, 100))
            print("sufficient for this pair", sufficient)
            print("ratio to universal lower %.5f" % (sufficient/need))
    print("probability comparisons", count, "max conditional difference", largest)
    print("conditional nonadjacency range %.9f %.9f" % (floor, ceil))
    print("above ten billion", need >= 10**10, "within factor 1000", sufficient <= 1000*need)


if __name__ == "__main__":
    check()
