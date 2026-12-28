"""Known mark assignments on moving 3-D receivers. No field inputs."""
from itertools import product, combinations
from math import ceil, sqrt
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from free import S, BASE, below, solve, score, matching

rng = Random(893531)
NS = 10**6


def ties():
    assert below(5, 4, 9) and not below(6, 4, 9)
    cfg = BASE._replace(U=0, V=0, mu=0, ppm=0)
    x = (0, 0, 0, 3000, 3000)

    def both(t):
        return score(x, (1, t, t, 3000, 3000), cfg)

    assert both(10*S)[0] == 10*NS
    assert both(10*S)[12] == 14*NS
    assert both(4*S)[3] > 200*NS  # can be a copy
    assert both(4*S+1)[3] < 5*NS
    print('Equality cases and one-tick departure pass')


def search():
    for _ in range(600):
        n = rng.randrange(2, 8)
        edges = [(i, j, [rng.randrange(2) for _ in range(16)])
                 for i, j in combinations(range(n), 2) if rng.random() < .8]
        brute = any(all(w[4*q[i]+q[j]] for i, j, w in edges)
                    for q in product(range(4), repeat=n))
        assert (solve(n, edges, 1) is not None) == brute
    print('600 four-state problems match exhaustive assignments')
    for _ in range(300):
        nodes = range(rng.randrange(1, 8))
        pool = list(combinations(nodes, 2))+[(i, i) for i in nodes]
        edges = rng.sample(pool, rng.randrange(1, min(12, len(pool))+1))
        brute = max(k for k in range(len(nodes)+1) for trial in combinations(edges, k)
                    if len(set().union(*trial)) == sum(len(set(e)) for e in trial))
        assert len(matching(edges)) == brute
    print('300 matching problems including loops match exhaustive subsets')


def geometry():
    def vec(scale):
        return tuple(rng.uniform(-scale,scale) for _ in range(3))

    def pos(base,vel,t):
        return tuple(x+v*t for x,v in zip(base,vel))

    def arrival(source,start,vel,reflect,te):
        # All lengths mm, times ms. The observed point moves during transit.
        src = list(source)
        if reflect:
            src[2] *= -1
        delta = [a-b for a,b in zip(src,pos(start,vel,te))]
        a = 1500**2-sum(v*v for v in vel)
        b = sum(x*v for x,v in zip(delta,vel))
        c = sum(x*x for x in delta)
        tau = (sqrt(b*b+a*c)-b)/a
        t = te+tau
        r = pos(start,vel,t)
        assert r[2]>0 and abs(sqrt(sum((x-y)**2 for x,y in zip(r,src)))-1500*tau)<1e-6
        return t,ceil(r[2])

    total = copies = mixed = reversed_order = 0
    for trial in range(500):
        gap = rng.randint(1,50)
        src0 = (*vec(40000)[:2],rng.uniform(30000,200000))
        vel0 = vec(5)
        starts = [(*vec(60000)[:2],rng.uniform(12000,60000)) for k in range(2)]
        speeds = [vec(5) for k in range(2)]
        offset = [rng.uniform(-50000,50000) for k in range(2)]
        schedule = []
        te = 0
        for _ in range(7):
            q = rng.randrange(4)
            schedule.append((te,q))
            if rng.random()<.35:
                schedule.append((te,q^3))
                copies += 1
            te += gap+rng.randint(0,10)
        marks = []
        for k,(te,q) in enumerate(schedule):
            src = pos(src0,vel0,te)
            assert src[2]>0
            ts,zs = [],[]
            for side in range(2):
                t,z = arrival(src,starts[side],speeds[side],q>>(1-side)&1,te)
                ts.append(round((t+offset[side]+rng.uniform(-.49,.49))*S))
                zs.append(z)
            marks.append((q,*ts,*zs))
            mixed += q in (1,2)
        for i, j in combinations(range(len(marks)), 2):
            a, b = marks[i], marks[j]
            g = min(schedule[j][0]-schedule[i][0], 200)
            ix = 4*a[0]+b[0]
            assert score(a, b, BASE, copies=False)[ix] >= g*NS
            caps = score(a, b, BASE)
            assert caps[ix] >= gap*NS
            if g:
                reversed_order += any(b[p] < a[p] for p in (1, 2))
            total += 1
    print('500 known moving geometries, pairs copies mixed marks order reversals',
          total, copies, mixed, reversed_order)


if __name__ == '__main__':
    ties()
    search()
    geometry()
