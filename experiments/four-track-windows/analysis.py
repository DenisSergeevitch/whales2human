import csv
from collections import defaultdict
from fractions import Fraction as F

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


rows = read("true-gap/layout.csv",
    "0881e0e465e2edc797cf182e8079eaedbe5868f8153584f55a4b8bc17084f36b")

tracks=defaultdict(lambda:defaultdict(set))
for r in csv.DictReader(rows):
    g=tracks[r["day"],r["track"]][r["kind"]]
    assert int(r["minute"]) not in g
    g.add(int(r["minute"]))


def triples(s):
    check = {m for m in s if m+1 in s and m+2 in s}
    ans = s & {m-1 for m in s} & {m-2 for m in s}
    assert ans==check
    return ans


def pack(starts):
    issued=[]
    dp=[0]
    for m in sorted(starts):
        if not issued or issued[-1]+3<=m:
            issued.append(m)
        dp.append(max(dp[-1],1+dp[sum(t<=m-3 for t in starts)]))
    assert dp[-1]==len(issued)
    return len(issued)


def total(g):
    mov=g["side"] & g["depth"] & g["rate"]
    pace=g["pace"]
    common=mov & pace
    p,c=triples(pace),triples(common)
    allm=set.union(*g.values())
    lo=min(allm)
    width=max(allm)-lo+1
    expected=F(0)
    for offset in range(width):
        shifted={lo+(m-lo+offset)%width for m in pace}
        expected+=F(len(triples(mov & shifted)),width)
    return (len(pace),len(common),len(p),len(c),pack(c),int(bool(p)),
            int(bool(c)),expected)


stats=defaultdict(list)
for (day,track),g in tracks.items():
    stats[day].append(total(g))
print("listed rows",len(rows)-1,"tracks",len(tracks))
print("day pace joint pace_triples joint_triples packed pace_tracks joint_tracks rotated")
daily=[]
for day,values in sorted(stats.items()):
    v=list(map(sum,zip(*values)))
    daily.append(v)
    print(day,*v[:-1],round(float(v[-1]),4))
full=list(map(sum,zip(*daily)))
print("all",*full[:-1],round(float(full[-1]),4))
print("days with triples pace, joint",*[sum(r[j]>0 for r in daily) for j in [2,3]])
if full[2]:
    shares=[(full[3]-r[3])/(full[2]-r[2]) for r in daily if full[2]>r[2]]
    print("overall, omit date",full[3]/full[2],min(shares),max(shares))
