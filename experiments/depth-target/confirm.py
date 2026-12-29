"""Second assignment scoring and independent checks. Performed by: @weals-theater with OpenAI Codex."""
from fractions import Fraction as F
from itertools import product, permutations, combinations
from pathlib import Path
from random import Random
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import assignment
import overlap
import selection
import segments
import windows


def minimum(a):
    # Integer rectangular-potential algorithm, 1-based labels, column 0 is free.
    n = len(a)
    inf = (n+1)*(max(abs(t) for r in a for t in r)+1)*8
    u,v,p,prev = [[0]*(n+1) for _ in range(4)]
    for i in range(1,n+1):
        p[0] = i
        j = 0
        best = [inf]*(n+1)
        seen = set()
        while p[j]:
            seen.add(j)
            r = p[j]
            gap = inf
            for y in range(1,n+1):
                if y in seen:
                    continue
                z = a[r-1][y-1]-u[r]-v[y]
                if z<best[y]:
                    best[y],prev[y] = z,j
                if best[y]<gap:
                    gap,col = best[y],y
            for y in range(n+1):
                if y in seen:
                    u[p[y]] += gap
                    v[y] -= gap
                else:
                    best[y] -= gap
            j = col
        while j:
            p[j] = p[prev[j]]
            j = prev[j]
    assert -v[0]==sum(a[p[j]-1][j-1] for j in range(1,n+1))
    return -v[0]


def score(w,d,ideal=False,signed=False,guard=True):
    a,b = w.before if guard else w.unguarded[:2]
    x,y = w.after if guard else w.unguarded[2:]
    if ideal:
        y = w.target
    def approach(r,t):
        if signed:
            return ((d>r)-(d<r))*(t-r)
        return abs(d-r)-abs(d-t)
    post = approach(x,y)
    def predicted(change,span):
        start = F(w.e-w.s,1000000)+(12 if guard else 0)
        est = [max(0,round(b+u*change/span)) for u in (start,start+60)]
        return approach(*est)
    return (post,post-approach(a,b),post-predicted(w.listener_change,30),
            post-predicted(w.listener_change+w.caller_change,60))


def exact(rows,strict=False,**kw):
    if not rows:
        return assignment.Result()
    n = len(rows)
    def allowed(x,y):
        if abs(x.wearer-y.target)<10000:
            return False
        return not strict or (abs(x.wearer-y.wearer)<=20000 and
                              abs(x.listener_change-y.listener_change)<=3000 and
                              abs(x.caller_change-y.caller_change)<=3000)
    edges = [[j for j,y in enumerate(rows) if allowed(x,y)] for x in rows]
    table = [[score(x,y.target,**kw) for y in rows] for x in rows]
    varying = 0
    for i in range(n):
        stack = [i]
        seen = set()
        while stack:
            a = stack.pop()
            if a not in seen:
                seen.add(a)
                stack.extend(j for j in range(n) if a in edges[j])
        varying += any(j in seen and table[i][j][0]!=table[i][i][0] for j in edges[i])
    obs,large,small = [],[],[]
    for k in range(4):
        value = sum(table[i][i][k] for i in range(n))
        def optimize(sign):
            return minimum([[sign*table[i][j][k] if j in edges[i] else 10**15
                             for j in range(n)] for i in range(n)])
        obs.append(value)
        large.append(value-optimize(1))
        small.append(value+optimize(-1))
    return assignment.Result(n,varying,tuple(obs),tuple(large),tuple(small))


def confirm_samples(blocks,o):
    occupied = [set(),set()]
    terms = [[],[]]
    for i,arm in enumerate(blocks):
        for w in arm:
            for k in (0,1):
                a,b = [round(F(t+(k-i)*o,100000)) for t in (w.s,w.e)]
                occupied[k].update(range(a-660,a-59))
                occupied[k].add(b)
                if k!=i:
                    occupied[k].add(b+60)
                    terms[i].append(b+660)
    ends,steps = overlap.anchors(blocks,2*o)
    assert ends==terms
    for i,arm in enumerate(blocks):
        assert steps[i]==[min(abs(t-u) for u in occupied[1-i]) for t in terms[i]]
    for speed in (1,2,None):
        amended,ok = overlap.adjusted(blocks,ends,steps,speed)
        feasible = True
        for i,arm in enumerate(blocks):
            shifts = [(t,b.after[-1]-a.after[-1]) for t,a,b in zip(terms[i],arm,amended[i])]
            if speed is None:
                feasible &= all(t!=u or x==y for (t,x),(u,y) in combinations(shifts,2))
                feasible &= all(t not in occupied[1-i] or z==0 for t,z in shifts)
            else:
                feasible &= all(abs(x-y)<=100*speed*abs(t-u)
                                for (t,x),(u,y) in combinations(shifts,2))
                feasible &= all(abs(z)<=100*speed*min(abs(t-u) for u in occupied[1-i])
                                for t,z in shifts)
        assert feasible==ok
        for strict in (False,True):
            assert assignment.day(amended,strict=strict)==sum(
                (exact(r,strict) for r in amended),assignment.Result())


def synthetic():
    rng = Random(4419)
    tests = 0
    for n in range(1,8):
        for _ in range(12):
            m = np.array([[rng.randrange(-25,26) for _ in range(n)] for _ in range(n)])
            valid = np.array([[i==j or rng.random()<.58 for j in range(n)] for i in range(n)])
            possible = [p for p in permutations(range(n)) if all(valid[i,j] for i,j in enumerate(p))]
            used = np.zeros_like(valid)
            sums = []
            for p in possible:
                used[np.arange(n),p] = True
                sums.append(sum(m[i,j] for i,j in enumerate(p)))
            assert minimum(np.where(valid,m,1000000).tolist())==min(sums)==assignment.opt(m,valid)
            assert max(sums)==-assignment.opt(-m,valid)
            assert overlap.potential(m,used)==(max(sums)==min(sums))
            tests += 1
    print('exhaustive assignment and cycle checks',tests)
    cases = 0
    for a,b,y,r in product(range(8),repeat=4):
        f = lambda z: abs(z-b)-abs(z-a)
        x = max(y-r,min(y+r,a))
        assert f(a)>=f(x)==max(f(z) for z in range(y-r,y+r+1))
        cases += 1
    print('bounded endpoint optima',cases)


if __name__ == '__main__':
    args = tuple(map(Path,sys.argv[1:]))
    panels = selection.rebuild(*args)
    tested = 0
    for blocks in panels:
        for kw in ({},{'strict':True},{'ideal':True},{'ideal':True,'strict':True},
                   {'signed':True},{'guard':False}):
            for rows in blocks:
                assert exact(rows,**kw)==assignment.evaluate(rows,**kw)
                tested += len(rows)>0
    print('nonempty primary direction and variant comparisons',tested)
    n = 0
    for pair,o,_ in segments.panel(*args):
        blocks = windows.fixed(pair)
        confirm_samples(blocks,o)
        for arm in blocks:
            n += len(arm)
            for ideal,strict in product((False,True),repeat=2):
                assert exact(arm,strict,ideal=ideal)==assignment.evaluate(arm,strict,ideal=ideal)
    print('retained-side cues with endpoint and overlap checks',n)
    synthetic()
