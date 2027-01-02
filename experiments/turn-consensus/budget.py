"""Best achievable advantage after paying for arbitrary changes on both views."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from math import lcm
from pathlib import Path
import runpy
import sys

lib=runpy.run_path(str(Path(__file__).with_name('consensus.py')))
blocks,issues,renamings,chunks,repair,raw = [lib[k] for k in (
    'blocks','issues','renamings','chunks','repair','raw')]
CAP=32


def prune(s):
    """Each key is (cost, gain over V, gain over U). Values are witnesses."""
    kept={}
    # At each first gain the largest second gain encountered at no higher cost.
    hi={}
    for c,x,y in sorted(s,key=lambda k:(k[0],-k[1],-k[2])):
        if any(u>=x and v>=y for u,v in hi.items()):
            continue
        kept[c,x,y]=s[c,x,y]
        hi={u:v for u,v in hi.items() if u>x or v>y}
        hi[x]=y
    return kept


def convolve(a,b,cap):
    out={}
    for (c,x,y),p in a.items():
        for (d,u,v),q in b.items():
            if c+d<=cap:
                out.setdefault((c+d,x+u,y+v),p+q)
    return prune(out)


def normalize(rows):
    """Only the equality pattern of the two labels in the run matters."""
    ids={}
    return tuple(tuple(ids.setdefault(j,len(ids)) for j in pair) for pair in rows)


def rescore(rows,z,signs):
    cost=sum((x!=a)+(x!=b) for (a,b),x in zip(rows,z,strict=True))
    return (cost,)+raw(z,signs)[:2]


@lru_cache(None)
def run(rows,pattern):
    signs=dict(pattern)
    labels=range(4+max(max(p) for p in rows))
    states={(None,None):{(0,0,0):()}}
    for i,(a,b) in enumerate(rows):
        out=defaultdict(dict)
        s=signs.get(i,0)
        for (u,v),prior in states.items():
            for w in labels:
                inc=(w!=a)+(w!=b)
                k=(u==w)-(v==w)
                gx=k if s>0 else 0
                gy=-k if s<0 else 0
                cell=out[v,w]
                for (c,x,y),seq in prior.items():
                    cell.setdefault((c+inc,x+gx,y+gy),seq+(w,))
        states={k:prune(v) for k,v in out.items()}
    frontier=prune({k:s for cell in states.values() for k,s in cell.items()})
    for key,path in frontier.items():
        assert rescore(rows,path,signs)==key
    return {key:(path,) for key,path in frontier.items()}


def block(a,b,signs):
    """Collapse renamings only when all runs have identical local problems."""
    L,R=tuple(sorted(set(a))),tuple(sorted(set(b)))
    x,y=tuple(map(L.index,a)),tuple(map(R.index,b))
    runs=list(chunks(signs))
    used={i for run in runs for i in range(run[0]-2,run[-1]+1)}
    rest=set(range(len(a)))-used
    types={}
    for m in renamings(L,R,False):
        paired=tuple(zip(x,(m[j] for j in y)))
        shapes=tuple(normalize(paired[t[0]-2:t[-1]+1]) for t in runs)
        outside=sum(paired[j][0]!=paired[j][1] for j in rest)
        if shapes not in types or types[shapes][0]>outside:
            types[shapes]=(outside,m)
    out={}
    for shapes,(outside,m) in types.items():
        f={(outside,0,0):()}
        for rows,t in zip(shapes,runs):
            pattern=tuple((i-t[0]+2,signs[i]) for i in t)
            f=convolve(f,run(rows,pattern),2*len(a))
        for (cost,u,v),paths in f.items():
            # Reconstruct the entire scored history. Codes outside a
            # run's local alphabet can always use fresh global names.
            paired=tuple(zip(x,(m[j] for j in y)))
            seq=list(x)
            for t,path in zip(runs,paths):
                names=list(dict.fromkeys(j for pair in paired[t[0]-2:t[-1]+1] for j in pair))
                names.extend(range(len(L)+len(R),len(L)+len(R)+3))
                seq[t[0]-2:t[-1]+1]=[names[i] for i in path]
            assert rescore(paired,seq,signs)==(cost,u,v)
            out.setdefault((cost,u,v),(m,tuple(seq)))
    return prune(out)


def hierarchy(pop):
    dates={}
    for key,links,a,b,windows in pop:
        d=key[0][:5]
        s=issues(windows)
        c,choices=repair(a,b)
        all_points=block(a,b,s)
        assert min(k for k,x,y in all_points)==c
        free={(x,y) for k,x,y in all_points if k==c}
        assert free==set(lib['frontier'](lib['joint'](choices,s)))
        price={(k-c,x,y):((links[0][0],k-c,x,y),) for k,x,y in all_points}
        n,base,saved=dates.get(d,(0,0,{(0,0,0):()}))
        dates[d]=n+len(s),base+c,convolve(saved,price,CAP)
    return dates


def measure(dates,equal,cap=CAP):
    scale=lcm(*(n for n,_,_ in dates.values())) if equal else 1
    denom=scale*len(dates) if equal else sum(n for n,_,_ in dates.values())
    acc={(0,0,0):()}
    weights={}
    for d,(n,base,points) in dates.items():
        weight=scale//n if equal else 1
        part={(k,x*weight,y*weight):seq for (k,x,y),seq in points.items()}
        for seq in part.values():
            for idx,_,_,_ in seq:
                weights[idx]=weight
        acc=convolve(acc,part,cap)
    previous=None
    curve=[]
    for budget in range(cap+1):
        k,x,y=max((p for p in acc if p[0]<=budget),
                  key=lambda p:(min(p[1:]),-p[0],p[1],p[2]))
        seq=acc[k,x,y]
        assert sum(c for i,c,u,v in seq)==k
        assert sum(u*weights[i] for i,c,u,v in seq)==x
        assert sum(v*weights[i] for i,c,u,v in seq)==y
        value=F(min(x,y),denom)
        assert previous is None or value>=previous
        curve.append((value,seq,F(x,denom),F(y,denom)))
        previous=value
    return curve


def report(folder):
    full=hierarchy(blocks(folder))
    for dates in (full,{d:v for d,v in full.items() if v[0]>1}):
        for equal in (True,False):
            print('dates',len(dates),'equal',int(equal),'base',sum(v[1] for v in dates.values()))
            curve=measure(dates,equal)
            print('best with 0 to 32 extra',*[v for v,_,_,_ in curve])
            for name,test in [('zero',lambda x:x>=0),('positive',lambda x:x>0),
                              ('five_points',lambda x:x>=F(1,20))]:
                for k,(v,seq,x,y) in enumerate(curve):
                    if not test(v):
                        continue
                    print(name,k,'gains',x,y,'paid blocks (first A line, extra, gV, gU)',
                          *(p for p in seq if p[1]))
                    print('all nonzero contributions',*(p for p in seq if p[2] or p[3]))
                    break
                else:
                    print(name,'>32')


if __name__=='__main__':
    report(Path(sys.argv[1]))
