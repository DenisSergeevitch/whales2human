"""Same-site tempo similarity at equal spacing in valid-date catalogue rows."""
from itertools import combinations
from math import comb
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import argparse
import csv
import math

import numpy as np


def require(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)


def read(path):
    require(path, "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf")
    keys = set()
    calls = []
    counts = Counter()
    with path.open(encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            counts["all"] += 1
            try:
                d = date.fromisoformat(r["date"])
            except ValueError:
                counts["date"] += 1
                continue
            key = (d, r["grpvar"], r["coda_number"])
            if key in keys:
                raise ValueError((path.name, line))
            keys.add(key)
            n = min(30, int(r["nclicks"])-1)
            size = 0
            for j in range(1, n+1):
                v = float(r[f"ICI{j}"] or "0")
                if not math.isfinite(v) or v <= 0:
                    break
                size += 1
            calls.append((d, size, r))
    print("source",dict(counts))
    return calls



def site_km(a,b):
    p,q = np.radians(a)
    w,z = np.radians(b)
    h = np.sin((p-w)/2)**2+np.cos(p)*np.cos(w)*np.sin((q-z)/2)**2
    return 12742*np.arcsin(np.sqrt(h))


def outside(labels):
    return all(area not in ("GAL", "", "#N/A") for area in labels)


def footprint(local):
    rng = np.random.default_rng(3502)
    reports = [defaultdict(list) for _ in range(3)]
    sites = mixed_sites = mixed_cells = 0
    for (d,c,t,length),cells in sorted(local.items()):
        usable = {a:rows for a,rows in cells.items() if len(rows)>=2}
        if len(usable)<2:
            continue
        ids = {}
        values = []
        for p,records in usable.items():
            ids[p] = np.arange(len(values),len(values)+len(records))
            values.extend(z for z,a in records)
        # The permutation pool includes every usable site, even for a
        # two-site score. Verify GAL membership on that entire pool.
        labels = [{area for _,area in records} for records in usable.values()]
        areas = set.union(*labels)
        sites += len(labels)
        mixed_sites += sum(len(a)>1 for a in labels)
        mixed_cells += len(areas)>1
        if areas & {"", "#N/A"} or ("GAL" in areas and len(areas)>1):
            raise ValueError("Unknown or mixed GAL status in permutation pool")
        non_gal = outside(areas)
        m = np.asarray(values)
        z = np.vstack((m,rng.permuted(np.tile(m,(999,1)),axis=1)))
        def difference(i,j):
            # Sorted empirical CDF integral avoids storing all pairwise distances.
            x = np.sort(z[:,i],axis=1)
            y = np.sort(z[:,j],axis=1)
            def internal(v):
                n = v.shape[1]
                return (v*(2*np.arange(n)+1-n)).sum(axis=1)
            a,b = internal(x),internal(y)
            total = internal(np.sort(np.column_stack((x,y)),axis=1))
            between = (total-a-b)/(len(i)*len(j))
            within = .5*(a/comb(len(i),2)+b/comb(len(j),2))
            return between-within
        scores = [(site_km(a,b),difference(ids[a],ids[b])) for a,b in combinations(usable,2)]
        for k in range(3):
            use = [value for km,value in scores if (k!=1 or non_gal) and (k!=2 or km>=5)]
            if use:
                reports[k][d].append(np.mean(use,axis=0))
    print("loc audit: sites, mixed-label sites, mixed-label cells",
          sites, mixed_sites, mixed_cells, "unknown or mixed GAL status", 0)
    for name,group in zip(["all","nonGAL","5 km"],reports):
        print("footprint",name,"units days",sum(map(len,group.values())),len(group))
        if group:
            days = np.array([np.mean(v,axis=0) for v in group.values()])
            v = days.mean(axis=0)
            print("difference",v[0],"as good of 999",sum(v[1:]>=v[0]-1e-12))
            if len(days)>1:
                omit = (days[:,0].sum()-days[:,0])/(len(days)-1)
                print("omit",omit.min(),omit.max())



def extract(path):
    local = defaultdict(lambda:defaultdict(list))
    fixed = defaultdict(lambda:defaultdict(dict))
    identifiers = defaultdict(dict)
    stats = Counter()
    for i,(d,n,r) in enumerate(read(path),1):
        if n<2:
            stats["short"] += 1
            continue
        if any(r[key] in ("","#N/A") for key in ("latitude","longitude","clan_name","coda_type")):
            stats["fields"] += 1
            continue
        group = d,r["clan_name"],r["coda_type"],int(r["nclicks"])
        site = float(r["latitude"]),float(r["longitude"])
        y = np.log((float(r["ICI1"])+float(r["ICI2"]))/2)
        local[group][site].append((y,r["loc"]))
        fixed[group+(r["grpvar"],)][site][i] = (y,r["loc"])
        identifiers[group][i] = r["grpvar"]
        stats["eligible"] += 1
    print("filters",dict(stats))
    single_key = 0
    # Count original cells whose retained positions all have one grpvar.
    initial = defaultdict(set)
    for group,cells in fixed.items():
        for site,members in cells.items():
            if len(local[group[:-1]][site])>=2:
                initial[group[:-1]].update(identifiers[group[:-1]][i] for i in members)
    for group,ids in initial.items():
        if sum(len(rows)>=2 for rows in local[group].values())>=2 and len(ids)==1:
            single_key += 1
    print("single key among original cells",single_key)
    footprint(local)
    return fixed


def triples(fixed):
    counts = Counter()
    samples = []
    for cell,sites in sorted(fixed.items()):
        rows = {i:(p,v[0],v[1]) for p,values in sites.items() if len(values)>=2 for i,v in values.items()}
        if sum(len(v)>=2 for v in sites.values())<2:
            continue
        counts["cells"] += 1
        counts["central candidates"] += len(rows)
        for i,(site,value,area) in sorted(rows.items()):
            sep = []
            for k in range(1,min(i-min(rows),max(rows)-i)+1):
                if i-k in rows and i+k in rows and ((rows[i-k][0]==site) != (rows[i+k][0]==site)):
                    sep.append(k)
            if not sep:
                continue
            counts["options"] += len(sep)
            k = min(sep)
            same,other = (i-k,i+k) if rows[i-k][0]==site else (i+k,i-k)
            err = [abs(value-rows[v][1]) for v in (same,other)]
            labels = (area,rows[same][2],rows[other][2])
            samples.append((i,same,other,cell,labels,*err))
    print("matching",dict(counts))
    return sorted(samples)


def report(samples,title):
    cells = defaultdict(list)
    for i,j,k,cell,area,x,y in samples:
        cells[cell].append((x,y))
    days = defaultdict(list)
    for cell,v in cells.items():
        days[cell[0]].append(np.mean(v,axis=0))
    print(title,"centers cells dates",len(samples),len(cells),len(days))
    if not days:
        return
    dates = sorted(days)
    losses = np.asarray([np.mean(days[d],axis=0) for d in dates])
    diff = losses[:,1]-losses[:,0]
    print("same other gain wins",*losses.mean(axis=0),diff.mean(),sum(diff>1e-12))
    if title!="primary":
        return
    cases = [(y-x,i,j,k,cell[0],x,y) for i,j,k,cell,a,x,y in samples]
    print("worst best",min(cases),max(cases))
    rng = np.random.default_rng(35797)
    sims = rng.choice(diff,size=(10000,len(diff))).mean(axis=1)
    omit = (sum(diff)-diff)/(len(diff)-1)
    print("95%",np.quantile(sims,[.025,.975]),"omit",min(omit),max(omit))
    # Additional sensitivity to repeated dates from the same campaign.
    years = sorted({d.year for d in dates})
    values = [[v for d,v in zip(dates,diff) if d.year==y] for y in years]
    draws = np.random.default_rng(35798).integers(len(years),size=(10000,len(years)))
    block = np.array(list(map(sum,values)))[draws].sum(axis=1)/np.array(list(map(len,values)))[draws].sum(axis=1)
    print("post hoc whole years",len(years),"95%",np.quantile(block,[.025,.975]))
    for d,loss,deleted in zip(dates,losses,omit):
        print(d,*np.round(loss,6),round(deleted,6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("--details",type=Path,required=True)
    args = parser.parse_args()
    rows = triples(extract(args.source))
    with args.details.open("x",newline="") as f:
        out = csv.writer(f,delimiter="\t")
        out.writerow("index same other date error_same error_other".split())
        for i,j,k,cell,area,x,y in rows:
            out.writerow([i,j,k,cell[0],x,y])
    report(rows,"primary")
    selected,seen = [],set()
    for v in rows:
        if seen.isdisjoint(v[:3]):
            selected.append(v)
            seen.update(v[:3])
    report(selected,"disjoint")
    # Keep the original catalogue indices and chosen neighbors. No rematching.
    old = {v[0] for v in rows if v[4][0]!="GAL"}
    strict = [v for v in rows if outside(v[4])]
    print("loc audit: mixed triples, unknown triples, changed centers",
          sum(len(set(v[4]))>1 for v in rows),
          sum(bool(set(v[4]) & {"", "#N/A"}) for v in rows),
          len(old.symmetric_difference(v[0] for v in strict)))
    report(strict,"nonGAL")
    report([v for v in rows if v[1]<v[0]],"same site before")
    report([v for v in rows if v[1]>v[0]],"same site after")
    report([v for v in rows if min(v[-2:])>1e-12],"post hoc no exact matches")


if __name__=="__main__":
    main()
