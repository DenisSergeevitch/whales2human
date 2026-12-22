"""May 2018 role-switch latency at 6 ms. See PLAN.md before interpreting."""
from pathlib import Path
from statistics import mean
from hashlib import sha256
from collections import defaultdict, Counter
import csv
import subprocess
import sys
import xlrd
import numpy as np

FS = 60000
DEC = 360
H = np.array([.1,.2,.4,.8,1.6])
O = Path(sys.argv[1])
O.mkdir(exist_ok=True,parents=True)
roots = list(map(Path,sys.argv[2:]))
paths={}
for entry in Path(__file__).with_name("may.sha256").read_text().splitlines():
    digest,name=entry.split()
    paths[name]=next(r/name for r in roots if (r/name).is_file())
    assert sha256(paths[name].read_bytes()).hexdigest()==digest

def dump(name,seq):
    with (O/name).open("w") as f:
        wr=csv.DictWriter(f, fieldnames=list(seq[0]))
        wr.writeheader()
        wr.writerows(seq)

def sound(z,t):
    # No sample at or after t+6 ms can enter any statistic.
    x=z[t-60:t+DEC].copy()
    assert len(x)==420
    peak=max(abs(x))
    x-=x.mean()
    amp=np.sqrt(np.mean(x*x))
    p=abs(np.fft.rfft(x))**2
    freq=np.fft.rfftfreq(len(x),1/FS)
    bands=np.array([p[(freq>=a)&(freq<b)].sum()
                    for a,b in [(2000,5000),(5000,9000),(9000,15000),(15000,24000)]])
    frac=np.log((bands+1e-14)/(sum(bands)+4e-14))
    echo=np.max(np.abs(np.correlate(x,x,mode="full")[len(x)-1+120:len(x)+240]))
    return np.r_[frac,np.log(1e-10+amp),echo/(x@x+1e-14)],peak,amp

def history(age):
    elapsed=age[0] if age else 30.
    p=age[1]-age[0] if len(age)>=2 else 30.
    return [elapsed,p,max(-10,min(10,p-elapsed)),sum(a<10 for a in age)]

skips=Counter()
records=[]
for name,source in sorted(paths.items()):
    if not name.endswith(".flac"):
        continue
    short=name[:-5]
    date=int(name[2:5])
    z=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(source),
                                            "-f","s16le","-"]),"<i2").astype(float)/32768
    table=xlrd.open_workbook(str(paths[short+".xls"])).sheet_by_index(0)
    calls=[]
    for j in range(1,table.nrows):
        n,r,_,_,*marks=table.row_values(j)
        ticks=[round(t*FS) for t in marks if t!=""]
        assert n==len(ticks) and n>=2 and min(np.diff(ticks))>0 and r in (0,1)
        calls.append((ticks[0],j+1,int(r),ticks))
    calls.sort()
    for t,uid,a,marks in calls:
        skips["starts"]+=1
        if t<FS*.05 or t+2*FS>len(z):
            skips["edge"]+=1
            continue
        if marks[1]<=t+DEC or any(abs(u-t)<=DEC for _,k,_,v in calls if uid!=k for u in v):
            skips["other mark"]+=1
            continue
        age={label:[(t-u)/FS for u,_,r,_ in reversed(calls) if r==label and t-30*FS<=u<t]
             for label in (0,1)}
        own,alt=age[a],age[1-a]
        if len(alt)<2 or alt[0]>10:
            skips["not enough history"]+=1
            continue
        skips["forecast"]+=1
        base=history(alt)
        both=base+[a]+history(own)+[abs(alt[0]-(own[0] if own else 30.)),
                                  sum(abs(i-j)<.5 for i in alt for j in own if max(i,j)<=10)]
        feat,peak,_=sound(z,t)
        ambient,_,bg=sound(z,t-1800)
        # Missing past click means this decision is excluded only for the paired control.
        old=None
        if own and t-round(own[0]*FS)>=60:
            old=sound(z,t-round(own[0]*FS))[0]
        record=dict(file=short,day=date,row=uid,role=a,clip=int(peak>=.999),clear=int(peak>=4*bg))
        # Evaluation only. No subsequent times or second click enter the forecasts.
        following=[(u,k,r) for u,k,r,v in calls if u>t+DEC]
        opp=[(u,k) for u,k,r in following if a!=r]
        gap=(opp[0][0]-t)/FS if opp else np.inf
        nxt=(following[0][0]-t)/FS if following else np.inf
        early=int(bool(opp) and opp[0][0]<marks[1])
        # Independent outcome count and next-time calculations on worksheet rows.
        starts=np.asarray(table.col_values(4,1))
        labels=np.asarray(table.col_values(1,1))
        nearby=(labels!=a)&(starts>t/FS+.006)
        delta=np.rint(starts[nearby]*FS).astype(int)-t
        assert early==int(np.any(delta<round(table.cell_value(uid-1,5)*FS)-t))
        assert min(2,gap)==min(2,delta.min(initial=2*FS)/FS)
        assert marks[1]-t<=2*FS
        record.update(next_row=opp[0][1] if gap<=2 else "",seconds=min(2.,gap),early=early)
        records.append(dict(record=record,X=dict(clock=base,shared=both,click=both+list(feat),
                            ambient=both+list(ambient),previous=both+list(old) if old is not None else None),
                            Y=np.r_[min(2.,gap),gap<=H,early,min(2.,nxt)]))
