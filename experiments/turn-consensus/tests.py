"""Slow enumerations independent of the optimizers. Standard library only."""
from fractions import Fraction as F
from itertools import product, permutations
from pathlib import Path
from random import Random
import runpy

extra=runpy.run_path(str(Path(__file__).with_name('budget.py')))
impl=extra['lib']


def calc(z,s):
    third=[]
    u=v=hit=r=0
    for i,direction in s.items():
        a,b,c=z[i-2:i+1]
        first=c==a
        last=c==b
        third.append(int(len({a,b,c})==3))
        r+=first and not last
        u+=first
        v+=last
        hit+=first if direction==1 else last
    return (hit-v,hit-u),third,r


def solve(a,b,s):
    # Fix left names. Try every full embedding of the right alphabet.
    A,B=sorted(set(a)),sorted(set(b))
    l=tuple(map(A.index,a))
    optimum=len(a)+1
    minimizers=set()
    for ids in permutations(range(len(A)+len(B)),len(B)):
        r=tuple(ids[B.index(k)] for k in b)
        c=sum(x!=y for x,y in zip(l,r))
        if c>optimum:
            continue
        if c<optimum:
            optimum=c
            minimizers.clear()
        minimizers.update(product(*({x,y} for x,y in zip(l,r))))
    scores,t,r=zip(*(calc(z,s) for z in minimizers))
    totals=list(map(sum,t))
    col=list(zip(*t))
    return optimum,set(scores),(min(totals),max(totals),min(r),max(r),
                                sum(map(min,col)),sum(map(max,col)))


def actual(a,b,s):
    price,rows=impl['repair'](a,b)
    return price,impl['joint'](rows,s),impl['counts'](rows,s)


def partitions(n,z=(0,)):
    if len(z)==n:
        yield z
    else:
        for k in range(max(z)+2):
            yield from partitions(n,z+(k,))


def cost(z,x):
    # Match observed labels to an anonymous consensus partition.
    names=sorted(set(x))
    cnt=max(len(names),max(z)+1)
    v=[names.index(t) for t in x]
    return min(sum(labels[i]!=j for i,j in zip(v,z))
               for labels in permutations(range(cnt),len(names)))


def all_budgets(a,b,s):
    raw=set()
    for z in partitions(len(a)):
        point,_,_=calc(z,s)
        raw.add((cost(z,a)+cost(z,b),*point))
    return {p for p in raw if not any(q[0]<=p[0] and q[1]>=p[1] and q[2]>=p[2]
                                      for q in raw if q!=p)}


def grouping(rng):
    # All simultaneous choices on a tiny collection of date frontiers.
    dates={}
    for d in range(3):
        n=rng.randint(1,9)
        pts={(0,0,0)}
        for _ in range(5):
            pts.add((rng.randrange(9),rng.randint(-n,n),rng.randint(-n,n)))
        dates[d]=(n,0,{p:((d,*p),) for p in pts})
    for equal in (True,False):
        got=[v[0] for v in extra['measure'](dates,equal,6)]
        want=[F(-10)]*7
        for combo in product(*(t[2] for t in dates.values())):
            k=sum(r[0] for r in combo)
            if k>6:
                continue
            if equal:
                val=min(sum(F(r[t],dates[d][0]) for d,r in enumerate(combo))/3 for t in (1,2))
            else:
                val=F(min(sum(r[t] for r in combo) for t in (1,2)),sum(x[0] for x in dates.values()))
            for j in range(k,7):
                want[j]=max(want[j],val)
        assert want==got


def examples(rng,n):
    def series():
        m=rng.randint(1,3)
        return tuple(rng.randrange(m) for _ in range(n))
    a,b=series(),series()
    s={i:rng.choice([-1,1]) for i in range(2,n) if rng.random()<.85}
    return a,b,s


def run():
    rng=Random(26012)
    clash=0
    for _ in range(300):
        a,b,s=examples(rng,rng.randint(3,8))
        brute=solve(a,b,s)
        assert actual(a,b,s)==brute==actual(b,a,s)
        assert actual(tuple(9-x for x in a),tuple(6*x+1 for x in b),s)==brute
        if brute[2][:2]!=brute[2][-2:]:
            if not clash:
                print('incompatible local optima',a,b,s,brute[2])
            clash+=1
    print('full injection checks 300, swaps 300, relabels 300, incompatible',clash)
    assert clash
    for a,b in [('0000','0000'),('0000','1111'),('0120','0121'),('0101','0011')]:
        for s in ({},{2:-1,3:1}):
            assert solve(a,b,s)==actual(a,b,s)
    assert impl['repair']('111','111',True)[0]==3
    assert impl['combine']({0:(0,{(0,0)})}) is None
    print('agreement, disagreement, tied mappings, no support passed')
    rng=Random(34452)
    for _ in range(100):
        a,b,s=examples(rng,rng.randint(3,6))
        assert set(extra['block'](a,b,s))==all_budgets(a,b,s)
        grouping(rng)
    print('arbitrary consensus partitions 100, weighted grouped frontiers 200')


if __name__=='__main__':
    run()
