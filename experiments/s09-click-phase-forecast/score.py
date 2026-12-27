"""Frozen S09 received-click phase forecast. See plan.md. Python + numpy only."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import csv, gzip, hashlib, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

HYD = "A1 A2 A3 C B1 B2 B3".split()
FILES = ("voices", "delays", "decisive-A", "decisive-B")
SHA = ("eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1",
       "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5",
       "bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1",
       "821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33")

def key(r):
    return int(float(r["time"])), r["site"], float(r["way"])

def num(v):
    return float(v) if v else float("nan")

def read(path):
    with gzip.open(path, "rt", newline="") as f:
        return list(csv.DictReader(f))

def pack(root):
    paths = [root / (f+".csv.gz") for f in FILES]
    assert tuple(hashlib.sha256(p.read_bytes()).hexdigest() for p in paths) == SHA
    V,D,C1,C2 = map(read, paths)
    assert len(V)==len(D) and all(key(v)==key(d) for v,d in zip(V,D))
    counts = Counter(key(v) for v in V)
    clicks = {}
    for c in C1+C2:
        k = (*key(c), c["hydrophone"])
        assert k not in clicks, ("duplicate decisive key", k)
        t = np.unique(np.array(c["clicks"].split(),float)/1000)
        clicks[k] = t[(t>=0)&(t<60)]
    groups = defaultdict(list)
    for v,d in zip(V,D):
        k=key(v)
        if k[1] in ("A","B") and num(v["share"])<.30:
            groups[k[:2]].append((v,d,k))
    flow = Counter(voice_rows=len(V), decisive_receiver_rows=len(clicks), group_minutes=len(groups))
    pairs=[]
    for (time,site), members in sorted(groups.items()):
        if len(members)!=2: continue
        flow["two_trains"]+=1
        (v,d,k),(w,e,j)=members
        if counts[k]!=1 or counts[j]!=1: continue
        if not all(num(r["quality"])>=2 and num(r["voice"])>5.75 for r in (v,w)): continue
        flow["clear"]+=1
        if abs(num(v["voice"])-num(w["voice"]))+1e-10<.30 or abs((k[2]-j[2]+180)%360-180)+1e-10<5: continue
        flow["separated"]+=1
        delta=np.array([num(d[h])-num(e[h]) for h in HYD])
        delta=np.sort(delta[np.isfinite(delta)])
        if len(delta)<4 or np.any(delta[2:]-delta[:-2]<=1.5+1e-10): continue
        flow["delay_guard"]+=1
        ts=[[clicks.get((*q,site+h),np.array([])) for h in "12"] for q in (k,j)]
        if min(map(len,ts[0]+ts[1]))<12:continue
        pairs.append((time,site,ts))
    flow["receiver_eligible_pair_minutes"]=len(pairs)
    return pairs,dict(flow)

def cases(pairs, swap=False, reverse=False, guard=.08):
    rows=[]
    for ip,(time,site,ts) in enumerate(pairs):
        night=(time+14400)//86400-1
        for direction in (0,1):
            A=ts[direction][int(swap)]
            B=ts[1-direction][1-int(swap)]
            if reverse:
                A=np.sort(60-A); A=A[(A>=0)&(A<60)]
                B=np.sort(60-B); B=B[(B>=0)&(B<60)]
            last=-100
            for block in range(5,55,5):
                bi=np.searchsorted(B,block)
                if bi<4 or bi>=len(B):continue
                t=B[bi]
                if t>=block+5 or t-last<=2:continue
                ai=np.searchsorted(A,t)-1
                if ai<4:continue
                bg=np.diff(B[bi-4:bi+1]); ag=np.diff(A[ai-4:ai+1])
                if np.any((bg<.2-1e-10)|(bg>1.5+1e-10)) or np.any((ag<.2-1e-10)|(ag>1.5+1e-10)):continue
                bm,am=np.median(bg),np.median(ag)
                age=t-A[ai]
                if age<guard-1e-10 or age>1.5+1e-10:continue
                if guard==.15 and age>am-.15+1e-10:continue
                last=t
                y=min(2.,B[bi+1]-t) if bi+1<len(B) else 2.
                x=[*bg,bm,*ag,am,block/60]
                phase=2*np.pi*age/am
                rows.append((night,ip,direction,block,x,[np.sin(phase),np.cos(phase)],y))
    return rows

def arrays(rows):
    n=np.array([r[0] for r in rows],int)
    group=np.array([r[1]*2+r[2] for r in rows],int)
    X=np.array([r[4] for r in rows],float)
    P=np.array([r[5] for r in rows],float)
    Y=np.array([r[6] for r in rows],float)
    return n,group,X,P,Y

def folds(n,X,Y):
    out=[]
    for night in np.unique(n):
        te=n==night; tr=~te; xx=X[tr]; yy=Y[tr]
        mean=xx.mean(axis=0); std=xx.std(axis=0); std[std==0]=1
        x=(xx-mean)/std
        z=(X[te]-mean)/std
        x=np.column_stack((np.ones(len(x)),x)); z=np.column_stack((np.ones(len(z)),z))
        ns,cts=np.unique(n[tr],return_counts=True)
        weights=len(xx)/(len(ns)*cts[np.searchsorted(ns,n[tr])])
        pen=np.diag([0]+[10.]*(x.shape[1]-1))
        beta=np.linalg.solve(x.T@(weights[:,None]*x)+pen,x.T@(weights*yy))
        pred=np.clip(z@beta,0,2)
        out.append(float(np.abs(pred-Y[te]).mean()*1000))
    return np.array(out)

def evaluate(rows):
    if not rows:return {"anchors":0,"pair_minutes":0,"nights":0},None
    n,g,X,P,Y=arrays(rows); nights=np.unique(n)
    out={"anchors":len(n),"pair_minutes":len(np.unique(g//2)),"nights":len(nights),
         "anchors_by_night":{str(k):int(sum(n==k)) for k in nights}}
    if len(nights)<2:return out,None
    m0=folds(n,X,Y);m1=folds(n,np.c_[X,P],Y);diff=m0-m1
    s0,s1=m0.mean(),m1.mean(); rng=np.random.default_rng(20261227)
    boot=diff[rng.integers(0,len(diff),(10000,len(diff)))].mean(axis=1)
    out.update(m0_mae_ms=float(s0),m1_mae_ms=float(s1),gain_ms=float(diff.mean()),
               gain_percent=float(100*diff.mean()/s0),ci95_ms=np.quantile(boot,[.025,.975]).tolist(),
               positive_nights=int(sum(diff>0)),min_delete_night_gain_ms=float(min((diff.sum()-diff)/(len(diff)-1))),
               night_losses_ms={str(k):[float(a),float(b)] for k,a,b in zip(nights,m0,m1)})
    return out,(n,g,X,P,Y,m0,diff)

def floor(o):
    return o["anchors"]>=200 and o["pair_minutes"]>=100 and o["nights"]>=8

def toy():
    a=np.arange(.23,60,.75); b=np.arange(.50,60,.75)
    c=cases([(0,"A",[[a,a],[b,b]])])
    assert len(c)==20 and all(abs(r[6]-.75)<1e-9 for r in c)
    assert np.allclose(c[0][4][:10],.75)
    assert abs(np.linalg.norm(c[0][5])-1)<1e-12
    # last click before right edge is scored as capped, not dropped
    b=b[b<=50.0]
    c=cases([(0,"A",[[a,a],[b,b]])])
    assert any(r[2]==0 and r[3]==50 and r[6]==2 for r in c)

def main(root):
    toy()
    pairs,flow=pack(root)
    outputs={"flow":flow}
    for name,args in [("primary",{}),("receiver_swap",{"swap":True}),
                      ("reversed_time",{"reverse":True}),("detector_guard",{"guard":.15})]:
        rows=cases(pairs,**args); o,data=evaluate(rows); outputs[name]=o
        if name=="primary" and data is not None:
            n,g,X,P,Y,m0,diff=data
            rng=np.random.default_rng(20261228)
            groups=[np.flatnonzero(g==u) for u in np.unique(g)]
            gains=[]
            for _ in range(199):
                index=np.arange(len(n))
                for ix in groups:index[ix]=rng.permutation(ix)
                gains.append(float((m0-folds(n,np.c_[X,P[index]],Y)).mean()))
            outputs["shuffle"]={"draws":199,"p":(1+sum(v>=o["gain_ms"] for v in gains))/200,
                "gain_quantiles_ms":np.quantile(gains,[0,.05,.5,.95,1]).tolist(),
                "fraction_non_singleton":sum(len(ix) for ix in groups if len(ix)>1)/len(n)}
    p=outputs["primary"]
    checks={"support":floor(p),"gain":p.get("gain_ms",-1)>=5 and p.get("gain_percent",-1)>=5,
            "ci":p.get("ci95_ms",[-1])[0]>0,
            "night_sign":p.get("positive_nights",0)>=math.ceil(2*p["nights"]/3),
            "shuffle":outputs.get("shuffle",{}).get("p",1)<=.05,
            "receiver_swap":floor(outputs["receiver_swap"]) and outputs["receiver_swap"].get("gain_ms",-1)>0,
            "reversed_time":outputs["reversed_time"].get("gain_ms",float("inf"))<min(5,p.get("gain_ms",-1)),
            "detector_guard":floor(outputs["detector_guard"]) and outputs["detector_guard"].get("gain_ms",-1)>0}
    outputs["gates"]=checks
    outputs["verdict"]="SUPPORTED" if all(checks.values()) else ("UNDER_SUPPORTED" if not checks["support"] else "NOT_SUPPORTED")
    outputs["python"]=sys.version.split()[0]; outputs["numpy"]=np.__version__
    print(json.dumps(outputs,indent=2,sort_keys=True))

if __name__=="__main__":
    main(Path(sys.argv[1]))