print("Exclusions",skips)
print("day / n / clip / clean / marked by 2s / marked by .2s / before click 2")
for d in [140,143]:
    a=[q["record"] for q in records if q["record"]["day"]==d]
    print(d,len(a),sum(q["clip"] for q in a),sum(q["clear"] and not q["clip"] for q in a),
          sum(bool(q["next_row"]) for q in a),sum(q["seconds"]<=.2 for q in a),sum(q["early"] for q in a))

def fit(X,Y,te):
    X=np.asarray(X,dtype=float)
    if X.shape[1]==0:
        return np.tile(Y[~te].mean(0),(te.sum(),1))
    X=X-X[~te].mean(0)
    X/=np.maximum(X[~te].std(0),1e-8)
    m=Y[~te].mean(0)
    A=X[~te]
    B=Y[~te]-m
    w=np.linalg.solve(A.T@A+np.eye(A.shape[1])*10,A.T@B)
    # Independent augmented regression rather than normal equations.
    v=np.linalg.lstsq(np.vstack([A,np.eye(A.shape[1])*np.sqrt(10)]),
                      np.vstack([B,np.zeros((A.shape[1],Y.shape[1]))]),rcond=None)[0]
    assert np.allclose(w,v,rtol=1e-7,atol=1e-8)
    return np.clip(m+X[te]@w,0,[2,1,1,1,1,1,1,2])

def scores(Y,hat):
    mse=((Y-hat)**2).mean(0)
    return dict(rmse_s=np.sqrt(mse[0]),mae_s=abs(Y[:,0]-hat[:,0]).mean(),
                brier_avg=mse[1:6].mean(),brier_200=mse[2],brier_early=mse[6],
                blind_rmse_s=np.sqrt(mse[7]))

metrics=[]
predictions=[]
def evaluate(case,rows):
    Day=np.array([r["record"]["day"] for r in rows])
    Y=np.array([r["Y"] for r in rows])
    X={"constant":[[] for _ in rows]}
    for key in ["clock","shared","click","ambient"]+(["previous"] if case=="previous" else []):
        X[key]=[r["X"][key] for r in rows]
    groups=defaultdict(list)
    for i,r in enumerate(rows):
        groups[r["record"]["file"],r["record"]["role"]].append(i)
    rot=np.asarray(X["click"]).copy()
    for g in groups.values():
        rot[g,-6:]=np.roll(rot[g,-6:],1,axis=0)
    X["rotated"]=rot
    for d in [140,143]:
        te=Day==d
        labels=[r["record"].copy() for i,r in enumerate(rows) if te[i]]
        for k,m in X.items():
            hat=fit(m,Y,te)
            units=np.array([s["file"] for s in labels])
            for file in ["date",*sorted(set(units))]:
                mask=np.ones(len(units),bool) if file=="date" else units==file
                metrics.append(dict(case=case,day=d,file=file,model=k,n=int(mask.sum()),
                                    **scores(Y[te][mask],hat[mask])))
            for r,p in zip(labels,hat):
                r[k+"_s"]=round(p[0],6)
                r[k+"_early"]=round(p[6],6)
        if case=="full":
            predictions.extend(labels)
    for k in X:
        pair=[m for m in metrics if m["case"]==case and m["model"]==k and m["file"]=="date"]
        print(case,k,"RMSE20/23/avg, Brier avg, pre-second Brier, role-blind RMSE",
              *[round(m["rmse_s"],5) for m in pair],
              *[round(mean(m[key] for m in pair),6) for key in ["rmse_s","brier_avg","brier_early","blind_rmse_s"]])
evaluate("full",records)
evaluate("clean",[q for q in records if q["record"]["clear"] and not q["record"]["clip"]])
evaluate("previous",[q for q in records if q["X"]["previous"] is not None])
dump("predictions.csv",predictions)
dump("metrics.csv",metrics)
