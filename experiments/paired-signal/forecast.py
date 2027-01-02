"""Event-conditioned paired forecast. Python 3.12 and NumPy, offline."""
from pathlib import Path
from collections import Counter
import bisect
import json
import math
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import gate
import source as src

MIN=60000
TAG=['199','182','186','241','244','254','259']
MUTATIONS=['primary','early20','late20','guard40','guard40early','guard40late',
           'attachment','original','minimal','drop244254','preDisturbance']
MODELS=['self','joint','signal','older']


def ms(x):
    return np.rint(x*1000).astype(np.int64)


def inputs(m,c,d,tag,version):
    use=tag.startswith("sw19_") and version!="original" and (version!="minimal" or tag=="sw19_241b")
    df=d if use else m
    k=df["ind" if use else "Deploy"]==tag
    t=ms(df["datetime"][k])
    y=df["depth_first"][k]
    assert np.all(np.diff(t)>0)
    idx=(c["ind"]==tag)&(c["label"]=="BUZZ")
    u,dur=c["GMTtime"][idx],c["duration"][idx]
    assert np.all(np.isfinite(u)) and np.all(np.isfinite(dur)&(dur>0))
    events=sorted(zip(ms(u+dur).tolist(),dur.tolist()))
    ik=m["Deploy"]==tag
    shock=ik&((m["Session"]!="Baseline")|(m["SON"]>0)|(m["UPAS"]!=""))
    shock2=(d["ind"]==tag)&np.logical_or.reduce([d[x]>0 for x in ["TS","NS","UPAS_2h","SEL_max_incr"]])
    stop=int(min([10**16,*ms(m["datetime"][shock]),*ms(d["datetime"][shock2])]))
    return t,y,events,stop


def features(y,ends,cut):
    assert len(y)==6 and np.all(np.isfinite(y))
    dif=np.diff(y)
    pos=bisect.bisect_right(ends,cut)
    age=min(1800.,(cut-ends[pos-1])/1000) if pos else 1800.
    return [y[-1],*dif,abs(dif[-1]),abs(dif[-1]-dif[-2]),sum(dif>0),
            pos-bisect.bisect_right(ends,cut-300000),math.log1p(age)]


def at_issue(ta,ya,ea,da,tb,yb,eb,t,q):
    # This function only uses observations at or before the two cutoffs.
    ai=bisect.bisect_right(ta,q)-1
    bi=bisect.bisect_right(tb,t)-1
    if ai<5 or bi<5 or tb[bi]!=t or q-ta[ai]>=MIN: return "grid"
    if ta[ai]-ta[ai-5]!=5*MIN or tb[bi]-tb[bi-5]!=5*MIN: return "gap"
    i=bisect.bisect_right(ea,q)
    if i<1 or ea[i-1]<=max(q-MIN,ta[0]): return "no_recent"
    if i<3 or ea[i-3]<=q-30*MIN: return "history"
    if len(set(ea[max(0,i-4):i]))<min(4,i): return "tie"
    aa,bb=ya[ai-5:ai+1],yb[bi-5:bi+1]
    if not np.all(np.isfinite(np.r_[aa,bb])) or min(min(aa),min(bb))<0: return "pressure"
    if min(aa[-1],bb[-1])<100: return "depth"
    xa=features(aa,ea,q)
    xb=features(bb,eb,t)
    delta=aa[-1]-bb[-1]
    x=xb+xa+[delta,abs(delta),xa[5]*xb[5],(q-ea[i-1])/1000,
             math.log(da[i-2]),math.log1p((ea[i-1]-ea[i-2])/1000),
             math.log(da[i-1]),math.log(da[i-3])]
    assert len(x)==30
    return x,ai


