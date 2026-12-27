"""Independent scalar anchor enumeration and augmented least squares, primary only."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
from bisect import bisect_left
from collections import Counter, defaultdict
from csv import DictReader
from gzip import open as gzopen
from itertools import combinations
from math import sin,cos,pi,isfinite
from statistics import median
import json,sys
from pathlib import Path
import numpy as np

def load(d,name):
    with gzopen(d/(name+".csv.gz"),"rt") as f:return list(DictReader(f))

def identity(row):return (int(float(row["time"])),row["site"],float(row["way"]))
def number(v):return float(v or "nan")
def angles(a,b):return min(abs(a-b)%360,360-abs(a-b)%360)

def independently(d):
    voices=load(d,"voices");delays=load(d,"delays")
    assert [identity(r) for r in voices]==[identity(r) for r in delays]
    counts=Counter(map(identity,voices)); pool=defaultdict(list)
    for i,r in enumerate(voices):
        if r["site"] in "AB" and number(r["share"])<.3:pool[identity(r)[:2]].append(i)
    arrivals={}
    for file in ("decisive-A","decisive-B"):
        for r in load(d,file):
            k=identity(r)+(r["hydrophone"],)
            assert k not in arrivals
            arrivals[k]=sorted(set(float(t)/1000 for t in r["clicks"].split() if 0<=float(t)<60000))
    by=defaultdict(list); minutes=set()
    for (time,site),idx in pool.items():
        if len(idx)!=2:continue
        i,j=idx
        ks=[identity(voices[k]) for k in idx]
        if any(counts[k]!=1 for k in ks):continue
        if not all(number(voices[k]["quality"])>=2 and number(voices[k]["voice"])>5.75 for k in idx):continue
        if abs(number(voices[i]["voice"])-number(voices[j]["voice"]))<.3-1e-10:continue
        if angles(ks[0][2],ks[1][2])<5-1e-10:continue
        diffs=[]
        for h in ("A1","A2","A3","C","B1","B2","B3"):
            a,b=(number(delays[k][h]) for k in idx)
            if isfinite(a) and isfinite(b):diffs.append(a-b)
        if len(diffs)<4 or any(max(trip)-min(trip)<=1.5+1e-10 for trip in combinations(diffs,3)):continue
        if any(len(arrivals.get(k+(site+h,),[]))<12 for k in ks for h in "12"):continue
        nt=(time+4*3600)//86400-1
        for c,b in [(ks[0],ks[1]),(ks[1],ks[0])]:
            A=arrivals[c+(site+"1",)];B=arrivals[b+(site+"2",)]
            prior=-999
            for block in range(5,55,5):
                bi=bisect_left(B,block)
                if bi>=len(B) or bi<4:continue
                t=B[bi]
                if not block<=t<block+5 or t-prior<=2:continue
                ai=bisect_left(A,t)-1
                if ai<4:continue
                bg=[B[k+1]-B[k] for k in range(bi-4,bi)]
                ag=[A[k+1]-A[k] for k in range(ai-4,ai)]
                if not all(.2-1e-10<=gap<=1.5+1e-10 for gap in bg+ag):continue
                age=t-A[ai]
                if not .08-1e-10<=age<=1.5+1e-10:continue
                prior=t
                y=min([2]+[q-t for q in B[bi+1:bi+2]])
                angle=2*pi*age/median(ag)
                xx=bg+[median(bg)]+ag+[median(ag),block/60]
                by[nt].append((xx+[sin(angle),cos(angle)],y))
                minutes.add((time,site))
    return by,minutes

def losses(by):
    result={}
    for nt,test in sorted(by.items()):
        train=[(x,y,len(rows)) for k,rows in by.items() if k!=nt for x,y in rows]
        x=np.array([r[0] for r in train]); y=np.array([r[1] for r in train])
        xt=np.array([r[0] for r in test]); yt=np.array([r[1] for r in test])
        w=np.sqrt(np.array([len(train)/((len(by)-1)*r[2]) for r in train]))
        mu=x.mean(axis=0);sd=x.std(axis=0);sd[sd==0]=1
        x=(x-mu)/sd;xt=(xt-mu)/sd;vals=[]
        for p in (11,13):
            mat=np.c_[np.ones(len(x)),x[:,:p]]
            testmat=np.c_[np.ones(len(xt)),xt[:,:p]]
            reg=np.sqrt(10)*np.eye(p+1);reg[0,0]=0
            beta=np.linalg.lstsq(np.vstack([mat*w[:,None],reg]),np.r_[y*w,np.zeros(p+1)],rcond=None)[0]
            vals.append(float(np.mean(abs(np.clip(testmat@beta,0,2)-yt))*1000))
        result[str(nt)]=vals
    return result

if __name__=="__main__":
    by,minutes=independently(Path(sys.argv[1]));expected=json.load(open(sys.argv[2]))["primary"]
    counts={str(k):len(v) for k,v in by.items()}
    assert counts==expected["anchors_by_night"]
    assert len(minutes)==expected["pair_minutes"] and sum(counts.values())==expected["anchors"]
    calc=losses(by)
    assert set(calc)==set(expected["night_losses_ms"])
    error=max(abs(a-b) for k in calc for a,b in zip(calc[k],expected["night_losses_ms"][k]))
    assert error<1e-7,error
    g=np.array(list(calc.values()));print(json.dumps({"status":"PASS","anchors":sum(counts.values()),"pair_minutes":len(minutes),"nights":len(by),"m0_mae_ms":float(g[:,0].mean()),"m1_mae_ms":float(g[:,1].mean()),"gain_ms":float((g[:,0]-g[:,1]).mean()),"max_night_loss_difference_ms":error},indent=2))
