"""T-911. Fourth pulse measurements. Selection adapted from T-897."""
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise
from math import log
from pathlib import Path
from statistics import median
import csv
import sys

import numpy as np

SEC = 10_000_000


def prepare(path):
    if sha256(path.read_bytes()).hexdigest()!="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("Check S19A")
    days = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig") as stream:
        for line,r in enumerate(csv.DictReader(stream),2):
            d,m,y = r["Date"].replace("מרץ","03").replace("מאי","05").split("-")
            day = f"{int(y):04}-{int(m):02}-{int(d):02}"
            n = int(r["nClicks"])
            gaps = tuple(round(float(r.get(f"ICI{i}") or 0)*SEC) for i in range(1,n))
            r["start"] = round(float(r["TsTo"])*SEC)
            r["gaps"] = gaps if 3<=n<=41 and min(gaps)>0 else ()
            r["end"] = r["start"]+sum(r["gaps"])
            r["role"] = (r["Focal"],r["Whale"])
            r["own"] = r["role"]==("1.0","1") and int(r["IDN"])>0
            r["known"] = r["own"] and r["IDN"]!="9999"
            r["other"] = r["role"]==("0.0","2") and r["IDN"]=="0"
            r["row"] = line
            r["ipi"] = tuple(Decimal(r[f"IPI{k}"] or 0) for k in range(1,5))
            days[day][r["Tag"]].append(r)
    return days


