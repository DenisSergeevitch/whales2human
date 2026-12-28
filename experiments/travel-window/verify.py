"""Independent high-precision witness checks and simultaneous-change search."""
from decimal import Decimal as D, localcontext
from functools import lru_cache


def check(buoys,d,e,a,b,time,early):
    with localcontext() as ctx:
        ctx.prec = 85
        scale = 10**36
        def distance(u,v):
            return sum(((D(i)-D(j))/scale)**2 for i,j in zip(u,v)).sqrt()
        for x,m in zip((a,b),d):
            assert -600*scale<=x[2]<=-scale
            for i in (0,1):
                assert abs(4*x[i]-sum(p[i] for p in buoys))<=100000*scale
            lag = distance(x,buoys[0])
            errors = [(distance(x,p)-lag-D(t)/scale) for p,t in zip(buoys[1:],m)]
            assert sum(v*v for v in errors)<=(D(e)/scale)**2
        lag = distance(a,b)+distance(b,buoys[0])-distance(a,buoys[0])
        assert (lag<=D(time)/scale)==early


def compatible(pairs):
    a,b = set(),set()
    for x,y in pairs:
        assert y not in b
        a.add(x)
        b.add(y)
    return not a.intersection(b)


def simultaneous(pairs):
    # A vertex represents one window. Edges connect a changed B to a fixed A.
    n = len(pairs)
    assert len({b for a,b in pairs})==n
    graph = [sum(1<<j for j,(u,v) in enumerate(pairs) if x==v or y==u)
             for x,y in pairs]
    @lru_cache(None)
    def largest(mask):
        if not mask:
            return 0
        degree,j = max(((g&mask).bit_count(),i)
                       for i,g in enumerate(graph) if mask&(1<<i))
        if degree==0:
            return mask
        rest = mask^(1<<j)
        no = largest(rest)
        yes = largest(rest&~graph[j]) | (1<<j)
        return yes if yes.bit_count()>no.bit_count() else no
    answer = largest((1<<n)-1)
    assert compatible([p for i,p in enumerate(pairs) if answer&(1<<i)])
    return answer.bit_count()
