"""Single-question exploratory analysis; see plan.md."""
import csv, hashlib, json, math, sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import numpy as np
EXPECTED = {
"DominicaCodas.csv":"53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
"hours-other.csv":"52b78ad12439eed24f2ebbf9ba031b0efbdd28fbda1dae4486d9520a225830ed",
"pace-other.csv":"96f19743a4a2a8e1de705f7653856e1b536b18f8f1cd438221d74d9f2427d06e",
"anchors.csv":"1d9de1fb05b025b2d9898b223c685cc99c72c6036ca84b7a4cb087457fdf737c"}
def read(root,name):
    p=root/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED[name]
    return list(csv.DictReader(p.open(encoding="utf-8-sig",newline="")))
def f(x):
    try:return float(x)
    except (ValueError,TypeError):return float("nan")
def finite(xs):return all(map(math.isfinite,xs))
def boot(d,seed):
    a=np.array(d);rng=np.random.default_rng(seed)
    return np.quantile(a[rng.integers(0,len(a),(10000,len(a)))].mean(axis=1),[.025,.975]).tolist()

def week_loss(X,y,week):
    losses=[]
    for w in sorted(set(week)):
        test=np.array([v==w for v in week]);train=~test
        rows=X[train];mu=rows.mean(axis=0);sd=rows.std(axis=0);sd[sd==0]=1
        z=np.c_[np.ones(train.sum()),(rows-mu)/sd];ztest=np.c_[np.ones(test.sum()),(X[test]-mu)/sd]
        ct=Counter(v for v,b in zip(week,train) if b)
        weights=np.array([train.sum()/(len(ct)*ct[v]) for v,b in zip(week,train) if b])
        beta=np.linalg.solve(z.T@(weights[:,None]*z)+np.diag([0]+[10.]*(z.shape[1]-1)),z.T@(weights*y[train]))
        losses.append(float(np.abs(ztest@beta-y[test]).mean()))
    return np.array(losses)

def environment(root):
    I=read(root,"hours-other.csv");P=read(root,"pace-other.csv")
    inst=defaultdict(list);pace=defaultdict(list);flow=Counter(input_instrument=len(I),input_acoustic=len(P))
    for r in I:
        if not r["season"].lower().startswith("hat"):continue
        flow["hat_instrument"]+=1
        h=f(r["hour"]);a=[f(r[k]) for k in ("depth38","depth125","celsius")]
        if finite([h]):inst[(r["season"],math.floor(h))].append(a)
    for r in P:
        if not r["season"].lower().startswith("hat"):continue
        flow["hat_acoustic"]+=1
        h=f(r["hour"]);a=[f(r[k]) for k in ("noise","snr","pace","early","late")]
        if finite([h]+a):pace[(r["season"],math.floor(h))].append(a)
    flow["finite_acoustic_rows"]=sum(map(len,pace.values()))
    flow["finite_acoustic_hour_bins"]=len(pace)
    cases=[]
    for k,x in sorted(pace.items()):
        if len(inst[k])!=1 or not finite(inst[k][0]):continue
        cases.append((k,*inst[k][0],*np.median(x,axis=0)))
    flow["eligible_hours"]=len(cases)
    if not cases:return {"flow":dict(flow),"verdict":"NO_MATCHED_HOURS"}
    keys=[r[0] for r in cases];week=[(s,h//168) for s,h in keys];season=sorted(set(s for s,h in keys))
    a=np.array([r[1:] for r in cases]);h=np.array([h for s,h in keys])
    cyclic=[z for t in (24,8766) for z in (np.sin(2*np.pi*h/t),np.cos(2*np.pi*h/t))]
    baseline=np.column_stack([np.array([[int(s==t) for t in season] for s,h in keys])]+cyclic+[a[:,2:5]])
    cue=a[:,5:8];sham=cue.copy()
    for s in season:
        ix=np.array([i for i,(k,h) in enumerate(keys) if k==s]);sham[ix]=cue[np.roll(ix,1)]
    result={"flow":dict(flow),"weeks":len(set(week)),"season_counts":dict(Counter(s for s,h in keys)),"tests":{}}
    if result["weeks"]<2:return result
    for j,k in enumerate(("depth38","depth125")):
        y=a[:,j];m0=week_loss(baseline,y,week);m1=week_loss(np.c_[baseline,cue],y,week);decoy=week_loss(np.c_[baseline,sham],y,week)
        d=m0-m1
        result["tests"][k]={"baseline_mae":float(m0.mean()),"acoustic_mae":float(m1.mean()),"gain_pct":float(100*d.mean()/m0.mean()),
                           "gain_ci":boot(d,20261228),"sham_gain_pct":float(100*(m0-decoy).mean()/m0.mean()),"weeks_improved":int(sum(d>0))}
    p=result["tests"]["depth38"];q=result["tests"]["depth125"]
    support=len(cases)>=100 and result["weeks"]>=20
    result["verdict"]="SUPPORTED_PROXY" if support and p["gain_pct"]>=10 and p["gain_ci"][0]>0 and q["gain_pct"]>0 and p["gain_pct"]>p["sham_gain_pct"] else ("NOT_SUPPORTED" if support else "UNDER_SUPPORTED")
    return result

if __name__=="__main__":
    root=Path(sys.argv[1])
    print(json.dumps(environment(root),indent=2,sort_keys=True))
