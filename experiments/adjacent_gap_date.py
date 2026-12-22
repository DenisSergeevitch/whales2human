"""Certify a lower bound while holding switches fixed at several scales."""
from bisect import bisect_left
from collections import Counter, defaultdict
from functools import cache
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise, product
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def reader():
    name = Path(__file__).with_name('adjacent_gap_switch.py')
    digest = '2ab8b3d294b368a02d189fe4bf3fee79d8acc728ad1d7c4a4fee7c71cad5dc26'
    if not __debug__ or name.is_symlink() or sha256(name.read_bytes()).hexdigest()!=digest:
        raise ValueError('Check reader and flags')
    return SimpleNamespace(**runpy.run_path(str(name)))


switch = reader()
r = switch.r
INF = 10**17


class Group:
    """Return one minimum of C-price*S and its continuation count."""
    def __init__(self,b):
        self.b = b
        self.n = len(b)
        starts = [c.t for c in b]
        self.gaps = [0]+[y-x for x,y in pairwise(starts)]
        self.release = [bisect_left(starts,c.end,i+1) for i,c in enumerate(b)]
        counts = Counter(c.role for c in b)
        self.d,self.m = len(counts),max(counts.values())
        self.fixed = self.d==1 or r.collision(b)
        edges = r.transitions([b])
        self.T = sum(e.gap for e in edges)
        self.N = len(edges)
        self.S = sum(e.same for e in edges)
        self.C = sum(e.gap for e in edges if e.same)

    @cache
    def solve(self,price):
        if self.fixed:
            return self.C-price*self.S,self.S
        n,gaps,free = self.n,self.gaps,self.release
        two = self.d==2

        @cache
        def visit(i,left,prev,a,b):
            if i==n:
                return 0,0
            best = (INF,0)
            if left and i>=a:
                w,s = visit(i+1,left-1,True,free[i],max(i+1,b) if two else i+1)
                if prev and gaps[i]:
                    w,s = w+gaps[i]-price,s+1
                best = min(best,(w,s))
            if left<n-i and (not two or i>=b):
                w,s = visit(i+1,left,False,max(i+1,a),free[i])
                # For 3+ labels a non-dominant pair may always switch.
                if not prev and i>=b and gaps[i] and (two or gaps[i]<price):
                    w,s = w+gaps[i]-price,s+1
                best = min(best,(w,s))
            return best

        # A true sequence always provides at least one route below INF.
        result = visit(0,self.m,False,0,0)
        visit.cache_clear()
        assert result[0]<=self.C-price*self.S
        return result


def estimate(groups):
    target = sum(g.S for g in groups)
    lo,hi = -30*r.UNIT,60*r.UNIT
    best = (-INF,0)
    while hi>=lo:
        p = (hi+lo)//2
        w,s = map(sum,zip(*(g.solve(p) for g in groups)))
        best = max(best,(w+p*target,p))
        if s==target:
            break
        if s<target:
            lo = p+1
        else:
            hi = p-1
    return best


