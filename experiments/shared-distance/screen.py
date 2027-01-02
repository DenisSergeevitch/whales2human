"""A necessary test for nearby sources on two moving receivers."""
from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from typing import NamedTuple
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from panel import panel, MS


class Case(NamedTuple):
    field: str='main'
    sigma: F=MS/2
    rho: F=F(1,50000)
    speed: F=F(9,2)
    variable: bool=False

    def c(self):
        return 1450 if self.variable else 1500

    def allowance(self):
        return (2+3*F(100 if self.variable else 0,self.c()))/self.c()


CASES = {
    'main':Case(),
    'no drift':Case(rho=F(0)),
    'compression':Case(rho=MS),
    'fast':Case(speed=F(9)),
    'peaks':Case(sigma=5*MS/2),
    'paths':Case(variable=True),
    'listed':Case(field='listed'),
    'loose':Case(field='loose'),
    'joint':Case('loose',5*MS/2,MS,F(9),True),
}


class Edge(NamedTuple):
    until: F
    lo: F
    hi: F
    rows: int


def strips(block,case):
    anchors=[getattr(a,case.field) for a in block]
    x,y=zip(*(pt for row in anchors for pt in row))
    x0,y0=(max(x)+min(x))/2,(max(y)+min(y))/2
    def err(a,b):
        return 2*case.sigma+case.rho*(abs(a-x0)+abs(b-y0))
    def choices(a,b):
        for (x,y),(u,v) in product(a,b):
            e=err(x,y)+err(u,v)
            base=e+(case.speed*(abs(x-u)+abs(y-v)+e)+(20 if case.variable else 0))/case.c()
            s,t=y-x,v-u
            yield abs(s-t)-base,s+t-base,s+t+base
    for i,j in combinations(range(len(block)),2):
        keys,lows,highs=zip(*choices(anchors[i],anchors[j]))
        if min(keys)>0:
            yield Edge(min(keys),min(lows),max(highs),(1<<i)|(1<<j))


def threshold(edges):
    # At each activation level, max lower versus min upper among those
    # active just below that level. Both ends move at unit speed.
    if not edges:
        return F(0)
    result=F(0)
    left,right=edges[0].lo,edges[0].hi
    for i,e in enumerate(sorted(edges,reverse=True)):
        if not i:
            left,right=e.lo,e.hi
        else:
            left=max(left,e.lo)
            right=min(right,e.hi)
        result=max(result,min(e.until,(left-right)/2))
    return result


def deletions(edges,q):
    tested=[e for e in edges if e.until>q]
    @lru_cache(None)
    def solve(gone):
        active=[e for e in tested if not gone&e.rows]
        if not active:
            return gone,F(0)
        low=max(active,key=lambda e:e.lo)
        high=min(active,key=lambda e:e.hi)
        if low.lo-high.hi<=2*q:
            return gone,(low.lo+high.hi)/2
        choose=low.rows|high.rows
        answers=[]
        while choose:
            bit=choose & -choose
            choose ^= bit
            answers.append(solve(gone|bit))
        return min(answers,key=lambda item:item[0].bit_count())
    gone,twice_offset=solve(0)
    assert all(e.lo-q<=twice_offset<=e.hi+q for e in tested if not e.rows&gone)
    return gone.bit_count()


def two_colors(edges,q):
    graph=defaultdict(list)
    for e in edges:
        if e.until>q:
            a=e.rows&-e.rows
            b=e.rows^a
            graph[a].append(b)
            graph[b].append(a)
    colored={}
    for root in graph:
        if root in colored:
            continue
        colored[root]=0
        wait=[root]
        while wait:
            a=wait.pop()
            for b in graph[a]:
                if b not in colored:
                    colored[b]=1-colored[a]
                    wait.append(b)
                elif colored[a]==colored[b]:
                    return False
    return True


def summary(rows,skip,name,case):
    values=defaultdict(F)
    drop=defaultdict(Counter)
    bad=Counter()
    contrast=Counter()
    for (group,keys),block in rows.items():
        edges=list(strips(block,case))
        minimum=threshold(edges)/case.allowance()
        values[group]=max(values[group],minimum)
        for radius in ((0,1,5,10) if name=='main' else (5,)):
            drop.setdefault(radius, Counter())
            count=deletions(edges,radius*case.allowance())
            assert (count>0)==(minimum>radius)
            if count:
                bad[radius]+=1
                drop[radius][group]+=count
        if name=='main':
            contrast[minimum>5,two_colors(edges,5*case.allowance())]+=1
    order=sorted(values,key=lambda g:values[g])
    print(name,"maximum radius by group (m)",*(f"{float(values[g]):.6f}" for g in order))
    print("omitted-group maximum range",*[f"{float(values[g]):.6f}" for g in order[-2:]])
    for r,x in sorted(drop.items()):
        print("R, blocks, groups, links, groups without skips, links without skips",
              r,bad[r],len(x),x.total(),len(set(x)-skip),sum(x[g] for g in set(x)-skip))
    if name=='main':
        print("at 5 m (conflict, two colors feasible)", sorted(contrast.items()))


if __name__=='__main__':
    rows,skip=panel(*sys.argv[1:])
    for name,case in CASES.items():
        summary(rows,skip,name,case)
