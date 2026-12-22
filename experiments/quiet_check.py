"""Independent annotation join and optimal matching of WAV-only proposals.

Run with python -B -s quiet_check.py remote detect-a.csv detect-b.csv.
Requires xlrd for the first worksheet. Times are in integer nanoseconds.
"""
import argparse
import csv
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from statistics import mean

import xlrd

NS = 10**9
MS = NS//1000


@dataclass(frozen=True)
class Call:
    ticks: tuple
    db: float
    hits: int

    @property
    def missing(self):
        return int(self.hits == 0)


def read_candidates(root,csv_path):
    recorded = {p.stem:[] for p in root.glob("CETI*.xls")}
    assert len(recorded)==33
    with csv_path.open(encoding="utf-8-sig", newline="") as fp:
        for row in csv.DictReader(fp):
            recorded[row["rec"]].append(row)
    for name, rows in sorted(recorded.items()):
        sheet = xlrd.open_workbook(str(root/(name+".xls"))).sheet_by_index(0)
        marks = {round(NS*c.value) for cells in sheet.get_rows() for c in cells
                 if c.ctype==xlrd.XL_CELL_NUMBER and c.value>0}
        calls = []
        for row in rows:
            ticks = tuple(round(NS*float(t)) for t in row["times"].split())
            assert all(x<y for x,y in zip(ticks,ticks[1:]))
            hits = sum(any(abs(t-m)<=MS for m in marks) for t in ticks)
            calls.append(Call(ticks,float(row["db"]),hits))
        yield name,calls


def categories(calls):
    groups = defaultdict(list)
    for a in calls:
        others = [b for b in calls if a is not b and a.ticks[0]<b.ticks[-1]
                  and b.ticks[0]<a.ticks[-1]]
        if not others:
            category = "solo"
        elif max(b.db for b in others)-a.db>=6:
            category = "under"
        else:
            category = "other"
        groups[category].append(a)
    return groups


def match(left,right):
    """Min-cost maximum bipartite matching by cheapest augmenting paths."""
    price = {}
    for i,a in enumerate(left):
        for j,b in enumerate(right):
            level = abs(a.db-b.db)
            count = abs(len(a.ticks)-len(b.ticks))
            ratio = (a.ticks[-1]-a.ticks[0])/(b.ticks[-1]-b.ticks[0])
            if level<=4 and count<=1 and .5<=ratio<=2:
                proximity = min(1,abs(a.ticks[0]-b.ticks[0])/(30*NS))
                price[i,~j] = level/4+count+abs(math.log(ratio))+proximity
    selected = set()
    while True:
        busy = {k for edge in selected for k in edge}
        d = {i:0 for i in range(len(left)) if i not in busy}
        prev = {}
        for _ in range(len(left)+len(right)):
            changed = False
            for (u,v),w in price.items():
                if (u,v) in selected:
                    u,v,w = v,u,-w
                if u in d and d[u]+w+1e-12<d.get(v,math.inf):
                    d[v],prev[v] = d[u]+w,u
                    changed = True
            if not changed:
                break
        end = min((v for v in d if v<0 and v not in busy),key=d.get,default=None)
        if end is None:
            return [(left[i],right[~j]) for i,j in sorted(selected)]
        old_size = len(selected)
        while end in prev:
            u = prev[end]
            if end<0:
                selected.add((u,end))
            else:
                selected.remove((end,u))
            end = u
        assert len(selected)==old_size+1 and len({v for e in selected for v in e})==2*len(selected)


def summary(groups):
    if not groups:
        print("No matched opportunities")
        return
    n, exposed, solo, only_e, only_s = map(sum,zip(*groups.values()))
    delta = [Fraction(e-s,k) for k,e,s,_,_ in groups.values()]
    target = sum(delta)
    totals = Counter({0:1})
    for v in delta:
        next_counts = Counter()
        for z,times in totals.items():
            next_counts[z+v]+=times
            next_counts[z-v]+=times
        totals = next_counts
    upper = sum(t for x,t in totals.items() if x>=target)/sum(totals.values())
    loo = [float((target-v)/(len(delta)-1)) for v in delta] if len(delta)>1 else [math.nan]
    print(f"files={len(groups)} n={n} E={exposed} ({exposed/n:.5f}) S={solo} ({solo/n:.5f})"
          f" Eonly={only_e} Sonly={only_s} E-S={(exposed-solo)/n:.5f}"
          f" file-E={mean(e/k for k,e,_,_,_ in groups.values()):.6f}"
          f" file-S={mean(s/k for k,_,s,_,_ in groups.values()):.6f}"
          f" file-mean={float(mean(delta)):.6f} upper={upper:.6f}"
          f" LOO=[{min(loo):.6f},{max(loo):.6f}]"
          f" +/-/0={sum(v>0 for v in delta)}/{sum(v<0 for v in delta)}/{sum(v==0 for v in delta)}")


def recount(root,path):
    print(path.name)
    raw = Counter()
    pairs = {}
    print("file N under solo matched missing-under missing-solo only-under only-solo")
    for name,calls in read_candidates(root,path):
        g = categories(calls)
        for cat,items in g.items():
            raw[cat]+=len(items)
            raw[cat+"_missing"]+=sum(i.missing for i in items)
            raw[cat+"_full"]+=sum(i.hits==len(i.ticks) for i in items)
        paired = match(g["under"],g["solo"])
        stats = (len(paired),sum(a.missing for a,b in paired),sum(b.missing for a,b in paired),
                 sum(a.missing>b.missing for a,b in paired),sum(b.missing>a.missing for a,b in paired))
        if paired:
            pairs[name] = stats
        print(name,len(calls),len(g["under"]),len(g["solo"]),*stats)
    print(raw)
    summary(pairs)
    print("Without motivating files")
    summary({k:v for k,v in pairs.items() if k not in {"CETI22-027","CETI23-223"}})


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("remote",type=Path)
    parser.add_argument("candidate_tables",type=Path,nargs="+")
    options = parser.parse_args()
    for path in options.candidate_tables:
        recount(options.remote,path)
