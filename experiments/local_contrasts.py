"""T-961. Count and test cue contrasts under the T-946 and T-947 definitions."""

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
import xlrd

MAY = ("2018-05-20", "2018-05-23")
SKIP = {"sw140b_Coda_27", "sw143a_Coda_8"}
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


def load(root, manifest):
    auto = {r["codanum"]:r for r in read(root, "S58B/codasp.csv")}
    hand = {r["codanum"]:r for r in read(root, "S58B/codamd.csv")}
    days = defaultdict(list)
    for i, r in enumerate(read(root, "S19A/retag.csv"), 2):
        d,m,y = r["Date"].replace("מרץ","03").replace("מאי","05").split("-")
        day = date(int(y),int(m),int(d)).isoformat()
        r["id"], r["row"] = int(r["IDN"]), i
        r["start"] = round(float(r["TsTo"])*SEC)
        n = int(r["nClicks"])
        g = [round(float(r.get(f"ICI{j}") or 0)*SEC) for j in range(1,n)]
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
    sheets = set()
    for entry in manifest.read_text().splitlines():
        digest, name = entry.split()
        if not name.startswith("S04/") or not name.endswith(".xls"):
            continue
        path = checked(root/name, digest)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        sheets.add(path.stem)
        day = {"sw140":MAY[0], "sw143":MAY[1]}[path.stem[:5]]
        for j in range(1,sheet.nrows):
            r = sheet.row_values(j)
            t = [round(v*60000) for v in r[4:] if v != ""]
            assert len(t)==r[0] and t==sorted(set(t))
            days[day].append(dict(row=j+1, id=1, Tag=path.stem[:6], REC=path.stem,
                                  wearer=r[1]==1, other=r[1]==0, start=t[0],
                                  g=[b-a for a,b in zip(t,t[1:])]))
    assert len(sheets)==27
    return days


def sessions(rows,may,sec):
    copies, records = defaultdict(list),defaultdict(list)
    freq = Counter()
    for r in rows:
        r["own"] = r["wearer"] and r["id"]!=9999
        r["end"] = r["start"] + sum(r["g"])
        if r["g"] and (may or r["wearer"]):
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
            other = (q for q in copies[len(r["g"])] if q["Tag"]!=r["Tag"] and (may or r["wearer"]))
            r["dist"] = min((max(abs(x-y) for x,y in zip(r["g"],q["g"])) for q in other),
                            default=sec)
        yield rec, may or rec[0]==chosen, sorted(seq,key=lambda r:(r["start"],r["row"]))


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


