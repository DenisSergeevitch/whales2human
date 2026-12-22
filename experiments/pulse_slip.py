"""A pulse-step forecast at click three. No inference of speaker identity."""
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


def returns(tags,tag):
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
                continue
            if any(counts[r["start"]]>1 or len(r["gaps"])<3 or min(r["gaps"][:3])<SEC//100
                   or not all(1<=v<=10 for v in r["ipi"]) for r in (p,a,b)):
                continue
            if any(all(abs(x-y)<SEC//500 for x,y in zip(r["gaps"],g))
                   for r in (p,b) for g in others[len(r["gaps"])]):
                continue
            if p["end"]>=a["start"] or b["start"]-a["end"]<SEC//20:
                continue
            if max(a["start"]-p["start"], b["start"]-a["start"])>30*SEC:
                continue
            out.append((p,a,b))
    return sorted(out,key=lambda q:(q[2]["start"],q[2]["REC"],q[2]["row"]))


def steps(values):
    return tuple(abs(x-y) for x,y in pairwise(values))


def features(triple, donor=None):
    p,a,b = triple
    pg,ag = p["gaps"],a["gaps"]
    past = [log(x/SEC) for x in (*pg[:3],*b["gaps"][:2])]
    for gaps in (pg,ag):
        past.extend((log(sum(gaps)/SEC),log(len(gaps)+1)))
    past.extend((log((a["start"]-p["start"])/SEC),log((b["start"]-a["end"])/SEC)))
    u = p["ipi"]
    v = a["ipi"] if donor is None else donor
    w = b["ipi"][:3]
    before = steps(w)
    variation = sum(steps(v))
    cue = max(steps(v))/variation if variation else 0
    return past+[*u,*w,*before,max(before),max(steps(u)),median(v),variation,
                 abs(median(v)-median(u)),cue]


def panels(days):
    groups = defaultdict(list)
    for day,tags in sorted(days.items()):
        def count(tag):
            return sum(r["known"] and bool(r["gaps"]) and "_" in r["REC"] for r in tags[tag])
        chosen = max(sorted(tags),key=count)
        for tag in sorted(tags):
            rows = returns(tags,tag)
            if tag!=chosen:
                print("alternate opportunities",day,tag,len(rows))
                if len(rows)>=2:
                    groups["alternate"].extend((day,tag,q) for q in rows)
                continue
            unique,small,used = [],[],set()
            for triple in rows:
                ids = {r["row"] for r in triple}
                if used.isdisjoint(ids):
                    unique.append(triple)
                    used.update(ids)
                if max(d for r,n in zip(triple,(4,4,3)) for d in steps(r["ipi"][:n]))<=Decimal(".5"):
                    small.append(triple)
            for name,seq in (("main",rows),("disjoint",unique),("small",small)):
                if len(seq)>=2:
                    groups[name].extend((day,tag,q) for q in seq)
    return groups


def event(triple):
    x,y,z = steps(triple[2]["ipi"])
    return int(z>max(x,y))


def model(x,y):
    mu,sd = x.mean(axis=0),x.std(axis=0)
    sd[sd<1e-12]=1
    z=(x-mu)/sd
    w=np.linalg.solve(z.T@z+10*np.eye(len(sd)),z.T@(y-y.mean()))

    def predict(t):
        return np.clip(y.mean()+((t-mu)/sd)@w,0,1)
    return predict,w[-1]


def score(panel, bank, mode):
    daily, misses, n, events = [],[],0,0
    for d in sorted({r[0] for r in panel}):
        train = [q for date,tag,q in bank if (date<d if mode=="forward" else date!=d)]
        if mode=="forward" and (len(train)<30 or len({date for date,_,_ in bank if date<d})<5):
            continue
        test = [(t,q) for date,t,q in panel if date==d]
        x = np.array([features(q) for q in train],float)
        y = np.array([event(q) for q in train],float)
        base,_ = model(x[:,:-1],y)
        added,slope = model(x,y)
        threshold=[max(steps(q[2]["ipi"][:3])) for q in train]
        outcomes=[]
        for tag,triple in test:
            actual = event(triple)
            events += actual
            n += 1
            z = features(triple)
            others = [a["ipi"] for t,(_,a,_) in test if t==tag and a["row"]!=triple[1]["row"]]
            donor_x = np.array([features(triple,v) for v in others],float)
            neighbors = sorted(range(len(train)),
                key=lambda i:(abs(threshold[i]-z[20]),train[i][2]["row"]))[:15]
            losses = [(p-actual)**2 for p in (added(np.array(z,float)),
                      base(np.array(z[:-1],float)),y.mean(),y[neighbors].mean())]
            losses.append(np.mean((added(donor_x)-actual)**2))
            outcomes.append(losses)
            misses.append((losses[0]-losses[1],d,tuple(r["row"] for r in triple),actual,
                           tuple(float(v) for v in np.round(losses,8))))
        mean = np.mean(outcomes,axis=0)
        print(mode,d,len(test),sum(event(q) for _,q in test),*np.round(mean,8),round(slope,8))
        daily.append([*mean,slope])
    if not daily:
        print(mode,"no scored dates")
        return
    scores=np.array(daily)
    print("summary",mode,n,len(daily),events,*np.round(scores.mean(axis=0),9))
    if len(daily)>1:
        diff=scores[:,1:5]-scores[:,:1]
        leave=(diff.sum(axis=0)-diff)/(len(daily)-1)
        print("wins",(diff>0).sum(axis=0),"omission bounds",np.round(leave.min(axis=0),8),
              np.round(leave.max(axis=0),8))
    print("worst vs history",*max(misses))


if __name__=="__main__":
    samples=panels(prepare(Path(sys.argv[1])))
    primary=samples["main"]
    print("distinct calls",len({r["row"] for _,_,q in primary for r in q}))
    print("ties at B4",sum(steps(q[2]["ipi"])[-1]==max(steps(q[2]["ipi"])[:2])
                            for _,_,q in primary))
    print("date, n, positives, added, history, rate, neighbors, donors, slope")
    for name in ("main","disjoint","small","alternate","forward"):
        panel=samples["main" if name=="forward" else name]
        bank=samples["main"] if name=="alternate" else panel
        score(panel,bank,name)
    # Post hoc: the largest history defeat has a constant A. Refit
    # without all zero denominators, dropping any new singleton date.
    changing=[r for r in primary if len(set(r[2][1]["ipi"]))>1]
    count=Counter(d for d,t,q in changing)
    changing=[r for r in changing if count[r[0]]>1]
    score(changing,changing,"posthoc")
