"""Frozen four partner forecasts; no raw output. python score.py INPUT.csv."""
import argparse, hashlib, json
from collections import Counter
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler

SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
ORIGIN = {"sw17_182a":60953, "sw17_182b":62236,
          "sw17_186a":61431, "sw17_186b":83338}
PAIRS = (("sw17_182a","sw17_182b"), ("sw17_186a","sw17_186b"))
# Exact date midnight origin: 16:55:53, 17:17:16, 17:03:51, 23:08:58.
assert ORIGIN == {k: h*3600+m*60+s for k,(h,m,s) in zip(ORIGIN,((16,55,53),(17,17,16),(17,3,51),(23,8,58)))}
SONAR = {"CAS","HPS","MPS"}

def load(path):
    with open(path,"rb") as f:
        assert hashlib.sha256(f.read()).hexdigest()==SHA
    t=pd.read_csv(path)
    groups={}
    for tag in ORIGIN:
        d=t[t.ind==tag].copy()
        d["start"]=(d.sfromtot+ORIGIN[tag]).round(6)
        d["end"]=(d.start+d.duration).round(6)
        d=d.sort_values("start",kind="stable")
        d["tie"]=d.start.duplicated(keep=False)
        groups[tag]=list(d.to_dict("records"))
    return groups

def valid(r,lo,hi,shift=0,guard=False):
    if r is None or r["tie"] or r["ExposureType"]!="BP":
        return False
    if not (np.isfinite(r["duration"]) and r["duration"]>0
            and r["end"]>r["start"]
            and r["start"]+shift>=lo and r["end"]+shift<=hi):
        return False
    return (not guard or r["label"]!="RC" or
            (r["ClickN"]>=5 and r["ClickN"]/r["duration"]<=5))

def prior(rows,i,lo,hi,shift=0,guard=False):
    p=rows[i-1] if i>0 else None
    if valid(p,lo,hi,shift,guard) and p["end"]<=rows[i]["start"]:
        return np.log1p(max(0,rows[i]["start"]-p["end"]))
    return None

def kin(r):
    if not np.isfinite(r["odba_rms"]) or r["odba_rms"]<0:
        return [np.nan]*4
    return [r["depth_last"], r["vspeed_mean"],r["pitch_mean"],
            np.log1p(r["odba_rms"])]

def pace(r,field):
    v=r[field]
    return np.log(v) if np.isfinite(v) and .20<=v<=2.50 else np.nan

def bounds(rows,shift=0):
    first=rows[0]["start"]+shift
    last=max(r["end"] for r in rows if np.isfinite(r["end"]))+shift
    sonar=min((r["start"]+shift for r in rows if r["ExposureType"] in SONAR),default=last)
    return first,min(sonar,last)

def make(groups,h,age=30,shift=0,guard=False,brute=False):
    cases=[]; counts={}
    for date, pair in enumerate(PAIRS):
        for b,a in (pair,pair[::-1]):
            B,A=groups[b],groups[a]
            blo,bhi=bounds(B); alo,ahi=bounds(A,shift)
            lo,hi=max(blo,alo),min(bhi,ahi)
            c=Counter(); counts[b]=c
            label="BUZZ" if h==2 else "RC"
            # Select by final end time, not start or acoustic quality.
            marks=[(r["end"]+shift,i) for i,r in enumerate(A)
                   if r["label"]==label and np.isfinite(r["end"])]
            ends=np.array([p[0] for p in marks])
            order=np.argsort(ends,kind="stable")
            ordered=ends[order]
            for i,r in enumerate(B):
                if r["label"]!=label:
                    continue
                c["anchors"]+=1
                if not valid(r,lo,hi,guard=guard):
                    c["anchor_invalid"]+=1; continue
                bgap=prior(B,i,lo,hi,guard=guard)
                if bgap is None:
                    c["B_predecessor"]+=1; continue
                t=r["end"]
                if brute:
                    eligible=[(end,j) for end,j in marks if age<=round(t-end,6)<=600]
                    chosen=max(eligible,default=None)
                else:
                    pos=np.searchsorted(ordered,round(t-age,6),side="right")-1
                    chosen=marks[order[pos]] if pos>=0 and round(t-ordered[pos],6)<=600 else None
                if chosen is None:
                    c["no_A"]+=1; continue
                end,j=chosen; q=A[j]
                if not valid(q,lo,hi,shift,guard):
                    c["A_invalid"]+=1; continue
                x=kin(r)+[np.log(r["duration"]),bgap]+kin(q)+[np.log1p(t-end)]
                if h!=2: x += [np.log(q["duration"])]
                if h in (1,3):
                    bm=pace(r,"ICI_med"); ba=pace(r,"ICI_first")-bm
                    x += [bm,ba]
                if h==1:
                    qm=pace(q,"ICI_med"); x += [qm]
                    cue=pace(q,"ICI_first")-qm
                elif h==2:
                    cue=np.log(q["duration"])
                elif h==3:
                    cue=pace(q,"ICI_med")
                else:
                    cue=prior(A,j,lo,hi,shift,guard)
                if cue is None or not np.isfinite([*x,cue]).all():
                    c["invalid_predictors"]+=1; continue
                # No future event before this point. Only now attach target.
                k=next((k for k in range(i+1,len(B)) if B[k]["label"]=="BUZZ"),None) if h==2 else (i+1 if i+1<len(B) else None)
                if k is None:
                    c["no_target"]+=1; continue
                nxt=B[k]
                if not valid(nxt,lo,hi,guard=guard) or not (t<=nxt["start"]<=t+600):
                    c["target_invalid"]+=1; continue
                if h==2 and (any(not valid(z,lo,hi,guard=guard) for z in B[i+1:k])
                             or any(B[z]["end"]>B[z+1]["start"] for z in range(i,k))):
                    c["intervening_invalid"]+=1; continue
                if (h==1 and nxt["label"] not in ("RC","BUZZ")) or (h in (3,4) and nxt["label"]!="RC"):
                    c["target_type"]+=1; continue
                y=(float(nxt["label"]=="BUZZ") if h==1 else np.log(nxt["duration"]) if h==2
                   else pace(nxt,"ICI_med") if h==3 else np.log1p(nxt["start"]-t))
                if not np.isfinite(y):
                    c["target_value"]+=1; continue
                cases.append(dict(date=date,b=b,a=a,i=i,j=j,end=end,cue=float(cue),x=x,y=float(y)))
                c["scored"]+=1
    return cases,counts