def possible(gs,p):
    target = sum(g.S for g in gs)
    costs = {0:(0,())}
    for g in gs:
        # At width 64 the long six-role group on line 330 only retained
        # its original sequence in the best combination. Widen it post hoc.
        wide = g.b[0].i==330
        offsets = (0,-1,1) if wide else (0,-1,1,-2,2,-4,4)
        prices = [p+j*r.UNIT//4 for j in offsets]
        options = switch.candidates(g.b,prices,width=1024 if wide else 64)
        nexts = {}
        for m,(v,a) in costs.items():
            for s,(w,q) in options.items():
                if s+m<=target and (s+m not in nexts or nexts[s+m][0]>v+w):
                    nexts[s+m] = v+w,a+(q,)
        costs = nexts
    _,strings = costs[target]
    assert sum(sum(x==y and v.t>u.t for (x,y),(u,v) in zip(pairwise(a),pairwise(g.b)))
               for a,g in zip(strings,gs,strict=True))==target
    return strings


def report(rows,width):
    def ratio(keep):
        n,s,t,c,u = map(sum,zip(*((g.N,g.S,g.T,x,y) for g,x,y in keep)))
        assert 0<=c<=u<t and 0<s<n
        return tuple(Fraction(v*(n-s),s*(t-v)) for v in (c,u))

    def show(items):
        return [(sum(x<=1 for x in col),round(float(min(col)),7),round(float(max(col)),7))
                for col in zip(*items)]

    for lock in (True,False):
        subset = [(g,x,y) for g,x,y in rows if lock or g.b[0].i!=3508]
        print('including lock' if lock else 'strict subset',list(map(float,ratio(subset))))
        days = sorted({g.b[0].date for g,_,_ in subset})
        print('omissions',show(ratio(v for v in subset if v[0].b[0].date!=day) for day in days))
        print('omitting 061',list(map(float,ratio(v for v in subset if v[0].b[0].date!='061'))))
        if width==6:
            # One tag with at least one usable gap per day, excluding no day.
            tags = [sorted({g.b[0].rec[:6] for g,_,_ in subset if g.N and g.b[0].date==d})
                    for d in days]
            panels = [ratio(v for v in subset if v[0].b[0].rec[:6] in panel)
                      for panel in product(*tags)]
            print('panels',len(panels),show(panels))
        if width in (0,5,6):
            # For retained subsets a lower price certificate still applies
            # when S is reset to that subset's observed count. The witnesses
            # can be reused only when every whole group is kept or dropped.
            bad = {778,892}
            reviewed = {g.b[0].i for g,x,y in subset if any(
                    c.i in (803,804,913,914,915,916) for c in g.b)}
            assert reviewed==bad
            sub = [(g,x,g.C) for g,x,_ in subset if g.b[0].i not in bad]
            if width==6:
                march = [g for g,_,_ in sub if g.b[0].date=='061']
                assert {g.b[0].rec[:6] for g in march}=={'sw061b'}
                _,price = estimate(march)
                local = possible(march,price)
                vals = []
                for g,q in zip(march,local,strict=True):
                    assert Counter(q)==Counter(c.role for c in g.b)
                    assert all(q[i]!=q[j] or x.end<=y.t for i,x in enumerate(g.b)
                               for j,y in enumerate(g.b) if i<j)
                    paid = sum((x==y)*gap for (x,y),gap in zip(pairwise(q),g.gaps[1:],strict=True))
                    vals.append((g,g.solve(price)[0]+price*g.S,paid))
                vals.extend(v for v in subset if v[0].b[0].date!='061')
                print('omit 778 and 892, refitted',list(map(float,ratio(vals))))
            print('omit 778 and 892, same prices',float(ratio(sub)[0]))


def free_check(data):
    # Replacing the mean lag with the next integer tick gives a safe lower
    # bound for C - (T/N)*S, also when the number of repeats can change.
    for keep in (True,False):
        for drop in (False,True):
            subset = [g for g in data if (keep or g.b[0].i!=3508)
                      and (not drop or g.b[0].date!='061')]
            price = -(-sum(g.T for g in subset)//sum(g.N for g in subset))
            low = sum(g.solve(price)[0] for g in subset)
            print('free S, lock, omit 061, lower seconds',keep,drop,low/r.UNIT)


@cache
def feasible(g):
    prices = range(28*r.UNIT//10,39*r.UNIT//10,r.UNIT//10)
    options = switch.candidates(g.b,prices)
    for count,(cost,q) in options.items():
        assert Counter(q)==Counter(c.role for c in g.b)
        if r.collision(g.b):
            assert q==bytes(c.role for c in g.b)
        else:
            assert all(x.end<=y.t or q[i]!=q[j] for i,x in enumerate(g.b)
                       for j,y in enumerate(g.b) if i<j)
        paid = [y.t-x.t for (x,y),(a,b) in zip(pairwise(g.b),pairwise(q),strict=True)
                if a==b and x.t<y.t]
        assert count==len(paid) and cost==sum(paid)
    return [(v,k) for k,(v,_) in options.items()]


def panels(data):
    for keep in (True,False):
        subset = [g for g in data if (keep or g.b[0].i!=3508) and g.b[0].date!='061']
        days = sorted({g.b[0].date for g in subset})
        tags = [sorted({g.b[0].rec[:6] for g in subset if g.N and g.b[0].date==d})
                for d in days]
        values = []
        for panel in product(*tags):
            use = [g for g in subset if g.b[0].rec[:6] in panel]
            n,t = sum(g.N for g in use),sum(g.T for g in use)
            p = -(-t//n)
            low = sum(g.solve(p)[0] for g in use)
            c,s = map(sum,zip(*(min(feasible(g),key=lambda q:q[0]*n-q[1]*t) for g in use)))
            high = c*n-s*t
            assert 0<s<n and low*n<=high
            values.append((low/r.UNIT,high/n/r.UNIT,c*(n-s)/(s*(t-c)),panel))
        print('free, no 061, lock',keep,len(values),sum(x[0]>0 for x in values),
              sum(x[1]<0 for x in values),min(x[2] for x in values),
              min(values),max(values),flush=True)
        print('unresolved',sum(v[0]<=0<=v[1] for v in values))
        assert all(v[0]>0 or v[1]<0 for v in values)


def main(bouts):
    data = [Group(b) for b in bouts]
    free_check(data)
    panels(data)
    for width in (0,5,6,None):
        groups = defaultdict(list)
        for g in data:
            groups[g.b[0].rec[:width]].append(g)
        rows = []
        seqs = []
        print('key length',width,'groups',len(groups))
        # With one group or REC grouping the upper value is the observed string.
        for gs in groups.values():
            low,p = estimate(gs)
            strings = possible(gs,p) if width in (5,6) else [bytes(x.role for x in g.b) for g in gs]
            seqs.extend(strings)
            for g,q in zip(gs,strings,strict=True):
                upper = sum((x==y)*gap for (x,y),gap in zip(pairwise(q),g.gaps[1:],strict=True))
                rows.append((g,g.solve(p)[0]+p*g.S,upper))
            assert sum(x for _,x,_ in rows[-len(gs):])==low
        assert [g.b for g,_,_ in rows]==bouts
        if width in (5,6):
            switch.verify(bouts,seqs,True)
        report(rows,width)


if __name__=='__main__':
    main(r.read(Path(sys.argv[1])))
