#!/usr/bin/env python3
"""Train exclusively on 4-5-click historical codas; predict unseen gap positions."""
import argparse
import bisect
import csv
import datetime
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

SHA="53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
BAD={5092,5111,5528,6319,6371,6627,6629,7497,8078,8305,8315,8563}
MODELS=("global","tempo","prefix","fragment","flat","shuffled")
RIVALS=("tempo","prefix","flat","shuffled")
EDGES=(.5,.8,1.25,2.)
TEMPO=(.05,.10,.20,.40)

def read(path):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==SHA
    rows=list(csv.DictReader(open(path,encoding="utf-8-sig")))
    keys=Counter(int(r["codaNUM2018"]) for r in rows)
    eligible=[]; rejected=Counter()
    for r in rows:
        try:
            k=int(r["codaNUM2018"])
            if k in BAD or keys[k]!=1 or not 1<=k<=8878:
                rejected["key"]+=1; continue
            d=datetime.datetime.strptime(r["Date"].replace("-","/"),"%d/%m/%Y").date().isoformat()
            n=int(r["nClicks"])
            if not 4<=n<=10:
                rejected["count"]+=1;continue
            if "NOISE" in r["CodaType"].upper():
                rejected["noise"]+=1;continue
            g=tuple(float(r[f"ICI{i}"]) for i in range(1,n))
            if any(not math.isfinite(x) or x<.015 for x in g):
                rejected["gap"]+=1;continue
        except (ValueError, KeyError):
            rejected["parse"]+=1;continue
        eligible.append((k,d,n,r["CodaType"],g))
    filtered=[];seen=set()
    for row in sorted(eligible):
        stamp=(row[1],row[2],row[4])
        if stamp in seen:
            rejected["duplicate_vector"]+=1;continue
        seen.add(stamp);filtered.append(row)
    train=[r for r in filtered if r[0]<=4930 and r[2]<=5]
    test=[r for r in filtered if r[0]>4930 and r[2]>=6]
    unused=Counter("historical_long" if r[0]<=4930 else "later_short"
                   for r in filtered if (r[0]<=4930 and r[2]>5) or (r[0]>4930 and r[2]<6))
    assert set(r[1] for r in train).isdisjoint(r[1] for r in test)
    return train,test,dict(rejected),dict(unused)

def q(r):return bisect.bisect_right(EDGES,r)

def features(g,j):
    a=bisect.bisect_right(TEMPO,g[j-1])
    p=q(g[j-1]/float(np.median(g[:j-1])))
    r=q(g[j-1]/g[j-2])
    return (a,p,r),q(g[j]/g[j-1])

def fit(rows,shuffle=None):
    counts=[defaultdict(lambda:np.zeros(5,dtype=np.int64)) for _ in range(4)]
    for k,_,n,_,g in rows:
        if shuffle is not None:g=np.random.default_rng(20261227+100000*shuffle+k).permutation(g)
        for j in range(2,n-1):
            x,y=features(g,j)
            for level in range(4):counts[level][x[:level]][y]+=1
    return counts

def predict(counts,x):
    c=counts[0][()]
    p=(c+1)/(c.sum()+5)
    ps=[p]
    for level in range(1,4):
        c=counts[level].get(x[:level],np.zeros(5))
        p=(c+10*p)/(c.sum()+10)
        ps.append(p)
    return ps

def predictions(ordered,decoys,x):
    return dict(zip(MODELS,predict(ordered,x)+[np.array([.025,.025,.9,.025,.025]),
                       np.mean([predict(bank,x)[-1] for bank in decoys],axis=0)]))

def measure(records):
    # records contain derived key,date,n,type,pos,class,prefix-uneven,nonfinal and metrics.
    days=defaultdict(list); by_coda=defaultdict(list)
    for r in records:by_coda[(r["date"],r["key"])].append(r)
    for (date,_),rs in by_coda.items():
        days[date].append(np.mean([r["metric"] for r in rs],axis=0))
    day_n={d:len(v) for d,v in sorted(days.items())}
    day_gaps=Counter(r["date"] for r in records)
    day={d:np.mean(v,axis=0) for d,v in sorted(days.items())}
    if not day:return {"codas":0,"gaps":0,"dates":0}
    equal=np.mean(list(day.values()),axis=0)
    pooled=np.mean([r["metric"] for r in records],axis=0)
    coda_pool=np.mean([np.mean([r["metric"] for r in rs],axis=0) for rs in by_coda.values()],axis=0)
    def asdict(a):return {m:{"loss":float(a[i,0]),"accuracy":float(a[i,1])} for i,m in enumerate(MODELS)}
    comparisons={}
    for i,m in enumerate(MODELS):
        if m=="fragment":continue
        diff=np.array([v[i,0]-v[3,0] for v in day.values()])
        boot=diff[np.random.default_rng(20261228).integers(0,len(diff),(10000,len(diff)))].mean(axis=1)
        lo,hi=np.quantile(boot,[.025,.975])
        loo=[float(np.delete(diff,i).mean()) for i in range(len(diff))] if len(diff)>1 else []
        comparisons[m]={"gain_bits":float(diff.mean()),"ci95":[float(lo),float(hi)],
            "positive_dates":int(np.sum(diff>0)),"leave_one_date_out":[min(loo),max(loo)] if loo else None}
    return {"codas":len(by_coda),"gaps":len(records),"dates":len(days),"day_n":day_n,
        "day_gaps":dict(day_gaps),"day":{d:asdict(v) for d,v in day.items()},
        "equal_date":asdict(equal),"pooled_gap":asdict(pooled),"pooled_coda":asdict(coda_pool),
        "comparisons":comparisons,"classes":dict(Counter(str(r["class"]) for r in records))}

