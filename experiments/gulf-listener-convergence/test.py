"""T-2923: matched convergence among echo-delay lines. No audio."""
import csv
import math
import hashlib
import json
import sys
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
import numpy as np

WEEK=604800
HASHES={"listeners.csv":"8afddbdfb2eef8f40ba88d7572dd0d8e92b2422f71ad2b539fb05df1ecd5067d",
        "looks.csv":"68866c6853e9b85477cc7efdb8eccceb203e593d2c7e9deb4146ab2e86badd10"}

def load(folder, separation=30):
    for p,h in HASHES.items():
        assert hashlib.sha256((folder/p).read_bytes()).hexdigest()==h,p
    with (folder/"looks.csv").open() as f:
        bad={r["call"] for r in csv.DictReader(f) if r["eye"]=="not"}
    groups=defaultdict(list)
    c=Counter()
    with (folder/"listeners.csv").open() as f:
        for r in csv.DictReader(f):
            c["rows"]+=1
            train,w=r["training"],r["what"]
            if not ((train=="1" and w=="quiet") or (train=="0" and w in ("bout","quiet","120 s before"))):
                c["other_rows"]+=1; continue
            tag=train+":"+w
            c[tag+":rows"]+=1
            k=(train,r["encounter"],r["deployment"],float(r["moment"]),w,r["call"])
            p=groups[k]  # retain empty eligible moments for accounting
            if r["call"] in bad:
                c[tag+":eye_not"]+=1; continue
            if not r["delay"]:
                c[tag+":no_line"]+=1; continue
            if r["own_ms"]:
                c[tag+":own_line"]+=1; continue
            try:
                d,b,s,z,a=map(float,(r["delay"],r["before"],r["strength"],r["last"],r["age"]))
                if not all(map(math.isfinite,(d,b,s,z,a))) or a<=0: raise ValueError
            except ValueError:
                c[tag+":invalid_pre"]+=1;continue
            try: y=float(r["way"])
            except ValueError:y=float("nan")
            p.append((d,b,s,z,a,y,bool(r["caller"])))
            c[tag+":valid_pre_lines"]+=1
    rows=[]
    for k,p in sorted(groups.items()):
        tr,e,dep,t,w,call=k; tag=tr+":"+w
        c[tag+":moments"]+=1
        if len(p)<2:
            c[tag+":less_than_2"]+=1;continue
        q=sorted(p,key=lambda a:a[0])
        if q[0][0]==q[1][0] or q[-1][0]==q[-2][0]:
            c[tag+":extreme_tie"]+=1;continue
        a,b=q[0],q[-1]; sep=b[0]-a[0]
        if sep<separation:
            c[tag+":separation"]+=1;continue
        x=[abs(a[1]-b[1]),(a[1]+b[1])/2,(abs(a[1])+abs(b[1]))/2,
           (a[2]+b[2])/2,(a[3]+b[3])/2,(math.log(a[4])+math.log(b[4]))/2,
           (a[0]+b[0])/2,sep,math.log2(1+len(p))]
        y=abs(a[5]-b[5]) if math.isfinite(a[5]) and math.isfinite(b[5]) else float("nan")
        c[tag+":pairs"]+=1
        if not math.isfinite(y):c[tag+":invalid_followup"]+=1
        rows.append(dict(train=int(tr),encounter=e,dep=dep,t=t,w=w,call=call,
                         week=int(t//WEEK),date=int(t//86400),x=x,y=y,echo=a[6] and b[6],n=len(p)))
    return rows,dict(c)

def design(rows):
    X=np.array([r["x"] for r in rows]); times=np.array([r["t"] for r in rows])
    Y=np.array([r["y"] for r in rows]); weeks=np.array([r["week"] for r in rows])
    train=np.array([i for i,r in enumerate(rows) if r["train"]==1 and math.isfinite(r["y"])])
    bouts=[i for i,r in enumerate(rows) if r["train"]==0 and r["w"]=="bout"]
    lead={r["call"]:i for i,r in enumerate(rows) if r["train"]==0 and r["w"]=="120 s before"}
    assert len(lead)==sum(r["train"]==0 and r["w"]=="120 s before" for r in rows)
    assert len({rows[i]["call"] for i in bouts})==len(bouts)
    pools=defaultdict(list); encounters=defaultdict(list)
    for i,r in enumerate(rows):
        if r["train"]==0:
            encounters[r["encounter"]].append(i)
            if r["w"]=="quiet":pools[r["encounter"],r["dep"]].append(i)
    K=[]; P=[]; L=[]; records=[]; foldlog=[]; skips=Counter()
    for wk in sorted({weeks[i] for i in bouts}):
        bs=[i for i in bouts if weeks[i]==wk]
        es={rows[i]["encounter"] for i in bs}
        et=[j for e in es for j in encounters[e]]
        tr=train[(weeks[train]!=wk)&np.array([rows[j]["encounter"] not in es for j in train])
                 &(np.min(abs(times[train,None]-times[et]),axis=1)>86400)]
        foldlog.append([int(wk),len(bs),len(tr),len(set(weeks[tr])),len(train)-len(tr)])
        if len(tr)<50 or len(set(weeks[tr]))<8:
            skips["unsupported_folds"]+=1;continue
        wt=np.array([1/sum(weeks[tr]==w) for w in weeks[tr]])
        wt/=wt.sum()
        center=wt@X[tr]
        sd=np.sqrt(wt@((X[tr]-center)**2));sd[sd<1e-12]=1
        Z=(X-center)/sd
        A=np.column_stack((np.ones(len(tr)),Z[tr]))
        B=np.linalg.solve(A.T@(wt[:,None]*A)+np.diag([0]+[.1]*X.shape[1]),A.T*wt)
        def compare(i):
            r=rows[i];q=pools[r["encounter"],r["dep"]]
            if len(q)<3:return None,"no_quiet"
            def dist(j):
                z=Z[j]-Z[i]
                return float(z@z+3*z[0]**2)
            qs=sorted(q,key=lambda j:(dist(j),times[j]))[:3]
            if not all(math.isfinite(Y[j]) for j in [i]+qs):return None,"missing_followup"
            zz=Z[qs].mean(0)-Z[i]
            k=np.zeros(len(rows));k[qs]=1/3;k[i]=-1
            k[tr]-=np.r_[0,zz]@B
            p=np.zeros(len(rows));p[i]=-1;p[tr]+=np.r_[1,Z[i]]@B
            return (k,p,qs,float(np.mean([math.sqrt(dist(j)) for j in qs])),
                    float(X[qs,0].mean()-X[i,0])),None
        for b in bs:
            cur,err=compare(b)
            if err:
                skips["bout_"+err]+=1;continue
            k,p,qs,dist,balance=cur
            pair=lead.get(rows[b]["call"])
            lval=None; lq=[]; ldist=None
            if pair is None:
                skips["lead_no_pair"]+=1
            elif (abs(times[pair]+120-times[b])>.0011 or rows[pair]["encounter"]!=rows[b]["encounter"]
                  or rows[pair]["dep"]!=rows[b]["dep"]):
                skips["lead_mismatch"]+=1
            else:
                comp,err=compare(pair)
                if err:skips["lead_"+err]+=1
                else:
                    lval,_,lq,ldist,_=comp
            K.append(k); P.append(p); L.append(np.full(len(rows),np.nan) if lval is None else lval)
            records.append(dict(b=b,q=qs,lead=pair if lval is not None else None,lq=lq,wk=int(wk),
                                date=rows[b]["date"],dist=dist,balance=balance,ldist=ldist,
                                echo=rows[b]["echo"]))
    if not records: raise ValueError("no scored bouts")
    return dict(rows=rows,X=X,Y=Y,K=np.array(K),P=np.array(P),L=np.array(L),
                records=records,folds=foldlog,skips=dict(skips))

def summary(vals,rec,seed=2920):
    if not len(rec):return None
    wk=np.array([r["wk"] for r in rec]); u=np.unique(wk)
    v=np.array([np.mean(vals[wk==w]) for w in u])
    n=np.array([sum(wk==w) for w in u])
    boot=np.random.default_rng(seed).integers(0,len(v),(1999,len(v)))
    ci=np.quantile(v[boot].mean(1),[.025,.975])
    return dict(mean=float(v.mean()),ci=ci.tolist(),weeks=len(v),
                without_largest=float(np.delete(v,np.argmax(n)).mean()) if len(v)>1 else None,
                fold_means=[[int(w),int(z),float(a)] for w,z,a in zip(u,n,v)])

def gates(a,b,rec,unsupported=0):
    both=np.array([r["lead"] is not None for r in rec])
    paired=[r for r in rec if r["lead"] is not None]
    s=summary(a,rec); lead=summary(b[both],paired); spec=summary((a-b)[both],paired)
    coverage=len(rec)>=40 and len({r["date"] for r in rec})>=15 and s["weeks"]>=12 and unsupported==0
    paircoverage=len(paired)>=30 and len({r["date"] for r in paired})>=10 and len({r["wk"] for r in paired})>=8
    g=dict(coverage=coverage,paired_coverage=paircoverage,gain=s["mean"]>=.04,
           ci=s["ci"][0]>0,influence=s["without_largest"] is not None and s["without_largest"]>0,
           specificity=spec is not None and spec["mean"]>=.025)
    return g,s,lead,spec

def evaluate(D,mask=None):
    y=np.nan_to_num(D["Y"],nan=0,posinf=0,neginf=0)
    a=D["K"]@y;b=D["L"]@y;r=D["records"];rows=D["rows"]
    if mask is None:mask=np.ones(len(r),bool)
    ix=np.flatnonzero(mask); r=[r[i] for i in ix];a=a[ix];b=b[ix]
    g,s,l,sp=gates(a,b,r,D["skips"].get("unsupported_folds",0))
    paired=[r for r in r if r["lead"] is not None]
    raw=np.array([D["X"][z["b"],0]-y[z["b"]]-
                  np.mean([D["X"][j,0]-y[j] for j in z["q"]]) for z in r])
    ridge=(D["P"]@y)[ix]
    q=Counter(j for z in r for j in z["q"])
    qb=Counter(j for z in paired for j in z["lq"])
    detail=dict(calls=len(r),dates=len({z["date"] for z in r}),weeks=s["weeks"],
                encounters=len({rows[z["b"]]["encounter"] for z in r}),deployments=len({rows[z["b"]]["dep"] for z in r}),
                paired_calls=len(paired),paired_dates=len({z["date"] for z in paired}),
                primary=s,lead=l,specificity=sp,gates=g,positive=all(g.values()),
                matched_bout=summary(a[np.isfinite(b)],paired),raw_contraction=summary(raw,r),ridge_only=summary(ridge,r),
                quiet_controls=len(q),control_max_reuse=max(q.values()),lead_controls=len(qb),
                control_overlap=len(set(q)&set(qb)),distance_median=float(np.median([z["dist"] for z in r])),
                pre_gap_balance=summary(np.array([z["balance"] for z in r]),r),
                utc_dates=[datetime.fromtimestamp(d*86400,timezone.utc).date().isoformat() for d in sorted({z["date"] for z in r})],
                matched_utc_dates=[datetime.fromtimestamp(d*86400,timezone.utc).date().isoformat() for d in sorted({z["date"] for z in paired})])
    vv=np.array([v[2] for v in s["fold_means"]])
    signs=np.random.default_rng(2921).choice([-1,1],size=(9999,len(vv)))
    detail["signflip_tail"]=(1+int(sum(abs((signs*vv).mean(1))>=abs(vv.mean()))))/10000
    if mask.all():
        detail["fold_train"]=D["folds"];detail["skips"]=D["skips"]
    return detail

def simulate(D):
    rows=D["rows"]; r=D["records"]; X=D["X"]
    finite=np.isfinite(D["Y"])
    wk=np.array([z["week"] for z in rows])
    _,wi=np.unique(wk,return_inverse=True)
    treatment=np.array([z["train"]==0 and z["w"]=="bout" for z in rows])
    weekcount=Counter(z["wk"] for z in r); largest=min(weekcount,key=lambda k:(-weekcount[k],k))
    keep=np.array([z["wk"]!=largest for z in r])
    rr=[z for z,ok in zip(r,keep) if ok]
    rng=np.random.default_rng(2922)
    out={}
    for effect in (0,.04,.08,.16):
        full=Counter();drop=Counter()
        for i in range(200):
            try:
                y=np.maximum(0,.15+.6*X[:,0]+.07*np.abs(X[:,1])+.05*rng.normal(size=max(wi)+1)[wi]
                             +rng.normal(0,.15,len(rows))-effect*treatment)
                y[~finite]=0
                a=D["K"]@y;b=D["L"]@y
                for z,aa,bb,rc in [(full,a,b,r),(drop,a[keep],b[keep],rr)]:
                    g,_,_,_=gates(aa,bb,rc,D["skips"].get("unsupported_folds",0))
                    z["pass" if all(g.values()) else "fail"]+=1
                    for k,v in g.items():z[k]+=bool(v)
            except (ValueError,np.linalg.LinAlgError,FloatingPointError):
                full["error"]+=1;drop["error"]+=1
        out[str(effect)]={"full":dict(full),"drop_largest":dict(drop)}
    return out

def run(folder):
    rows,c=load(folder)
    D=design(rows)
    print(json.dumps({"blind_preflight":c,"matched_bouts":len(D["records"]),
                      "matched_leads":sum(z["lead"] is not None for z in D["records"]),"skips":D["skips"]}),file=sys.stderr,flush=True)
    sim=simulate(D)
    print(json.dumps({"simulation":sim}),file=sys.stderr,flush=True)
    ans=evaluate(D)
    out=dict(hashes=HASHES,selection=c,simulation=sim,score=ans)
    echo=np.array([z["echo"] for z in D["records"]])
    out["echo_coverage"]={"calls":int(echo.sum()),"weeks":len({z["wk"] for z,b in zip(D["records"],echo) if b})}
    if echo.sum()>=10 and out["echo_coverage"]["weeks"]>=5:
        out["echo_sensitivity"]=evaluate(D,echo)
    else:out["echo_sensitivity"]="insufficient"
    r60,c60=load(folder,60)
    try:
        D60=design(r60);out["separation60"]=evaluate(D60)
    except ValueError as e:out["separation60"]=str(e)
    out["selection60"]=c60
    # component bootstrap only if an encounter spans weeks; keep week weights.
    f=ans["primary"]["fold_means"];w=np.array([z[0] for z in f]);v=np.array([z[2] for z in f])
    es=defaultdict(set)
    for z in D["records"]:es[rows[z["b"]]["encounter"]].add(z["wk"])
    blocks=[{int(k)} for k in w]
    for ws in es.values():
        if len(ws)>1:
            pieces=[b for b in blocks if b&ws]
            blocks=[b for b in blocks if not b&ws]+[set.union(*pieces)]
    ix=[np.flatnonzero(np.isin(w,list(b))) for b in blocks]
    wins=np.array([v[j].sum() for j in ix]);sizes=np.array([len(j) for j in ix])
    boot=np.random.default_rng(2920).integers(0,len(ix),(1999,len(ix)))
    out["connected_week_sensitivity"]={"components":len(ix),"multi":[sorted(b) for b in blocks if len(b)>1],
                "ci":np.quantile(wins[boot].sum(1)/sizes[boot].sum(1),[.025,.975]).tolist()}
    print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))
if __name__=="__main__":run(Path(sys.argv[1]))