def opportunities(seq,may,chosen,sec):
    for j in range(1,len(seq)-1):
        p,a,b = group = seq[j-1:j+2]
        wait = b["start"]-a["end"]
        sep = wait >= sec//20
        if not a["usable"] or not b["usable"]:
            continue
        # A is a five-click wearer. Use the last eligible prior in B's slot.
        if (not may and sep and wait<=10*sec and b["other"] and a["own"]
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
        if not may and sep and all(1<=v<=10 for r in (p,a) for v in r["ipi"]):
            for rec in tests(p,a,b,None):
                yield p,a,b,sep,rec
        if (chosen and a["REC"] not in SKIP
                and all(len(r["g"])>=3 and r["g"][2]>=sec//100 for r in group)
                and b["start"]+sum(b["g"][:2])-a["start"]-sum(a["g"][:3])>=sec//20):
            for name,x,c,y in thresholds(p,a,b,sec):
                yield p,a,b,sep,(name+"-opening",x,c,y)
                if sep:
                    yield p,a,b,sep,(name+"-end",x,c,y)


def panels(root,manifest):
    raw = defaultdict(lambda:defaultdict(list))
    for day,rows in sorted(load(root,manifest).items()):
        may = day in MAY
        sec = 60000 if may else SEC
        for rec,chosen,seq in sessions(rows,may,sec):
            for p,a,b,sep,(key,x,c,y) in opportunities(seq,may,chosen,sec):
                lines = (p["row"],a["row"],b["row"])
                raw[key][day].append(Case(rec,lines,a["start"],x,float(c),float(y),sep))
    return raw


def pair_key(pair):
    a,b = pair
    return abs(a.onset-b.onset),a.rec,a.lines,b.lines


def compare(group,matched):
    counts = np.zeros(5,dtype=int)
    pairs = []
    for a,b in combinations(sorted(group,key=lambda c:(c.onset,c.lines)),2):
        if a.cue==b.cue:
            continue
        counts[0] += 1
        if a.rec!=b.rec:
            continue
        counts[1] += 1
        if set(a.lines)&set(b.lines):
            continue
        counts[2] += 1
        if matched and a.separated!=b.separated:
            continue
        counts[3] += 1
        pairs.append((a,b))
        if abs(a.target-b.target)>1e-12:
            counts[4] += 1
    # This choice is blind to the two targets.
    return counts,min(pairs,key=pair_key,default=None)


def score(key,train,test):
    group = train+list(test)
    x = np.array([r.history+[r.cue] for r in group],float)
    y = np.array([r.target for r in group])
    mu = y[:-2].mean()
    binary = key not in LABEL[:2]

    def cost(p):
        if binary:
            return (np.clip(p,0,1)-y[-2:])**2
        return np.abs(p-y[-2:])

    def ridge(v):
        sd = v[:-2].std(0)
        z = (v-v[:-2].mean(0))/np.where(sd<1e-12,1.,sd)
        m = z[:-2]
        beta = np.linalg.solve(m.T@m+10*np.eye(m.shape[1]),m.T@(y[:-2]-mu))
        return mu+z[-2:]@beta,beta[-1],z[-2:,-1]

    history = ridge(x[:,:-1])[0]
    cue,slope,z = ridge(x)
    constant = mu if binary else np.median(y[:-2])
    swapped = cue+slope*(z[::-1]-z)
    cols = [cost(history),cost(cue),cost(constant),cost(swapped)]
    if key==LABEL[1]:
        cols.append(cost(0))
    return np.column_stack(cols),slope


def summarize(values):
    if not values:
        print("abstain")
        return
    n = len(values)
    costs = np.array([r[0] for r in values])
    slope = np.mean([r[1] for r in values])
    informative = sum(r[2] for r in values)
    avg = costs.mean(0)
    print("selected",n,informative,*np.round(avg,9),"slope",round(slope,9))
    if n>1:
        draws = np.random.default_rng(44946).integers(n,size=(9999,n))
        beats = slope>0
        advance = slope>0
        for j,name in enumerate(("history","cue","constant","swap","zero")[:len(avg)]):
            if j==1:
                continue
            gain = costs[:,j]-costs[:,1]
            lower,upper = np.quantile(gain[draws].mean(1),[.025,.975])
            omitted = (gain.sum()-gain)/(n-1)
            print("gain",name,*np.round([gain.mean(),lower,upper,min(omitted),max(omitted)],9))
            beats &= gain.mean()>0
            advance &= gain.mean()>=.01*avg[j] and lower>0 and min(omitted)>0
        if informative>=5:
            print("decision","advance" if advance else "fails" if not beats else "open")


def run(root,manifest=Path(__file__).with_name("inputs.sha256")):
    for key,raw in sorted(panels(root,manifest).items()):
        panel = {d:v for d,v in raw.items() if len(v)>=2}
        for may in (False,True):
            dates = [d for d in panel if (d in MAY)==may]
            if not dates:
                continue
            seq = [(d,r) for d in dates for r in panel[d]]
            for matched in ((False,True) if key.endswith("-opening") else (False,)):
                print("panel",key,"May" if may else "early","matched" if matched else "main")
                print("counts",len(seq),len(dates),len({(d,r.rec) for d,r in seq}),
                      len({(d,r.rec,i) for d,r in seq for i in r.lines}),
                      sum(len(v)==1 and (d in MAY)==may for d,v in raw.items()))
                results,coverage = [],[]
                for d in dates:
                    counts,pair = compare(panel[d],matched)
                    coverage.append(counts)
                    print("day",d,len(panel[d]),*counts)
                    if pair is None:
                        continue
                    train = [r for dt in panel if dt!=d and dt not in MAY for r in panel[dt]]
                    losses,slope = score(key,train,pair)
                    changed = abs(pair[0].target-pair[1].target)>1e-12
                    results.append((losses.mean(0),slope,changed))
                    for row,loss in zip(pair,losses):
                        print("case",d,*row.rec,*row.lines,int(row.separated),row.cue,
                              round(row.target,9),*np.round(loss,9))
                print("coverage",*np.sum(coverage,0),"dates",*np.sum(np.array(coverage)>0,0))
                summarize(results)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
