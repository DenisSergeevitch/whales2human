"""Independent CSV/decimal enumeration and closed-form/Newton score check."""
import csv, hashlib, sys, json
from decimal import Decimal
from collections import Counter
import math
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize
import score

def f(row,key):
    try:
        return float(row[key])
    except (ValueError,TypeError):
        return math.nan

def check_rows(path,h):
    assert hashlib.sha256(open(path,'rb').read()).hexdigest()==score.SHA
    origins={"sw17_182a": (16,55,53), "sw17_182b": (17,17,16),
             "sw17_186a": (17,3,51), "sw17_186b": (23,8,58)}
    rows={tag:[] for tag in origins}
    with open(path,newline="") as stream:
        for r in csv.DictReader(stream):
            tag=r["ind"]
            if tag not in rows: continue
            hour,minute,sec=origins[tag]
            start=(Decimal(hour*3600+minute*60+sec)+Decimal(r["sfromtot"])).quantize(Decimal("0.000001"))
            try: end=(start+Decimal(r["duration"])).quantize(Decimal("0.000001"))
            except Exception: end=Decimal("NaN")
            rows[tag].append((start,end,r))
    for tag in rows: rows[tag].sort(key=lambda v:v[0])
    cases=[]
    for day, pair in enumerate((("sw17_182a","sw17_182b"),("sw17_186a","sw17_186b"))):
        t0=max(rows[tag][0][0] for tag in pair)
        t1=min(min([s for s,e,r in rows[tag] if r["ExposureType"] in ("CAS","HPS","MPS")]
                   +[max(e for s,e,r in rows[tag] if e.is_finite())]) for tag in pair)
        for b,a in (pair,pair[::-1]):
            B,A=rows[b],rows[a]
            ties={tag:Counter(s for s,e,r in rows[tag]) for tag in pair}
            def valid(mark,tag):
                s,e,r=mark
                return e.is_finite() and s>=t0 and e<=t1 and e>s and r["ExposureType"]=="BP" and ties[tag][s]==1
            def gap(seq,k,tag):
                if k==0 or not valid(seq[k-1],tag) or seq[k-1][1]>seq[k][0]: return math.nan
                return math.log1p(float(seq[k][0]-seq[k-1][1]))
            def kine(r):
                od=f(r,"odba_rms")
                return [f(r,"depth_last"),f(r,"vspeed_mean"),f(r,"pitch_mean"),
                        math.log1p(od) if od>=0 else math.nan]
            def pace(r,name):
                value=f(r,name)
                return math.log(value) if 0.2<=value<=2.5 else math.nan
            def acc(r): return pace(r,"ICI_first")-pace(r,"ICI_med")
            lab="BUZZ" if h==2 else "RC"
            for i,(bs,be,br) in enumerate(B):
                if br["label"]!=lab or not valid(B[i],b): continue
                bgap=gap(B,i,b)
                if not math.isfinite(bgap): continue
                matches=[(ae,j) for j,(ast,ae,ar) in enumerate(A)
                         if ar["label"]==lab and ae.is_finite() and 30<=be-ae<=600]
                if not matches: continue
                ae,j=max(matches)
                if not valid(A[j],a): continue
                ast,ae,ar=A[j]
                base=kine(br)+[math.log(f(br,"duration")),bgap]+kine(ar)+[math.log1p(float(be-ae))]
                if h!=2: base.append(math.log(f(ar,"duration")))
                if h in (1,3): base.extend([pace(br,"ICI_med"),acc(br)])
                if h==1: base.append(pace(ar,"ICI_med")); cue=acc(ar)
                elif h==2: cue=math.log(f(ar,"duration"))
                elif h==3: cue=pace(ar,"ICI_med")
                else: cue=gap(A,j,a)
                if not all(map(math.isfinite,base+[cue])): continue
                candidates=[k for k in range(i+1,len(B)) if h!=2 or B[k][2]["label"]=="BUZZ"]
                if not candidates: continue
                k=candidates[0]; ns,ne,nr=B[k]
                if not valid(B[k],b) or not 0<=ns-be<=600: continue
                if h==2 and (any(not valid(z,b) for z in B[i+1:k])
                    or any(B[k2][1]>B[k2+1][0] for k2 in range(i,k))): continue
                if h==1 and nr["label"] not in ("RC","BUZZ"): continue
                if h in (3,4) and nr["label"]!="RC": continue
                y=(int(nr["label"]=="BUZZ") if h==1 else math.log(f(nr,"duration")) if h==2
                   else pace(nr,"ICI_med") if h==3 else math.log1p(float(ns-be)))
                if math.isfinite(y): cases.append((day,b,i,a,j,base,cue,y))
    return cases

def independent_fit(train,test,h,with_cue):
    x=np.array([r[5]+([r[6]] if with_cue else []) for r in train])
    y=np.array([r[7] for r in train])
    mean=x.mean(axis=0); sd=x.std(axis=0); sd[sd==0]=1
    x=np.c_[np.ones(len(x)),(x-mean)/sd]
    z=np.array([r[5]+([r[6]] if with_cue else []) for r in test])
    z=np.c_[np.ones(len(z)),(z-mean)/sd]
    penalty=np.eye(x.shape[1])*10; penalty[0,0]=0
    if h==1:
        def fun(w):
            logits=x@w
            return np.logaddexp(0,logits).sum()-y@logits+0.5*w@penalty@w
        def jac(w): return x.T@(expit(x@w)-y)+penalty@w
        def hess(w):
            p=expit(x@w)
            return x.T@((p*(1-p))[:,None]*x)+penalty
        res=minimize(fun,np.zeros(x.shape[1]),jac=jac,hess=hess,method="trust-exact",
                     options={"gtol":1e-8})
        assert np.max(np.abs(jac(res.x)))<1e-5
        pred=np.clip(expit(z@res.x),1e-12,1-1e-12)
    else:
        pred=z@np.linalg.solve(x.T@x+penalty,x.T@y)
    outcome=np.array([r[7] for r in test])
    err=-(outcome*np.log(pred)+(1-outcome)*np.log(1-pred)) if h==1 else (pred-outcome)**2
    return err.mean()

def main():
    path=sys.argv[1]
    result=json.load(open(sys.argv[2]))
    groups=score.load(path)
    for h in range(1,5):
        cases=check_rows(path,h)
        primary,_=score.make(groups,h)
        assert len(cases)==len(primary), (h,len(cases),len(primary))
        for r,q in zip(cases,primary):
            assert r[:5]==(q["date"],q["b"],q["i"],q["a"],q["j"])
            np.testing.assert_allclose(r[5]+[r[6],r[7]],q["x"]+[q["cue"],q["y"]],atol=1e-9,rtol=1e-9)
        for date in (0,1):
            train=[r for r in cases if r[0]!=date]
            test=[r for r in cases if r[0]==date]
            expected=result["H"+str(h)]["primary"][date]
            actual=[independent_fit(train,test,h,k) for k in (False,True)]
            assert len(test)==expected["n"]
            assert len({(r[3],r[4]) for r in test})==expected["distinct_A"]
            np.testing.assert_allclose(actual,[expected["baseline"],expected["full"]],atol=3e-6,rtol=3e-6)
            print("H",h,"date",date,"n",len(test),"baseline/full",*[round(v,8) for v in actual])
    print("All matched case keys, predictors, outcomes and 16 primary losses independently verified.")
if __name__=="__main__": main()
