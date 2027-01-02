"""Small exhaustions of fixed-type and date-only directional bounds."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path
from random import Random
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import joint_projection, date_components, date_refine

@dataclass(frozen=True)
class Mark:
    day: int
    kind: int
    name: int
    x: int
    y: int


def statistics(data, keys, omit):
    groups=defaultdict(list)
    for r,k in zip(data,keys):
        if r.day!=omit:
            groups[k,r.kind].append((r.x,r.y))
    xx=xy=yy=Q(0)
    for values in groups.values():
        u,v=map(sum,zip(*values)); n=len(values)
        xx+=sum(x*x for x,_ in values)-Q(u*u,n)
        yy+=sum(y*y for _,y in values)-Q(v*v,n)
        xy+=sum(x*y for x,y in values)-Q(u*v,n)
    return xx,xy,yy


def check(rows, fixed):
    cells=defaultdict(list)
    for r in rows:
        cells[r.day,r.kind if fixed else 0].append(r)
    data=sum(cells.values(),[])
    choices=[set(permutations(r.name for r in cell)) for cell in cells.values()]
    folds={None}|{r.day for r in data}
    direction=joint_projection.direction if fixed else date_components.direction
    rays=[Q(-2),Q(-1,2),Q(0),Q(1),Q(2)]
    x=direction(data,1,0,folds)
    tables={r:direction(data,r.numerator,r.denominator,folds) for r in rays}
    cases=slopes=0
    for omit in folds:
        support={statistics(data,sum(p,()),omit) for p in product(*choices)}
        xx=[v[0] for v in support]
        assert x[omit][0]<=min(xx)<=max(xx)<=x[omit][1]
        assert not fixed or x[omit][0]==min(xx)
        bounds={}
        for r,table in tables.items():
            low,high=[z/r.denominator**2 for z in table[omit]]
            vals=[r*r*a+2*r*b+c for a,b,c in support]
            assert low<=min(vals)<=max(vals)<=high
            assert not fixed or low==min(vals)
            bounds[r]=(low,high)
            cases+=1
        if not fixed:
            train=[r for r in data if r.day!=omit]
            lower,upper=date_refine.margin(train,[Q(1,2),Q(1),Q(2)])
            assert all(lower<=b and a<=upper for a,b,c in support)
            slopes+=1
    return cases,slopes


def main():
    rng=Random(4410)
    sums=Counter()
    for _ in range(90):
        rows=[Mark(day,rng.randrange(2),rng.randrange(2),rng.randrange(-5,6)*10**12,
                   rng.randrange(-8,9)*10**12) for day in range(3) for _ in range(rng.randint(2,4))]
        for fixed in [True,False]:
            n,k=check(rows,fixed)
            sums[fixed,"directions"]+=n
            sums[fixed,"slopes"]+=k
    print("Fixed-type and date-only projection checks", sums[True,"directions"], sums[False,"directions"])
    print("Date-only covariance bounds",sums[False,"slopes"])
    anchors=0
    for _ in range(120):
        k=rng.randrange(1,4)
        capacity={i:rng.randint(1,4) for i in range(k)}
        fixed={i:(rng.randint(1,3),[rng.randint(-5,5) for j in range(rng.randrange(4))]) for i in range(k)}
        z=[rng.randint(-8,8) for j in range(rng.randint(1,min(6,sum(capacity.values()))))]
        values=[]
        for assignment in product(range(k),repeat=len(z)):
            if any(assignment.count(i)>capacity[i] for i in range(k)):
                continue
            cost=Q(0)
            for i,(q,base) in fixed.items():
                points=[x for x,a in zip(z,assignment) if a==i]
                n=len(base)+q*len(points)
                if n:
                    cost+=Q(sum(x*x for x in base),q)+sum(x*x for x in points)
                    cost-=Q((sum(base)+q*sum(points))**2,q*n)
            values.append(cost)
        assert date_refine.cluster_cost(z,capacity,fixed)==min(values)
        anchors+=1
    print("Anchored allocations tested",anchors)


if __name__=="__main__":
    main()
