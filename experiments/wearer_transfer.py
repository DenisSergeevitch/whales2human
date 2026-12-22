"""T-945. Are the acceleration gains specific to future motion on new wearers?"""
from collections import Counter
from math import sin, cos, log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from wearer_transfer_windows import SEC, ALT, OMITTED, TAGS, cases



def div(a,b):
    return a/b if b else 0.


def geometry(v):
    change=np.diff(v,axis=0)
    steps=np.linalg.norm(change,axis=1)
    path=steps.sum()
    reach=np.linalg.norm(v[1:]-v[0],axis=1)
    area=np.linalg.norm(np.cross(change[:-1],change[1:]),axis=1)
    return [div(reach.max(),path),1-div(reach[-1],path),
            div(area.sum(),steps[:-1]@steps[1:]),
            np.mean(reach[30:]<=np.median(reach[:30]))],np.log1p(path),np.log1p(steps.max())



def inputs(p,a,raw,vectors,past):
    pa,aa=sum(p.gaps[:3]),sum(a.gaps[:3])
    base=[log((a.start-p.start)/SEC),log(pa/SEC),log(aa/SEC)]
    s=0 if past else 60
    motion=raw[:,s:s+61].copy()
    motion[1:]=np.degrees(np.unwrap(motion[1:],axis=1))
    for i,z in enumerate(motion):
        angle=raw[i,s+60]
        level=[sin(angle),cos(angle)] if i==3 else [np.degrees(angle) if i else angle]
        base.extend(level+[z[-1]-z[0],abs(np.diff(z)).sum()])
    before,path,peak=geometry(vectors[s:s+61])
    after=geometry(vectors[60:121] if past else vectors[121:])[0]
    gaps=[log(g/SEC) for g in a.gaps[:3]]
    x=base+[path,peak]+before+[log(p.gaps[0]/SEC)]+sorted(gaps)+[base[2]**2]
    return x,gaps,after[0]


def fit(x,y,train,test):
    sd=x[train].std(0)
    sd[sd<1e-12]=1
    z=(x-x[train].mean(0))/sd
    d=z[train]
    center=y[train].mean()
    beta=np.linalg.solve(d.T@d+10*np.eye(len(sd)),d.T@(y[train]-center))
    return center+z[test]@beta,beta[-1]/sd[-1],beta[-1]


def compare(data,view,group,first,past,verbose):
    dates,tags,p,a,ids,x,gaps,y=map(np.asarray,zip(*data))
    counts=Counter(tags)
    scope=np.isin(tags,group)&np.array([counts[tag]>=2 for tag in tags])
    label=("first" if first else "all","before" if past else "after",view)
    full=np.c_[x,gaps[:,0]]
    scores=[]
    misses=[]
    for d in sorted(set(dates[scope])):
        test=scope & (dates==d)
        old=np.isin(tags,TAGS) & (dates!=d)
        train=old & ~np.isin(ids,ids[test])
        assert set(ids[test]).isdisjoint(ids[train])
        initial=fit(x,y,old,test)[0]
        prior=fit(full,y,old,test)[0]
        history=fit(x,y,train,test)[0]
        pred,effect,slope=fit(full,y,train,test)
        order=pred+effect*(gaps[test].mean(1)-gaps[test,0])
        median=np.median(y[train])
        donor=[]
        for j,i in enumerate(np.flatnonzero(test)):
            replacements=test & (tags==tags[i]) & (a!=a[i])
            assert replacements.any()
            delta=gaps[replacements,0]-gaps[i,0]
            donor.append(abs(pred[j]+effect*delta-y[i]).mean())
            misses.append((abs(pred[j]-y[i])-abs(history[j]-y[i]),d,tags[i],p[i],a[i],
                           y[i],pred[j],history[j],order[j],median))
        loss=abs(np.c_[initial,prior,history,pred,order,np.full(sum(test),median)]-y[test,None])
        score=[*loss.mean(0),np.mean(donor),slope]
        scores.append(score)
        if verbose:
            print("date",*label,d,sum(test),sum(old),sum(train),
                  ",".join(map(str,sorted(set(ids[test])))),*np.round(score,10))
    return label,np.array(scores),sum(scope),len(set(p[scope])),len(set(ids[scope])),max(misses)


def evaluate(rows,first,verbose=False):
    seen=set()
    keep=[]
    for t in rows:
        if first and t[2].row in seen:
            continue
        seen.add(t[2].row)
        keep.append(t)
    for past in (False,True):
        data=[(day,tag,p.row,a.row,p.identity,*inputs(p,a,r,v,past)) for day,tag,p,a,r,v in keep]
        for name,group in (("original",TAGS),("alternate",ALT),("omitted",OMITTED)):
            yield compare(data,name,group,first,past,verbose)


def describe(label,scores,n,previous,ids,worst):
    days=len(scores)
    print("mean",*label,n,days,previous,ids,*np.round(scores.mean(0),10))
    print("worst",*label,*worst)
    gains=scores[:,[2,4,5,6]]-scores[:,[3]]
    omission=(gains.sum(0)-gains)/(days-1)
    boot=np.random.default_rng(43916).integers(0,days,(9999,days))
    lo,hi=np.quantile(gains[boot].mean(1),[.025,.975],axis=0)
    for j,kind in enumerate(("history","order","median","substitution")):
        print("gain",*label,kind,*np.round([gains[:,j].mean(),lo[j],hi[j],
              min(omission[:,j]),max(omission[:,j])],10),sum(gains[:,j]>0))


if __name__=="__main__":
    rows=list(cases(*sys.argv[1:]))
    for first in (False,True):
        for part in evaluate(rows,first,True):
            describe(*part)
