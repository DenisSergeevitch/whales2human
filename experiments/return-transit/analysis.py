import csv
from collections import defaultdict
from datetime import datetime
from fractions import Fraction as F
from statistics import mean

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


rows = read("up-together/dives.csv",
    "9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6")

def time(s):
    return int(datetime.fromisoformat(s).timestamp())


def risk(x,past,model):
    def distance(y):
        d=abs(x[0]-y[0])
        a=abs(x[1]-y[1])
        z=abs(x[2]-y[2])
        return d+6*z+[0,5*a,d][model]
    chosen=sorted(reversed(past),key=distance)[:5]
    # Independent exact sort on the normalized, unscaled terms.
    def rank(i):
        d,a,z,*rest=past[i]
        time_gap=F(abs(d-x[0]),600)
        transit=F(abs(a-x[1]),120)
        return (time_gap+F(abs(z-x[2]),100)+[0,transit,time_gap][model],-i)
    assert chosen==[past[i] for i in sorted(range(len(past)),key=rank)[:5]]
    return 1+sum(v[3] for v in chosen)


dives=defaultdict(list)
for r in csv.DictReader(rows):
    dives[r["whale"]].append((time(r["leaves"]),time(r["turns"]),time(r["back"]),
                              int(r["deepest_m"]),r["back"][:10]))
panel={}
skipped=0
print("tag eligible positives duration transit extra_duration recent")
for tag, series in sorted(dives.items()):
    ordered=sorted(series)
    completed=[]
    scores=[]
    for (start,turn,back,z,day),nxt in zip(ordered,ordered[1:]):
        assert start<=turn<=back<=nxt[0]
        x=(back-start,back-turn,z,int(nxt[0]-back<=600),nxt[0])
        past=[v for v in completed if v[4]<back][-20:]
        completed.append(x)
        if len(past)!=20:
            skipped+=1
            continue
        p=[risk(x,past,j) for j in range(3)]+[1+sum(u[3] for u in past[-5:])]
        scores.append((day,x[3],tuple((q-7*x[3])**2 for q in p)))
    if scores:
        panel[tag]=scores
        print(tag,len(scores),sum(y for d,y,e in scores),
              *(round(mean(col)/49,6) for col in zip(*(e for d,y,e in scores))))
    else:
        print(tag,"no supported forecasts")


def summarize(omit_tag=None,omit_date=None):
    values=[]
    for tag,scores in panel.items():
        if tag==omit_tag:
            continue
        use=[e for d,y,e in scores if d!=omit_date]
        if use:
            values.append([mean(col)/49 for col in zip(*use)])
    return [mean(col) for col in zip(*values)]


dates={d for scores in panel.values() for d,_,_ in scores}
print("dives terminal insufficient total positive dates",len(rows)-1,len(dives),skipped,
      sum(map(len,panel.values())),sum(y for g in panel.values() for _,y,_ in g),len(dates))
print("equal-tag",*map(lambda x:round(x,7),summarize()))
for kind,sets in [("tag",[summarize(omit_tag=k) for k in panel]),
                  ("day",[summarize(omit_date=k) for k in dates])]:
    for i in (0,2,3):
        gains=[v[i]-v[1] for v in sets]
        print("omit",kind,"gain vs",i,round(min(gains),7),round(max(gains),7),
              "positive",sum(v>0 for v in gains),"/",len(sets))
