"""Frozen temporal negative-control test; see buzz-time-direction-plan.md."""
import argparse
import csv
import itertools
from collections import Counter
from pathlib import Path
import numpy as np
from buzz_rdx import read_table

PAIRS = {1:("sw19_241a","sw19_241b"), 3:("sw19_244a","sw19_245a"),
         8:("sw19_255b","sw19_255c"), 9:("sw19_259a","sw19_259b")}


def get_sequence(table, tag, strict=False):
    ix = np.flatnonzero(table["tag"] == tag)
    ix = ix[np.argsort(table["datetime"][ix])]
    d = {k:v[ix] for k,v in table.items()}
    assert np.all(np.diff(d["datetime"]) > 0)
    d["valid"] = ((d["baseline"] == 1) & np.isin(d["DW_2h"],[0,1]) &
                  np.isin(d["UPAS_2h"],[0,1]) & np.isin(d["TS"],[0,1]) &
                  np.isfinite(d["depth_first"]) & np.isin(d["BUZZ_pres"], [0,1]) &
                  np.isfinite(d["fluken"]) & (d["fluken"]>=0))
    if strict:
        d["valid"] &= (d["DW_2h"]==0)&(d["UPAS_2h"]==0)&(d["TS"]==0)
    return d


def contiguous(d, lo, hi):
    return (lo>=0 and hi<len(d["row"]) and
            np.all(np.abs(np.diff(d["datetime"][lo:hi+1])-60)<=.001))


def select(table, strict=False):
    events, gates = [], {}
    for pair, tags in PAIRS.items():
        for bt, at in (tags,tags[::-1]):
            B,A = get_sequence(table,bt,strict),get_sequence(table,at,strict)
            b, a = B["depth_first"],A["depth_first"]
            c = gates[pair,bt] = Counter()
            for j,t in enumerate(B["datetime"]):
                c["candidate"] += 1
                if not contiguous(B,j-4,j+1):
                    c["B_coverage"] += 1; continue
                if not np.all(B["valid"][j-4:j+2]):
                    c["B_mask_or_missing"] += 1; continue
                s = int(np.searchsorted(A["datetime"],t-120,side="right")-1)
                f = int(np.searchsorted(A["datetime"],t+120,side="left"))
                if not (0<=s<len(a) and 0<=f<len(a)
                        and t-180<A["datetime"][s]<=t-120
                        and t+120<=A["datetime"][f]<t+180
                        and contiguous(A,s-3,f+1)):
                    c["A_coverage"] += 1; continue
                if not np.all(A["valid"][s-3:f+2]):
                    c["A_mask_or_missing"] += 1; continue
                gap=a[s+1]-b[j]
                if min(a[s+1],b[j])<100:
                    c["shallow"] += 1; continue
                if abs(gap)<50:
                    c["depth_gap"] += 1; continue
                direction = np.sign(gap)
                b1 = direction*(b[j]-b[j-1])
                a1 = direction*(a[s+1]-a[s])
                xown=[b[j],direction,b1,direction*(b[j]-b[j-2]),
                      direction*(b[j]-b[j-4]),abs(b1),B["BUZZ_pres"][j-1],
                      np.mean(B["BUZZ_pres"][j-3:j]),np.mean(B["fluken"][j-3:j])]
                if not strict:
                    xown += [B[k][j-1] for k in ("DW_2h","UPAS_2h","TS")]
                xjoint=xown+[a[s+1],abs(gap),a1,direction*(a[s+1]-a[s-1]),
                      direction*(a[s+1]-a[s-3]),abs(a1),A["BUZZ_pres"][s-1],
                      np.mean(A["BUZZ_pres"][s-3:s]),np.mean(A["fluken"][s-3:s])]
                if not strict:
                    xjoint += [A[k][s] for k in ("DW_2h","UPAS_2h","TS")]
                events.append(dict(pair=pair,recipient=bt,donor=at,Brow=int(B["row"][j]),
                    Prow=int(A["row"][s]),Frow=int(A["row"][f]),Bnext=int(B["row"][j+1]),
                    direction=int(direction),past=int(A["BUZZ_pres"][s]),future=int(A["BUZZ_pres"][f]),
                    y=direction*(b[j+1]-b[j]),last=b1,own=np.array(xown),joint=np.array(xjoint),
                    past_lead=t-A["datetime"][s]-60,future_delay=A["datetime"][f]-(t+60),t=t))
                c["scored"] += 1
    return events,gates


def weights_mse(items, pred):
    groups={}
    for e in items:
        groups.setdefault(e["pair"],{}).setdefault(e["recipient"],[]).append((e[pred]-e["y"])**2)
    return float(np.mean([np.mean([np.mean(v) for v in byrec.values()]) for byrec in groups.values()]))


def fit(train,model):
    def features(e):
        z=e["own"] if model=="own" else e["joint"]
        return np.r_[z,e[model]] if model in ("past","future") else z
    x=np.array([features(e) for e in train])
    y=np.array([e["y"] for e in train])
    mu,sd=x.mean(axis=0),x.std(axis=0)
    sd[sd==0]=1
    z=(x-mu)/sd
    assert np.all(np.isfinite(z)) and np.all(np.isfinite(y))
    # Explicit contractions avoid spurious BLAS floating-status warnings on
    # some Accelerate builds; the normal equations are unchanged.
    gram=np.einsum("ni,nj->ij",z,z)+np.eye(x.shape[1])
    rhs=np.einsum("ni,n->i",z,y-y.mean())
    beta=np.linalg.solve(gram,rhs)
    assert np.all(np.isfinite(beta))
    def predict(e):
        return float(y.mean()+np.sum(((features(e)-mu)/sd)*beta))
    return predict,beta


