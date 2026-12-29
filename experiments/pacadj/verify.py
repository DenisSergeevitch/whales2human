"""Independent clock alignment and chronological support enumeration."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys


def load(path, pin):
    assert sha256(Path(path).read_bytes()).hexdigest() == pin
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def sessions(ids):
    times = {}
    kept = []
    for i in sorted(ids, key=lambda i: clock[i]["time"]):
        times[i] = t = datetime.fromisoformat(clock[i]["time"]).replace(tzinfo=timezone.utc).timestamp()
        n = int(rows[i]["nclicks"])
        if n >= 4 and any(t-times[j] <= 2 and int(rows[j]["nclicks"]) == n and
                          all(abs(float(rows[i][f"ICI{k}"])-float(rows[j][f"ICI{k}"])) <= .001
                              for k in range(1,31)) for j in kept[-30:]):
            continue
        kept.append(i)
    counts["retained"] += len(kept)
    group = []
    for i in kept:
        if group and times[i]-group[-1][0] > 300:
            yield group
            group = []
        group.append((times[i], rows[i]["coda_type"], i))
    if group:
        yield group


def pairs(group):
    freq = Counter(t for t, _, _ in group)
    pool = defaultdict(lambda: [[], []])
    for i, (t, kind, key) in enumerate(group):
        if kind == "#N/A":
            continue
        prior = [k for s, k, _ in group[:i] if t-30 <= s < t]
        share = prior.count(kind)/max(1, len(prior)-prior.count("#N/A"))
        for gap in (0, 1):
            j = i+gap+1
            if j >= len(group):
                continue
            end, other, last = group[j]
            if other == "#N/A" or not 3 <= end-t <= 10:
                continue
            if any(freq[s] > 1 for s, _, _ in group[i:j+1]):
                continue
            counts["adjacent" if not gap else "interrupted"] += 1
            pool[kind, end-t][gap].append((t, len(prior), share, key, last))
    for (kind, wait), (a,b) in pool.items():
        candidates = []
        for u,v in product(a,b):
            dc, ds = abs(u[1]-v[1]), abs(u[2]-v[2])
            if dc <= 2 and ds <= .20:
                candidates.append((dc,ds,u,v))
        counts["feasible"] += len(candidates)
        used = set()
        for _, _, u, v in sorted(candidates):
            if u not in used and v not in used:
                used.update([u,v])
                yield kind,wait,u,v


rows = dict(enumerate(load(sys.argv[1],"96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),1))
stamps = load(sys.argv[2],"8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01")
clock = {int(r["row"]):r for r in stamps}
assert len(clock) == len(stamps)
by_date, covered = defaultdict(list), defaultdict(set)
for i,r in rows.items():
    if len(r["date"]) == 10:
        by_date[r["date"]].append(i)
for i,r in clock.items():
    assert rows[i]["coda_number"] == r["coda_number"]
    covered[r["time"][:10]].add(i)
counts = Counter()
matches = []
for day, ids in sorted(by_date.items()):
    if set(ids) != covered[day]:
        continue
    counts["complete_dates"] += 1
    if day[:4] >= "2013" or any(clock[i]["gaps"] != "same" or clock[i]["step_s"] != "1" or
                                "year differs" in clock[i]["note"] or rows[i]["year"] != day[:4]
                                for i in ids):
        continue
    counts["eligible_dates"] += 1
    counts["raw"] += len(ids)
    for group in sessions(ids):
        counts["sessions"] += 1
        matches.extend((day,*m) for m in pairs(group))
days = Counter(m[0] for m in matches)
years = Counter(m[0][:4] for m in matches)
print(dict(counts))
print("matches days years",len(matches),len(days),len(years))
print("matches per year",dict(years))
if len(days)<20 or len(years)<4:
    raise SystemExit("insufficient support")

import numpy as np
from scipy.special import expit


def predict(x, y, train):
    # Newton iterations on the summed loss with unit ridge except intercept.
    a,b = x[train],y[train]
    beta = np.zeros(a.shape[1])
    penalty = np.eye(len(beta))
    penalty[0,0] = 0
    for _ in range(100):
        prob = expit(a @ beta)
        grad = a.T @ (prob-b) + penalty @ beta
        if np.max(abs(grad)) < 1e-9:
            return expit(x[~train] @ beta)
        h = (a.T * (prob*(1-prob))) @ a + penalty
        beta -= np.linalg.solve(h,grad)
    raise RuntimeError("no convergence")


def score(label, sets):
    data = [(d,k,w,n,s,adj,int(rows[end]["coda_type"]==k))
            for d,k,w,u,v in sets for adj,(_,n,s,_,end) in [(1,u),(0,v)]]
    dates,types = np.array([r[:2] for r in data]).T
    values = np.array([r[2:] for r in data])
    raw,adj,y = values[:,:3],values[:,3],values[:,4]
    errors = np.empty((len(data),2))
    for year in years:
        train = ~np.char.startswith(dates,year)
        scale = raw[train].std(axis=0)
        z = (raw-raw[train].mean(axis=0))/np.where(scale==0,1,scale)
        categories = types[:,None]==np.unique(types[train])
        base = np.column_stack((np.ones(len(data)),z,categories))
        for j,x in enumerate((base,np.column_stack((base,adj)))):
            errors[~train,j] = (predict(x,y,train)-y[~train])**2
    days = np.unique(dates)
    daily = np.array([errors[dates==d].mean(axis=0) for d in days])
    props = np.array([[y[(dates==d)&(adj==i)].mean() for i in [1,0]] for d in days])
    diff = daily[:,0]-daily[:,1]
    draws = np.random.default_rng(4403).integers(0,len(days),size=(10000,len(days)))
    a,b = daily.mean(axis=0)
    print(label,"sets dates",len(sets),len(days))
    print("repeat counts",int(y[adj==1].sum()),int(y[adj==0].sum()),"date means",props.mean(axis=0))
    print("base augmented relative gain interval",*(round(float(x),8) for x in (a,b,1-b/a,a-b)),np.quantile(diff[draws].mean(axis=1),[.025,.975]))
    for yr in sorted(years):
        yr_mask = np.char.startswith(days,yr)
        print(yr,"dates",sum(yr_mask),"gain",round(float(diff[yr_mask].mean()),8),"omitted",round(float(diff[~yr_mask].mean()),8))


used = set()
disjoint = []
for m in sorted(matches,key=lambda r: (r[0],*sorted((r[3][0],r[4][0])))):
    ends = set(m[3][-2:]+m[4][-2:])
    if len(ends)==4 and used.isdisjoint(ends):
        disjoint.append(m)
        used.update(ends)
score("primary",matches)
score("disjoint",disjoint)
