"""T-1021. Local exchanges under T-1004 unit blocking. Selection and fit from T-1004."""

from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import log
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np


SEC = 10_000_000
PINS = {
    "S19A/retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S58B/codasp.csv": "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    "S58B/codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899"}
LABEL = ("majority-delay", "isolate-slow", "front-vs-tail", "minority-double")
PULSE = "pulse-crossing-rank"


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return path


def read(root, name):
    with checked(root/name, PINS[name]).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load(root,labels):
    auto = {r["codanum"]:r for r in read(labels, "S58B/codasp.csv")}
    hand = {r["codanum"]:r for r in read(labels, "S58B/codamd.csv")}
    days = defaultdict(list)
    rows = read(root, "S19A/retag.csv")
    print("indices",len(auto),len(hand),len(set(hand)&set(auto)),
          len((set(hand)&set(auto))-{r["codaNUM2018"] for r in rows}))
    for i, r in enumerate(rows, 2):
        d,m,y = r["Date"].replace("מרץ","03").replace("מאי","05").split("-")
        day = date(int(y),int(m),int(d)).isoformat()
        r["id"], r["row"] = int(r["IDN"]), i
        r["start"] = round(float(r["TsTo"])*SEC)
        n = int(r["nClicks"])
        g = [round(float(r.get(f"ICI{j}") or 0)*SEC) for j in range(1,min(n,41))]
        r["g"] = g if 3 <= n <= 41 and min(g) > 0 else []
        r["ipi"] = [Fraction(r[f"IPI{j}"] or 0) for j in range(1,4)]
        r["wearer"] = r["Whale"] == "1" and r["Focal"] == "1.0" and r["id"] > 0
        r["other"] = r["Whale"] == "2" and r["Focal"] == "0.0" and not r["id"]
        key = r["codaNUM2018"]
        r["code"] = None
        if key in auto and key in hand:
            s = auto[key]["autovpkcodastr"]
            if (len(s) == 5 and set(s) <= set("ai")
                    and all(t["focal"] == "True" and t["whale"].strip().casefold()
                            == r["Name"].strip().casefold() for t in (auto[key],hand[key]))
                    and abs(round(float(hand[key]["Duration"])*SEC)-sum(g)) <= 10000):
                r["code"] = s,hand[key]["handv"]
        days[day].append(r)
    return days


def sessions(rows,sec):
    copies, records = defaultdict(list),defaultdict(list)
    freq = Counter()
    for r in rows:
        r["own"] = r["wearer"] and r["id"]!=9999
        r["end"] = r["start"] + sum(r["g"])
        if r["g"] and r["wearer"]:
            copies[len(r["g"])].append(r)
        if "_" in r["REC"]:
            records[r["Tag"],r["REC"]].append(r)
            if r["own"] and r["g"]:
                freq[r["Tag"]] += 1
    chosen = max(sorted({r["Tag"] for r in rows}),key=lambda t:freq[t])
    for rec,seq in sorted(records.items()):
        counts = Counter(r["start"] for r in seq)
        for r in seq:
            r["usable"] = bool(r["g"]) and counts[r["start"]]==1
            other = (q for q in copies[len(r["g"])] if q["Tag"]!=r["Tag"] and r["wearer"])
            r["dist"] = min((max(abs(x-y) for x,y in zip(r["g"],q["g"])) for q in other),
                            default=sec)
        yield rec, rec[0]==chosen, sorted(seq,key=lambda r:(r["start"],r["row"]))



def tests(p,a,b,activity,sec):
    z,g,h = (c["g"] for c in (p,a,b))
    if activity is None:
        base = []
        for u in (z,g):
            base.extend(log(v/sec) for v in (u[0],u[1],u[-1],sum(u[:2]),sum(u)))
            base.append(log(1+len(u)))
        base += [log((a["start"]-p["start"])/sec),abs(log(z[1]/z[0])),abs(log(g[1]/g[0]))]
        count = None
        if p["ipi"] is not None:
            m = sorted(p["ipi"])[1]
            u,v,w = a["ipi"]
            count = int((u-m)*(v-m)<0) + int((v-m)*(w-m)<0)
        yield PULSE,base,count,(h[-1]-h[0])*(z[-1]-z[0])<0
        return
    base = [log(v/sec) for v in (z[0],z[1],z[-1])]
    base += [log(len(z)+1),log(sum(z)/sec),abs(log(z[1]/z[0])),
             log((a["start"]-p["end"])/sec),*[log(v/sec) for v in g],log(sum(g)/sec),
             log(max(z)/min(z)),z[0]/sum(z[:2]),len(z)==2,log(1+activity),abs(log(sum(z)/sum(g)))]
    targets = [log((b["start"]-a["end"])/sec),log(h[1]/h[0])-log(z[1]/z[0]),
               len(h)==2,h[0]>z[0] and h[1]>z[1]]
    s,manual = a["code"]
    rare = [j for j,l in enumerate(s) if s.count(l)<3]
    if manual in ("a","i"):
        yield LABEL[0],base,s.count(manual)<3,targets[0]
    yield LABEL[1],base,s[1]==s[3]!=s[2],targets[1]
    switches = sum(1 if i>=2 else -1 for i in range(4) if s[i]!=s[i+1])
    yield LABEL[2],base,switches,targets[2]
    if len(rare)==2:
        yield LABEL[3],base,rare[1]==rare[0]+1,targets[3]


def thresholds(p,a,b,sec):
    z,g,h = (c["g"] for c in (p,a,b))
    m = sorted(z[:3])[1]
    values = (*z[:3],sum(z),*g[:2],*h[:2],a["start"]-p["start"],b["start"]-a["start"],m)
    for name,ta,tb in (("fourth-cross",m,m), ("third-echo",max(g[:2]),max(h[:2]))):
        x = [log(v/sec) for v in values]+[log(1+len(z))]
        for v in h[:2]:
            x.extend((log(v/tb),int(v>tb)))
        x.extend((log(g[2]/sec),log(g[2]/ta)))
        yield name,x,g[2]>ta,h[2]>tb


def opportunities(seq,chosen,sec):
    for j in range(1,len(seq)-1):
        p,a,b = group = seq[j-1:j+2]
        wait = b["start"]-a["end"]
        sep = wait >= sec//20
        if not a["usable"] or not b["usable"]:
            continue
        # A is a five-click wearer. Use the last eligible prior in B's slot.
        if (sep and wait<=10*sec and b["other"] and a["own"]
                and a["dist"]>sec//500
                and len(a["g"])==4 and a["code"]):
            prior = [r for r in seq[:j] if r["other"] and r["usable"]
                     and sec//20<=a["start"]-r["end"]<=60*sec]
            if prior:
                n = sum(r["other"] and 0<a["start"]-r["start"]<=60*sec for r in seq[:j])
                last = max(prior,key=lambda r:r["end"])
                for rec in tests(last,a,b,n,sec):
                    yield last,a,b,sep,rec
        # P and B are the wearer. Use consecutive starts for pulse and thresholds.
        if not (a["other"] and p["own"] and b["own"] and p["id"]==b["id"]
                and p["usable"] and p["end"]<a["start"]
                and max(a["start"]-p["start"],b["start"]-a["start"]) <= 30*sec
                and all(r["dist"]>=sec//500 and min(r["g"][:2])>=sec//100 for r in group)):
            continue
        if sep and all(1<=v<=10 for r in (p,a) for v in r["ipi"]):
            for rec in tests(p,a,b,None,sec):
                yield p,a,b,sep,rec
        if (sep and chosen
                and all(len(r["g"])>=3 and r["g"][2]>=sec//100 for r in group)
                and b["start"]+sum(b["g"][:2])-a["start"]-sum(a["g"][:3])>=sec//20):
            for name,x,c,y in thresholds(p,a,b,sec):
                yield p,a,b,sep,(name,x,c,y)


def fit(x,y):
    mu,sd = x.mean(0),x.std(0)
    sd[sd<1e-12] = 1
    z = (x-mu)/sd
    b = np.linalg.solve(z.T@z+10*np.eye(len(sd)),z.T@(y-y.mean()))
    # Independent fit on the original scale, with a free intercept.
    u = np.c_[np.ones(len(x)),x]
    penalty = np.diag(np.r_[0,np.sqrt(10)*sd])
    alt = np.linalg.lstsq(np.vstack([u,penalty]),np.r_[y,np.zeros(len(penalty))],rcond=None)[0]
    def predict(a):
        v = y.mean()+((a-mu)/sd)@b
        np.testing.assert_allclose(v,alt[0]+a@alt[1:],atol=1e-9,rtol=0)
        return v
    return predict,b[-1]


class Trial(NamedTuple):
    day: str
    identity: int
    unit: str
    locator: tuple
    rec: str
    onset: int
    x: list
    cue: float
    y: float


def assemble(days):
    pools = defaultdict(list)
    for d,items in sorted(days.items()):
        for rec,chosen,seq in sessions(items,SEC):
            for p,a,b,sep,(k,x,c,y) in opportunities(seq,chosen,SEC):
                assert sep and c is not None
                wearer = a if k in LABEL else p
                rows = (p["row"],a["row"],b["row"])
                unit = wearer["Unit"].strip()
                if unit in ("ZZZ",""):
                    unit = ""
                pools[k].append(Trial(d,wearer["id"],unit,rows,a["REC"],a["start"],x,float(c),float(y)))
    return pools


PANELS = ("day","record","minute","distinct","matching")


def contrasts(test):
    edges = defaultdict(list)
    for i,j in combinations(range(len(test)),2):
        a,b = test[i],test[j]
        if a.cue == b.cue:
            continue
        edges['day'].append((i,j))
        if (a.rec,a.identity)!=(b.rec,b.identity):
            continue
        edges['record'].append((i,j))
        if abs(a.onset-b.onset)>60*SEC:
            continue
        edges['minute'].append((i,j))
        if set(a.locator).isdisjoint(b.locator):
            edges['distinct'].append((i,j))
    def order(pair):
        a,b = sorted((test[i] for i in pair),key=lambda t:t.locator)
        return abs(a.onset-b.onset),a.locator,b.locator
    seen = set()
    for i,j in sorted(edges['distinct'],key=order):
        rows = test[i].locator + test[j].locator
        if seen.isdisjoint(rows):
            edges['matching'].append((i,j))
            seen.update(rows)
    return edges


def evidence(k,train,test):
    x,c,y = [np.asarray([getattr(t,f) for t in train]) for f in ('x','cue','y')]
    w,q,z = [np.asarray([getattr(t,f) for t in test]) for f in ('x','cue','y')]
    h = fit(x,y)[0](w)
    model,b = fit(np.c_[x,c],y)
    actual = model(np.c_[w,q])
    binary = k not in LABEL[:2]
    for name,pairs in contrasts(test).items():
        if not pairs:
            continue
        i = np.ravel(pairs)
        j = np.ravel(np.flip(pairs,axis=1))
        pred = np.c_[h[i],actual[i],model(np.c_[w[i],q[j]])]
        if binary:
            pred = pred.clip(0,1)
        loss = abs(pred-z[i,None])**(2 if binary else 1)
        effect = (loss[:,2]-loss[:,1]).reshape(-1,2).mean(1)
        m = np.argmin(effect)
        u,v = pairs[m]
        misses = (effect[m],test[u].locator,test[v].locator,z[u],z[v],
                  *pred[2*m],*pred[2*m+1])
        n = np.count_nonzero(z[i[::2]]!=z[j[::2]])
        counts = (len(pairs),len(set(i)),n,len({test[j].rec for j in i}),
                  len({r for j in i for r in test[j].locator}))
        yield name,counts,loss.mean(0),b,misses


def evaluate(k,trials):
    days = Counter(t.day for t in trials if t.unit)
    used = [t for t in trials if t.unit and days[t.day]>=2]
    folds = defaultdict(list)
    print('pool',k,len(trials),len(used),len({t.day for t in used}))
    for d in sorted({t.day for t in used}):
        test = [t for t in used if t.day==d]
        ids = {t.identity for t in test}
        groups = {t.unit for t in test}
        train = [t for t in used if t.day!=d and t.identity not in ids and t.unit not in groups]
        if (len(train)<10 or len({t.day for t in train})<2 or
                min(len({getattr(t,f) for t in train}) for f in ("cue","y"))<2):
            print("abstain",k,d,len(train),len(test))
            continue
        print('fold',k,d,len(train),len(test),len(test)*(len(test)-1)//2)
        for name,counts,loss,b,miss in evidence(k,train,test):
            print("date",k,name,d,*counts,*loss,b)
            folds[name].append((d,counts,loss,b,miss))
    for name in PANELS:
        if not folds[name]:
            print("empty",k,name)
            continue
        ds,counts,loss,slopes,misses = zip(*folds[name])
        n = len(ds)
        varied = sum(int(c[2]>0) for c in counts)
        l = np.asarray(loss)
        gains = l[:,[0,2]]-l[:,[1]]
        omit = (gains.sum(0)-gains)/(n-1) if n>1 else np.full_like(gains,np.nan)
        print('summary',k,name,n,varied,*np.sum(counts,axis=0),
              *l.mean(0),np.mean(slopes),*np.sum(gains>0,axis=0),
              *omit.min(0),*omit.max(0))
        pos = min(range(n),key=lambda i:misses[i][0])
        print('miss',k,name,ds[pos],*misses[pos])


if __name__=="__main__":
    days = load(*map(Path,sys.argv[1:]))
    pools = assemble(days)
    for k in (*LABEL,PULSE,"fourth-cross","third-echo"):
        evaluate(k,pools[k])
