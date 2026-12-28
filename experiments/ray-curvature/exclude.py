"""T-3389. Exact speed and chord conflicts, including long chords."""
from fractions import Fraction as F
from itertools import combinations
from math import lcm
from pathlib import Path
import runpy
import sys

rebuild = runpy.run_path(str(Path(__file__).with_name('marks.py')))['rebuild']


def coordinates(paired):
    """One unit D ticks per ms. A B-clock shift translates both axes."""
    d = 2*lcm(*(x.denominator for _, a, b in paired for x in (a,b)))
    t = [int((a+b)*d/2) for _, a, b in paired]
    y = [int((b-a)*d) for _, a, b in paired]
    return t, y, d


def limits(velocity, acceleration):
    L = F(2*velocity, 1500)
    K = (2*acceleration + F(velocity**2, 500)) / (1500-velocity)
    return L, K


def allowance(s, d, L, K):
    """Q in the plan as a pair of integers. s measured in ticks."""
    a, b = L.numerator, L.denominator
    u, w = K.numerator*s, K.denominator*d*1000
    if u*b <= 2*a*w:
        return u, 2*w
    return 2*a*(b*u - a*w), b*b*u


def enumerate_conflicts(paired, velocity, acceleration):
    t, y, d = coordinates(paired)
    order = sorted(range(len(paired)), key=t.__getitem__)
    L, K = limits(velocity, acceleration)
    # r = 4 mu in ms. Dict values are exact positive excesses in ms.
    pairs = {2: {}, 4: {}}
    triples = {2: {}, 4: {}}
    for i, j in combinations(order, 2):
        e = abs(y[j]-y[i])*L.denominator - (t[j]-t[i])*L.numerator
        for r, edges in pairs.items():
            if e > r*d*L.denominator:
                edges[tuple(sorted((i,j)))] = F(e, d*L.denominator)-r
    spans = {(i,k): allowance(t[k]-t[i], d, L, K) for i,k in combinations(order,2)}
    for i, j, k in combinations(order, 3):
        h, g = t[j]-t[i], t[k]-t[j]
        if not h or not g:
            continue
        resid = abs((y[j]-y[i])*g - (y[k]-y[j])*h)
        unit = (h+g)*d
        if resid <= 2*unit:
            continue
        num, den = spans[i,k]
        e = resid*den - h*g*num
        if e > 2*unit*den:
            edge = tuple(sorted((i,j,k)))
            triples[2][edge] = F(e, unit*den)-2
            if e > 4*unit*den:
                triples[4][edge] = triples[2][edge]-2
    return pairs, triples


def prune(edges):
    """Keep only inclusion-minimal edges."""
    return {e for e in edges if not any(sub in edges for size in range(1,len(e))
                                      for sub in combinations(e,size))}


def collapse(edges, unit):
    return {tuple(sorted({unit[i] for i in e})) for e in edges}


def disjoint(edges):
    out, seen = [], set()
    for edge in sorted(edges, key=lambda e: (len(e), e)):
        if seen.isdisjoint(edge):
            out.append(edge)
            seen.update(edge)
    return out


solve = runpy.run_path(str(Path(__file__).with_name('hit.py')))['solve']


def label(item):
    return '/'.join(f'{r}.{j}' for r,j in zip(item[::2], item[1::2])) if len(item)==4 else '/'.join(map(str,item))


def describe(paired, v, a, r, pairs, triples, by_series):
    names = [p[0][::2] if by_series else p[0] for p in paired]
    types = sorted(set(names))
    unit = [types.index(x) for x in names]
    speed = collapse(pairs, unit)
    curve = collapse(triples, unit)
    for mode, family in [('speed', speed), ('both', speed | curve)]:
        minimal = prune(family)
        best, must, possible = solve(minimal)
        pack = disjoint(minimal)
        print('series' if by_series else 'marks', len(types), 'V', v, 'A', a, 'mu', r/4,
              mode, 'edges', *(sum(len(e)==k for e in family) for k in (1,2,3)),
              'pruned', *(sum(len(e)==k for e in minimal) for k in (1,2,3)),
              'min', len(best), 'disjoint', len(pack))
        if r != 2:
            continue
        for title, indices in [('first',best), ('must',sorted(must)), ('may',sorted(possible))]:
            print(title, *(label(types[i]) for i in indices))
        print('pack', *('+'.join(label(types[i]) for i in e) for e in pack))
    if by_series or r != 2:
        return
    # Include all incident marks, including those never optimal for deletion.
    bad = prune(pairs.keys() | triples.keys())
    for i in sorted({i for e in bad for i in e}):
        print('max-ms', label(names[i]),
              *(f'{float(max((cost[e] for e in bad if i in e and e in cost),default=0)):.9f}'
                for cost in (pairs, triples)))


def main(folder):
    for k, (paired, pools, counts) in enumerate(rebuild(folder),1):
        print('exchange',k, counts, 'kept',len(paired))
        for v,a in [(5,2),(10,10)]:
            pairs, triples = enumerate_conflicts(paired, v, a)
            for r in [2,4]:
                for unit in [False, True]:
                    describe(paired, v,a,r,pairs[r],triples[r],unit)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