def returns(tags,tag,counts_out):
    others = defaultdict(list)
    for name,seq in tags.items():
        if name!=tag:
            for r in seq:
                if r["own"] and r["gaps"]:
                    others[len(r["gaps"])].append(r["gaps"])
    records = defaultdict(list)
    for r in tags[tag]:
        if "_" in r["REC"]:
            records[r["REC"]].append(r)
    out = []
    for seq in records.values():
        seq.sort(key=lambda r:(r["start"],r["row"]))
        counts = Counter(r["start"] for r in seq)
        for p,a,b in zip(seq,seq[1:],seq[2:]):
            if not (p["known"] and a["other"] and b["known"] and p["IDN"]==b["IDN"]):
                counts_out["role"]+=1
                continue
            if any(counts[r["start"]]>1 or len(r["gaps"])<3 or min(r["gaps"][:3])<SEC//100
                   or not all(1<=v<=10 for v in r["ipi"]) for r in (p,a,b)):
                counts_out["quality"]+=1
                continue
            if any(all(abs(x-y)<SEC//500 for x,y in zip(r["gaps"],g))
                   for r in (p,b) for g in others[len(r["gaps"])]):
                counts_out["duplicate"]+=1
                continue
            if p["end"]>=a["start"] or b["start"]-a["end"]<SEC//20:
                counts_out["separation"]+=1
                continue
            if max(a["start"]-p["start"], b["start"]-a["start"])>30*SEC:
                counts_out["time"]+=1
                continue
            counts_out["eligible"]+=1
            out.append((p,a,b))
    return sorted(out,key=lambda q:(q[2]["start"],q[2]["REC"],q[2]["row"]))


def steps(values):
    return tuple(abs(x-y) for x,y in pairwise(values))


def features(triple, key, donor=None):
    p,a,b = triple
    pg,ag = p["gaps"],a["gaps"]
    past = [log(x/SEC) for x in (*pg[:3],*b["gaps"][:2])]
    for gaps in (pg,ag):
        past.extend((log(sum(gaps)/SEC),log(len(gaps)+1)))
    past.extend((log((a["start"]-p["start"])/SEC),log((b["start"]-a["end"])/SEC)))
    u = p["ipi"]
    v = a["ipi"] if donor is None else donor
    w = b["ipi"][:3]
    gap = abs(sum(w)/3-median(w))
    extra = [*steps(w),abs(w[2]-2*w[1]+w[0]),gap,sum(steps(u)),
             median(v),abs(median(v)-median(u))]
    cues = {"sandwich":min(v[1:3])<=v[3]<=max(v[1:3]),
            "precision":-sum(steps(v)), "center":sum(v)/4-median(v)}
    return past+[*u,*w]+extra+[cues[key]]


def sample(days):
    all_rows, disjoint = [], []
    counts=Counter()
    for day,tags in sorted(days.items()):
        def count(tag):
            return sum(r["known"] and bool(r["gaps"]) and "_" in r["REC"] for r in tags[tag])
        tag = max(sorted(tags),key=count)
        triples = returns(tags,tag,counts)
        unique, used = [], set()
        for triple in triples:
            ids = {r["row"] for r in triple}
            if used.isdisjoint(ids):
                unique.append(triple)
                used.update(ids)
        for panel, rows in ((all_rows,triples),(disjoint,unique)):
            if len(rows)>=2:
                panel.extend((day,q) for q in rows)
        print("selection",day,tag,len(tags[tag]),len(triples),len(unique))
    print("adjacent triples",sum(counts.values()),dict(counts))
    return all_rows, disjoint


def target(triple,key):
    a,b,c,d = triple[2]["ipi"]
    if key=="sandwich":
        return float(min(b,c)<=d<=max(b,c))
    if key=="precision":
        return -float(abs(d-2*c+b))
    return float(abs(d-median([a,b,c]))-abs(d-(a+b+c)/3))


def fit(x,y):
    mu,sd = x.mean(0),x.std(0)
    sd[sd<1e-12]=1
    z=(x-mu)/sd
    w=np.linalg.solve(z.T@z+10*np.eye(len(sd)),z.T@(y-y.mean()))
    return lambda t: y.mean()+((t-mu)/sd)@w,w[-1]


def score(rows,key,mode):
    binary = key=="sandwich"
    dates,errors,misses = [],[],[]
    total = events = 0
    for date in sorted({d for d,q in rows}):
        train=[q for d,q in rows if d<date or (mode!="forward" and d>date)]
        if mode=="forward" and (len(train)<30 or len({d for d,q in rows if d<date})<5):
            continue
        test=[q for d,q in rows if d==date]
        assert len(test)>=2
        dates.append(date)
        x=np.array([features(q,key) for q in train],float)
        y=np.array([target(q,key) for q in train])
        base,_=fit(x[:,:-1],y)
        full,slope=fit(x,y)
        thresholds=[steps(q[2]["ipi"])[1] for q in train]
        constant=y.mean() if binary else np.median(y)
        records=[]
        for q in test:
            z=np.array(features(q,key),float)
            label=target(q,key)
            step = steps(q[2]["ipi"])[1]
            if binary:
                near=sorted(range(len(train)),key=lambda i:
                            (abs(thresholds[i]-step),train[i][2]["row"]))[:15]
                direct=y[near].mean()
                events+=int(label)
            else:
                direct=-float(step) if key=="precision" else 0.
            substitutes=np.array([features(q,key,t[1]["ipi"]) for t in test if t is not q],float)
            def loss(v):
                return (np.clip(v,0,1)-label)**2 if binary else abs(v-label)
            losses=[loss(full(z)),loss(base(z[:-1])),loss(constant),loss(direct),
                    loss(full(substitutes)).mean()]
            records.append([*losses,slope])
            misses.append((losses[0]-losses[1],date,tuple(r["row"] for r in q),label,*losses))
            total+=1
        mean=np.mean(records,axis=0)
        errors.append(mean)
        print("date",key,mode,date,len(test),*np.round(mean,9))
    daily=np.array(errors)
    summary=daily.mean(0)
    print("summary",key,mode,total,len(dates),events if binary else "-",*np.round(summary,9))
    print("miss",key,mode,*max(misses))
    gain=daily[:,1:5]-daily[:,0,None]
    omission=(gain.sum(0)-gain)/(len(gain)-1)
    draw=np.random.default_rng(4001).integers(len(gain),size=(9999,len(gain)))
    lower,upper=np.quantile(gain[draw].mean(1),[.025,.975],axis=0)
    for j,rival in enumerate(("history","constant","direct","substitute")):
        print("gain",key,mode,rival,*np.round([gain[:,j].mean(),lower[j],upper[j],
              omission[:,j].min(),omission[:,j].max()],9),int((gain[:,j]>0).sum()))


if __name__=="__main__":
    source=prepare(Path(sys.argv[1]))
    main,apart=sample(source)
    print("source rows",sum(len(seq) for tags in source.values() for seq in tags.values()),
          "distinct selected calls",len({r["row"] for d,q in main for r in q}))
    print("loss order: cue history constant direct substitute then slope")
    for name in ("sandwich","precision","center"):
        for mode,panel in (("main",main),("disjoint",apart),("forward",main)):
            score(panel,name,mode)
