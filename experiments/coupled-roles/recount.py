"""T-4030. Separate calculation using sign moments and explicit samples."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import fsum

Q, ERROR = F(13, 25), F(1, 20)
STATES = list(product([1, -1], repeat=2))


def world(p, informative=False):
    # The two signs are +1 for role zero and -1 for role one.
    def mass(x, y):
        return (1+x*y*(1-2*ERROR))/4

    def link(s, t):
        x, y = s
        rate = F(9, 10)*(ERROR/(1-ERROR) if x == y else 1)
        a, b = x*t[0], y*t[1]
        return (1+a*(1-2*p)+b*(1-2*Q)+a*b*(1-2*rate))/4

    def signals(t):
        l = F(3, 5) if t[1] == 1 else F(4, 5)
        r = (F(2, 5) if t[1] == 1 else F(3, 5)) if informative else F(1, 2)
        return {0: (1-l)*(1-r), t[1]: l*(1-r), 2*t[1]: (1-l)*r, 3*t[1]: l*r}

    def reach(i):
        return 1-signals((0, 1 if i > 0 else -1))[0]

    for t in STATES:
        assert all(link(s, t) > 0 for s in STATES)
        assert sum(mass(*s)*link(s, t) for s in STATES) == mass(*t)
        assert sum(link(t, s) for s in STATES if s[0] != t[0]) == p
        assert sum(link(t, s) for s in STATES if s[1] != t[1]) == Q
    one = {(x, y, sz): mass(x, y)*val for x, y in STATES
           for sz, val in signals((x, y)).items()}
    cover = 1-sum(v for k, v in one.items() if k[-1] == 0)
    retained, early, late, check = [defaultdict(F) for _ in range(4)]
    for s, t, z in product(STATES, repeat=3):
        w = mass(*s)*link(s, t)*link(t, z)
        if s[0] == t[0] == z[0] == 1:
            check[s[1] != t[1], t[1] != z[1]] += w
        for (i, a), (j, b), (k, c) in product(
                signals(s).items(), signals(t).items(), signals(z).items()):
            v = w*a*b*c
            retained[i, j, k] += v
            if i*j:
                early[s[0], i, j] += v
                late[t[0], i, j] += v
    w = sum(check.values())
    cov = (check[1, 1]*check[0, 0]-check[0, 1]*check[1, 0])/w**2

    def comparison(weights, idx):
        v = total = 0
        for (x, i, j), prob in weights.items():
            adj = prob/(reach(i)*reach(j))
            v += adj*(x*(i, j)[idx] < 0)
            total += adj
        assert total == 1
        return v

    print(p, informative, cover, len(one), len(retained), len(early),
          comparison(early, 1), comparison(late, 0), cov)
    assert sum(retained.values()) == 1
    assert comparison(late, 0) == ERROR+(1-2*ERROR)*p
    return one, retained, early, late


def margins():
    # Enumerate all integer contingency tables, sorting by margins.
    by_key = defaultdict(set)
    for x, y, z in product(range(11), repeat=3):
        if x+y+z <= 10 and 0 < x+z < 10 and 0 < y+z < 10:
            by_key[F(x+z, 10), F(y+z, 10)].add(F(x+y, 10))
    for (u, v), values in by_key.items():
        low, high = abs(u-v), 1-abs(1-u-v)
        rates = [a/(a+b) for a, b in product(values, repeat=2) if a+b]
        assert min(rates) == low/(low+high) and max(rates) == high/(low+high)
    print(len(by_key), "grids")


def binomial(n, p):
    # Start at the mode and normalize to avoid underflow in the tails.
    mode = int((n+1)*p)
    pmf = [0.]*(n+1)
    pmf[mode] = 1.
    for k in range(mode, 0, -1):
        pmf[k-1] = pmf[k]*k/(n-k+1)*(1-p)/p
    for k in range(mode, n):
        pmf[k+1] = pmf[k]*(n-k)/(k+1)*p/(1-p)
    total = fsum(pmf)
    return [val/total for val in pmf]


def rejection(null, alternative):
    prob = 0.
    for k, val in enumerate(null):
        if prob + val >= .05:
            return fsum(alternative[:k]) + (.05-prob)*alternative[k]/val
        prob += val
    raise AssertionError("insufficient mass")


def signed(plus, minus):
    row = [1.]
    for _ in range(500):
        new = [0.]*(len(row)+2)
        for i, v in enumerate(row):
            new[i] += v*plus
            new[i+1] += v*(1-plus-minus)
            new[i+2] += v*minus
        row = new
    return row


def power_checks():
    # Count non-errors for a high-tail binomial test.
    for n, h, g in [(374, 1/32, 1/80), (1430, 97/104, 119/130),
                    (4769, .5, 241/500), (1742, 1/38, 17/970),
                    (5148, 13/14, 947/1030), (1220, 13/478, 201/12050),
                    (4080, 485/522, 11899/12950)]:
        before, at = [rejection(binomial(m, h), binomial(m, g)) for m in (n-1, n)]
        assert before < .8 <= at
        print(n, f"{before:.8f}", f"{at:.8f}")
    value = rejection(signed(3/86, 145/9632), signed(66/1505, 29/4816))
    assert round(value, 7) == .5475983
    print("signed 500", f"{value:.8f}")


if __name__ == "__main__":
    for flag in (False, True):
        a, b = [world(F(i, 25), flag) for i in (12, 13)]
        assert a[:3] == b[:3] and a[3] != b[3]
    margins()
    power_checks()
