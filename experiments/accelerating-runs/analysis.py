import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

CAT = Path(__file__).resolve().parents[1] / "coda-catalogue"
PIN = {
    "codas-gulf": "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "codas-pacific": "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944",
    "left-out-gulf": "525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41",
    "left-out-pacific": "26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3",
}


def catalogue(sea, include_left=False):
    rows, days = [], set()
    for name in (["codas", "left-out"] if include_left else ["codas"]):
        key = f"{name}-{sea}"
        raw = (CAT / f"{key}.csv").read_bytes()
        if sha256(raw).hexdigest() != PIN[key]:
            raise ValueError(key)
        for r in csv.DictReader(raw.decode().splitlines()):
            r["date"] = date.fromisoformat(r["recording"][:8])
            r["day"] = date.fromisoformat(r["utc"][:10]) if r["utc"] else r["date"]
            days.update([r["date"], r["day"]])
            r["n"] = int(r["nClicks"])
            r["g"] = tuple(int(Decimal(r[f"ICI{i}"]) * 10000) for i in range(1, r["n"]))
            rows.append(r)
    group, end = {}, {}
    last = None
    for d in sorted(days):
        if last is None or (d - last).days > 1:
            first = d.isoformat()
        group[d] = first
        end[first] = d.isoformat()
        last = d
    good = []
    for r in rows:
        if "s9" in r["recorder"].lower() and sea == "gulf" and r["date"] >= date(2020, 4, 2):
            continue
        if min(r["g"]) > 0:
            r["block"] = group[r["date"]]
            good.append(r)
    print(sea, "input", len(rows), "removed for faults or invalid gaps", len(rows)-len(good))
    print("calendar blocks (start through end)", " ".join(f"{k}/{v}" for k,v in end.items()))
    return good


from fractions import Fraction
from itertools import pairwise
from math import log,exp


def speeds(g):
    k = g.index(min(g))
    yes = (k>=2 and 10*g[0]>17*g[k] and 5*g[-1]<8*g[k] and g[k]<1000
           and all(log(y)-log(x)<.05 for x,y in pairwise(g[:k+1])))
    assert yes == (k>=2 and g[0]/g[k]>1.7 and g[-1]/g[k]<1.6 and g[k]<1000
                   and all(y<x*exp(.05) for x,y in pairwise(g[:k+1])))
    return int(yes)


def rearranged(labels,size):
    p = []
    within = 0
    for j in range(0,len(labels),size):
        chunk = labels[j:j+size]
        n,a = len(chunk),sum(chunk)
        p.append(Fraction(a,n))
        count = sum(x!=y for x in chunk for y in chunk)
        assert count == 2*a*(n-a)
        within += Fraction(count,n)
    return within + sum(a*(1-b)+b*(1-a) for a,b in pairwise(p))


rows = catalogue("gulf")
files = defaultdict(list)
for row in rows:
    if row["n"]==6:
        files[row["block"],row["recorder"],row["recording"]].append(
            (Decimal(row["start_s"]),row["coda"],speeds(row["g"])))
blocks = defaultdict(list)
for (d,_,_),group in files.items():
    labels = [x for _,_,x in sorted(group)]
    n = len(labels)
    switches = sum(i!=j for i,j in pairwise(labels))
    blocks[d].append((n,sum(labels),switches,rearranged(labels,n),rearranged(labels,10)))


def summarize(z):
    n,h,obs,exp,local = map(sum,zip(*z))
    def saving(val):
        return round(float(100*(1-obs/val)),5) if val else None
    return (n,h,obs,round(float(exp),4),round(float(local),4),saving(exp),saving(local))


all_files = [z for group in blocks.values() for z in group]
print("excluded by length",len(rows)-sum(r[0] for r in all_files))
print("files with both labels",sum(0<h<n for n,h,*_ in all_files),"of",len(files))
print("rows, hits, switches, expected file, expected local, reductions (%)")
print("all",summarize(all_files))
for d,part in sorted(blocks.items()):
    other = [z for k,g in blocks.items() if k!=d for z in g]
    print(d,summarize(part),"omitted reductions",summarize(other)[-2:])
