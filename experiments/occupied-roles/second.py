"""Integer times, alternate rate builder and linear programming, primary panels."""
from hashlib import sha256
from math import exp, expm1, log
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import brentq, linprog
from scipy.sparse import csr_matrix


def records(directory,source):
    if sha256(Path(source).read_bytes()).hexdigest()!='ec6594f13b2d6b3a4b1e33322280d6ef9c60e5cf1fe85e92c904e2a9b9522f7b':
        raise ValueError('Use pinned check.py')
    v=runpy.run_path(str(source))
    tick=v['T']
    groups=v['marks'](Path(directory))[1]
    index={r[1]:(r[0]+tick,sorted(group)) for group in groups.values() for r in group}
    training,cases=v['choices'](Path(directory))
    clocks={t:v['train'](t,training,cases) for t in v['VIEWS']}
    for tag,line,cue,active,wait,y,_ in cases:
        if y is None:
            continue
        t0,rows=index[line]
        after=[(t,who) for t,_,who,*_ in rows if t0<t<=t0+15*tick]
        bucket=(4*(after[0][0]-t0)-1)//tick
        limit=t0+(bucket+1)*tick//4
        sides={int(who!=1) for t,who in after if t<=limit}
        assert y in sides
        point=np.array([int(i in sides) for i in (0,1)])
        high=np.ones(2,dtype=int) if rows[-1][0]<limit else point
        t,rates,_=v['curves'](active,clocks[tag])
        span=np.maximum(0,np.minimum((bucket+1)/4,t[1:])-np.maximum(bucket/4,t[:-1]))
        assert abs(span.sum()-.25)<1e-10
        yield cue,point,high,span@rates,rates[span>0]


def patch(a,b,kind):
    if min(a,b)==0:
        return [(float(a>0),float(b>0))]
    if kind=='separate':
        return [(1,0),(0,1),(1,1)]
    if kind=='fixed':
        w,c=1-exp(-a),1-exp(-b)
        return [(w/x,c/x) for x in [max(w,c),min(1.,w+c)]]
    assert kind=='shared'
    # Solve for the scale, avoiding the primary rate-ratio root.
    cut=brentq(lambda x:exp(-a*x)+exp(-b*x)-1,0,2/min(a,b),xtol=1e-13)
    return [(1,1),(a/(a+b),b/(a+b)),(a/max(a,b),b/max(a,b)),
            (-expm1(-a*cut),-expm1(-b*cut))]


def distance(sets,lo,hi):
    # Each case has its own convex weights. Only the final two totals couple cases.
    ix=np.repeat(np.arange(len(sets)),[len(v) for v in sets])
    xy=np.asarray([p for items in sets for p in items]).T
    obj=np.zeros(len(ix)+1)
    obj[-1]=1
    constraints=csr_matrix((np.ones(len(ix)),(ix,np.arange(len(ix)))),
                           shape=(len(sets),len(ix)+1))
    cap=np.column_stack([np.vstack([xy,-xy]),-np.ones(4)])
    limit=np.concatenate([hi,-np.asarray(lo)])
    fit=linprog(obj,A_ub=cap,b_ub=limit,A_eq=constraints,b_eq=np.ones(len(sets)),
                method='highs',options={'primal_feasibility_tolerance':1e-9,
                                        'dual_feasibility_tolerance':1e-9})
    assert fit.success and min(fit.x)>=-1e-8
    assert max(abs(constraints@fit.x-1))<1e-7 and max(cap@fit.x-limit)<1e-7
    return fit.fun


def run(folder,source,baseline):
    data=list(records(folder,source))
    assert len(data)==806
    rows=[line.split() for line in Path(baseline).read_text().splitlines() if line.startswith('step0.25 ')]
    assert len(rows)==8
    for row in rows:
        cue,kind=int(row[1]),row[2]
        group=[r for r in data if r[0]==cue]
        lo,hi=[np.sum([r[i] for r in group],axis=0) for i in (1,2)]
        assert len(group)==int(row[3]) and np.all(np.r_[lo,hi]==np.array(row[7:11],float))
        if kind=='variable':
            # Keep every constant-rate piece instead of reducing to extremes.
            sets=[([p for w,c in parts if w+c>0 for p in patch(w,c,'shared')]
                   + patch(*tot,'shared')) for _,_,_,tot,parts in group]
        else:
            sets=[patch(*tot,kind) for _,_,_,tot,_ in group]
        raw=distance(sets,lo,lo)
        edge=distance(sets,lo,hi)
        assert max(abs(raw-float(row[11])),abs(edge-float(row[12])))<1e-5
        print(cue,kind,len(group),*lo,*hi,f'{raw:.6f}',f'{edge:.6f}')


if __name__=='__main__':
    run(*sys.argv[1:])