def losses(y,p,h):
    if h==1:
        p=np.clip(p,1e-12,1-1e-12)
        return -y*np.log(p)-(1-y)*np.log1p(-p)
    return (y-p)**2

def fit(train,h,with_cue):
    X=np.array([r["x"]+([r["cue"]] if with_cue else []) for r in train])
    y=np.array([r["y"] for r in train])
    scale=StandardScaler().fit(X)
    model=(LogisticRegression(C=.1,solver="lbfgs",max_iter=5000,tol=1e-10)
           if h==1 else Ridge(alpha=10)).fit(scale.transform(X),y)
    def predict(rows,cues=None):
        data=[r["x"]+([r["cue"] if cues is None else cues[i]] if with_cue else [])
              for i,r in enumerate(rows)]
        X=scale.transform(data)
        return model.predict_proba(X)[:,1] if h==1 else model.predict(X)
    return predict,float(model.coef_.ravel()[-1])

def score(cases,h,rotations=True):
    rng=np.random.default_rng(20261227)
    out=[]
    for date in (0,1):
        train=[r for r in cases if r["date"]!=date]
        test=[r for r in cases if r["date"]==date]
        distinct=len({(r["a"],r["j"]) for r in test})
        if not train or not test or len(set(r["y"] for r in train))<2:
            out.append({"date":date,"n":len(test),"distinct_A":distinct,"unscored":True}); continue
        base,_=fit(train,h,False); full,coef=fit(train,h,True)
        y=np.array([r["y"] for r in test])
        l0=losses(y,base(test),h); l1=losses(y,full(test),h); diff=l0-l1
        groups={}
        for i,r in enumerate(test):
            groups.setdefault((r["a"],r["j"]),[]).append(i)
        dropped=[float(np.mean(np.delete(diff,idx))) for idx in groups.values() if len(idx)<len(diff)]
        d=dict(date=date,n=len(test),distinct_A=distinct,directions=dict(Counter(r["b"] for r in test)),
               baseline=float(l0.mean()),full=float(l1.mean()),saving_pct=float(100*diff.mean()/l0.mean()),
               coef=coef,better=int((diff>1e-12).sum()),worse=int((diff< -1e-12).sum()),
               y_var=float(y.var()),cue_var=float(np.var([r["cue"] for r in test])),
               worst_excess=float((-diff).max()), drop_A_gain_range=[min(dropped),max(dropped)] if dropped else None)
        if h==1: d["positives"]=int(y.sum())
        if rotations:
            cues=np.array([r["cue"] for r in test])
            sender_groups={}
            for key,idx in groups.items():
                sender_groups.setdefault(key[0],[]).append((test[idx[0]]["end"],idx))
            ge=0
            for z in range(199):
                shuffled=cues.copy()
                for seq in sender_groups.values():
                    seq=sorted(seq,key=lambda v:v[0]); n=len(seq)
                    shift=int(rng.integers(1,n)) if n>1 else 0
                    for j,(_,idx) in enumerate(seq):
                        shuffled[idx]=cues[seq[(j+shift)%n][1][0]]
                ge+=float(losses(y,full(test,shuffled),h).mean())<=float(l1.mean())+1e-12
            d["shift_fraction"]=(1+ge)/200
        out.append(d)
    return out

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    groups=load(args.input)
    result={}
    for h in range(1,5):
        cases,counts=make(groups,h)
        if args.check:
            check,cc=make(groups,h,brute=True)
            assert cases==check and counts==cc, h
        entry={"counts":counts,"primary":score(cases,h)}
        for name,opts in (("age60",dict(age=60)),("clock_minus10",dict(shift=-10)),
                          ("clock_plus10",dict(shift=10)),("detector_guard",dict(guard=True))):
            cs,ct=make(groups,h,**opts)
            entry[name]=score(cs,h,False)
        result["H"+str(h)]=entry
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":
    main()
