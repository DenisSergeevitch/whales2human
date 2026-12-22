"""T-1094. Fixed centres on the millisecond grid of five-click calls."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import numpy as np

HASHES = {
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}
MS = 1_000_000  # nanoseconds, exact for every field used


def read(key, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[key]:
        raise ValueError(f"Unexpected version of {key}")
    rows, counts = [], Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            counts["total"] += 1
            try:
                if key == "S01":
                    date = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
                    if not 2005 <= date.year <= 2012:
                        counts["later"] += 1
                        continue
                    n = int(r["nClicks"])
                else:
                    date = datetime.strptime(r["date"], "%Y-%m-%d").date()
                    if date.year != int(r["year"]):
                        counts["wrong year"] += 1
                        continue
                    n = int(r["nclicks"])
            except ValueError:
                counts["invalid"] += 1
                continue
            if n != 5:
                counts["length"] += 1
                continue
            v = [Decimal(r[f"ICI{i}"] or 0)*10**9 for i in range(1,n)]
            assert all(x == int(x) for x in v)
            if min(v) < 15*MS:
                counts["short"] += 1
                continue
            rows.append((line, date, tuple(map(int, v))))
    print(key, dict(counts), "before copies", len(rows))
    return rows


def screen(rows, bound):
    seen = defaultdict(list)
    for line, date, g in rows:
        bag = seen[date, len(g)]
        if bound and any(max(abs(a-b) for a,b in zip(g,h)) < bound for h in bag):
            continue
        bag.append(g)
        yield line, date, g


CENTRES = ((2,3),(61,100),(73,100))
NEAR = tuple(j for j in range(-8,9) if 3<=abs(j)<=8)


def measure(m,large,a,b):
    # Test the exact distance to a*large/b, including both endpoints.
    delta = b*m-a*large
    hit = int(abs(delta)<=b)
    expected = sum(abs(delta-b*j)<=b for j in NEAR)/12
    return hit,expected,hit-expected


def show(values):
    return " ".join(f"{x:.8f}" for x in values)


def summarize(key,variant,period,days,table):
    daily = np.array([np.mean(table[d],axis=0) for d in days])
    mu = daily.mean(axis=0)
    n = len(days)
    rows = sum(len(table[d]) for d in days)
    print(key,variant,period,'rows',rows,'dates',n,'range',days[0],days[-1],
          'means',show(mu.ravel()))
    print('raw hits',*[sum(int(r[j][0]) for d in days for r in table[d]) for j in range(3)])
    # Three paired contrasts, always resampling entire dates together.
    x = daily[:,:,2]
    lead = np.column_stack((x[:,0],x[:,0]-x[:,1],x[:,0]-x[:,2]))
    omitted = (lead.sum(axis=0)-lead)/(n-1)
    print('leads',show(lead.mean(axis=0)),'omit min',show(omitted.min(axis=0)),
          'max',show(omitted.max(axis=0)))
    if period=='late':
        print('decision', 'inadequate' if n<10 else
              'pass' if np.all(omitted>0) and np.all(lead.mean(axis=0)>0) else 'fail')
    rng = np.random.default_rng(1094)
    weights = rng.multinomial(n,np.full(n,1/n),size=9999)
    lo,hi = np.quantile(weights@lead/n,[.025,.975],axis=0)
    print('paired date bootstrap 95%',show(lo),show(hi))
    if '--dates' in sys.argv:
        for d,v in zip(days,lead):
            print('date',d,len(table[d]),show(v))


def run(key,rows,variant):
    table = defaultdict(list)
    skipped = 0
    edges = {}
    for line,d,v in screen(rows,2*MS if variant=='main' else 0):
        m,large = sorted((x+MS//2)//MS for x in v[::2])
        if large<100:
            skipped += 1
            continue
        table[d].append([measure(m,large,*c) for c in CENTRES])
        if abs(3*m-2*large)==3:
            edges.setdefault(d,(line,m,large,measure(m,large,2,3)))
    days = sorted(table)
    split = len(days)-len(days)//2
    print(key,variant,'removed by screen',len(rows)-sum(map(len,table.values()))-skipped,
          'below 100',skipped)
    for period,part in [('early',days[:split]),('late',days[split:])]:
        summarize(key,variant,period,part,table)
        example = next((d for d in part if d in edges),None)
        if example:
            print('boundary',key,variant,period,example,*edges[example])


if __name__=='__main__':
    for i,key in enumerate(HASHES,1):
        rows = read(key,Path(sys.argv[i]))
        for variant in ('main','all'):
            run(key,rows,variant)
