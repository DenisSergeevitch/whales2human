"""Transfer the original T-886 minority fit without Dominica calibration."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

import numpy as np

PINS = {
    "S58B/codasp.csv":"770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    "S58B/codamd.csv":"e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    "S19A/retag.csv":"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}


def tables(folder):
    data = []
    for name, expected in PINS.items():
        path = folder/name
        if sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError(name)
        with path.open(encoding="utf-8-sig",newline="") as f:
            rows = list(csv.DictReader(f))
            keyed = {r.get("codanum",r.get("codaNUM2018")):(i,r) for i,r in enumerate(rows,2)}
            assert len(rows)==len(keyed)
            data.append(keyed)
    return data


def join(folder):
    auto, manual, retag = tables(folder)
    other = defaultdict(list)
    for line,r in retag.values():
        date = r["Date"].replace("מרץ","03").replace("מאי","05")
        r["day"] = datetime.strptime(date,"%d-%m-%Y").date().isoformat()
        n = int(r["nClicks"])
        g = [round(float(r.get(f"ICI{j}") or 0)*1e7) for j in range(1,n)]
        r["ticks"] = g
        if r["Focal"]=="1.0" and len(g)>0 and min(g)>0:
            other[r["day"],n].append(r)
    counts = Counter()
    for key,(line,u) in auto.items():
        s = u["autovpkcodastr"]
        if len(s)<6 or set(s)-set("ai"):
            counts["short or incomplete"]+=1
            continue
        if key not in manual or key not in retag:
            counts["missing"]+=1
            continue
        _,m = manual[key]
        _,r = retag[key]
        g = r["ticks"]
        if (u["focal"]!="True" or m["focal"]!="True" or r["Focal"]!="1.0"
                or r["Whale"]!="1" or int(r["IDN"])<=0 or int(r["IDN"])==9999 or "_" not in r["REC"]):
            counts["role or key"]+=1
        elif len({x.strip().casefold() for x in (u["whale"],m["whale"],r["Name"])})!=1:
            counts["wearer"]+=1
        elif (len(g)+1!=len(s) or min(g)<=0 or
              abs(round(float(m["Duration"])*1e7)-sum(g))>10000):
            counts["count, gaps or duration"]+=1
        elif any(t["Tag"]!=r["Tag"] and max(abs(a-b) for a,b in zip(g,t["ticks"]))<=20000
                 for t in other[r["day"],len(s)]):
            counts["other focal credit"]+=1
        else:
            counts["valid"]+=1
            yield line,r["day"],r["Name"],s,[v/1e7 for v in g]
    print("join",dict(counts))


def panel(data):
    for donors in (False,True):
        rows = [r for r in data if not donors or r[-1] is not None]
        days = sorted({r[1] for r in rows})
        cols = [4,8] if donors else [4,5,6,7]
        print("donors" if donors else "all",len(rows),len(days),sum(r[3] for r in rows))
        daily = []
        for d in days:
            sub = [r for r in rows if r[1]==d]
            mean = np.mean([[r[j] for j in cols] for r in sub],axis=0)
            print(d,len(sub),sum(r[3] for r in sub),*np.round(mean,8))
            daily.append(mean)
        daily = np.array(daily)
        if len(daily)>1:
            gain = daily[:,1:]-daily[:,:1]
            omit = (gain.sum(axis=0)-gain)/(len(days)-1)
            print("Brier",*np.round(daily.mean(axis=0),9))
            print("gain date wins",(gain>0).sum(axis=0),"omission min max",
                  np.round(omit.min(axis=0),9),np.round(omit.max(axis=0),9))
            miss = max(rows,key=lambda r:r[4]-r[cols[1]])
            print("largest loss increase, S58B automatic CSV line, event, added, rival",
                  miss[0],miss[3],round(miss[4],8),round(miss[cols[1]],8))


def main(source,folder):
    prior = run_path(str(Path(__file__).with_name("sixth_code.py")))
    training = prior["read"](source,"minority")
    assert len(training)==91
    _,_,words,y,_,base,added = map(np.asarray,zip(*training))
    train = np.ones(len(y),dtype=bool)
    history,_ = prior["fit"](base,y,train)
    model,_ = prior["fit"](np.c_[base,added[:,0]],y,train)
    data = []
    for line,day,name,s,g in join(folder):
        design = prior["features"](s,g,"minority")
        if design is None:
            continue
        _,strong,cues = design
        event = int(s[:5].count(s[5])<3)
        def loss(v):
            return float((event-v)**2)
        def moved(v):
            return loss(model(np.r_[strong,v]))
        mask = words==s[:5]
        rate = (y[mask].sum()+5*y.mean())/(mask.sum()+5)
        donor = np.mean([moved(v) for v in added[mask,0]]) if mask.any() else None
        data.append((line,day,name,event,moved(cues[0]),loss(history(np.asarray(strong))),
                     loss(rate),np.mean([moved(v) for v in cues]),donor))
    n = Counter(r[1] for r in data)
    print("eligible",len(data),len(n))
    data = [r for r in data if n[r[1]]>=2]
    counts = Counter(r[2] for r in data)
    print("wearers",counts)
    panel(data)
    dominant = min(counts,key=lambda w:(-counts[w],w))
    print("remove",dominant)
    panel([r for r in data if r[2]!=dominant])


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
