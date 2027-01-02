"""Sharpness certificates for the frozen selection, D = 100 ms."""
from fractions import Fraction
from itertools import chain, pairwise
from pathlib import Path
from sys import argv
from cost import ALLOWANCES, REF, gap_cost, profiles
from panel import MS, panel


def options(lo, hi, cuts):
    points = sorted({lo, hi} | {t for t in cuts if lo < t < hi})
    yield from (Fraction(a+b, 2) for a, b in pairwise(points))
    yield from points


def assign(entry, g, w, r):
    # Keep all forced marks at their earliest times, move the others past
    # their triggering window if necessary. Avoid even weak-order ties.
    arrivals = []
    for x in entry.external:
        t = x+g
        for u, v in pairwise(entry.own):
            if u < t <= v-r < t+w:
                t = Fraction(v-r+min(v, t+w), 2)
                break
        if arrivals and t <= arrivals[-1]:
            end = next(v for v in entry.own if v > arrivals[-1])
            t = Fraction(arrivals[-1]+min(end, x+g+w), 2)
            assert t > arrivals[-1]
        assert x+g <= t <= x+g+w
        arrivals.append(t)
    return arrivals


def forward(u, v, arrivals, r, d, inactive=0):
    # Keep the earliest actionable marks. Use the smallest compulsory delays.
    local = [x for x in arrivals if u < x <= v-r]
    k = len(local)-inactive
    target = v-k*d
    if k < 0 or target-u < 15*MS:
        return False
    for x in local[:k]:
        if x+r > target:
            return False
        target += d
    return target == v


def split(u, v, arrivals, r, d):
    choices = (t for x in arrivals if u < x < v
               for t in chain([x], (x+r+j*d for j in range(len(arrivals)+1))))
    for h in options(u+15*MS, v-15*MS, choices):
        if h in arrivals or not u+15*MS <= h <= v-15*MS:
            continue
        if forward(u, h, arrivals, r, d) and forward(h, v, arrivals, r, d):
            return h
    return None


def find(entry, m, w, r, d, best, gaps):
    cuts = set()
    for u, v in pairwise(entry.own):
        for x in entry.external:
            cuts.update((u-x, v-x-r-w))
            cuts.update(v-x-r-j*d for j in range(1, len(entry.external)+1))
    for g in options(-m, m-w, cuts):
        fail = [gap_cost(u, v, entry.external, g, g+r, w, d)[0]
                for u, v in pairwise(entry.own)]
        if sum(fail) != best or sum(k > 0 for k in fail) != gaps:
            continue
        a = assign(entry, g, w, r)
        if set(a).intersection(entry.own) or len(set(a)) != len(a):
            continue
        shifts = [t-x for t, x in zip(a, entry.external, strict=True)]
        assert -m <= min(shifts) <= max(shifts) <= m and max(shifts)-min(shifts) <= w
        assert a == sorted(a)
        for k, (u, v) in zip(fail, pairwise(entry.own), strict=True):
            assert forward(u, v, a, r, d, k)
            if k and split(u, v, a, r, d) is None:
                break
        else:
            return [k for k in fail if k]
    return None


def frontier(rows, m, w, fixed):
    where, matrix = profiles(rows, m, w, 100)
    times = list(where)
    columns = list(zip(*matrix))
    ix = [where[REF]] if fixed else range(len(columns))
    px = min(sum(c[0] for c in columns[i]) for i in ix)
    nh = min(sum(c[3] for c in columns[i]) for i in ix)
    for i in sorted(ix, key=lambda j: j % 2, reverse=True):
        targets = columns[i]
        if sum(c[0] for c in targets) != px or sum(c[3] for c in targets) != nh:
            continue
        r = Fraction(times[i//2]+times[(i+1)//2], 2)
        cert = []
        for z, (a, _, _, g) in zip(rows, targets, strict=True):
            f = find(z, m*MS, w*MS, r, 100*MS, a, g)
            if f is None:
                break
            cert.extend(f)
        else:
            assert sum(cert) == px and len(cert) == nh
            cert.sort(reverse=True)
            for h in range(nh+1):
                lower = px if h == 0 else nh-h
                # With no timing choice the largest H losses are an exact bound.
                if fixed and not m:
                    lower = px-sum(cert[:h])
                assert sum(cert[h:]) == lower
            return px, nh, cert.count(2), cert.count(1), max(cert)
    raise AssertionError('Lower bounds need further construction')


def main(source, root):
    rows = [z for z in panel(source, root)[0] if len(z.own) > 1]
    # One violating gap can require two hidden marks. See proof.md.
    x = (340*MS, 440*MS)
    assert forward(0, 500*MS, x, 50*MS, 100*MS, 1)
    assert not forward(0, 500*MS, x, 50*MS, 100*MS)
    assert split(0, 500*MS, x, 50*MS, 100*MS) is None
    for a, b in pairwise((0, 350, 450, 500)):
        assert forward(a*MS, b*MS, x, 50*MS, 100*MS)
    print('M w latency  inactivities gaps doubles singles max')
    for m, w in ALLOWANCES:
        for fixed in (False, True):
            print(m, w, 'fixed' if fixed else 'free', *frontier(rows, m, w, fixed))
    print('All mixed budgets matched with strict arrival order and no ties against wearer clicks.')


if __name__ == '__main__':
    main(argv[1], Path(__file__).resolve().parents[2])
