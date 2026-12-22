"""Second-recorder audit of the seven S19A questions in T-961."""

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
from itertools import accumulate, product
from statistics import median

MS = 10_000
SEC = 10_000_000
PINS = {
    "S19A/retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S58B/codasp.csv": "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    "S58B/codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899"}
LABEL = ("majority-delay", "isolate-slow", "front-vs-tail", "minority-double")
PULSE = "pulse-crossing-rank"


class Case(NamedTuple):
    rec: tuple
    lines: tuple
    onset: int
    history: list
    cue: float
    target: float
    separated: bool


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return path


def read(root, name):
    with checked(root/name, PINS[name]).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load(root):
    auto = {r["codanum"]:r for r in read(root, "S58B/codasp.csv")}
    hand = {r["codanum"]:r for r in read(root, "S58B/codamd.csv")}
    days = defaultdict(list)
    for i, r in enumerate(read(root, "S19A/retag.csv"), 2):
        d,m,y = r["Date"].replace("מרץ","03").replace("מאי","05").split("-")
        day = date(int(y),int(m),int(d)).isoformat()
        r["id"], r["row"] = int(r["IDN"]), i
        r["start"] = round(float(r["TsTo"])*SEC)
        n = int(r["nClicks"])
        g = [round(float(r.get(f"ICI{j}") or 0)*SEC) for j in range(1,min(n,41))]
        # Count only the available prefix when nClicks exceeds the 40 gap columns.
        r["marks"] = list(accumulate(g,initial=r["start"]))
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


def history(p,a,activity):
    s,manual = a["code"]
    z,g = [[u/SEC for u in c["g"]] for c in (p,a)]
    return [log(z[0]),log(z[1]),log(z[-1]),log(len(z)+1),log(sum(z)),
            abs(log(z[1]/z[0])),log((a["start"]-p["end"])/SEC),
            *map(log,g),log(sum(g)),s.count("a"),s.count("a") >= 3,
            manual == "a",manual == "i",log(max(z)/min(z)),z[0]/sum(z[:2]),
            len(z) == 2,log(1+activity),abs(log(sum(z)/sum(g)))]


def tests(p,a,b,activity):
    z,g,h = (c["g"] for c in (p,a,b))
    if activity is None:
        base = []
        for u in (z,g):
            base.extend(log(v/SEC) for v in (u[0],u[1],u[-1],sum(u[:2]),sum(u)))
            base.append(log(1+len(u)))
        m = sorted(p["ipi"])[1]
        u,v,w = a["ipi"]
        level = sorted(a["ipi"])[1]
        x,y = abs(u-v),abs(v-w)
        q = p["ipi"]
        base += [log((a["start"]-p["start"])/SEC),*q,level,abs(m-level),
                 abs(q[1]-q[0])+abs(q[2]-q[1]),x+y,abs(log(z[1]/z[0])),abs(log(g[1]/g[0]))]
        count = int((u-m)*(v-m)<0) + int((v-m)*(w-m)<0)
        yield PULSE,base,count,(h[-1]-h[0])*(z[-1]-z[0])<0
        return
    base = history(p,a,activity)
    s,manual = a["code"]
    rare = [j for j,l in enumerate(s) if s.count(l)<3]
    if manual in ("a","i"):
        yield LABEL[0],base,s.count(manual)<3,log((b["start"]-a["end"])/SEC)
    yield LABEL[1],base,s[1]==s[3]!=s[2],log(h[1]/h[0])-log(z[1]/z[0])
    switches = sum(1 if i>=2 else -1 for i in range(4) if s[i]!=s[i+1])
    yield LABEL[2],base,switches,len(h)==2
    if len(rare)==2:
        yield LABEL[3],base,rare[1]==rare[0]+1,h[0]>z[0] and h[1]>z[1]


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
                and a["dist"]>sec//500 and len(a["g"])==4 and a["code"]):
            prior = [r for r in seq[:j] if r["other"] and r["usable"]
                     and sec//20<=a["start"]-r["end"]<=60*sec]
            if prior:
                n = sum(r["other"] and 0<a["start"]-r["start"]<=60*sec for r in seq[:j])
                last = max(prior,key=lambda r:r["end"])
                for rec in tests(last,a,b,n):
                    yield last,a,b,sep,rec
        # P and B are the wearer. Use consecutive starts for pulse and thresholds.
        if not (a["other"] and p["own"] and b["own"] and p["id"]==b["id"]
                and p["usable"] and p["end"]<a["start"]
                and max(a["start"]-p["start"],b["start"]-a["start"]) <= 30*sec
                and all(r["dist"]>=sec//500 and min(r["g"][:2])>=sec//100 for r in group)):
            continue
        if sep and all(1<=v<=10 for r in (p,a) for v in r["ipi"]):
            for rec in tests(p,a,b,None):
                yield p,a,b,sep,rec
        if (chosen
                and all(len(r["g"])>=3 and r["g"][2]>=sec//100 for r in group)
                and b["start"]+sum(b["g"][:2])-a["start"]-sum(a["g"][:3])>=sec//20):
            for name,x,c,y in thresholds(p,a,b,sec):
                yield p,a,b,sep,(name+"-opening",x,c,y)
                if sep:
                    yield p,a,b,sep,(name+"-end",x,c,y)


def links(rows,verbose):
    """T-217 anchor rule. Do not search for B at this step."""
    tags = defaultdict(list)
    for r in rows:
        tags[r["Tag"]].append(r)
    bad = set()
    for seq in tags.values():
        times = sorted((t,r["row"]) for r in seq for t in r["marks"])
        for k,(t,i) in enumerate(times):
            j = k+1
            while j<len(times) and times[j][0]-t<=2*MS:
                if times[j][1]!=i:
                    bad.update((i,times[j][1]))
                j += 1
    all_links = []
    for ta,tb in combinations(sorted(tags),2):
        cand = [(a["row"],b["row"],a["start"]-b["start"]) for a,b in product(tags[ta],tags[tb])
                if len(a["g"])>=4 and len(a["g"])==len(b["g"])
                and all(abs(x-y)<=MS for x,y in zip(a["g"],b["g"]))]
        counts = Counter(i for a,b,t in cand for i in (a,b))
        unique = [(a,b,t) for a,b,t in cand if counts[a]==counts[b]==1]
        window = max(([z for a,b,z in unique if abs(z-t)<=100*MS]
                      for t in sorted({z for a,b,z in unique})),key=len,default=[])
        kept,decoys = [],0
        if len(window)>=5:
            m = median(window)
            kept = [(a,b) for a,b,t in unique if abs(t-m)<=100*MS]
            decoys = sum(abs(t-m-i*SEC)<=100*MS for a,b,t in unique
                         for i in range(-10,11) if i)
            all_links.extend(kept)
        if verbose:
            print("offset",ta,tb,len(cand),len(unique),len(kept),decoys)
    freq = Counter(i for p in all_links for i in p)
    clean = [(a,b) for a,b in all_links if freq[a]==freq[b]==1 and not bad.intersection((a,b))]
    return {i:j for p in clean for i,j in (p,p[::-1])}


def setup(root,verbose=False):
    lookup,matched,recordings = {},{},defaultdict(list)
    data = load(root)
    raw = defaultdict(lambda: defaultdict(list))
    for day,rows in sorted(data.items()):
        cross = links(rows,verbose)
        matched.update(cross)
        if verbose:
            print("source",day,len(rows),sum(len(r["marks"]) for r in rows),len(cross)//2)
        for r in rows:
            lookup[r["row"]] = r
            recordings[r["Tag"],r["REC"]].append(r)
        for rec,chosen,seq in sessions(rows,SEC):
            for p,a,b,sep,(key,x,c,y) in opportunities(seq,chosen,SEC):
                lines = p["row"],a["row"],b["row"]
                raw[key][day].append(Case(rec,lines,a["start"],x,float(c),float(y),sep))
    return raw,lookup,matched,recordings


def alternate(case,key,lookup,matched,recordings):
    p,a,b = [lookup[i] for i in case.lines]
    if a["row"] not in matched:
        return "no-link",None
    x = lookup[matched[a["row"]]]
    seq = recordings[x["Tag"],x["REC"]]
    starts = Counter(r["start"] for r in seq)
    y = min((r for r in seq if r["start"]>x["start"]),key=lambda r:r["start"],default=None)
    if y is None:
        return "missing",None
    if starts[x["start"]]>1 or starts[y["start"]]>1:
        return "ties",None
    lag = y["start"]-x["start"]
    wait = lag-sum(x["g"])
    if abs(lag-(b["start"]-a["start"]))>100*MS:
        return "lag",None
    roles = int(x["Whale"]),int(y["Whale"])
    if min(roles)<=0 or roles[0]==roles[1]:
        return "switch",None
    g,z = y["g"],p["g"]
    if not g:
        return "short",None
    if not key.endswith("-opening") and wait<50*MS:
        return "early",None
    if key in LABEL:
        if wait>10*SEC:
            return "late",None
        target = (log(wait/SEC),log(g[1]/g[0])-log(z[1]/z[0]),
                  len(g)==2,g[0]>z[0] and g[1]>z[1])[LABEL.index(key)]
    else:
        if lag>30*SEC or min(g[:2])<10*MS or min(x["g"][:2])<10*MS:
            return "gate",None
        if key==PULSE:
            target = (g[-1]-g[0])*(z[-1]-z[0])<0
        else:
            if (len(g)<3 or min(g[2],x["g"][2])<10*MS
                    or lag+sum(g[:2])-sum(x["g"][:3])<50*MS):
                return "gate",None
            target = g[2]>(median(z[:3]) if key.startswith("fourth") else max(g[:2]))
    status = ("count" if len(g)!=len(b["g"]) else
              "gaps" if any(abs(r-t)>MS for r,t in zip(g,b["g"])) else "agree")
    def other(r):
        return int(r["Whale"])>1 and r["Focal"]=="0.0" and r["id"]==0
    def wearer(r):
        return r["wearer"] and r["id"]!=9999
    opposite = (other(x) and wearer(y) if key in LABEL else wearer(x) and other(y))
    return status,(x["row"],y["row"],float(target),opposite)


def scores(train,group,key):
    v = np.array([r.history+[r.cue] for r in train+group],float)
    n = len(train)
    y = np.array([r.target for r in train])
    mean = y.mean()
    sd = v[:n].std(0)
    u = (v-v[:n].mean(0))/np.where(sd<1e-12,1.,sd)
    def fit(z):
        a = z[:n]
        beta = np.linalg.solve(a.T@a+10*np.eye(a.shape[1]),a.T@(y-mean))
        return mean+z[n:]@beta,beta[-1]
    baseline,_ = fit(u[:,:-1])
    cue,slope = fit(u)
    binary = key not in LABEL[:2]
    control = mean if binary else np.median(y)
    def loss(i,target):
        alt = cue[i]+slope*(np.delete(u[n:,-1],i)-u[n+i,-1])
        def cost(p):
            return (np.clip(p,0,1)-target)**2 if binary else abs(p-target)
        values = [cost(baseline[i]),cost(cue[i]),cost(control),cost(alt).mean()]
        if key==LABEL[1]:
            values.append(cost(0))
        return np.array(values)
    return loss,slope


def summary(label,rows):
    if not rows:
        print("abstain",label)
        return
    days = sorted({r[0] for r in rows})
    print("answers",label,len(rows),len(days),sum(r[2]!=r[3] for r in rows),
          max(abs(r[2]-r[3]) for r in rows),Counter(r[1] for r in rows))
    for j in (0,1):
        active = [d for d in days if len({r[1] for r in rows if r[0]==d})>1
                  and len({r[2+j] for r in rows if r[0]==d})>1]
        nonmodal = [len(rows)-max(Counter(r[k] for r in rows).values()) for k in (1,2+j)]
        daily = np.array([np.mean([r[4+j] for r in rows if r[0]==d],axis=0) for d in days])
        slope = np.mean([next(r[6] for r in rows if r[0]==d) for d in days])
        sup = len(rows)>=30 and len(active)>=5 and min(nonmodal)>=8
        avg = daily.mean(0)
        print("scores",label,j,len(active),*nonmodal,*np.round(avg,9),"slope",round(slope,9))
        win = slope>0
        fails = slope<=0
        for k in [0,*range(2,len(avg))]:
            gain = daily[:,k]-daily[:,1]
            fails |= gain.mean()<=0
            if len(days)>1:
                sample = np.random.default_rng(45961).integers(len(days),size=(9999,len(days)))
                lo,hi = np.quantile(gain[sample].mean(1),[.025,.975])
                om = (gain.sum()-gain)/(len(days)-1)
                print("gain",label,j,k,*np.round([gain.mean(),lo,hi,min(om),max(om)],9))
                win &= gain.mean()>=.01*avg[k] and min(om)>0 and lo>0
        print("decision",label,j,"low" if not sup else "fails" if fails else "pass" if win else "open")


def run(root):
    raw,*source = setup(root,True)
    for key,by_day in sorted(raw.items()):
        panel = {d:v for d,v in by_day.items() if len(v)>1}
        print("panel",key,sum(map(len,panel.values())),len(panel),
              sum(len(seq)==1 for seq in by_day.values()))
        counts = Counter()
        all_rows,opposite = [],[]
        for day,seq in sorted(panel.items()):
            train = [r for d,v in panel.items() if d!=day for r in v]
            cost,slope = scores(train,seq,key)
            daily = Counter()
            for i,c in enumerate(seq):
                status,other = alternate(c,key,*source)
                daily[status] += 1
                if other:
                    x,y,alt,opp = other
                    one,two = cost(i,c.target),cost(i,alt)
                    record = (day,c.cue,c.target,alt,one,two,slope)
                    all_rows.append(record)
                    if opp:
                        opposite.append(record)
                    print("case",day,*c.lines,x,y,status,int(opp),c.cue,c.target,alt,
                          *np.round(np.r_[one,two],9))
            print("day",day,len(seq),dict(daily))
            counts.update(daily)
        print("counts",dict(counts))
        summary("all",all_rows)
        summary("opposite",opposite)


if __name__=="__main__":
    run(Path(sys.argv[1]))