def rows(tables,case,verbose=False):
    shift={"early20":-20,"late20":20,"guard40early":-20,"guard40late":20}.get(case,0)*1000
    guard=40000 if case.startswith("guard40") else 20000
    hits=[]
    attrition=Counter()
    counts=Counter()
    days={}
    for block,(a,b) in zip(TAG,src.PAIRS):
        if (case=="original" and block=="241") or (case=="drop244254" and block in ("244","254")): continue
        x=inputs(*tables,a,case)
        z=inputs(*tables,b,case)
        for tag,(dates,*_) in ((a,x),(b,z)):
            assert np.all(np.diff(dates)==MIN)
            for day in set(dates//86400000):
                assert days.setdefault(day,block)==block
        def fix(tag):
            if case!="attachment":return 0
            return 7200000 if tag.startswith("sw05") else {"sw17_182a":282000,"sw17_186b":-5000}.get(tag,0)
        for at,bt,A,B in ((a,b,x,z),(b,a,z,x)):
            ta,ya,ev,stop=A
            tb,yb,evt,stopb=B
            delta=shift+fix(at)-fix(bt)
            ta=ta+delta
            ea=[v+delta for v,d in ev]
            da=[d for v,d in ev]
            eb=[v for v,d in evt]
            for i,nom in enumerate(tb):
                t=int(nom)
                q=t-guard
                issue=at_issue(ta,ya,ea,da,tb,yb,eb,t,q)
                if isinstance(issue,str):
                    attrition[issue]+=1
                    continue
                xrow,ai=issue
                if i+1==len(tb) or not np.isfinite(yb[i+1]):
                    attrition["outcome"]+=1
                    continue
                if case=="preDisturbance" and t+MIN>=min(stop+delta,stopb):
                    attrition["disturbance"]+=1
                    continue
                if verbose:
                    na,nb=bisect.bisect_right(ea,q),bisect.bisect_right(eb,t)
                    check=at_issue(ta[:ai+1],ya[:ai+1],ea[:na],da[:na],tb[:i+1],yb[:i+1],eb[:nb],t,q)
                    assert check==issue
                # Outcomes are accessed only after all predictors have been fixed.
                change=abs((yb[i+1]-yb[i])-xrow[5])
                j=bisect.bisect_left(ta,t)
                own=abs((ya[j+1]-ya[j])-xrow[16]) if j+1<len(ta) else np.nan
                counts[block]+=1
                hits.append((block,at,bt,t,xrow,change,own))
    if verbose:
        print("Primary eligible before block minimum",dict(counts))
        print("Cuts in order of application",dict(attrition))
        print("Precut predictor invariance",len(hits),"rows")
    return hits,dict(counts),dict(attrition)


def sample(rows,target):
    yidx=5 if target=="B" else 6
    keep=[r for r in rows if np.isfinite(r[yidx])]
    counts=Counter(r[0] for r in keep)
    keep=[r for r in keep if counts[r[0]]>=15]
    if not keep: return None
    return (np.array([r[0] for r in keep]),np.array([r[4] for r in keep]),
            np.array([r[yidx] for r in keep]),keep)


def fit(x,y,g,train,test):
    w=np.zeros(len(y))
    for label in np.unique(g[train]):
        idx=train&(g==label)
        w[idx]=1/idx.sum()
    w/=w.sum()
    mu=w@x
    sd=np.sqrt(w@((x-mu)**2))
    z=(x-mu)/np.where(sd<1e-10,1,sd)
    z[:,sd<1e-10]=0
    center=w@y
    b=np.linalg.solve((z.T*w)@z+np.eye(x.shape[1])/20,z.T@(w*(y-center)))
    return np.maximum(0,center+z[test]@b),float(b[-1])


def predict(data,forward=False):
    if data is None: return dict(status="no rows")
    g,x,y,keep=data
    labels=sorted(set(g))
    if len(labels)<5 or (forward and not set(TAG[:4])<=set(labels)):
        return dict(status="under-supported",groups=labels)
    designs=[x[:,:11],x[:,:28],x[:,:29],x[:,list(range(28))+[29]]]
    out={}
    allerrors=[]
    for label in (["241"] if forward else labels):
        test=g==label
        train=np.isin(g,TAG[:3]) if forward else ~test
        pairs=[fit(z,y,g,train,test) for z in designs]
        err=np.column_stack([(pred-y[test])**2 for pred,_ in pairs])
        allerrors.append(err)
        loss=err.mean(axis=0)
        gain=1-loss[2]/loss[1]
        directions={}
        for tag in sorted(set(r[2] for r in keep if r[0]==label)):
            mask=[r[2]==tag for r in keep if r[0]==label]
            sub=err[mask].mean(axis=0)
            directions[tag]={"n":int(sum(mask)),"joint":float(sub[1]),"signal":float(sub[2])}
        out[label]=dict(n=int(test.sum()),loss=loss.tolist(),gain=float(gain),
                        coef=pairs[2][1],directions=directions)
    stack=np.array([v["loss"] for v in out.values()])
    avg=stack.mean(axis=0)
    pooled=np.vstack(allerrors).mean(axis=0)
    drop=[1-v[2]/v[1] for v in stack.sum(axis=0)-stack] if len(stack)>1 else []
    return dict(status="scored",n=len(np.vstack(allerrors)),folds=out,mean=avg.tolist(),
                rmse=np.sqrt(avg).tolist(),gain=float(1-avg[2]/avg[1]),pooled=float(1-pooled[2]/pooled[1]),
                wins=sum(v["gain"]>0 for v in out.values()),drop=drop,
                older_gain=float(1-avg[3]/avg[1]))


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    tables=gate.tables()
    result={}
    for case in MUTATIONS:
        items,cuts,attrition=rows(tables,case,case=="primary")
        d=sample(items,'B')
        if case=="primary":
            assert d is not None and len(set(d[0]))>=5, "stop at support"
        result[case]=dict(counts=cuts,cut=attrition,B=predict(d))
        if case=="primary":
            result[case].update(A=predict(sample(items,"A")),chronological=predict(d,True))
        for key in ("B","A","chronological"):
            if key not in result[case]: continue
            s=result[case][key]
            if s["status"]!="scored":
                print(case,key,s["status"],cuts)
                continue
            print(case,key,s["n"],"gain %",round(100*s["gain"],4),"wins",s["wins"],"/",len(s["folds"]),
                  "older %",round(100*s["older_gain"],4),"241 %",round(100*s["folds"].get("241",{}).get("gain",np.nan),4))
            if case=="primary":
                print("RMSE",np.round(s["rmse"],5),"pooled %",round(100*s["pooled"],4))
                if s["drop"]: print("deletion %",np.round(100*np.array(s["drop"]),4))
                for label,row in s["folds"].items():
                    print(label,row["n"],"gain %",round(100*row["gain"],4),"slope",round(row["coef"],4))
    (src.HERE/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
