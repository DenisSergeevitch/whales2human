"""T-2937 exploratory exact missing-label bounds, without refitting opener forecasts."""
import json, math, runpy, sys
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
P=Path(__file__).parent
M=runpy.run_path(str(P/"cases.py"))
A=runpy.run_path(str(P/"selection_audit.py"))

def collect(path):
    runs,_,_=M["load"](path)
    train,_=M["build"](runs)
    train=train["initiation"]
    byid={r["anchor"]:r for r in train}
    rows=[]
    for group,src in sorted(A["source"](path,False).items()):
        try:
            t=[float(r["TsTo"]) for r in src]
            if not all(map(math.isfinite,t)):raise ValueError
        except ValueError:continue
        src.sort(key=lambda r:(float(r["TsTo"]),r["_id"]))
        t=[float(r["TsTo"]) for r in src]
        v=[M["valid"](r) for r in src]
        for i,a in enumerate(v):
            if a is None or a["f"]!=0:continue
            eligible,opening,_=A["prefix"](v,t,i)
            if not (eligible and opening):continue
            # prefix() requires anchor last onset by issue, so rows up to i are exact prefix.
            rr,_=A["screen"](v[:i+1],t[:i+1])
            p=[r for run in rr[:-1] for r in run if r["end"]<=a["t"]-.05]+rr[-1][:-1]
            x=M["context"](a,p);z=M["cue"](a,p)
            h=None;target=None;reason="no_future_row"
            if i+1<len(v):
                reason="invalid_future_row" if v[i+1] is None else "late_future_row"
                if a["end"]<t[i+1]<=a["end"]+60 and v[i+1] is not None:
                    target=v[i+1]["id"];h=int(v[i+1]["f"]==1 and t[i+1]-a["end"]<=5)
                    reason="excluded_recorded"
            if a["id"] in byid:
                old=byid[a["id"]]
                assert target==old["target_id"] and h==old["y"],(a["id"],target,h,old["target_id"],old["y"])
                assert np.array_equal(x,old["base"]) and np.array_equal(z,old["extra"]),("prefix feature mismatch",a["id"])
                reason="retained"
            rows.append(dict(anchor=a["id"],date=group[0],base=x,extra=z,y=h,target=target,status=reason))
    rows.sort(key=lambda r:r["anchor"])
    assert set(byid)=={r["anchor"] for r in rows if r["status"]=="retained"}
    return train,rows

def matrix(rows,added):
    return np.asarray([r["base"]+r["extra"] if added else r["base"] for r in rows],float)

def predict(train,rows,added):
    X=matrix(train,added);Q=matrix(rows,added)
    dates=np.asarray([r["date"] for r in train]);td=np.asarray([r["date"] for r in rows])
    Y=np.eye(2)[[r["y"] for r in train]]
    result=np.zeros(len(rows));folds={}
    for d in sorted(set(td)):
        tr=np.flatnonzero(dates!=d);te=np.flatnonzero(td==d)
        counts=Counter(dates[tr]);assert len(tr)>=20 and len(counts)>=4,("unsupported fold",d,len(tr),len(counts))
        w=np.array([1/counts[x] for x in dates[tr]]);w/=w.sum()
        mu=w@X[tr];sd=np.sqrt(w@((X[tr]-mu)**2));sd[sd<1e-12]=1
        a=(X[tr]-mu)/sd;c=(Q[te]-mu)/sd;g=np.sqrt(w[:,None])*a
        if a.shape[1]>len(tr):
            k=np.linalg.solve(g@g.T+.1*np.eye(len(tr)),np.diag(np.sqrt(w)))
            op=c@g.T@k+w
        else:
            k=np.linalg.solve(a.T@(w[:,None]*a)+.1*np.eye(a.shape[1]),a.T*w)
            op=c@k+w
        p=np.clip(op@Y[tr],0,1);s=p.sum(1,keepdims=True);p=np.divide(p,s,out=np.full_like(p,.5),where=s>0)
        result[te]=p[:,1]
        folds[d]=[int(len(tr)),len(counts),int(len(te))]
    return result,folds

def weights(rows):
    n=Counter(r["date"] for r in rows)
    return np.asarray([1/(len(n)*n[r["date"]]) for r in rows])

def date_gain(rows,y):
    ans={}
    for d in sorted({r["date"] for r in rows}):
        ix=np.array([r["date"]==d for r in rows]);a=np.array([r["p0"] for r in rows]);b=np.array([r["p1"] for r in rows])
        ans[d]=[int(ix.sum()),float(2*np.mean((a[ix]-y[ix])**2)),float(2*np.mean((b[ix]-y[ix])**2))]
    return ans

