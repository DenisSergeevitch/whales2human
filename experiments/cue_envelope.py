"""Bounds with missing inputs. Eligibility adapted from T-974 and T-981."""

from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
from math import log
from pathlib import Path
import sys
import xlrd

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


def sessions(rows,sec,may):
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



MAY = ("2018-05-20", "2018-05-23")
SKIP = {"sw140b_Coda_27","sw143a_Coda_8"}
TIMING = ("fourth-cross","third-echo")


def worksheets(root,pins):
    days = defaultdict(list)
    for line in pins.read_text().splitlines():
        digest,name = line.split()
        if not (name.startswith("S04/") and name.endswith(".xls")):
            continue
        path = checked(root/name,digest)
        rec = path.stem
        day = {"sw140": MAY[0], "sw143": MAY[1]}[rec[:5]]
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1,sheet.nrows):
            r = sheet.row_values(i)
            times = [round(v*60000) for v in r[4:] if v != ""]
            assert len(times)==r[0] and times==sorted(set(times))
            g = [b-a for a,b in pairwise(times)]
            days[day].append(dict(Tag=rec[:6],REC=rec,row=i+1,start=times[0],id=1,
                                  g=g if len(g)>=2 else [],wearer=r[1]==1,other=r[1]==0,
                                  code=None,ipi=None))
    assert len({c["REC"] for d in MAY for c in days[d]})==27
    return days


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
    if a["code"] is None:
        for k,y in zip(LABEL,targets):
            yield k,base,None,y
        return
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


def opportunities(seq,chosen,sec,may):
    for j in range(1,len(seq)-1):
        p,a,b = group = seq[j-1:j+2]
        wait = b["start"]-a["end"]
        sep = wait >= sec//20
        if not a["usable"] or not b["usable"]:
            continue
        # A is a five-click wearer. Use the last eligible prior in B's slot.
        if (sep and wait<=10*sec and b["other"] and a["own"]
                and (may or a["dist"]>sec//500) and a["dist"]>=sec//500
                and len(a["g"])==4 and (may or a["code"])):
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
        if sep and (may or all(1<=v<=10 for r in (p,a) for v in r["ipi"])):
            for rec in tests(p,a,b,None,sec):
                yield p,a,b,sep,rec
        if (sep and chosen
                and all(len(r["g"])>=3 and r["g"][2]>=sec//100 for r in group)
                and b["start"]+sum(b["g"][:2])-a["start"]-sum(a["g"][:3])>=sec//20):
            for name,x,c,y in thresholds(p,a,b,sec):
                yield p,a,b,sep,(name,x,c,y)


def pools(root,labels,pins):
    earlier = load(root,labels)
    may_data = worksheets(root,pins)
    assert not set(earlier)&set(may_data)
    raw = defaultdict(lambda:defaultdict(list))
    for d,items in sorted({**earlier,**may_data}.items()):
        may = d in MAY
        sec = 60000 if may else SEC
        for rec,chosen,seq in sessions(items,sec,may):
            if rec[1] in SKIP:
                continue
            for p,a,b,sep,(k,x,c,y) in opportunities(seq,chosen,sec,may):
                assert sep and (c is None)==(may and k not in TIMING)
                rows = (rec[1],p["row"],a["row"],b["row"])
                raw[k][d].append((rows,x,c,float(y)))
    return raw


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


def envelope(gains):
    """All subset sizes. First sort row extrema, then solve a separate recursion."""
    n = len(gains)
    counts = np.arange(1,n+1)
    lo = np.cumsum(np.sort(gains.min(1)))/counts
    hi = np.cumsum(np.sort(gains.max(1))[::-1])/counts
    large,small = [0.],[0.]
    for v in gains:
        for src,op,init in ((large,max,-np.inf),(small,min,np.inf)):
            src.append(init)
            for k in reversed(range(1,len(src))):
                src[k] = op(src[k],op(src[k-1]+g for g in v))
    np.testing.assert_allclose(np.array(large[1:])/counts,hi,atol=1e-12,rtol=0)
    np.testing.assert_allclose(np.array(small[1:])/counts,lo,atol=1e-12,rtol=0)
    return np.c_[lo,hi]


def score(raw,drop=None):
    for k in (*LABEL,PULSE,*TIMING):
        panel = raw[k]
        train = [r for d in panel if d not in MAY and d!=drop and len(panel[d])>=2 for r in panel[d]]
        variant = range(-2,3) if k==LABEL[2] else range(3) if k==PULSE else range(2)
        _,x,c,y = map(np.array,zip(*train))
        assert all(q in variant for q in c)
        h,_ = fit(x,y)
        add,slope = fit(np.c_[x,c],y)
        continuous = k in LABEL[:2]
        baseline = np.median(y) if continuous else y.mean()
        if drop is None:
            print("train",k,len(train),sum(d not in MAY and len(v)>=2 for d,v in panel.items()),
              slope,baseline,dict(Counter(map(int,c))))
            print("counts",k,{d:len(v) for d,v in panel.items()})
        for d in MAY:
            rows,w,actual,t = map(np.array,zip(*panel[d]))
            n = len(t)
            potential = np.stack([add(np.c_[w,np.repeat(i,n)]) for i in variant],axis=1)
            def loss(a):
                return abs(a-t[:,None]) if continuous else (np.clip(a,0,1)-t[:,None])**2
            control = loss(h(w)[:,None])
            simple = loss(np.full((n,1),baseline))
            free = loss(potential)
            chosen = free[np.arange(n),actual.astype(int)] if k in TIMING else None
            if drop is not None:
                if drop in panel and len(panel[drop])>=2:
                    print("omit",drop,k,d,control.mean()-free.min(1).mean(),simple.mean()-free.min(1).mean(),
                          control.mean()-free.max(1).mean(),simple.mean()-free.max(1).mean())
                continue
            print("test",k,d,n,len(set(t)) if continuous else int(t.sum()),
                  control.mean(),simple.mean(),free.min(1).mean(),free.max(1).mean(),
                  chosen.mean() if chosen is not None else "?")
            for name,ref in (("history",control),("simple",simple)):
                gains = ref-free
                limits = envelope(gains)
                onset = (n+1)//2
                if chosen is not None:
                    g = ref[:,0]-chosen
                    assert limits[-1,0]-1e-12<=g.mean()<=limits[-1,1]+1e-12
                    print("measured",k,d,name,g.mean())
                print("bound",k,d,name,onset,*limits[onset-1],n,*limits[-1],
                      int(sum(limits[:,1]>1e-12)),int(sum(limits[:,0]>1e-12)))
                for m,(small,large) in enumerate(limits,1):
                    print("size",k,d,name,m,small,large)
            worst = np.argmax(free.max(1)-control[:,0])
            print("miss",k,d," ".join(rows[worst]),t[worst],control[worst,0],*free[worst])


if __name__=="__main__":
    root = Path(sys.argv[1])
    labels = Path(sys.argv[2]) if len(sys.argv)>2 else root
    pins = Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).with_name('inputs.sha256')
    raw = pools(root,labels,pins)
    score(raw)
    for day in sorted(set().union(*raw.values())-set(MAY)):
        score(raw,day)
