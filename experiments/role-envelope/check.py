"""Finite paired role perturbations with all starts sharing each scene map."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations,product
from math import isfinite
from pathlib import Path
import csv
import sys
import numpy as np


def choose(rows,ticks,mode):
    seq=sorted(rows,key=lambda x:(x.start,x.line))
    if isinstance(mode,str):
        if mode=="last":
            seq=seq[::-1]
        pairs=[(a.line,b.line) for a,b in zip(seq[::2],seq[1::2]) if a.role!=b.role]
        return pairs,len(pairs)
    candidates=[]
    for j,a in enumerate(seq):
        x=ticks[a.line]
        if not x:
            continue
        for b in seq[j+1:]:
            if b.start>max(a.start+.25,x[-1]+mode):
                break
            y=ticks[b.line]
            if a.role==b.role or not y:
                continue
            gap=min(abs(t-s) for t in x for s in y)
            echo=(len(x)==len(y) and b.start-a.start<=.25 and
                  max(abs((t-a.start)-(s-b.start)) for t,s in zip(x,y))<=.002)
            if gap<=mode or echo:
                candidates.append((gap,*sorted((a.line,b.line))))
    used=set()
    result=[]
    for _,a,b in sorted(candidates):
        if a not in used and b not in used:
            used.update((a,b))
            result.append((a,b))
    return result,len(candidates)


def sweep(scene,pairs,base,counts,K,*,per_map=False):
    # Track the last ten completions per role in parallel for every map.
    allrows=sorted(scene,key=lambda t:(t.end,t.start,t.line))
    m=1<<len(pairs)
    ids=np.arange(m)
    labels={s:j for j,s in enumerate(sorted({e.label for e in scene}))}
    roles=sorted({e.role for e in scene})
    lookup={e.line:e.role for e in scene}
    altered={}
    for j,(a,b) in enumerate(pairs):
        change=(ids>>j)&1
        for u,v in [(a,b),(b,a)]:
            altered[u]=np.where(change,lookup[v],lookup[u])
    times=np.array([e.end for e in allrows]+[-np.inf])
    types=np.array([labels[e.label] for e in allrows]+[-1])
    recent={r:np.full((m,10),-1,dtype=np.int32) for r in roles}
    total=np.zeros(m)
    stats=np.zeros(6)
    cur=0
    for e in sorted(scene,key=lambda v:v.start):
        if e.line not in base or e.line in altered:
            continue
        while cur<len(allrows) and allrows[cur].end<e.start:
            row=allrows[cur]
            if row.line in altered:
                for r in np.unique(altered[row.line]):
                    hit=altered[row.line]==r
                    buf=recent[r]
                    buf[hit,:-1]=buf[hit,1:]
                    buf[hit,-1]=cur
            else:
                buf=recent[row.role]
                buf[:,:-1]=buf[:,1:]
                buf[:,-1]=cur
            cur+=1
        own=recent[e.role]
        if np.any(own[:,-1]<0):
            continue
        best=np.full(m,-np.inf)
        other=np.full_like(own,-1)
        for r in roles:
            if r==e.role:
                continue
            opts=recent[r]
            t=times[opts[:,-1]]
            hit=(opts[:,0]>=0)&(t>best)
            other[hit]=opts[hit]
            best[hit]=t[hit]
        if not np.isfinite(best).all():
            continue
        n=(own>=0).sum(1)
        y=labels[e.label]
        w=np.where(e.start-times[own[:,-1]]<=5,1.,.25)
        extra=w*(2+(e.start-best<=2))
        p=(4*(1+counts[e.label])/(K+counts.total())+(types[own]==y).sum(1)
           +extra*(types[own[:,-1]]==y))/(4+n+extra)
        v=np.log2(.9+.01*(types[other]==y).sum(1)/p)
        assert abs(v[0]-base[e.line])<1e-10
        total+=v
        stats+=[1,v[0],v.min(),v.max(),int(v.min()>0),int(v.max()<0)]
    if per_map:
        return int(stats[0]),total
    return np.r_[stats,total.min(),total.max()]


def analysis(events,ticks,panel,mode,parent,K):
    scenes=defaultdict(list)
    for e in events:
        scenes[e.day,e.tag,e.scene].append(e)
    byday=defaultdict(lambda:np.zeros(8))
    ctrl=Counter()
    for (day,tag,name),scene in scenes.items():
        cases=[a for a in panel if (a.row.tag,a.row.scene)==(tag,name)]
        if not cases:
            continue
        counts=Counter(a.row.label for a in panel if a.row.day!=day)
        base={a.row.line:parent["gains"](a,counts,K)[1] for a in cases}
        pairs,options=choose(scene,ticks,mode)
        ctrl.update(candidates=options,reused=options-len(pairs),pairs=min(12,len(pairs)),
                    capped=max(0,len(pairs)-12),maps=2**min(12,len(pairs)))
        res=sweep(scene,pairs[:12],base,counts,K)
        assert res[2]<=res[6]+1e-8 and res[7]<=res[3]+1e-8
        byday[day]+=res
        if len({e.role for e in scene})==2:
            a,b=sorted({e.role for e in scene})
            rev=[e._replace(role=a+b-e.role) for e in scene]
            assert all(abs(parent["gains"](c,counts,K)[1]-base[c.row.line])<1e-10
                       for c in parent["cases"](rev))
    print(mode,dict(ctrl))
    vals=[]
    for day,v in sorted(byday.items()):
        n=v[0]
        if n==0:
            print(day,"empty")
            continue
        score=v[[1,6,7,2,3]]/n
        vals.append(score)
        print(day,int(n),*(f"{x:+.6f}" for x in score),int(v[4]),int(v[5]))
    t=sum(byday.values())
    print("kept removed positive negative",int(t[0]),len(panel)-int(t[0]),int(t[4]),int(t[5]))
    if len(vals)>1:
        print("equal",*(f"{x:+.6f}" for x in np.mean(vals,axis=0)))
        omit=np.array([np.delete(vals,i,axis=0).mean(0) for i in range(len(vals))])
        print("omit range",f"{omit[:,1].min():+.6f}",f"{omit[:,2].max():+.6f}")


def prepare(table,pairs,code):
    raw=code.read_bytes().replace(b"\r\n",b"\n")
    if sha256(raw).hexdigest()!="27df0383dd15160d1f19d6fe869823ea0448a6a9e7bf7095df989f712a72820e":
        raise ValueError("review the parent")
    parent={"__name__":"partner"}
    exec(compile(raw,"parent.py","exec"),parent)
    allrows,exclude=parent["data"](table,pairs)
    events=[e for e in allrows if e.day not in exclude]
    panel=parent["cases"](events)
    assert len(panel)==1284
    ticks={}
    with table.open(encoding="utf-8-sig",newline="") as f:
        source=list(csv.DictReader(f))
    for e in events:
        row=source[e.line-2]
        try:
            ici=[float(row["ICI"+str(i)]) for i in range(1,int(row["nClicks"]))]
            assert all(isfinite(v) and v>0 for v in ici)
            ticks[e.line]=[e.start]+list(e.start+np.cumsum(ici))
        except (ValueError,KeyError,AssertionError):
            ticks[e.line]=[]
    print("histories without complete ticks",sum(not x for x in ticks.values()))
    return events,ticks,panel,parent,len({e.label for e in allrows})


def main(table,pairs,code):
    events,ticks,panel,parent,K=prepare(table,pairs,code)
    for mode in (.001,.002,.005,"first","last"):
        analysis(events,ticks,panel,mode,parent,K)
    s=[[.3,-.4],[-.2,.1,.5]]
    assert min(map(sum,product(*s)))==sum(map(min,s))
    assert max(map(sum,product(*s)))==sum(map(max,s))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
