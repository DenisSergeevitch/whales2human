"""Independent time-walk and augmented least-squares check of the issue audit."""
import argparse
import csv
import hashlib
from collections import defaultdict, Counter
from pathlib import Path
import math
import numpy as np
from buzz_rdx import read_table

PAIRS=((1,"sw19_241a","sw19_241b"),(3,"sw19_244a","sw19_245a"),
       (8,"sw19_255b","sw19_255c"),(9,"sw19_259a","sw19_259b"))
FLAGS=("DW_2h","UPAS_2h","TS")
FIELDS=("datetime","depth_first","baseline","BUZZ_pres","fluken",*FLAGS,"row")

def valid(r):
    return (r["baseline"]==1 and math.isfinite(r["depth_first"]) and
            r["BUZZ_pres"] in (0,1) and r["fluken"]>=0 and math.isfinite(r["fluken"]) and
            all(r[k] in (0,1) for k in FLAGS))

def contiguous(rows):
    return all(abs(v["datetime"]-u["datetime"]-60)<=.001 for u,v in zip(rows,rows[1:]))

def features(H,C,d):
    # H: B four completed start pressures and issue depth.
    # C: A four completed start pressures and completed endpoint depth.
    def depth(r): return r["depth_first"]
    b=[depth(r) for r in H]; a=[depth(r) for r in C]
    deltas=lambda x:[d*(x[-1]-x[-1-i]) for i in (1,2,4)]
    bd=deltas(b); ad=deltas(a)
    def avg(rows,k): return sum(r[k] for r in rows)/len(rows)
    own=[b[-1],d,*bd,abs(bd[0]),H[-2]["BUZZ_pres"],avg(H[1:4],"BUZZ_pres"),avg(H[1:4],"fluken"),
         *(H[-2][k] for k in FLAGS)]
    joint=own+[a[-1],abs(a[-1]-b[-1]),*ad,abs(ad[0]),C[-3]["BUZZ_pres"],
               avg(C[:3],"BUZZ_pres"),avg(C[:3],"fluken"),*(C[-2][k] for k in FLAGS)]
    return own,joint

def reconstruct(table):
    ys=defaultdict(list)
    for i,tag in enumerate(table["tag"]):
        ys[tag].append({k:table[k][i].item() for k in FIELDS})
    for seq in ys.values(): seq.sort(key=lambda r:r["datetime"])
    out={}; counts=Counter()
    for pair,a,b in PAIRS:
        for bt,at in ((a,b),(b,a)):
            B,A=ys[bt],ys[at]
            s=-1; f=0
            for j,r in enumerate(B):
                t=r["datetime"]
                while s+1<len(A) and A[s+1]["datetime"] <= t-120: s+=1
                while f<len(A) and A[f]["datetime"] < t+120: f+=1
                h=B[max(j-4,0):j+1]
                c=A[max(s-3,0):s+2] if s>=0 else []
                def past_ok(seq):
                    return len(seq)==5 and contiguous(seq) and all(valid(i) for i in seq[:-1]) and math.isfinite(seq[-1]["depth_first"])
                if not past_ok(h) or not past_ok(c) or not(t-180 < c[-2]["datetime"] <= t-120): continue
                gap=c[-1]["depth_first"]-r["depth_first"]
                if min(c[-1]["depth_first"],r["depth_first"])<100 or abs(gap)<50: continue
                d=1 if gap>0 else -1
                own,joint=features(h,c,d)
                last_pre=max(i for i in range(1,len(h)) if h[i]["datetime"]<=c[-2]["datetime"])
                pre=d*(h[last_pre]["depth_first"]-h[last_pre-1]["depth_first"])
                z=dict(pair=pair,recipient=bt,donor=at,Brow=r["row"],Prow=c[-2]["row"],
                       t=t,past=c[-2]["BUZZ_pres"],direction=d,baseline_t=r["baseline"],
                       own=own,joint=joint,last=own[2],zero=0,pre_cue=pre,lead=t-c[-2]["datetime"]-60,
                       Bnext=None,y=None,old=False,reasons="")
                out[z["Brow"]]=z
                counts[pair,bt,"issued"]+=1
                if j+1==len(B) or not contiguous(B[j:j+2]) or not math.isfinite(B[j+1]["depth_first"]):
                    counts[pair,bt,"censored"]+=1; continue
                nxt=B[j+1]
                z["Bnext"]=nxt["row"]; z["y"]=d*(nxt["depth_first"]-r["depth_first"])
                rejects=[]
                if not valid(r): rejects.append("B_t_invalid")
                if not valid(nxt): rejects.append("B_next_invalid")
                if f>=len(A) or A[f]["datetime"]>=t+180: rejects.append("A_future_absent")
                elif f+1>=len(A) or not contiguous(A[s-3:f+2]): rejects.append("A_future_gap")
                elif not all(valid(q) for q in A[s+1:f+2]): rejects.append("A_future_invalid")
                z["old"]=not rejects
                z["reasons"]=";".join(rejects)
                if z["old"]: z["future"]=A[f]["BUZZ_pres"]
                counts[pair,bt,"old" if z["old"] else "new"]+=1
    return out,counts

