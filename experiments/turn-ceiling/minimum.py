"""Independent small-state check at the minimum. No distribution optimizer."""
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
import runpy
import sys

reader=runpy.run_path(str(Path(__file__).with_name('audit.py')))


def signs(a,b,windows):
    idx=[k for k,s in windows]
    relevant=sorted({i+j for i in idx for j in range(3)})
    cost=min(sum(u!=v for u,v in zip(x,b)) for x in reader["maps"](a,b))
    allowed=set()
    for x in reader['maps'](a,b):
        n=sum(u!=v for u,v in zip(x,b))
        if n>cost:
            continue
        # At a minimum either observed name can be used at disagreements.
        slots=[sorted({x[j],b[j]}) for j in relevant]
        for z in product(*slots):
            seq=dict(zip(relevant,z))
            allowed.add(tuple((seq[i+2]==seq[i])-(seq[i+2]==seq[i+1]) for i in idx))
    return cost,sorted(allowed)


def frontier(rows):
    best=None
    out=[]
    for u,v in sorted(set(rows),reverse=True):
        if best is None or v>best:
            best=v
            out.append((u,v))
    return out


def gains(p,d):
    return sum(x*y for x,y in zip(p,d)),sum((x-1)*y for x,y in zip(p,d))


def policies(rows):
    # Choose the dominating action in each column where one exists.
    opts=[(1,) if min(col)>=0 else (0,) if max(col)<=0 else (0,1)
          for col in zip(*rows)]
    for p in product(*opts):
        yield tuple(map(min,zip(*(gains(p,d) for d in rows))))


def solve(groups,weight):
    least=[0,0]
    best=[(0,0)]
    binary=[(0,0)]
    for date,p,rows in groups:
        factor=weight[date]
        def join(left,right):
            return frontier((u+factor*a,v+factor*b) for u,v in left for a,b in right)
        scores=[gains(p,d) for d in rows]
        for i in range(2):
            least[i]+=factor*min(v[i] for v in scores)
        best=join(best,frontier(scores))
        binary=join(binary,frontier(policies(rows)))
    norm=sum(weight[date]*len(p) for date,p,rows in groups)
    return tuple(F(v,norm) for v in (min(least),max(map(min,best)),max(map(min,binary))))


def main(folder,path):
    groups=[]
    cost=0
    for date,_,a,b,windows in reader['read'](Path(folder),path):
        n,ref=signs(a,b,windows)
        cost+=n
        if windows:
            assert ref==signs(b,a,windows)[1]
            assert ref==signs(tuple(100-x for x in a),tuple(x*3 for x in b),windows)[1]
            groups.append((date,tuple(1-s for i,s in windows),ref))
    assert cost==63
    counts=reader['COUNTS']
    scale=lcm(*counts.values())
    equal=solve(groups,{d:scale//n for d,n in counts.items()})
    pooled=solve(groups,{d:1 for d in counts})
    assert equal==(F(-2499,15950),F(-1589,15950),F(562,23925))
    assert pooled==(F(-8,29),F(-19,116),F(9,116))
    print('minimum',cost,'blocks with windows',len(groups),'swap and relabel checks passed')
    print('opening worst, opening best, binary optimum')
    print('equal',*equal)
    print('pooled',*pooled)


if __name__=='__main__':
    main(*sys.argv[1:])
