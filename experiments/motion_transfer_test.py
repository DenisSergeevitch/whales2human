"""T-936. Gap position and future acceleration on three held-date panels."""
from collections import Counter
from math import sin, cos, log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion_transfer_test_windows import SEC, ALT, OMITTED, TAGS, cases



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


def inputs(p,a,raw,vectors):
    pa,aa=sum(p.gaps[:3]),sum(a.gaps[:3])
    base=[log((a.start-p.start)/SEC),log(pa/SEC),log(aa/SEC)]
    motion=raw[:,:121].copy()
    motion[1:]=np.degrees(np.unwrap(motion[1:],axis=1))
    for i,z in enumerate(motion[:,60:121]):
        angle=raw[i,120]
        level=[sin(angle),cos(angle)] if i==3 else [np.degrees(angle) if i else angle]
        base.extend(level+[z[-1]-z[0],abs(np.diff(z)).sum()])
    before,path,peak=geometry(vectors[60:121])
    after=geometry(vectors[121:])[0]
    extra=[log(p.gaps[0]/SEC),log(sum(a.gaps[1:3])/SEC)]
    gaps=[log(g/SEC) for g in a.gaps[:3]]
    span,tail=base[2],extra[-1]
    assert abs(log(np.exp(span)-np.exp(tail))-gaps[0])<1e-10
    return base+[path,peak]+before,extra,gaps,after[0]


def fit(x,y,train,test):
    sd=x[train].std(0)
    sd[sd<1e-12]=1
    z=(x-x[train].mean(0))/sd
    d=z[train]
    center=y[train].mean()
    beta=np.linalg.solve(d.T@d+10*np.eye(len(sd)),d.T@(y[train]-center))
    return center+z[test]@beta,beta[-1]


def panel(rows,first):
    seen=set()
    for day,tag,p,a,raw,v in rows:
        if first and p.row in seen:
            continue
        seen.add(p.row)
        yield (day,tag,p.row,a.row,*inputs(p,a,raw,v))


def evaluate(rows,first,linear):
    data=list(panel(rows,first))
    dates,tags,p,a,base,extra,cues,y=map(np.asarray,zip(*data))
    origins=np.isin(tags,TAGS)
    counts=Counter(tags)
    repeat=np.array([counts[tag]>1 for tag in tags])
    old=np.c_[base,extra]
    x=np.c_[base,extra[:,0],np.sort(cues,axis=1),base[:,2]**2]
    controls=[old,np.c_[old,cues[:,0]],x]+[np.c_[x,u] for u in cues.T]
    for mode,group in (("original",TAGS),("alternate",ALT),("omitted",OMITTED)):
        if linear and mode!="omitted":
            continue
        scope=repeat & np.isin(tags,group)
        label=("linear" if linear else "nearest","first" if first else "all",mode)
        score=[]
        misses=[]
        for d in sorted(set(dates[scope])):
            train=origins & (dates!=d)
            test=scope & (dates==d)
            fitted=[fit(model,y,train,test) for model in controls]
            preds=[r[0] for r in fitted]
            preds.append(np.mean(preds[-3:],axis=0))
            loss=abs(np.column_stack(preds)-y[test,None])
            score.append([*loss.mean(0),fitted[3][1]])
            print("date",*label,d,sum(test),*np.round(score[-1],10))
            for j,i in enumerate(np.flatnonzero(test)):
                misses.append((loss[j,3]-loss[j,2],d,tags[i],p[i],a[i],
                               y[i],preds[3][j],preds[2][j]))
        yield label,np.array(score),sum(scope),len(set(p[scope])),max(misses)


def describe(label,scores,n,previous,worst):
    days=len(scores)
    print("mean",*label,n,days,previous,*np.round(scores.mean(0),10))
    print("worst",*label,*worst)
    gains=scores[:,[2,4,5,6,0]]-scores[:,[3,3,3,3,1]]
    omission=(gains.sum(0)-gains)/(days-1)
    boot=np.random.default_rng(42916).integers(0,days,(9999,days))
    lo,hi=np.quantile(gains[boot].mean(1),[.025,.975],axis=0)
    for j,kind in enumerate(("history","second","third","ensemble","T-921")):
        print("gain",*label,kind,*np.round([gains[:,j].mean(),lo[j],hi[j],
              min(omission[:,j]),max(omission[:,j])],10),sum(gains[:,j]>0))


def datasets(*args):
    rows=list(cases(*args))
    prior={p.identity for _,k,p,*_ in rows if k in TAGS}
    print("training wearer IDs",sorted(prior))
    print("omitted wearer IDs",sorted({p.identity for _,k,p,*_ in rows if k in OMITTED}))
    yield rows,False
    yield [r for r in rows if r[1]!="134a"]+list(cases(*args,linear=True)),True


if __name__=="__main__":
    for rows,linear in datasets(*sys.argv[1:]):
        for first in (False,True):
            for part in evaluate(rows,first,linear):
                describe(*part)