def check_fields(given,derived):
    assert set(given)==set(derived)
    for row,e in derived.items():
        g=given[row]
        for k,v in e.items():
            raw=g[k]
            if v is None: assert raw=="", (row,k,raw)
            elif isinstance(v,bool): assert raw==str(v),(row,k)
            elif isinstance(v,list): np.testing.assert_allclose([float(x) for x in raw.split(";")],v,rtol=0,atol=1e-10)
            elif isinstance(v,str): assert raw==v,(row,k,raw,v)
            else: assert abs(float(raw)-v)<=1e-8,(row,k,raw,v)

def check_predictions(given,train,test,prefix,include_future=False):
    largest=0.; count=0
    for pair,*_ in PAIRS:
        tr=[e for e in train if e["pair"]!=pair]; te=[e for e in test if e["pair"]==pair]
        def design(e,m):
            if m=="own": return e["own"]
            return e["joint"]+([e[m]] if m in ("past","future") else [])
        for m in ("own","joint","past")+(("future",) if include_future else ()):
            X=np.asarray([design(e,m) for e in tr]); Y=np.array([e["y"] for e in tr])
            avg=X.mean(axis=0); scale=np.sqrt(np.mean((X-avg)**2,axis=0)); scale[scale==0]=1
            X=(X-avg)/scale
            # Ridge as least-squares augmented with identity rows; independent solver.
            rhs=np.r_[Y-Y.mean(), np.zeros(X.shape[1])]
            beta=np.linalg.lstsq(np.vstack([X,np.eye(X.shape[1])]),rhs,rcond=None)[0]
            preds=[(e,prefix+m, Y.mean()+((np.asarray(design(e,m))-avg)/scale)@beta) for e in te]
            if m=="past":
                for recipient in set(e["recipient"] for e in te):
                    seq=sorted([e for e in te if e["recipient"]==recipient],key=lambda e:e["t"])
                    for i,e in enumerate(seq):
                        decoy=dict(e,past=seq[(i+1)%len(seq)]["past"])
                        preds.append((e,prefix+"rotated",Y.mean()+((np.asarray(design(decoy,m))-avg)/scale)@beta))
            for e,k,value in preds:
                error=abs(value-float(given[e["Brow"]][k]))
                assert error<1e-8,(e["Brow"],k,error)
                largest=max(largest,error); count+=1
    return count,largest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path); p.add_argument("--details",type=Path,required=True)
    args=p.parse_args()
    assert hashlib.sha256(Path(__file__).with_name("buzz_rdx.py").read_bytes()).hexdigest()=="eeef8d547b107c13b0052360e4b9e401fdaa4722a81a290ef91368ad9184664b"
    with args.details.open() as f:
        given={int(r["Brow"]):r for r in csv.DictReader(f)}
    derived,counts=reconstruct(read_table(args.data))
    check_fields(given,derived)
    scored=[e for e in derived.values() if e["y"] is not None]
    old=[e for e in scored if e["old"]]; base=[e for e in scored if e["baseline_t"]==1]
    print("Independent issued/scored/old/new/baseline",len(derived),len(scored),len(old),len(scored)-len(old),len(base))
    print("Independent counts",sorted(counts.items()))
    for train,test,prefix,future in ((old,old,"old_",True),(scored,scored,"all_",False),
                                     (old,scored,"transfer_",False),(base,base,"baseline_",False)):
        n,largest=check_predictions(given,train,test,prefix,future)
        print(prefix,"independently verified",n,"predictions, max discrepancy",largest)
        def rmse(m):
            values=[]
            for pair,*_ in PAIRS:
                by=defaultdict(list)
                for e in test:
                    if e["pair"]==pair: by[e["recipient"]].append((float(given[e["Brow"]][prefix+m])-e["y"])**2)
                values.append(sum(sum(v)/len(v) for v in by.values())/len(by))
            return math.sqrt(sum(values)/len(values))
        print("RMSE", {m:rmse(m) for m in ("own","joint","past","rotated")})
    print("PASS independent matching, feature construction and held-encounter predictions")

if __name__=="__main__":
    main()
