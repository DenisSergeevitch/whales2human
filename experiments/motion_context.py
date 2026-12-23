"""T-921. Four fixed acceleration forecasts on original and alternate tags."""
from collections import Counter, defaultdict
from math import sin, cos, log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion_context_windows import SEC, ALT, cases

KEYS = ("radius","return","cross","revisit")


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
    u,v,w=a.gaps[:3]
    cues=[log(u/SEC),-abs(log(aa/pa)),log(w/v),-abs(log(w/u))]
    return base+[path,peak]+before,extra,cues,after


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
    for day,tag,p,a,raw,v in rows:
        if first and p.row in seen:
            continue
        seen.add(p.row)
        yield (day,tag,p.row,a.row,*inputs(p,a,raw,v))


def evaluate(rows,first):
    data=list(panel(rows,first))
    dates,tags,p,a,base,extra,cues,targets=map(np.asarray,zip(*data))
    alt=np.isin(tags,ALT)
    counts=Counter(tags)
    repeat=np.array([counts[tag]>1 for tag in tags])
    print("anchors",len(data),"original",sum(~alt),"alternate",sum(alt),
          "singleton tags",sorted(tag for tag,n in counts.items() if n==1))
    for g,key in enumerate(KEYS):
        x=np.c_[base,extra] if g==0 else base
        full=np.c_[x,cues[:,g]]
        y=targets[:,g]
        for mode in ("original","alternate"):
            scope=repeat & (alt==(mode=="alternate"))
            label=("first" if first else "all",mode,key)
            score=[]
            misses=[]
            swaps=0
            for d in sorted(set(dates[scope])):
                train=~alt & (dates!=d)
                test=scope & (dates==d)
                b=fit(x,y,train,test)[0]
                pred,slope,z=fit(full,y,train,test)
                median=np.median(y[train])
                target=y[test]
                substitute=pred[:,None]+slope*(z[None,:]-z[:,None])
                same=tags[test,None]==tags[test][None,:]
                np.fill_diagonal(same,False)
                swaps+=same.sum()
                donor=(abs(substitute-target[:,None])*same).sum(1)/same.sum(1)
                loss=np.c_[abs(pred-target),abs(b-target),abs(median-target),donor]
                score.append([*loss.mean(0),slope])
                print("date",*label,d,sum(test),*np.round(score[-1],10))
                for j,i in enumerate(np.flatnonzero(test)):
                    misses.append((loss[j,0]-loss[j,1],d,tags[i],p[i],a[i],
                                   y[i],pred[j],b[j],donor[j]))
            yield label,np.array(score),sum(scope),len(set(p[scope])),swaps,max(misses)


def describe(label,scores,n,previous,swaps,worst):
    days=len(scores)
    print("mean",*label,n,days,previous,swaps,*np.round(scores.mean(0),10))
    print("worst",*label,*worst)
    gains=scores[:,1:4]-scores[:,:1]
    omission=(gains.sum(0)-gains)/(days-1)
    boot=np.random.default_rng(41916).integers(0,days,(9999,days))
    lo,hi=np.quantile(gains[boot].mean(1),[.025,.975],axis=0)
    for j,kind in enumerate(("history","median","donor")):
        print("gain",*label,kind,*np.round([gains[:,j].mean(),lo[j],hi[j],
              min(omission[:,j]),max(omission[:,j])],10),sum(gains[:,j]>0))


if __name__=="__main__":
    rows=list(cases(*sys.argv[1:]))
    for first in (False,True):
        for part in evaluate(rows,first):
            describe(*part)
