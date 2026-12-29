"""Independent numerical check of one companion track (no shared scorer code)."""
import csv,json,math,sys
from collections import Counter,defaultdict
from statistics import median,mean
from datetime import datetime
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);out={'environment':json.load(open(sys.argv[2]))}
def rows(n):return list(csv.DictReader((root/n).open(encoding="utf-8-sig")))
def num(s):
    try:return float(s)
    except ValueError:return math.nan

def eco():
    weather=defaultdict(list);sounds=defaultdict(list)
    for x in rows("hours-other.csv"):
        if x["season"].startswith("hat"):weather[(x["season"],int(float(x["hour"])))].append(tuple(num(x[k]) for k in ("depth38","depth125","celsius")))
    for x in rows("pace-other.csv"):
        if x["season"].startswith("hat"):
            v=[num(x[k]) for k in ("noise","snr","pace","early","late")]
            if all(math.isfinite(a) for a in v):sounds[(x["season"],int(float(x["hour"])))].append(v)
    joined=[]
    for k in sorted(sounds):
        if len(weather[k])==1 and all(map(math.isfinite,weather[k][0])):
            joined.append((k,*weather[k][0],*[median(v) for v in zip(*sounds[k])]))
    labels=[(k[0],k[1]//168) for k,*v in joined];seasons=sorted({k[0] for k,*v in joined})
    assert len(joined)==out["environment"]["flow"]["eligible_hours"]
    X=[];P=[];Y=[]
    for (s,h),d38,d125,temp,noise,snr,p,e,l in joined:
        X.append([int(s==o) for o in seasons]+[q for z in (24,8766) for q in (math.sin(2*math.pi*h/z),math.cos(2*math.pi*h/z))]+[temp,noise,snr]);P.append([p,e,l]);Y.append([d38,d125])
    X=np.array(X,float);P=np.array(P);Y=np.array(Y);Q=P.copy()
    for season in seasons:
        ids=[i for i,(k,*v) in enumerate(joined) if k[0]==season]
        for j,i in enumerate(ids):Q[i]=P[ids[j-1]]
    def loss(a,y):
        losses=[]
        for w in sorted(set(labels)):
            te=np.array([v==w for v in labels]);tr=~te;train=a[tr]
            mu=train.mean(axis=0);sd=train.std(axis=0);sd[sd==0]=1
            mat=np.column_stack([np.ones(len(train)),(train-mu)/sd]);test=np.column_stack([np.ones(te.sum()),(a[te]-mu)/sd])
            counts=Counter(v for i,v in enumerate(labels) if tr[i])
            weights=np.sqrt([tr.sum()/(len(counts)*counts[v]) for i,v in enumerate(labels) if tr[i]])
            reg=np.sqrt(10)*np.eye(mat.shape[1]);reg[0,0]=0
            c=np.linalg.lstsq(np.vstack([mat*weights[:,None],reg]),np.r_[y[tr]*weights,np.zeros(len(reg))],rcond=None)[0]
            preds=np.sum(test*c,axis=1);losses.append(float(np.mean(abs(preds-y[te]))))
        return mean(losses)
    err=0
    for j,k in enumerate(("depth38","depth125")):
        m0,m1,m2=[loss(a,Y[:,j]) for a in (X,np.column_stack([X,P]),np.column_stack([X,Q]))]
        r=out["environment"]["tests"][k]
        err=max(err,abs(m0-r["baseline_mae"]),abs(m1-r["acoustic_mae"]),abs(100*(m0-m2)/m0-r["sham_gain_pct"]))
    assert err<1e-8,err
    return {"hours":len(joined),"weeks":len(set(labels)),"max_difference":err}
print(json.dumps({'environment':eco(),"status":"PASS"},indent=2))
