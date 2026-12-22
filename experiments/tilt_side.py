"""T-940. Does agreement in rhythm forecast tilt-pressure agreement?"""
from collections import Counter
from math import sin, cos, log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from tilt_side_windows import SEC, ALT, OMITTED, TAGS, cases


def target(z):
    depth=abs(np.diff(z[0,::10]))
    tilt=abs(np.sin(z[1,1:]).reshape(6,10).mean(1))
    fraction=(np.diff(depth)*np.diff(tilt)>0).mean()
    return depth.mean(),tilt.mean(),fraction


def inputs(p,a,raw):
    base=[log((a.start-p.start)/SEC),log(sum(p.gaps[:3])/SEC),log(sum(a.gaps[:3])/SEC)]
    moved=raw[:,:121].copy()
    moved[1:]=np.degrees(np.unwrap(moved[1:],axis=1))
    for i,z in enumerate(moved[:,60:]):
        t=raw[i,120]
        level=[sin(t),cos(t)] if i==3 else [np.degrees(t) if i else t]
        base.extend(level+[z[-1]-z[0],abs(np.diff(z)).sum()])
    u,v,w=(log(x/SEC) for x in a.gaps[:3])
    U,V,W=(log(x/SEC) for x in p.gaps[:3])
    ratios=[w-u,W-U]
    cue=-abs(ratios[0]-ratios[1])
    return base+list(target(raw[:,60:121])),ratios,cue,target(raw[:,121:])[-1]


def fit(x,y,train,test):
    sd=x[train].std(0)
    sd[sd<1e-12]=1
    z=(x-x[train].mean(0))/sd
    d=z[train]
    center=y[train].mean()
    beta=np.linalg.solve(d.T@d+10*np.eye(len(sd)),d.T@(y[train]-center))
    return center+z[test]@beta,beta[-1],z[test,-1]


def panel(rows,first):
    seen=set()
    for day,tag,p,a,raw in rows:
        if first and p.row in seen:
            continue
        seen.add(p.row)
        yield (day,tag,p.row,a.row,*inputs(p,a,raw))


def evaluate(rows,first,linear):
    dates,tags,p,a,x,ratios,cue,y=map(np.asarray,zip(*panel(rows,first)))
    origins=np.isin(tags,TAGS)
    counts=Counter(tags)
    repeat=np.array([counts[tag]>1 for tag in tags])
    for mode,group in (("original",TAGS),("alternate",ALT),("omitted",OMITTED)):
        if linear and mode!="omitted":
            continue
        scope=repeat & np.isin(tags,group)
        label=("linear" if linear else "nearest","first" if first else "all",mode)
        score=[]
        misses=[]
        swaps=0
        for d in sorted(set(dates[scope])):
            train=origins & (dates!=d)
            test=scope & (dates==d)
            b=fit(x,y,train,test)[0]
            pred,slope,z=fit(np.c_[x,cue],y,train,test)
            both=fit(np.c_[x,ratios],y,train,test)[0]
            full,added,_=fit(np.c_[x,ratios,cue],y,train,test)
            median=np.median(y[train])
            t=y[test]
            substitute=pred[:,None]+slope*(z[None,:]-z[:,None])
            same=tags[test,None]==tags[test][None,:]
            np.fill_diagonal(same,False)
            swaps+=same.sum()
            donor=(abs(substitute-t[:,None])*same).sum(1)/same.sum(1)
            loss=np.c_[abs(b-t),abs(pred-t),abs(median-t),donor,abs(both-t),abs(full-t)]
            score.append([*loss.mean(0),slope,added])
            print("date",*label,d,sum(test),*np.round(score[-1],10))
            for j,i in enumerate(np.flatnonzero(test)):
                misses.append((loss[j,1]-loss[j,0],d,tags[i],p[i],a[i],
                               y[i],pred[j],b[j],both[j],full[j]))
        yield label,np.array(score),sum(scope),len(set(p[scope])),swaps,max(misses)


def describe(label,scores,n,previous,swaps,worst):
    days=len(scores)
    print("mean",*label,n,days,previous,swaps,*np.round(scores.mean(0),10))
    print("worst",*label,*worst)
    gains=scores[:,[0,2,3,4,4]]-scores[:,[1,1,1,1,5]]
    omission=(gains.sum(0)-gains)/(days-1)
    boot=np.random.default_rng(42937).integers(0,days,(9999,days))
    lo,hi=np.quantile(gains[boot].mean(1),[.025,.975],axis=0)
    for j,kind in enumerate(("history","median","donor","separate","conditional")):
        print("gain",*label,kind,*np.round([gains[:,j].mean(),lo[j],hi[j],
              min(omission[:,j]),max(omission[:,j])],10),sum(gains[:,j]>0))


def datasets(*args):
    rows=list(cases(*args))
    yield rows,False
    yield [r for r in rows if r[1]!="134a"]+list(cases(*args,linear=True)),True


if __name__=="__main__":
    for rows,linear in datasets(*sys.argv[1:]):
        for first in (False,True):
            for part in evaluate(rows,first,linear):
                describe(*part)
