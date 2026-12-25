"""T-910. Expand seven underpowered S58B forecasts to other tags."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from itertools import accumulate
from math import log
from pathlib import Path
from statistics import fmean
import sys

import numpy as np


def read(folder, name, digest, key):
    path = folder / name
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(name)
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    index = {r[key]:r for r in rows}
    assert len(index)==len(rows)
    return index


def prepare(folder):
    spectra = read(folder,"S58B/codasp.csv",
        "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b","codanum")
    human = read(folder,"S58B/codamd.csv",
        "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899","codanum")
    tags = read(folder,"S19A/retag.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856","codaNUM2018")
    days = defaultdict(lambda:defaultdict(list))
    for line,(key,r) in enumerate(tags.items(),2):
        stamp = r["Date"].replace("מרץ","03").replace("מאי","05")
        day = datetime.strptime(stamp,"%d-%m-%Y").date().isoformat()
        n = int(r["nClicks"])
        intervals = [round(float(r.get(f"ICI{k}") or 0)*1e7) for k in range(1,n)]
        r["g"] = intervals
        r["start"] = round(float(r["TsTo"])*1e7)
        r["end"] = r["start"] + sum(intervals)
        r["line"] = line
        r["good"] = "_" in r["REC"] and 3<=n<=41 and min(intervals)>0
        r["own"] = r["Whale"]=="1" and r["Focal"]=="1.0" and int(r["IDN"])>0
        r["other"] = r["Whale"]=="2" and r["Focal"]=="0.0" and int(r["IDN"])==0
        days[day][r["Tag"]].append(r)

    counts = Counter()
    for day,group in sorted(days.items()):
        def eligible(r):
            return r["good"] and r["own"] and r["IDN"]!="9999"
        primary = max(sorted(group),key=lambda t:sum(map(eligible,group[t])))
        for selected in sorted(group):
            rivals = [r["g"] for t in group if t!=selected for r in group[t]
                      if r["own"] and len(r["g"])==4 and min(r["g"])>0]
            records = defaultdict(list)
            for r in group[selected]:
                records[r["REC"]].append(r)
            sample = []
            for seq in records.values():
                seq.sort(key=lambda r:(r["start"],r["line"]))
                starts = Counter(x["start"] for x in seq)
                def other(r):
                    return r["good"] and r["other"] and starts[r["start"]]==1
                counts["credited"]+=sum(eligible(r) and len(r["g"])==4 for r in seq)
                counts["unique"]+=sum(eligible(r) and len(r["g"])==4 and starts[r["start"]]==1 for r in seq)
                for i,(a,b) in enumerate(zip(seq,seq[1:])):
                    if not (eligible(a) and starts[a["start"]]==1 and len(a["g"])==4 and other(b)
                            and 500_000<=b["start"]-a["end"]<=100_000_000):
                        continue
                    counts["next B"]+=1
                    if any(max(abs(x-y) for x,y in zip(q,a["g"]))<=20_000 for q in rivals):
                        continue
                    counts["veto passed"]+=1
                    prior = [r for r in seq[:i] if other(r)
                             and 500_000<=a["start"]-r["end"]<=600_000_000]
                    counts["earlier P"]+=int(bool(prior))
                    key = a["codaNUM2018"]
                    if not prior or key not in spectra or key not in human:
                        continue
                    counts["linked"]+=1
                    u,m = spectra[key],human[key]
                    s = u["autovpkcodastr"]
                    if len(s)!=5 or set(s)-set("ai") or u["focal"]!="True" or m["focal"]!="True":
                        continue
                    if len({x.strip().casefold() for x in (u["whale"],m["whale"],a["Name"])})>1:
                        continue
                    if abs(round(float(m["Duration"])*1e7)-sum(a["g"]))>10000:
                        continue
                    counts["complete"]+=1
                    activity = sum(r["other"] and 0<a["start"]-r["start"]<=600_000_000
                                   for r in seq[:i])
                    sample.append((max(prior,key=lambda v:v["end"]),a,b,s,m["handv"],activity))
            yield from ((day,selected==primary,*r) for r in sorted(sample,key=lambda t:(t[1]["start"],t[1]["line"])))

    print("eligibility",dict(counts))


KEYS = ("majority-delay","isolate-slow","front-vs-tail","late-minority",
        "minority-double","first-transition","last-jump")


def make(row,k,donor=None):
    day,selected,p,a,b,s,manual,count = row
    z,g,h = ([v/1e7 for v in r["g"]] for r in (p,a,b))
    def span(q):
        return log(max(q)/min(q))
    history = [log(z[0]),log(z[1]),log(z[-1]),log(len(z)+1),log(sum(z)),
               abs(log(z[1]/z[0])),log((a["start"]-p["end"])/1e7),
               *map(log,g),log(sum(g)),s.count("a"),s.count("a")>=3,
               manual=="a",manual=="i",span(z),z[0]/sum(z[:2]),len(z)==2,
               log(1+count),abs(log(sum(z)/sum(g)))]
    if donor is not None:
        s=donor
    lead="a" if s.count("a")>=3 else "i"
    t=[v/sum(g) for v in accumulate(g,initial=0.)]
    flips=[j for j in range(4) if s[j]!=s[j+1]]
    minority=[j for j,v in enumerate(s) if v!=lead]
    cues = (manual!=lead if manual in ("a","i") else None,
            s[1]==s[3]!=s[2],sum(1 if j>=2 else -1 for j in flips),
            fmean(t[j] for j in minority) if minority else None,
            minority[1]==minority[0]+1 if len(minority)==2 else None,
            t[flips[0]+1] if flips else None,1-t[flips[-1]+1] if flips else None)
    outcomes = (log((b["start"]-a["end"])/1e7),log(h[1]/h[0])-log(z[1]/z[0]),
                len(h)==2,h[0]/sum(h[:2])-z[0]/sum(z[:2]),h[0]>z[0] and h[1]>z[1],
                log(sum(h)/sum(z)),span(h)-span(z))
    return history,cues[k],outcomes[k]


def select(data,k,mode):
    seen, rows = set(), []
    for row in data:
        if (mode=="original" and not row[1]) or (mode=="alternate" and row[1]):
            continue
        if make(row,k)[1] is None:
            continue
        labels = {r["line"] for r in row[2:5]}
        if mode=="disjoint" and labels.intersection(seen):
            continue
        seen.update(labels)
        rows.append(row)
    totals=Counter(r[0] for r in rows)
    return [r for r in rows if totals[r[0]]>=2]


def fit(x,y):
    mean=x.mean(axis=0)
    sd=x.std(axis=0)
    sd[sd<1e-12]=1
    z=(x-mean)/sd
    w=np.linalg.solve(z.T@z+10*np.eye(len(mean)),z.T@(y-y.mean()))
    return lambda t:y.mean()+((t-mean)/sd)@w,w[-1]


def run(data,k,mode):
    rows=select(data,k,mode)
    if not rows:
        print(mode,KEYS[k],"no dates")
        return
    training=select(data,k,"original") if mode=="alternate" else rows
    binary=k in (2,4)
    def arrays(panel):
        x,c,y=zip(*(make(r,k) for r in panel))
        return np.column_stack((x,c)).astype(float),np.array(y,float)
    x,y=arrays(rows)
    days=np.array([r[0] for r in rows])
    varied=0
    daily=[]
    misses=[]
    for d in sorted(set(days)):
        group=np.flatnonzero(days==d)
        tr,z=arrays([r for r in training if r[0]!=d])
        test=x[group]
        basic,_=fit(tr[:,:-1],z)
        added,slope=fit(tr,z)
        actual=y[group]
        varied+=int(np.ptp(test[:,-1])>0)
        def error(q):
            return (np.clip(q,0,1)-actual)**2 if binary else abs(q-actual)
        original=error(basic(test[:,:-1]))
        candidate=error(added(test))
        loss=[candidate.mean(),original.mean(),error(z.mean() if binary else np.median(z)).mean()]
        if mode!="alternate":
            replacements=[]
            for step in range(1,len(group)):
                new=test.copy()
                for j,i in enumerate(group):
                    new[j,-1]=make(rows[i],k,rows[group[(j+step)%len(group)]][5])[1]
                replacements.append(error(added(new)))
            loss.append(np.mean(replacements))
        daily.append([*loss,slope])
        print("date",mode,KEYS[k],d,len(group),*np.round(daily[-1],8))
        for j,i in enumerate(group):
            misses.append((candidate[j]-original[j],tuple(r["line"] for r in rows[i][2:5]),
                           round(float(original[j]),7),round(float(candidate[j]),7)))
    scores=np.array(daily)
    out=scores.mean(axis=0)
    gain=scores[:,1:-1]-scores[:,:1]
    nonmodal=len(y)-max(Counter(x[:,-1]).values())
    support=(len(y)>=30 and varied>=5 and nonmodal>=8 and
             (not binary or min(sum(y),len(y)-sum(y))>=8))
    print("summary",mode,KEYS[k],len(y),len(daily),varied,nonmodal,int(sum(y)) if binary else "-",
          "supported" if support else "open",*np.round(out,9))
    if len(daily)>1:
        leave=(gain.sum(axis=0)-gain)/(len(daily)-1)
        print("wins",(gain>0).sum(axis=0),"omit min/max",leave.min(axis=0),leave.max(axis=0))
    print("worst",*max(misses))


if __name__=="__main__":
    data=list(prepare(Path(sys.argv[1])))
    print("before endpoint masks",len(data),"original",sum(r[1] for r in data),
          "distinct rows",len({r["line"] for item in data for r in item[2:5]}))
    for k in range(len(KEYS)):
        print("before singleton filter",KEYS[k],sum(make(r,k)[1] is not None for r in data))
        for mode in ("main","disjoint","alternate"):
            run(data,k,mode)
