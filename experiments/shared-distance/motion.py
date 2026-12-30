"""Ordered changes necessary for one moving source and sufficient direct-path examples."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from screen import CASES
from panel import MS,panel


def bounds(block,case):
    """Clock uncertainties use all retained anchors, including the erased ones."""
    rows=[getattr(a,case.field) for a in block]
    x,y=zip(*(pair for row in rows for pair in row))
    def points(row):
        for u,v in row:
            dx=case.sigma+case.rho*abs(u-(max(x)+min(x))/2)
            dy=case.sigma+case.rho*abs(v-(max(y)+min(y))/2)
            yield u-dx,u+dx,v-dy,v+dy
    return [tuple(points(row)) for row in rows]


def directed(block,case):
    rows=bounds(block,case)
    c,v=case.c(),case.speed
    lag=F(5,c)
    slack=100*(F(1,5)+lag) if case.variable else F(0)
    def force(a,b):
        for (u,U,w,W),(x,X,y,Y) in product(a,b):
            lo,hi=x-U,y-W
            if min(lo,hi)<=lag:
                return False
            earliest=((c-v)*max(lo,hi)-slack)/(c+v)
            latest=((c+v)*min(X-u,Y-w)+slack)/(c-v)
            if earliest<=latest:
                return False
        return True
    for i,j in combinations(range(len(rows)),2):
        if force(rows[i],rows[j]):
            yield i,j
        elif force(rows[j],rows[i]):
            yield j,i


def profile(edges):
    @lru_cache(None)
    def longest(x):
        return max((1+longest(y) for u,y in edges if x==u),default=0)
    @lru_cache(None)
    def erase(active):
        if not active:
            return 0
        return 1+min(erase(tuple(e for e in active if x not in e)) for x in active[0])
    return max((longest(i) for i,j in edges),default=0),erase(tuple(edges))


def necessary(rows,skip):
    print("ordered exclusions (links counted separately across blocks)")
    for name in ('main','fast','peaks','loose','paths','joint'):
        results=[]
        for omit in (set(),skip):
            groups=set()
            count=links=depth=0
            for (group,keys),block in rows.items():
                if group in omit:
                    continue
                edges=list(directed(block,CASES[name]))
                if edges:
                    groups.add(group)
                    count+=1
                    length,erase=profile(edges)
                    depth=max(depth,length)
                    links+=erase
            results.append((count,len(groups),depth,links))
        print(name,"(blocks,groups,max steps,minimum erased) all | no skips",*results)


C=1500
V=F(9,2)
LIMIT=F(1,5)


def domain(block,sigma):
    times=[a.main[0] for a in block]
    lags=[y-x for x,y in times]
    n=len(block)
    w=[[2*V*max(F(0),min(abs(u-x),abs(v-y))-2*sigma)/C
        for u,v in times] for x,y in times]
    for k in range(n):
        for i in range(n):
            for j in range(i):
                w[i][j]=w[j][i]=min(w[i][j],w[i][k]+w[k][j])
    a=max(lags)-LIMIT-2*sigma
    b=min(lags)+LIMIT+2*sigma
    for i,j in combinations(range(n),2):
        allow=w[i][j]+4*sigma
        if abs(lags[i]-lags[j])>allow:
            centre=(lags[i]+lags[j])/2
            a=max(a,centre-allow/2)
            b=min(b,centre+allow/2)
    return times,lags,w,a,b


def realize(times,lags,w,h,sigma,side=None):
    """Times and coordinates are exact rational numbers."""
    d=[x-h for x in lags]
    x,y,tx,ty,events=[],[],[],[],[]
    zeros=0
    for i,(u,v) in enumerate(times):
        p=max(F(0),max(abs(z)-2*sigma-w[i][j] for j,z in enumerate(d)))
        sign=1 if d[i]>=0 else -1
        if side is not None:
            sign=side
        correction=(sign*p-d[i])/2
        t=u-correction
        s=v-h+correction
        assert abs(correction)<=sigma and abs(s-t)==p<=LIMIT
        x.append(-p*C/2)
        y.append(p*C/2)
        tx.append(t)
        ty.append(s)
        start=min(s,t)
        assert start==(t if sign==1 else s)
        assert max(s,t)-start==(y[-1]-x[-1])/C
        events.append((start,sign))
        zeros+=p==0
    for i,j in combinations(range(len(times)),2):
        assert abs(x[i]-x[j])<=V*abs(tx[i]-tx[j])
        assert abs(y[i]-y[j])<=V*abs(ty[i]-ty[j])
    if len({t for t,sign in events})!=len(events):
        return None
    events.sort()
    returns=sum(a[1]==b[1] for a,b in zip(events,events[1:]))
    return zeros,returns,len({sign for t,sign in events})==2


def witnesses(rows):
    print("direct witnesses using the midpoint in each domain")
    for sigma in (0,MS/2,MS,5*MS/2):
        counts=Counter(whole=0,single=0,both=0,zeros=0,returns=0,inserted=0,emission_ties=0)
        for block in rows.values():
            times,lags,w,a,b=domain(block,sigma)
            if a>b:
                continue
            result=realize(times,lags,w,(a+b)/2,sigma)
            if result is None:
                counts["emission_ties"]+=1
            else:
                zeros,returns,both=result
                counts["whole"]+=1
                counts["zeros"]+=zeros
                counts["returns"]+=(returns>0)
                counts["inserted"]+=returns
            lower,upper=max(a,min(lags)),min(b,max(lags))
            if lower<=upper and min(lags)<(lower+upper)/2<max(lags):
                mix=realize(times,lags,w,(lower+upper)/2,sigma)
                if mix and mix[2]:
                    counts["both"]+=1
            for lo,hi,sign in ((a,min(b,min(lags)),1),(max(a,max(lags)),b,-1)):
                if lo<=hi and realize(times,lags,w,(lo+hi)/2,sigma,sign):
                    counts["single"]+=1
                    break
        print("arrival ms",float(sigma/MS),sorted(counts.items()))


if __name__=="__main__":
    rows,skip=panel(*sys.argv[1:],quiet=True)
    necessary(rows,skip)
    witnesses(rows)
