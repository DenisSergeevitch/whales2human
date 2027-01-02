"""Independent exact decimal check of clock-bound pair and step denominators."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from itertools import combinations, product
from pathlib import Path
import csv
import hashlib
import sys


def load(path,pin):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == pin
    with open(path,encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


source = load(sys.argv[1],"96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf")
clock = load(sys.argv[2],"8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01")
rows = dict(enumerate(source,1))
by_date, stamps = defaultdict(set),defaultdict(list)
for i,r in rows.items():
    by_date[r["date"]].add(i)
for mark in clock:
    i = int(mark["row"])
    assert rows[i]["coda_number"] == mark["coda_number"]
    when = datetime.fromisoformat(mark["time"])
    t = when.hour*3600+when.minute*60+when.second
    stamps[when.date().isoformat()].append((t,i,mark))
intervals = {i:tuple(D(r[f"ICI{k}"] or 0) for k in range(1,31)) for i,r in rows.items()}
n = {i:int(r["nclicks"]) for i,r in rows.items()}
duration = {i:sum(x[:n[i]-1]) for i,x in intervals.items()
            if 1 < n[i] <= 31 and all(g > 0 for g in x[:n[i]-1])}


def similar(i,j,strict):
    if n[i] != n[j] or n[i] < (4 if strict else 3):
        return False
    if not strict and "--float" in sys.argv:
        return all(abs(float(a)-float(b)) <= .010 for a,b in zip(intervals[i],intervals[j]))
    if strict:
        return all(abs(float(a)-float(b)) <= .001 for a,b in zip(intervals[i],intervals[j]))
    return all(abs(a-b) <= D(".010") for a,b in zip(intervals[i],intervals[j]))


def summarize(seconds,delta,drop):
    count = Counter()
    for t,first in seconds.items():
        candidates = product(first,seconds.get(t+1,())) if delta else combinations(first,2)
        forced = []
        for i,j in candidates:
            if i not in duration or j not in duration:
                count["incomplete"] += 1
                continue
            if drop and similar(i,j,False):
                continue
            slack = 1+delta-(duration[i] if delta else min(duration[i],duration[j]))
            same = rows[i]["coda_type"] == rows[j]["coda_type"]
            forced.append(slack<=0)
            count.update(pairs=1,same=int(same),forced=int(slack<=0),zero=int(slack==0),
                         positive=int(slack>0),gt100=int(slack>D(".1")),gt500=int(slack>D(".5")),
                         same_forced=int(same and slack<=0))
        if forced:
            count["units"] += 1 if delta else len(forced)
            count["forced_units"] += int(all(forced)) if delta else sum(forced)
    return count


results = defaultdict(dict)
dates = Counter()
for day,records in sorted(stamps.items()):
    if day[:4]>="2013" or any(m["gaps"]=="doubled" for _,_,m in records):
        continue
    ids = {i for _,i,_ in records}
    complete = (ids==by_date[day] and len(ids)==len(records) and
                all(m["step_s"]=="1" and m["note"]!="year differs" for _,_,m in records))
    kept = []
    seconds = defaultdict(list)
    for t,i,m in sorted(records,key=lambda item:item[0]):
        if m["note"]=="year differs":
            continue
        if any(t-s<=2 and similar(i,j,True) for s,j in kept[-30:]):
            continue
        kept.append((t,i))
        if rows[i]["coda_type"] not in ("","#N/A"):
            seconds[t].append(i)
    for name in ["main","drop_similar"]+(["complete"] if complete else []):
        dates[name]+=1
        for delta in (0,1):
            results[name,delta][day]=summarize(seconds,delta,name=="drop_similar")
for key, data in results.items():
    print(key,"dates",dates[key[0]],"with_pairs",sum(c["pairs"]>0 for c in data.values()))
    for minimum in (1,5):
        cut=[c for c in data.values() if c["units"]>=minimum]
        print("minimum",minimum,"days",len(cut),dict(sum(cut,Counter())),
              "incomplete",sum(c["incomplete"] for c in data.values()))
    if "--daily" in sys.argv:
        for day,c in data.items():
            if c["pairs"]:
                print(day,dict(c))