def bounds(rows,scenario):
    # primary = all excluded unknown; narrower = recorded conflicts trusted.
    unknown=[i for i,r in enumerate(rows) if r["status"]!="retained" and not (scenario=="recorded_fixed" and r["y"] is not None)]
    assert len(unknown)<=20,("too many unknown",len(unknown))
    w=weights(rows);p0=np.asarray([r["p0"] for r in rows]);p1=np.asarray([r["p1"] for r in rows])
    y=np.array([0 if r["y"] is None else r["y"] for r in rows],float)
    y=np.tile(y,(2**len(unknown),1))
    if unknown:
        bits=((np.arange(len(y),dtype=np.uint64)[:,None]>>np.arange(len(unknown)-1,-1,-1,dtype=np.uint64))&1)
        y[:,unknown]=bits
    b0=2*((p0-y)**2)@w;b1=2*((p1-y)**2)@w;g=b0-b1
    good=b0>0
    rel=np.divide(g,b0,out=np.full_like(g,np.nan),where=good)
    def point(ix):
        i=int(ix)
        return dict(baseline=float(b0[i]),added=float(b1[i]),gain=float(g[i]),relative_gain=float(rel[i]) if good[i] else None,
                    unknown_h=[(rows[j]["anchor"],int(y[i,j])) for j in unknown],
                    n_unknown_positive=int(y[i,unknown].sum()),
                    date_losses=date_gain(rows,y[i]))
    ext={"min_gain":point(np.argmin(g)),"max_gain":point(np.argmax(g))}
    if good.any():ext.update(min_relative=point(np.nanargmin(rel)),max_relative=point(np.nanargmax(rel)))
    conflict=[i for i,r in enumerate(rows) if r["status"]=="excluded_recorded"]
    mismatch=np.sum(y[:,conflict]!=np.array([rows[i]["y"] for i in conflict]),axis=1)
    return dict(n=len(rows),dates=len({r["date"] for r in rows}),unknown=len(unknown),assignments=len(y),
                baseline_range=[float(b0.min()),float(b0.max())],added_range=[float(b1.min()),float(b1.max())],
                gain_range=[float(g.min()),float(g.max())],
                relative_range=[float(np.nanmin(rel)),float(np.nanmax(rel))] if good.any() else None,
                positive=int(sum(g>0)),zero=int(sum(g==0)),negative=int(sum(g<0)),
                at_least_two_percent=int(sum(rel>=.02)),undefined_relative=int(sum(~good)),
                min_recorded_disagreements_nonpositive=int(min(mismatch[g<=0])) if any(g<=0) else None,
                extrema=ext)

def main(path):
    train,rows=collect(path)
    p0,folds=predict(train,rows,False);p1,f1=predict(train,rows,True);assert folds==f1
    for r,x,z in zip(rows,p0,p1):r.update(p0=float(x),p1=float(z))
    retained=[r for r in rows if r["status"]=="retained"];y=np.array([r["y"] for r in retained])
    score=date_gain(retained,y);old=json.load(open(P/"result.json"))["endpoints"]["initiation"]
    discrepancy=max(abs(score[d][j]-v) for d,n,b,a,_,_ in old["date_scores"] for j,v in [(1,b),(2,a)])
    assert discrepancy<1e-9,discrepancy
    largest=min(Counter(r["date"] for r in rows),key=lambda d:(-sum(r["date"]==d for r in rows),d))
    sub=[r for r in rows if r["date"]!=largest]
    result=dict(source_sha256=M["SHA"],status_counts=dict(Counter(r["status"] for r in rows)),folds=folds,
                retained_replay={"baseline":float(np.mean([a[1] for a in score.values()])),"added":float(np.mean([a[2] for a in score.values()])),
                                 "date_losses":score,"max_date_loss_discrepancy":discrepancy},
                largest_date=largest,
                primary=bounds(rows,"all_excluded_unknown"),recorded_fixed=bounds(rows,"recorded_fixed"),
                without_largest=bounds(sub,"all_excluded_unknown"),
                without_largest_recorded_fixed=bounds(sub,"recorded_fixed"),
                case_predictions=[{k:r[k] for k in ("anchor","date","target","status","y","p0","p1")} for r in rows])
    print(json.dumps(result,indent=2,sort_keys=True,allow_nan=False))
if __name__=="__main__":main(sys.argv[1])
