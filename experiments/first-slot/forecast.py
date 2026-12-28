"""Presence in the first occupied slot under arbitrary conditional dependence."""
from decimal import Decimal, ROUND_CEILING
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import numpy as np


def parent():
    f=Path(__file__).resolve().parent.parent/'after-overlap'/'score.py'
    if sha256(f.read_bytes()).hexdigest()!='fd3d285f5c71c84e951797786c40df54595b5f83b3fb886c01f75354d6808333':
        raise ValueError('Use the pinned T-1806 reader')
    spec=spec_from_file_location('parent',f)
    p=module_from_spec(spec)
    spec.loader.exec_module(p)
    p.censor(True)
    return p


P=parent()


def load(folder,pool=False):
    if sha256((Path(folder)/'retagged.csv').read_bytes()).hexdigest()!='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError('Check S19A revision')
    codas,_=P.read_s19a(Path(folder))
    P.mark_disputed(codas)
    s=P.Study([c for c in codas if c.tag in P.FIRST],one_clock=pool)
    assert len(s.dates)==13 and len(s.all)==846 and len(s.cases)==806
    if not pool:
        for cue,n,wins,expected in [(1,262,98,139.56),(0,544,323,348.24)]:
            group=[k for k in s.cases if k.cue==cue]
            assert len(group)==n and sum(k.y for k in group)==wins
            assert round(sum(k.p for k in group),2)==expected
    return s


def visible(k):
    if not k.cue:
        return True
    for c in k.home.between(k.t+P.MS10,k.t+1):
        if c.focal==0 and not P.is_copy(c,k.pair[0],k.t+1):
            return c.clicks[2]<=k.t+1
    raise ValueError('missing joiner')


def actual(k,h,half):
    """W, C, both, extra C after W in row order, missing-edge or unknown C."""
    start=k.t+1
    delta=k.next.t-start
    step=Decimal(str(h))
    offset=step/2 if half else 0
    j=((delta+offset)/step).to_integral_value(rounding=ROUND_CEILING)
    end=start+min(Decimal(15),j*step-offset)
    assert end>=k.next.t>end-step
    marks=k.home.between(k.next.t,end)
    roles={m.focal for m in marks}
    c=0 in roles
    w=1 in roles
    assert (c if k.y else w)
    return w,c,w and c,c and k.y==0,not c and (None in roles or end>k.home.t[-1])


def integrated(k,clock,cuts):
    """Cumulative hazards at slot boundaries. Extrapolate flat after age 30."""
    totals=np.zeros((2,len(cuts)))
    totals[1]=clock.newcomer*cuts
    grid=np.arange(121)/4
    for side,age,prev,recent in k.run:
        level=np.cumsum([0]+clock.curve(side,prev,recent)[:120])/4
        integral=np.interp(age+cuts,grid,level)
        totals[side]+=integral-integral[0]
    return np.maximum(0,np.diff(totals,axis=1))


def first(A,B,mode='min',conditional=True):
    """A and B hold integrated hazards of target and rival, respectively."""
    a,b=-np.expm1(-A),-np.expm1(-B)
    if mode=='min':
        r=np.maximum(0,1-a-b)
    elif mode=='max':
        r=1-np.maximum(a,b)
    else:
        assert mode=='ind'
        r=np.exp(-A-B)
    survival=np.cumprod(r,axis=1)
    result=a[:,0]+np.sum(a[:,1:]*survival[:,:-1],axis=1)
    if conditional:
        assert np.all(survival[:,-1]<1)
        result/=1-survival[:,-1]
    return result


def crossing(A,B,observed):
    def value(k):
        return first(A/k,B*k).sum()
    if value(1)<=observed:
        return 1.
    if value(16)>observed:
        return float('inf')
    lo,hi=1.,16.
    for _ in range(40):
        mid=(lo+hi)/2
        if value(mid)<=observed:
            hi=mid
        else:
            lo=mid
    return hi


def panel(study,name,h=.25,half=False,drop=None,date=None,three=False):
    cuts=np.r_[0.,np.arange(h/2 if half else h,15,h),15.]
    assert np.all(np.diff(cuts)>1e-10)
    results=[]
    for cue in [1,0]:
        rows=[k for k in study.all if k.cue==cue and k.date!=drop and
              (not date or date==k.date) and (not three or visible(k))]
        costs=np.array([integrated(k,study.clocks(k.date,drop) if drop else
                                   study.clocks(k.date),cuts) for k in rows])
        scored=np.array([k.y is not None for k in rows])
        cases=[k for k in rows if k.y is not None]
        if not cases:
            print(name,cue,'no support',len(rows))
            results.append(None)
            continue
        n=len(cases)
        nw,nc,both,extra,edge=map(int,np.sum([actual(k,h,half) for k in cases],axis=0))
        assert nc-extra==sum(k.y for k in cases) and nc+nw-both==n
        W,C=costs[scored].transpose(1,0,2)
        cval=[first(C,W,mode).sum() for mode in ('min','ind','max')]
        wval=[first(W,C,mode).sum() for mode in ('min','ind','max')]
        assert cval==sorted(cval) and wval==sorted(wval)
        raw=first(costs[:,1],costs[:,0],conditional=False).sum()
        top=nc+edge
        alltop=top+len(rows)-n
        factor=crossing(C,W,top) if h==.25 and not half else None
        print(name,cue,len(rows),n,nc-extra,nc,nw,both,extra,edge,
              *(f'{x:.6f}' for x in cval+wval+[cval[0]-top,raw]),alltop,
              f'{raw-alltop:.6f}',f'{factor:.8f}' if factor is not None else '-',flush=True)
        results.append(np.array([nc,top,cval[0],cval[0]-top])/n)
    return results


def run(folder):
    study=load(folder)
    print('panel joined anchors n C_first C W both C_after_W C_edge',
          'C_low C_ind C_high W_low W_ind W_high C_low_minus_stressed',
          'C_unconditional_low all_stressed gap factor')
    for step in (.25,.01,.05,.1,.5,1,2.5,5,15):
        panel(study,'step'+str(step),step)
    panel(study,'half',half=True)
    panel(study,'three',three=True)
    panel(load(folder,True),'pooled')
    daily=[panel(study,'day'+d,date=d) for d in study.dates]
    for d in study.dates:
        panel(study,'drop'+d,drop=d)
    for cue,vals in zip([1,0],zip(*daily)):
        active=[r for r in vals if r is not None]
        print('equal-date',cue,len(active),'C stressed lower gap',
              *(f'{x:.8f}' for x in np.mean(active,axis=0)))


if __name__=='__main__':
    run(sys.argv[1])
