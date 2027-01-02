"""Exact fixed-margin comparison on published slow-click tables."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import comb
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
SEASONS = (2022, 2023, 2024)
sums = dict(line.split()[::-1] for line in (HERE/"inputs.sha256").read_text().splitlines())


def read(year, label):
    path = f"experiments/slow-listeners/{year}-{label}.csv"
    raw = (HERE.parents[1]/path).read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != sums[path]:
        raise ValueError(path)
    return list(csv.DictReader(raw.decode().splitlines()))


def select(mode):
    rows = []
    for year in SEASONS:
        files = read(year,"recordings")
        bouts = defaultdict(list)
        for r in read(year,"bouts"):
            bouts[r["recording"]].append(r)
        assert len({r["recording"] for r in files}) == len(files)
        assert set(bouts) <= {r["recording"] for r in files}
        audit = Counter()
        for f in files:
            name = f["recording"]
            group = bouts[name]
            if len(group) != 2:
                audit[min(len(group),3)] += 1
                continue
            a,b = sorted(group,key=lambda r:D(r["begin"]))
            sep = abs(D(a["bearing"])-D(b["bearing"]))
            if min(sep,360-sep)<=15:
                audit["bearing"] += 1
                continue
            t,u = D(a["begin"]),D(b["begin"])
            x,y = D(a["end"])-t,D(b["end"])-u
            lag = u-t
            end = max(t+x,u+y) if mode=="actual" else u+max(x,y)
            if t<10:
                audit["start"] += 1
            elif lag<=8:
                audit["lag"] += 1
            elif end+(0 if mode=="zero" else 10)>D(f["seconds"]):
                audit["end"] += 1
            elif x==y or 2*lag==x+y:
                audit["tie"] += 1
            else:
                stamp = datetime.strptime(name.split(".")[1],"%Y%m%dT%H%M%SZ")
                week = stamp.date()-timedelta(days=stamp.weekday())
                rows.append((stamp,name,year,week,lag,x,y))
                audit["kept"] += 1
        print(mode,year,len(files),dict(audit))
    first = {}
    for row in sorted(rows):
        first.setdefault(row[3],row)
    return sorted(rows),list(first.values())


def margins(rows):
    for year in SEASONS:
        pairs = [(2*g<x+y,x<y) for _,_,s,_,g,x,y in rows if s==year]
        yield (len(pairs),sum(a for a,b in pairs),sum(b for a,b in pairs),
               sum(a and b for a,b in pairs))


def distribution(n,a,b,k):
    return {j:comb(a,j)*comb(n-a,b-j) for j in range(max(0,a+b-n),min(a,b)+1)}


def test(rows, full=False):
    cells = list(margins(rows))
    options = [distribution(*m) for m in cells]
    observed = [m[3] for m in cells]
    expected = [F(a*b,n) if n else F(0) for n,a,b,k in cells]
    offset = sum(n-a-b for n,a,b,k in cells)
    outcomes = Counter()
    passes = Counter()
    for js in product(*options):
        weight = 1
        for counts,j in zip(options,js):
            weight *= counts[j]
        outcomes[sum(js)] += weight
        if all(sum(js)-j > sum(expected)-e for j,e in zip(js,expected)):
            passes[sum(js)] += weight
    tail = {k:F(sum(v for j,v in outcomes.items() if j>=k),sum(outcomes.values()))
            for k in outcomes}
    gap = 2*(sum(observed)-sum(expected))
    if full:
        print("n,short preferred,short first,both",cells)
        print("minimum tail",float(min(tail.values())))
        for odds in (1,4):
            numerator = sum(v*odds**k for k,v in passes.items() if tail[k]<=F(1,20))
            print("pass probability",odds,float(F(numerator,sum(v*odds**k for k,v in outcomes.items()))))
    return (len(rows),offset+2*sum(observed),round(float(offset+2*sum(expected)),5),
            round(float(tail[sum(observed)]),6),round(float(gap),5))


if __name__=="__main__":
    all_rows,rows = select("primary")
    print("primary",test(rows,True),"all files",test(all_rows))
    for mode in ("zero","actual"):
        extra,first = select(mode)
        print(mode,len(extra),len(set(extra)-set(all_rows)),test(first))
    for season in SEASONS:
        print("omit",season,test([r for r in rows if r[2]!=season]))
    omitted = [test([q for q in rows if q!=r]) for r in rows]
    print("delete week ranges",[(min(z),max(z)) for z in zip(*omitted)])
    for index in (5,6):
        differences = [row[index]-row[4] for row in rows]
        print("actual" if index==5 else "swap","median distance",median(map(abs,differences)),
              "overlap,touch",sum(v>0 for v in differences),differences.count(0))
    print("recording,week,lag,first,second,actual_distance,swapped_distance")
    for _,name,s,week,g,x,y in rows:
        print(name,week,g,x,y,abs(x-g),abs(y-g),sep=",")