def score(events):
    slopes={}
    for pair in PAIRS:
        train=[e for e in events if e["pair"]!=pair]
        test=[e for e in events if e["pair"]==pair]
        if not train or not test:
            continue
        for model in ("own","joint","past","future"):
            pred,beta=fit(train,model)
            if model in ("past","future"):
                slopes[pair,model]=float(beta[-1])
            for e in test:
                e["pred_"+model]=pred(e)
            if model=="past":
                for recipient in PAIRS[pair]:
                    seq=sorted([e for e in test if e["recipient"]==recipient],key=lambda e:e["t"])
                    for e,nxt in zip(seq,seq[1:]+seq[:1]):
                        e["pred_rotated"]=pred({**e,"past":nxt["past"]})
        for e in test:
            e["zero"]=0
    return slopes


def report(events,gates,slopes):
    names=("zero","last","pred_own","pred_joint","pred_past","pred_future","pred_rotated")
    print("Gates")
    for k,g in gates.items():
        print(k,dict(g))
    print("pair recipient n past future deeper RMSE zero last own joint past future rotated")
    for pair in PAIRS:
        for recipient in PAIRS[pair]:
            rows=[e for e in events if e["pair"]==pair and e["recipient"]==recipient]
            if rows:
                print(pair,recipient,len(rows),sum(e["past"] for e in rows),
                    sum(e["future"] for e in rows),sum(e["direction"]>0 for e in rows),
                    *(f"{np.sqrt(weights_mse(rows,n)):.6f}" for n in names))
    gains=[]; support=[]
    for pair in PAIRS:
        rows=[e for e in events if e["pair"]==pair]
        if not rows:
            support.append(False); continue
        p,f=sum(e["past"] for e in rows),sum(e["future"] for e in rows)
        support.append(len(rows)>=30 and min(p,len(rows)-p,f,len(rows)-f)>=5)
        g=weights_mse(rows,"pred_joint")-weights_mse(rows,"pred_past")
        gains.append(g)
        print("Pair",pair,"n",len(rows),"past/future",p,f,"RMSE",
            *(f"{np.sqrt(weights_mse(rows,n)):.6f}" for n in names),"slopes",
            slopes[pair,"past"],slopes[pair,"future"])
    r={n:float(np.sqrt(weights_mse(events,n))) for n in names}
    largest=max(PAIRS,key=lambda p:sum(e["pair"]==p for e in events))
    without=[e for e in events if e["pair"]!=largest]
    drop={n:float(np.sqrt(weights_mse(without,n))) for n in names}
    flips=[np.mean(np.array(s)*gains) for s in itertools.product([-1,1],repeat=len(gains))]
    p=sum(v>=np.mean(gains)-1e-10 for v in flips)/len(flips)
    gain=1-r["pred_past"]/r["pred_joint"]
    print("Overall",len(events),r,"relative gain",gain,"sign flip",p)
    print("Largest omitted",largest,drop)
    print("Coverage leads seconds",min(e["past_lead"] for e in events),max(e["past_lead"] for e in events),
          "future delays",min(e["future_delay"] for e in events),max(e["future_delay"] for e in events))
    pass_rule=(gain>=.05 and r["pred_past"]<min(r[n] for n in ("pred_own","last","pred_future","pred_rotated"))
            and sum(g>0 for g in gains)>len(PAIRS)/2
            and sum(v>0 for (p0,m),v in slopes.items() if m=="past")>len(PAIRS)/2
            and drop["pred_past"]<drop["pred_joint"])
    print("Verdict:", "INCONCLUSIVE" if not all(support) else "CANDIDATE" if pass_rule else "FAILED")
    for e in sorted(events,key=lambda e:(e["pred_past"]-e["y"])**2-(e["pred_joint"]-e["y"])**2,
                    reverse=True)[:5]:
        print("Worst incremental miss", {k:e[k] for k in ("pair","recipient","Brow","Prow","Frow","Bnext","direction","past","future","y","pred_joint","pred_past","pred_future")})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data",type=Path)
    parser.add_argument("--events",type=Path,required=True)
    parser.add_argument("--strict-coverage",action="store_true",help="Recount first gate-only attempt")
    args=parser.parse_args()
    events,gates=select(read_table(args.data),args.strict_coverage)
    if args.strict_coverage or len({e["pair"] for e in events})<2:
        for k,g in gates.items():
            print(k,dict(g))
        print("INCONCLUSIVE gate-only",len(events),"eligible rows on",len({e["pair"] for e in events}),"pairs"); return
    slopes=score(events)
    report(events,gates,slopes)
    fields=[k for k in events[0] if k not in ("own","joint")]
    with args.events.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore",lineterminator="\n")
        writer.writeheader(); writer.writerows(events)

if __name__=="__main__":
    main()
