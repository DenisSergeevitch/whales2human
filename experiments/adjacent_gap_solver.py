"""Bounds conditional on complete strings of local roles.
All costs are sums over positive adjacent same-role gaps, in S01 ticks.
"""
from bisect import bisect_left
from collections import Counter
from hashlib import sha256
from itertools import accumulate, pairwise, permutations
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def reader():
    name = Path(__file__).with_name('adjacent_gap_bounds.py')
    digest = 'b3b053b98fc561a6ef294447d653d06c415fbb2081f536bdb04075320d5c5761'
    if not __debug__ or name.is_symlink() or sha256(name.read_bytes()).hexdigest()!=digest:
        raise ValueError('Check reader and flags')
    return SimpleNamespace(**runpy.run_path(str(name)))


r = reader()


def check(b,labels,disjoint):
    # Independent validation using interval endpoints, not graph states.
    assert Counter(labels)==Counter(x.role for x in b)
    if disjoint:
        for i,k in enumerate(labels):
            for j in range(i+1,len(b)):
                if b[j].t>=b[i].end:
                    break
                assert labels[j]!=k
    selected = [j for j in range(1,len(b)) if b[j].t>b[j-1].t and labels[j]==labels[j-1]]
    assert len(selected)==sum(x.role==y.role and y.t>x.t for x,y in pairwise(b))
    return sum(b[j].t-b[j-1].t for j in selected)


def brute(b,disjoint):
    outcomes = set()
    for labels in set(permutations(c.role for c in b)):
        try:
            score = check(b,labels,disjoint)
        except AssertionError:
            continue
        outcomes.add(score)
    return min(outcomes),max(outcomes)


def solve(b,disjoint,sign,limit):
    # sign +1 minimizes the same-role total, -1 maximizes.
    # A branch bound forgets all counts except remaining S and excludes
    # directly overlapping neighbors. It includes every valid completion.
    n = len(b)
    roster = tuple(c.role for c in b)
    counts = Counter(roster)
    names = sorted(counts)
    initial = tuple(counts[i] for i in names)
    ns = sum(a.role==c.role and c.t>a.t for a,c in pairwise(b))
    g = [0]+[v.t-u.t for u,v in pairwise(b)]
    t = [c.t for c in b]
    release = [bisect_left(t,c.end,j+1) if disjoint else j+1 for j,c in enumerate(b)]
    lower = []
    for i in range(n+1):
        pool = sorted(sign*g[j] for j in range(max(1,i),n)
                      if g[j]>0 and release[j-1]<=j)
        lower.append(list(accumulate(pool,initial=0)))
    outer = lower[0][ns]
    incumbent = sign*check(b,roster,disjoint)
    witness = roster
    choice = []
    seen = {}
    exhausted = False

    def visit(i,left,free,prev,k,paid):
        nonlocal incumbent,witness,exhausted
        if k<0 or k>=len(lower[i]) or paid+lower[i][k]>=incumbent:
            return
        if i==n:
            incumbent = paid
            witness = tuple(names[y] for y in choice)
            return
        # The previous label is special. Other labels with the same count
        # and release are interchangeable for all future decisions.
        slots = tuple((num,f) for num,f in zip(left,free) if num)
        prior = (left[prev],free[prev]) if prev>=0 and left[prev] else None
        state = (i,k,prior,tuple(sorted(slots)))
        if state in seen and seen[state]<=paid:
            return
        if len(seen)>=limit:
            exhausted = True
            return
        seen[state] = paid
        branches = []
        used = set()
        for idx,m in enumerate(left):
            if not m or free[idx]>i:
                continue
            same = int(idx==prev and g[i]>0)
            token = (same,m)
            if token in used:
                continue
            used.add(token)
            need = k-same
            if need<0 or need>=len(lower[i+1]):
                continue
            cost = paid+same*sign*g[i]
            bound = cost+lower[i+1][need]
            if bound<incumbent:
                branches.append((bound,-m,idx,need,cost))
        for bound,_,idx,need,cost in sorted(branches):
            if bound>=incumbent or exhausted:
                break
            rem = list(left)
            rem[idx] -= 1
            hold = tuple(max(i+1,release[i] if z==idx else f) for z,f in enumerate(free))
            choice.append(idx)
            visit(i+1,tuple(rem),hold,idx,need,cost)
            choice.pop()

    visit(0,initial,(0,)*len(names),-1,ns,0)
    assert sign*check(b,witness,disjoint)==incumbent
    certified = not exhausted or incumbent==outer
    return sign*(incumbent if certified else outer),sign*incumbent,len(seen),certified


def main(bouts,limit=80000):
    edges = r.transitions(bouts)
    ns = sum(e.same for e in edges)
    nd = len(edges)-ns
    total = sum(e.gap for e in edges)
    assert (ns,nd)==(1379,2225)
    for disjoint in [True,False]:
        results = []
        solved_small = 0
        for b in sorted(bouts,key=len,reverse=True):
            if r.collision(b):
                v = check(b,tuple(t.role for t in b),False)
                results.append((v,v,v,v))
                continue
            out = [solve(b,disjoint,k,limit) for k in (1,-1)]
            a,c = out
            if len(b)<=8:
                assert a[3] and c[3] and brute(b,disjoint)==(a[1],c[1])
                solved_small += 1
            if not a[3] or not c[3] or len(b)>=60:
                print(disjoint,'line',b[0].i,len(b),out,flush=True)
            results.append((a[0],a[1],c[1],c[0]))
        sums = list(map(sum,zip(*results)))
        print('disjoint',disjoint,'enumerated',solved_small,'sums',sums,
              'ratios outer, feasible, feasible, outer',
              [v*nd/(ns*(total-v)) for v in sums],flush=True)


if __name__=='__main__':
    main(r.read(Path(sys.argv[1])))
