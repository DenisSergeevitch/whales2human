"""How many singleton timestamp pairs stay adjacent given missing times?"""
from collections import defaultdict, Counter
import csv
from datetime import date, datetime
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

DAYS = "d750019439c6c0617c155c906fe07f11bde06934f6fae860fbdaaf7577ad6fe6"
TIMES = "8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01"
COARSE = {"1993-"+d for d in "01-11 02-04 02-26 02-27 03-28 04-13 04-15 04-16 04-23 04-24 04-26 04-27 04-28".split()}


def load(name,pin):
    raw = (Path(__file__).resolve().parents[1]/"pacific-clock"/name).read_bytes()
    if sha256(raw).hexdigest()!=pin:
        raise ValueError(name)
    return list(csv.DictReader(raw.decode().splitlines()))


def loss(edges,budget):
    # Pair consecutive eligible edges when a single tie can hit both.
    used = pairs = 0
    while used+1<len(edges):
        if edges[used][1]==edges[used+1][0]:
            pairs += 1
            used += 2
        else:
            used += 1
    return min(len(edges),budget+min(budget,pairs))


def dynamic(edges,budget):
    # An interior stamp can be moved to an endpoint without losing a hit.
    starts = {a:b for a,b in edges}
    times = sorted({t for edge in edges for t in edge})
    state = {(0,0):0}
    prev = None
    for t in times:
        future = defaultdict(int)
        joins = starts.get(prev)==t
        for (spent,left),count in state.items():
            for take in (0,1):
                if spent+take<=budget:
                    key = (spent+take,take)
                    future[key] = max(future[key],count+int(joins and (left or take)))
        state,prev = future,t
    return max(state.values())


def summarize(rows):
    n,missing,e,strict,closed = map(sum,zip(*rows))
    return len(rows),n,missing,e,strict,closed,round(closed/e,6) if e else None


calendar = load("days.csv",DAYS)
by_date = defaultdict(list)
for row in load("times.csv",TIMES):
    by_date[row["time"][:10]].append(row)
blocks,previous = {},None
for r in sorted(calendar,key=lambda r:r["day"]):
    day = date.fromisoformat(r["day"])
    if previous is None or (day-previous).days>1:
        first = day.isoformat()
    blocks[r["day"]] = first
    previous = day
assert set(by_date)<=set(blocks)
data,excluded,flagged = {},Counter(),{}
for r in calendar:
    d = r["day"]
    z = by_date[d]
    if not z:
        excluded["no matches"] += 1
        continue
    if d[:4] in ("1992","2013","2014") or d in COARSE:
        excluded["excluded year or coarse date"] += 1
        continue
    if int(r["doubled"]) or any(x["gaps"]=="doubled" for x in z):
        excluded["doubled"] += 1
        continue
    if any(x["step_s"]!="1" for x in z):
        excluded["resolution"] += 1
        continue
    missed = int(r["ours"])-len(z)
    assert len(z)==int(r["matched"]) and missed>=0
    # Compute the missing budget from the original coverage table.
    # A disputed stamp is excluded, not an additional unplaced row.
    if any(x["note"] for x in z):
        flagged[d] = sum(bool(x["note"]) for x in z)
        z = [x for x in z if not x["note"]]
    counts = Counter((datetime.fromisoformat(x["time"])-datetime.fromisoformat(d)).seconds
                     for x in z)
    edges = [(a,b) for a,b in pairwise(sorted(counts)) if counts[a]==counts[b]==1 and 2<=b-a<=9]
    damaged = loss(edges,missed)
    assert damaged==dynamic(edges,missed)
    m = len(edges)
    data[d] = (len(z),missed,m,max(0,m-missed),m-damaged)
    print(d,"block",blocks[d],"rows, missing, links, strict and closed survivors",*data[d])
print("calendar",len(calendar),"excluded",dict(excluded))
print("days, rows, missing, links, strict survivors, closed survivors, closed share")
print("excluded flagged rows",flagged)
print("all",summarize(list(data.values())))
print("incomplete",summarize([v for v in data.values() if v[1]]))
for key in (lambda d:d[:4], lambda d:blocks[d]):
    for group in sorted({key(d) for d in data}):
        print("omit",group,summarize([v for d,v in data.items() if key(d)!=group]))
# A more conservative screen drops a whole day if any note occurs.
clean = {d:v for d,v in data.items() if d not in flagged}
print("omit every flagged day",summarize(list(clean.values())))
print("remaining incomplete",summarize([v for v in clean.values() if v[1]]))
for y in sorted({d[:4] for d in clean}):
    print("strict omit",y,summarize([v for d,v in clean.items() if d[:4]!=y]))
