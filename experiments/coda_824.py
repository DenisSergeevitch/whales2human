import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from math import log
from pathlib import Path

import numpy as np

HASHES = {
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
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
                elif key == "S02":
                    date = datetime.strptime(r["date"], "%Y-%m-%d").date()
                    if date.year != int(r["year"]):
                        counts["wrong year"] += 1
                        continue
                    n = int(r["nclicks"])
                else:
                    date = datetime.strptime(r["date"], "%Y%m%d").date()
                    n = 1 + max(j for j in range(1, 26) if Decimal(r[f"ICI{j}"] or 0))
            except ValueError:
                counts["invalid"] += 1
                continue
            if n not in LENGTHS:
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


def show(v):
    return " ".join(f"{x:.6f}" for x in v)


def display(key, label, panels, signs):
    for j, (days, sign) in enumerate(zip(panels, signs), 1):
        dates = sorted(days)
        x = np.array([np.mean(days[d], axis=0) for d in dates])
        assert len(x) >= 2
        mu = x.mean(0)
        print(key, label, "H"+str(j), "n", sum(map(len, days.values())),
              "dates", len(x), "means", show(mu))
        if label != "main":
            continue
        g = sign*(x[:, :1]-x[:, 1:])
        # Pair all methods on every draw. Intervals concern absolute differences.
        rng = np.random.default_rng(SEED+j)
        w = rng.multinomial(len(x), np.full(len(x), 1/len(x)), 9999)
        lo, hi = np.quantile(w@g/len(x), [.025, .975], axis=0)
        print("gains", show(g.mean(0)), "lower", show(lo), "upper", show(hi))
        if "--dates" in sys.argv:
            for d,v in zip(dates, x):
                print("date", d, len(days[d]), show(v))
        if key == "S02":
            years = np.array([d.year for d in dates])
            omit = []
            for y in sorted(set(years)):
                z = g[years != y].mean(0)
                omit.append(z)
                if "--dates" in sys.argv:
                    print("omit", y, show(z))
            print("omit ranges", show(np.min(omit,0)), show(np.max(omit,0)))

from fractions import Fraction as F
from math import sqrt
from statistics import median

SEED, LENGTHS = 824, {6}


def ratio(x, y):
    return F(max(x, y), min(x, y))


def key(q, p):
    a, e = q[0], q[-1]
    x, y = p[0], p[-1]
    # Monotone transforms of log distances. Keep rational ties exact.
    return ratio(a,x)*ratio(e,y), ratio(a*e,x*y), ratio(a*y,x*e)


def sign(v):
    return (v > 0) - (v < 0)


def answers(g):
    a,b,c,d,e = g
    return ((b+c+d)/sqrt(a*e), sign(d-b), int(c>max(b,d)),
            log(max(b,c,d)/min(b,c,d)))


def losses(q, candidates):
    keys = [key(q,g) for g in candidates]
    picks = [min(range(len(keys)), key=lambda i:z[i]) for z in zip(*keys)]
    pool = list(map(answers, candidates))
    u, s, d, v = answers(q)
    x,y,z,t = zip(*pool)
    p = sum(z)/len(z)
    span = [x[j] for j in picks] + [median(x), 3]
    side = [y[j] for j in picks] + [sign(sum(y)), sign(q[-1]-q[0]), 0]
    middle = [(z[j]+p)/2 for j in picks] + [p]
    spread = [t[j] for j in picks] + [median(t), abs(log(q[0]/q[-1]))]
    return ([abs(log(u/w)) for w in span], [(1+s*w)/2 for w in side],
            [(d-w)**2 for w in middle], [abs(v-w) for w in spread]), picks


def run(k, path):
    rows = read(k, path)
    for label, cutoff, avoid in [('main',2*MS+1,0), ('strict',2*MS,0), ('no screen',0,0), ('5ms',2*MS+1,5*MS)]:
        dates = defaultdict(list)
        panels = [defaultdict(list) for _ in range(4)]
        worst = [(-1,) for _ in panels]
        for i,d,g in screen(rows,cutoff):
            dates[d].append((i,g))
        for d,b in dates.items():
            for i,g in b:
                opts = [(j,h) for j,h in b if j!=i and
                        (not avoid or max(abs(x-y) for x,y in zip(g,h))>avoid)]
                if len(opts)<4:
                    continue
                vec, donors = losses(g,[h for _,h in opts])
                for n,r in enumerate(vec):
                    panels[n][d].append(r)
                    miss = (r[3]-r[0]) if n==1 else (r[0]-r[3])
                    worst[n] = max(worst[n],(miss,str(d),i,opts[donors[0]][0]))
        print(k,label,'screened',sum(map(len,dates.values())))
        if label=='main':
            print('largest losses vs pool, date, query and donor', worst)
        display(k,label.replace(' ',''),panels,[-1,1,-1,-1])


if __name__ == '__main__':
    for name,filename in zip(HASHES,sys.argv[1:4],strict=True):
        run(name,Path(filename))