def main(path):
    tr,te,rejected,unused=read(path)
    windows=sum(r[2]-3 for r in tr)
    supported=windows>=1000 and len(te)>=100 and len({r[1] for r in te})>=8
    ordered=fit(tr);decoys=[fit(tr,b) for b in range(16)]
    chosen={}
    for k,d,n,_,_ in te:chosen.setdefault((d,n),k)
    sample_keys={chosen[x] for x in sorted(chosen)[:12]}
    records=[];sample=[]
    for k,d,n,t,g in te:
        for j in range(4,n-1):
            x,y=features(g,j)
            p=predictions(ordered,decoys,x)
            metric=[[-math.log2(float(p[m][y])),int(np.argmax(p[m])==y)] for m in MODELS]
            r={"key":k,"date":d,"count":n,"type":t,"position":j,"class":y,
               "uneven":any(q(g[i]/g[i-1])!=2 for i in range(1,j)),"nonfinal":j<n-2,"metric":metric}
            records.append(r)
            if k in sample_keys:sample.append({"key":k,"position":j,"class":y,"context":list(x),
                  "probabilities":{m:p[m].tolist() for m in MODELS},"metrics":dict(zip(MODELS,metric))})
    report=measure(records)
    gate=supported and all(report["comparisons"][m]["gain_bits"]>=.1 and report["comparisons"][m]["ci95"][0]>0
                          for m in RIVALS)
    diagnostics={name:measure([r for r in records if pred(r)]) for name,pred in [
        ("first_unseen",lambda r:r["position"]==4),("nonfinal",lambda r:r["nonfinal"]),
        ("uneven_prefix",lambda r:r["uneven"]),("even_prefix",lambda r:not r["uneven"])]}
    count_breakdown={str(n):measure([r for r in records if r["count"]==n]) for n in range(6,11)}
    type_breakdown={t:{"n":a["codas"],"gaps":a["gaps"],"dates":a["dates"],"pooled_gap":a["pooled_gap"]}
                    for t in sorted({r["type"] for r in records}) if (a:=measure([r for r in records if r["type"]==t]))["gaps"]}
    # compact source locators, not raw records and not used for any fitting.
    examples=[]
    for name,pred in [("fragment_beats_prefix",lambda r:r["metric"][3][0]+.1<r["metric"][2][0]),
                      ("fragment_loses_to_prefix",lambda r:r["metric"][3][0]>r["metric"][2][0]+.1),
                      ("fragment_loses_to_flat",lambda r:r["metric"][3][0]>r["metric"][4][0]+.1)]:
        hit=next((r for r in records if pred(r)),None)
        if hit:examples.append({"case":name,"key":hit["key"],"position":hit["position"],"class":hit["class"],
                               "loss":{m:hit["metric"][i][0] for i,m in enumerate(MODELS)}})
    return {"input_sha256":SHA,"train_n":len(tr),"training_windows":windows,"train_dates":sorted({r[1] for r in tr}),
            "train_count":dict(Counter(str(r[2]) for r in tr)),"train_global_counts":ordered[0][()].tolist(),
            "test_n":len(te),"test_dates":sorted({r[1] for r in te}),"rejected":rejected,"unused":unused,
            "supported":supported,"gate":gate,"primary":report,"diagnostics":diagnostics,
            "by_count":count_breakdown,"by_type":type_breakdown,"sample":sample,"examples":examples}

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("input");ap.add_argument("--output",required=True);a=ap.parse_args()
    o=main(a.input);Path(a.output).write_text(json.dumps(o,indent=2,sort_keys=True)+"\n")
    print("train",o["train_n"],"windows",o["training_windows"],"test",o["test_n"],"gaps",o["primary"]["gaps"],"dates",o["primary"]["dates"],"gate",o["gate"])
    print({m:round(v["loss"],5) for m,v in o["primary"]["equal_date"].items()})
    print({m:(round(v["gain_bits"],5),v["ci95"]) for m,v in o["primary"]["comparisons"].items()})
