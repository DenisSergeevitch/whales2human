"""Independent integer-clock join and augmented least squares for T01 study."""
import argparse
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import numpy as np
from buzz_rdx import read_table

PAIRS=((1,"sw19_241a","sw19_241b"),(3,"sw19_244a","sw19_245a"),
       (8,"sw19_255b","sw19_255c"),(9,"sw19_259a","sw19_259b"))
MIN=60000
FLAGS=("DW_2h","UPAS_2h","TS")


def reconstruct(path,strict=False):
    data=read_table(path)
    ts=defaultdict(dict)
    for i,tag in enumerate(data["tag"]):
        if tag not in {t for _,a,b in PAIRS for t in (a,b)}:
            continue
        row={k:v[i] for k,v in data.items()}
        t=round(float(row["datetime"])*1000)
        assert t not in ts[tag]
        ts[tag][t]=row
    # Independently confirm a published row example from #163 (direct depth difference).
    depth={int(r):v for r,v in zip(data["row"],data["depth_first"])}
    assert abs((depth[32883]-depth[32882])-87.67272191329766)<1e-8
    for seq in ts.values():
        assert len({t%MIN for t in seq})==1
    def valid(row):
        return (row["baseline"]==1 and all(row[k] in (0,1) for k in FLAGS)
            and (not strict or all(row[k]==0 for k in FLAGS))
            and math.isfinite(row["depth_first"]) and row["BUZZ_pres"] in (0,1)
            and math.isfinite(row["fluken"]) and row["fluken"]>=0)
    events={}; counts=Counter()
    for pair,a,b in PAIRS:
        for B,A in ((a,b),(b,a)):
            epoch=min(ts[A])
            for t,row in sorted(ts[B].items()):
                # Join against the actual independent A minute lattice, not
                # pairwise sorted nearest-neighbor offsets.
                s=epoch+((t-2*MIN-epoch)//MIN)*MIN
                f=epoch+(-(-(t+2*MIN-epoch)//MIN))*MIN
                bkeys=list(range(t-4*MIN,t+2*MIN,MIN))
                akeys=list(range(s-3*MIN,f+2*MIN,MIN))
                if not all(k in ts[B] and valid(ts[B][k]) for k in bkeys):
                    continue
                if not (t-3*MIN<s<=t-2*MIN and t+2*MIN<=f<t+3*MIN):
                    continue
                if not all(k in ts[A] and valid(ts[A][k]) for k in akeys):
                    continue
                br=ts[B]; ar=ts[A]
                bd=lambda i: float(br[t+i*MIN]["depth_first"])
                ad=lambda i: float(ar[s+i*MIN]["depth_first"])
                gap=ad(1)-bd(0)
                if min(ad(1),bd(0))<100 or abs(gap)<50:
                    continue
                d=1 if gap>0 else -1
                bz=lambda i: int(br[t+i*MIN]["BUZZ_pres"])
                az=lambda i: int(ar[s+i*MIN]["BUZZ_pres"])
                bm=[d*(bd(0)-bd(-k)) for k in (1,2,4)]
                am=[d*(ad(1)-ad(1-k)) for k in (1,2,4)]
                bmean=mean([bz(j) for j in (-3,-2,-1)])
                amean=mean([az(j) for j in (-3,-2,-1)])
                bstroke=mean([float(br[t+j*MIN]["fluken"]) for j in (-3,-2,-1)])
                astroke=mean([float(ar[s+j*MIN]["fluken"]) for j in (-3,-2,-1)])
                own=[bd(0),d,*bm,abs(bm[0]),bz(-1),bmean,bstroke]
                if not strict:
                    own.extend(float(br[t-MIN][k]) for k in FLAGS)
                joint=own+[ad(1),abs(gap),*am,abs(am[0]),az(-1),amean,astroke]
                if not strict:
                    joint.extend(float(ar[s][k]) for k in FLAGS)
                key=int(row["row"])
                assert key not in events
                events[key]=dict(pair=pair,recipient=B,donor=A,Brow=key,
                    Prow=int(ar[s]["row"]),Frow=int(ar[f]["row"]),Bnext=int(br[t+MIN]["row"]),
                    direction=d,past=az(0),future=int(ar[f]["BUZZ_pres"]),
                    y=d*(bd(1)-bd(0)),last=bm[0],own=own,joint=joint,
                    past_lead=(t-s-MIN)/1000,future_delay=(f-t-MIN)/1000,t=t/1000)
                counts[pair,B]+=1
    return events,counts


def calc(train, test, model):
    def f(e):
        v=e["own"] if model=="own" else e["joint"]
        return v+[e[model]] if model in ("past","future") else v
    x=np.array([f(i) for i in train])
    y=np.array([e["y"] for e in train])
    # Different solve: append identity penalty rows and solve by SVD,
    # including a separately estimated unpenalized intercept.
    mu=np.mean(x,axis=0); scale=np.std(x,axis=0)
    scale[scale==0]=1
    z=(x-mu)/scale
    p=x.shape[1]
    full=np.vstack([np.column_stack([np.ones(len(z)),z]),
                    np.column_stack([np.zeros(p),np.eye(p)])])
    coef=np.linalg.lstsq(full,np.r_[y,np.zeros(p)],rcond=None)[0]
    def predict(e):
        return float(coef[0]+np.sum(((np.array(f(e))-mu)/scale)*coef[1:]))
    return predict,coef[-1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data",type=Path); parser.add_argument("--events",type=Path,required=True)
    args=parser.parse_args()
    strict,scount=reconstruct(args.data,True)
    assert len(strict)==229 and set(e["pair"] for e in strict.values())=={1}
    print("Independently checked strict gate: 229 rows, only one pair")
    events,counts=reconstruct(args.data)
    with args.events.open(newline="") as f:
        ref={int(e["Brow"]):e for e in csv.DictReader(f)}
    assert set(events)==set(ref),(len(events),len(ref),set(events)^set(ref))
    for key,e in events.items():
        for k in ("pair","Brow","Prow","Frow","Bnext","direction","past","future"):
            assert int(ref[key][k])==e[k],(key,k,e[k],ref[key][k])
        for k in ("recipient","donor"):
            assert ref[key][k]==e[k]
        for k in ("y","last","t","past_lead","future_delay"):
            assert abs(float(ref[key][k])-e[k])<1e-6,(key,k)
    print("Exact independent row/cue/target reconstruction",len(events))
    maxdiff=0
    predmap={}
    for pair,a,b in PAIRS:
        train=[e for e in events.values() if e["pair"]!=pair]
        test=[e for e in events.values() if e["pair"]==pair]
        for model in ("own","joint","past","future"):
            pred,coef=calc(train,test,model)
            for e in test:
                v=pred(e); key=e["Brow"]
                maxdiff=max(maxdiff,abs(v-float(ref[key]["pred_"+model])))
                predmap[key,"pred_"+model]=v
            if model=="past":
                for recipient in (a,b):
                    rec=sorted((e for e in test if e["recipient"]==recipient),key=lambda e:e["t"])
                    for e,nxt in zip(rec,rec[1:]+rec[:1]):
                        v=pred({**e,"past":nxt["past"]}); key=e["Brow"]
                        maxdiff=max(maxdiff,abs(v-float(ref[key]["pred_rotated"])))
                        predmap[key,"pred_rotated"]=v
            if model in ("past","future"):
                print(pair,model,"coefficient",round(float(coef),9))
    assert maxdiff<1e-8,maxdiff
    print("Maximum held-prediction or rotation discrepancy:",maxdiff)
    for model in ("pred_own","pred_joint","pred_past","pred_future","pred_rotated"):
        by_rec=defaultdict(list)
        for key,e in events.items():
            by_rec[e["pair"],e["recipient"]].append((predmap[key,model]-e["y"])**2)
        by_pair=defaultdict(list)
        for (pair,_),sq in by_rec.items():
            by_pair[pair].append(mean(sq))
        print(model,"RMSE",math.sqrt(mean(mean(v) for v in by_pair.values())))
    print("Verified",len(ref),"rows and",len(predmap),"independent predictions, all corresponding held folds and rotations.")

if __name__=="__main__":
    main()
