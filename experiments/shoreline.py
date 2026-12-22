"""S02. Match historical site pairs by survey date and sample size."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
from statistics import fmean, median

import numpy as np


def load(path):
    if sha256(path.read_bytes()).hexdigest()!="96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
        raise ValueError("expected S02 v2")
    counts, groups, keys = Counter(), defaultdict(list), set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            counts["source"] += 1
            try:
                day = date.fromisoformat(r["date"])
            except ValueError:
                counts["missing date"] += 1
                continue
            key = day,r["grpvar"],r["coda_number"]
            if key in keys:
                raise ValueError("duplicate key")
            keys.add(key)
            if any(r[k] in ("","#N/A") for k in ("loc","clan_name","latitude","longitude")):
                counts["missing fields"] += 1
                continue
            g,h = [float(r[k] or "0") for k in ("ICI1","ICI2")]
            if int(r["nclicks"])<3 or min(g,h)<=0:
                counts["short"] += 1
                continue
            groups[r["loc"],r["clan_name"],day.year,day].append(
                (float(r["latitude"]),float(r["longitude"]),np.log(h/g)))
    units = defaultdict(dict)
    for (a,c,y,d),v in groups.items():
        if len(v)<5:
            counts["small cells"] += 1
            counts["small-cell rows"] += len(v)
            continue
        units[a,c,y][d] = (*map(median,zip(*v)),len(v))
        counts["eligible cells"] += 1
        counts["eligible rows"] += len(v)
    print("filters",dict(counts))
    return units


def km(x,y):
    p,q = radians(x[0]),radians(y[0])
    h = sin((p-q)/2)**2+cos(p)*cos(q)*sin(radians(x[1]-y[1])/2)**2
    return 12742*asin(sqrt(h))


def prepare(groups):
    screen, records = [], []
    counts = Counter()
    for (a,c,y),cell in sorted(groups.items()):
        dates = sorted(cell)
        for i,d in enumerate(dates):
            if i<2:
                counts["fewer than two donors"] += 1
                continue
            prior = dates[:i]
            dist = {u:km(cell[d],cell[u]) for u in prior}
            lo,hi = min(dist.values()),max(dist.values())
            if hi-lo<1e-8:
                counts["tied distances"] += 1
                continue

            def error(u):
                return abs(cell[d][2]-cell[u][2])

            def extremes(x):
                return fmean(error(u) for u in prior if abs(dist[u]-x)<1e-8)

            screen.append((a,d,hi-lo,extremes(lo),extremes(hi),error(prior[-1])))
            # Rank using dates, distance contrast and donor sizes only.
            choices = []
            for t,u in combinations(prior,2):
                diff = abs(dist[u]-dist[t])
                if diff<10:
                    continue
                counts["pair distance"] += 1
                lag = (u-t).days
                if lag>3:
                    continue
                counts["pair date"] += 1
                ns = cell[t][-1],cell[u][-1]
                if max(ns)>2*min(ns):
                    continue
                counts["pair size"] += 1
                choices.append((-diff,lag,t,u))
            if not choices:
                counts["no matched donors"] += 1
                continue
            _,_,t,u = min(choices)
            near,far = sorted((t,u),key=dist.get)
            all_previous = median(cell[m][2] for m in prior)
            records.append((d,a,c,near,far,cell[d][-1],cell[near][-1],cell[far][-1],
                            error(near),error(far),error(u),abs(cell[d][2]-all_previous)))
    print("abstentions and qualifying historical pairs",dict(counts))
    for mode in ("screen","10 km","nonGAL"):
        subset = [row[3:] for row in screen if (mode!="nonGAL" or row[0]!="GAL")
                  and (mode!="10 km" or row[2]>=10)]
        print(mode,len(subset),"near far recent",np.mean(subset,axis=0))
    # Post hoc decomposition. Restrict the original comparison to
    # retained targets while leaving its unrestricted donors unchanged.
    retained = {(v[0],v[1]) for v in records}
    shared = [r[3:] for r in screen if (r[1],r[0]) in retained]
    if shared:
        print("post hoc original donors on retained dates",len(shared),np.mean(shared,axis=0))
    return sorted(records)


def report(rows,name):
    groups = defaultdict(list)
    for row in rows:
        d,a,c = row[:3]
        key = (a,c,d.year) if name=="by group" else d
        groups[key].append(row[-4:])
    if not groups:
        print(name,"no support")
        return
    keys = sorted(groups)
    scores = np.array([np.mean(groups[k],axis=0) for k in keys])
    near,far,recent,pool = scores.mean(axis=0)
    gains = scores[:,1]-scores[:,0]
    print(name,"units",len(scores),"near far recent all",near,far,recent,pool,
          "gain %",100*(1-near/far),"wins",sum(gains>1e-12),"ties",sum(abs(gains)<=1e-12))
    if name!="primary":
        return
    examples = [(r[-3]-r[-4],r) for r in rows]
    print("worst best",min(examples),max(examples))
    years = sorted({d.year for d in keys})
    sums,sizes = [],[]
    for year in years:
        selected = np.array([d.year==year for d in keys])
        print("year",year,selected.sum(),"errors",scores[selected].mean(axis=0),
              "omit gain",gains[~selected].mean() if len(years)>1 else "na")
        sums.append(gains[selected].sum())
        sizes.append(selected.sum())
    draws = np.random.default_rng(35788).integers(len(years),size=(10000,len(years)))
    samples = np.array(sums)[draws].sum(axis=1)/np.array(sizes)[draws].sum(axis=1)
    print("95% by year",np.quantile(samples,[.025,.975]))
    for d,v in zip(keys,scores):
        print(d,*np.round(v,6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("--details",type=Path,required=True)
    args = parser.parse_args()
    cases = prepare(load(args.source))
    with args.details.open("x",newline="") as f:
        writer = csv.writer(f,delimiter="\t")
        writer.writerow("date area clan near far n countnear countfar errnear errfar recent all".split())
        writer.writerows(cases)
    report(cases,"primary")
    report([r for r in cases if r[3]<r[4]],"older-near")
    report([r for r in cases if r[1]!="GAL"],"nonGAL")
    report(cases,"by group")


if __name__=="__main__":
    main()
