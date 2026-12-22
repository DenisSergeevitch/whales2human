"""Repeat registration in S02 after matching effort and excluding starting areas."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from math import comb
from pathlib import Path
import argparse
import csv

import numpy as np


def known(x):
    return x not in ("", "#N/A")


def load(path):
    if sha256(path.read_bytes()).hexdigest() != "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
        raise ValueError("expected S02 v2")
    counts, seen = Counter(), set()
    samples = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            counts["source"] += 1
            try:
                day = date.fromisoformat(row["date"])
            except ValueError:
                counts["date"] += 1
                continue
            key = day, row["grpvar"], row["coda_number"]
            if key in seen:
                raise ValueError("duplicate")
            seen.add(key)
            clan = row["clan_name"]
            if not known(clan):
                counts["clan"] += 1
                continue
            if int(row["nclicks"]) < 3 or min(Decimal(row[k] or "0") for k in ("ICI1", "ICI2")) <= 0:
                counts["short"] += 1
                continue
            if not known(row["loc"]):
                raise ValueError("location")
            label = row["coda_type"]
            counts["eligible"] += 1
            counts["untyped eligible"] += int(not known(label))
            samples[clan, day.year].append((label, day, row["loc"]))
    print("filter", dict(counts), "clan-years", len(samples))
    return samples


def hit(pool, name):
    n = pool.total()
    return 1-comb(n-pool[name], min(20, n))/comb(n, min(20, n))


def cohorts(samples, exact=False):
    strata = defaultdict(list)
    lost = Counter()
    for clan, year in sorted(samples):
        future = [y for c,y in samples if c == clan and y > year]
        calls = defaultdict(list)
        for label, day, region in samples[clan, year]:
            if known(label):
                calls[label].append((day, region))
        for label, rows in calls.items():
            n = len(rows)
            lost["typed cells"] += 1
            if n < 3:
                lost["fewer than three"] += 1
                continue
            if not future:
                lost["no follow-up"] += 1
                continue
            band = n if exact else sum(n>=q for q in (6,11,21))
            places = frozenset(region for day,region in rows)
            visits = len({day for day,region in rows})
            strata[clan, year, min(future), band].append((label, n, visits, places))
    complete = {k:v for k,v in strata.items() if len({len(r[-1]) > 1 for r in v}) == 2}
    print("exact", exact, dict(lost), "candidate cells strata",sum(map(len,strata.values())),len(strata),
          "complete cells strata",sum(map(len,complete.values())),len(complete))
    return complete


def screen(samples, exact):
    effects = []
    rng = np.random.default_rng(34303)
    groups = cohorts(samples,exact)
    for (c,y,later,band), rows in sorted(groups.items()):
        pool = Counter(t for t,d,a in samples[c,later])
        wide = np.array([len(areas)>1 for t,n,v,areas in rows])
        weight = wide/wide.sum()-(~wide)/(~wide).sum()
        scores = np.array([(int(pool[t]>0),hit(pool,t)) for t,n,v,a in rows])
        draws = rng.permuted(np.tile(weight, (9999,1)), axis=1)
        effects.append(np.vstack((weight @ scores, draws @ scores)))
    values = np.mean(effects,axis=0)
    print("screen unrestricted and capped",values[0],"as good of 9999",
          (values[1:]>=values[0]-1e-12).sum(axis=0))
    return groups


def matching(samples, groups):
    filters = Counter()
    kept = []
    for (clan, year, later, band), rows in sorted(groups.items()):
        follow = samples[clan,later]
        unrestricted = Counter(t for t,d,a in follow)
        for b, nb, vb, broad in rows:
            if len(broad)<2:
                continue
            for s, ns, vs, single in rows:
                if len(single)!=1:
                    continue
                filters["all pairs"] += 1
                if 2*max(nb,ns)>3*min(nb,ns):
                    continue
                filters["similar counts"] += 1
                if abs(vb-vs)>1:
                    continue
                filters["similar days"] += 1
                pool = Counter(t for t,d,a in follow if a not in broad|single)
                if pool.total()<20:
                    continue
                filters["other locations"] += 1
                pb, ps = hit(pool,b),hit(pool,s)
                kept.append((clan, year, later, b, s, nb, ns, vb, vs, pool.total(),
                             pb, ps, hit(unrestricted,b), hit(unrestricted,s)))
    print("pair filters",dict(filters))
    return kept


def summarize(rows, label):
    by_group = defaultdict(list)
    examples = []
    for clan,year,later,b,s,nb,ns,vb,vs,n,pb,ps,ub,us in rows:
        by_group[clan,year].append((pb,ps,pb-ps,ub-us))
        examples.append((pb-ps,clan,year,later,b,s,nb,ns,vb,vs,n,pb,ps))
    years = sorted({y for c,y in by_group})
    clans = sorted({c for c,y in by_group})
    print(label, "pairs groups years clans",len(rows),len(by_group),len(years),len(clans))
    if not by_group:
        return
    data = {k: np.mean(v,axis=0) for k,v in sorted(by_group.items())}
    print("wide, local, gain, gain same pairs without geographic filter", np.mean(list(data.values()),axis=0))
    if label != "primary":
        return
    print("worst best",min(examples),max(examples))
    for k,v in data.items():
        print("group",*k,len(by_group[k]),*np.round(v,6))
    if len(clans)>1:
        for c in clans:
            print("omit clan",c,np.mean([v[2] for (a,y),v in data.items() if c!=a]))
    if len(years)>1:
        for year in years:
            print("omit year",year,np.mean([v[2] for (a,y),v in data.items() if year!=y]))
        blocks = [[v[2] for (a,y),v in data.items() if y==year] for year in years]
        totals, sizes = np.array(list(map(sum,blocks))),np.array(list(map(len,blocks)))
        draws = np.random.default_rng(34782).integers(len(years), size=(10000,len(years)))
        score = totals[draws].sum(axis=1)/sizes[draws].sum(axis=1)
        print("95% by year",np.quantile(score,[.025,.975]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("--details",type=Path,required=True)
    args = p.parse_args()
    data = load(args.source)
    groups = screen(data,False)
    screen(data,True)
    rows = matching(data,groups)
    with args.details.open("x",newline="") as f:
        writer = csv.writer(f,delimiter="\t")
        writer.writerow("clan year later wide local nw nl dw dl pool pw pl allw alll".split())
        writer.writerows(rows)
    summarize(rows,"primary")
    summarize([r for r in rows if r[5]==r[6]],"exact counts")
    summarize([r for r in rows if r[7]==r[8]],"exact days")


if __name__ == "__main__":
    main()
