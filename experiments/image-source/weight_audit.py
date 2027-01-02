"""Extra audit of weighted witnesses, using exact endpoints and implication closure."""
import sys
from bisect import bisect_left
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from math import dist, hypot, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intervals import raw, sample, S, U, LO, HI, feasible


def best(data, g):
    lines = sorted(data)
    pairs = [(i, a+b, b-a) for i in lines for a, b in data[i]]
    forced, implications, tests = set(), [], {LO, HI}
    for (i,t,l), (j,u,h) in combinations(pairs, 2):
        d = t-u
        if 1000*abs(l-h) > 3*abs(d) or abs(d) < g*U:
            if i == j:
                return None
            forced.add((i,j))
        if i == j:
            continue
        for a,b,x in ((i,j,d), (j,i,-d)):
            low, high = x-g*U, x+g*U
            if low < HI and high > LO:
                implications.append((a,b,low,high))
                tests.update(z for z in (low, high) if LO <= z <= HI)
    forced = sorted(forced)
    winner = None
    def visit(ones):
        nonlocal winner
        pending = list(ones)
        while pending:
            a = pending.pop()
            for b in succ[a]:
                if b not in ones:
                    ones.add(b)
                    pending.append(b)
        count = sum(len(data[i]) for i in ones)
        if winner and (count, H) > winner[:2]:
            return
        if any(i in ones and j in ones for i,j in forced):
            return
        for i, j in forced:
            if i not in ones and j not in ones:
                visit(ones | {i})
                visit(ones | {j})
                return
        choice = (count, H, tuple(int(i in ones) for i in lines))
        if winner is None or choice < winner:
            winner = choice
    # Each labeling feasible on an open cell is feasible at both endpoints.
    for H in sorted(tests):
        succ = {k: set() for k in data}
        for a,b,x,y in implications:
            if x < H < y:
                succ[a].add(b)
        visit(set())
    if winner:
        cost, h, labels = winner
        return cost, h, {key for key,x in zip(lines,labels) if x}


def geometry(data, reflected, h):
    # Exact interpolation directly in receiver-time coordinates. Then recover
    # both positions independently by intersecting the two distance circles.
    pairs = [(int(i in reflected), a,b) for i,seq in data.items() for a,b in seq]
    hi = max(b-a for _,a,b in pairs)
    lo = min(b-a for _,a,b in pairs)
    assert (hi+lo)%2 == 0 and (hi-lo)*10000 == 522426*U
    offset = (hi+lo)//2
    marks = [(x, a,b-offset) for x,a,b in pairs]
    emissions = sorted(a+b-x*h for x,a,b in marks)
    gap = min(y-x for x,y in zip(emissions, emissions[1:]))
    assert gap >= 17*U
    h2 = h/U
    f = (2500., 0.)
    z = (0., 2500.+h2)
    D = dist(f,z)
    v = (-f[0]/D, z[1]/D)
    n = (z[1]/D, f[0]/D)
    maxerr = 0.
    for sign in (-1,1):
        knots = [sorted(((a if sign < 0 else b),b-a) for x,a,b in marks if x==p)
                 for p in (0,1)]
        for label,a,b in marks:
            t = a if sign < 0 else b
            radii = []
            for p, seq in enumerate(knots):
                i = bisect_left(seq, (t,))
                if not i or i == len(seq):
                    lag = seq[0 if i == 0 else -1][1]
                else:
                    (u,l),(w,r) = seq[i-1:i+1]
                    lag = l + Fraction((r-l)*(t-u), w-u)
                radii.append(2500.+p*h2+sign*lag/U)
            d,e = radii
            foot = (d*d-e*e+D*D)/(2*D)
            height = sqrt(d*d-foot*foot)
            X = tuple(f[j]+foot*v[j]+sign*height*n[j] for j in (0,1))
            got = [dist(X,f), dist(X,z)]
            assert got[0] < got[1]
            maxerr = max(maxerr, abs(got[0]-d), abs(got[1]-e),
                         abs((2*t-a-b+label*h)/U+2500-got[label]))
    print('witness minimum spacing', Decimal(gap)/U, 'worst error ms', maxerr)
    assert maxerr < 1e-6


if __name__ == '__main__':
    (_,first),(_,second)=sample(raw(sys.argv[1]))
    for label,data in (('first',first),('second',second),('joint',first|second)):
        for gap in (1,10,17,18,25,50,61,62,75,100):
            if (label == 'first' and gap in (17,18)) or (label != 'first' and gap in (61,62)):
                continue
            out = best(data,gap)
            runs = feasible(data,gap)
            assert bool(out) == bool(runs)
            if out:
                cost,h,reflected = out
                assert any(l <= h <= u for l,u in runs)
                print(label, gap, cost, Decimal(h)/U, sorted(reflected))
                if label == 'joint' and gap == 17:
                    geometry(data,reflected,h)
            else:
                print(label,gap,'infeasible')
