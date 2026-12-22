"""Recount H2 included contrasts and spectral changes directly from the CSVs.

Reuse the selector's locators and nuisance covariates. Independently
check consecutive wearer rows, endpoints, fold arithmetic and claims
on the other tags. The cross-tag check is diagnostic only.
"""
import argparse
import csv
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from math import log
from pathlib import Path
from statistics import median

import numpy as np


def audit(rows, folder, calls_name):
    with (folder/calls_name).open(newline="") as src:
        labels = {n:r for n,r in enumerate(csv.DictReader(src),2)}
    with (folder/"clickspec.csv").open(newline="") as src:
        reader = csv.reader(src)
        hz = [Decimal(x) for x in next(reader)[2:]]
        spectrum = {(k,int(i)):max((Decimal(v), -f) for f,v in zip(hz,p)
                                    if 1000 <= f < 10000)[1]*-1
                    for k,i,*p in reader}

    def time(row):
        return Decimal(row["TsTo"])

    def span(row):
        return Decimal(row["ICI1"])+Decimal(row["ICI2"])

    def length(row):
        return int(float(row["nClicks"]))

    def peak(row,i):
        return spectrum[row["codaNUM2018"],i]

    def values(record):
        prev,a,b = (labels[i] for i in record["lines"])
        assert prev["Tag"] == a["Tag"] == b["Tag"]
        assert prev["REC"] == a["REC"] == b["REC"]
        assert prev["Focal"] == b["Focal"] == "1.0" and a["Focal"] == "0.0"
        assert not any(r["Tag"]==b["Tag"] and r["REC"]==b["REC"] and
                       r["Focal"]=="1.0" and time(prev)<time(r)<time(b)
                       for r in labels.values())
        assert 0 < time(b)-time(a)-span(a) <= 10
        x = abs(log(float(span(a)/span(prev))))
        y = abs(log(float(peak(b,1)/peak(prev,length(prev)))))
        assert abs(x-abs(record["a"]-record["b"])) < 1e-8
        assert abs(y-record["y"]) < 1e-12
        return x, y

    check = np.array([values(r) for r in rows])
    assert len({r["lines"][2] for r in rows}) == len(rows)
    print("verified endpoints, unique returns", len(check))

    # A separate ridge calculation. Solve the augmented least-squares system.
    tags = np.array([r["tag"] for r in rows])
    context = np.array([r["context"] for r in rows])
    for omit in ["none",*sorted(set(tags))]:
        scores = []
        for x in (context, np.c_[context,check[:,0]]):
            loss = []
            for t in sorted(set(tags)-{omit}):
                tr = (tags!=omit)&(tags!=t)
                z = x-x[tr].mean(axis=0)
                z /= np.where(x[tr].std(axis=0)>1e-10,x[tr].std(axis=0),1)
                m = np.c_[np.ones(len(z)),z]
                penalty = np.c_[np.zeros(x.shape[1]),np.sqrt(10)*np.eye(x.shape[1])]
                beta = np.linalg.lstsq(np.vstack([m[tr],penalty]),
                                       np.r_[check[tr,1],np.zeros(x.shape[1])],
                                       rcond=None)[0]
                loss.append(np.mean((np.maximum(m[tags==t]@beta,0)-check[tags==t,1])**2))
            scores.append(np.mean(loss))
        print("recount",omit,*[round(s,8) for s in scores])

    # Like #132, use the densest two-second offset band of all full
    # timing matches on the date and require one-to-one focal partners.
    table = defaultdict(list)
    for n,r in labels.items():
        tag = r["Tag"][2:]
        if tag[:3] not in {t[:3] for t in tags} or not 3 <= length(r) <= 41:
            continue
        gaps = [float(r[f"ICI{i}"] or 0) for i in range(1,length(r))]
        if min(gaps)>0:
            table[tag].append((n,float(time(r)),gaps,r["Focal"]=="1.0"))
    cues = {r["lines"][1] for r in rows}
    for t in sorted(set(tags)):
        for k in sorted(table):
            if k[:3]!=t[:3] or t==k:
                continue
            matches = sorted((s-z,i,j,f) for i,z,g,_ in table[t]
                             for j,s,h,f in table[k] if len(g)==len(h)
                             and max(abs(a-b) for a,b in zip(g,h))<=.002000001)
            offsets = [a for a,*_ in matches]
            band = max((offsets[i:bisect_right(offsets,v+2)] for i,v in enumerate(offsets)),
                       key=len,default=[])
            if len(band)<5:
                print("no band",t,k,len(band))
                continue
            for shift in (0,30):
                near = [a for a in matches if abs(a[0]-median(band)-shift)<=1]
                ni,nj = (Counter(r[m] for r in near) for m in (1,2))
                links = [(i,j) for _,i,j,f in near if f and i in cues and ni[i]==nj[j]==1]
                print("cross-tag",t,k,shift,len(band),len(links),links)


if __name__ == "__main__":
    # Use run_path so python -I cannot import unreviewed nearby modules.
    import runpy
    source = runpy.run_path(str(Path(__file__).with_name("spectrum.py")))
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder",type=Path)
    cli.add_argument("sensor",type=Path)
    args = cli.parse_args()
    audit(source["select"](args.folder,args.sensor),args.folder,source["CALLS"])
