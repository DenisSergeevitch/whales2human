"""T-818. Fourth-step timing on complete seven- to ten-click rows."""
LENGTHS = range(7, 11)
SEED = 81800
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


def hit(x, y):
    return 0.5 if x*y == 0 else float(x*y > 0)


def summarize(rows, key):
    panels = [defaultdict(list) for _ in range(4)]
    blocks = defaultdict(lambda: ([], []))
    miss = {}
    for line, date, g in rows:
        a,b,c,d,e,f = g[:6]
        step = 5*max(c,d) >= 6*min(c,d)
        delta = abs(log(f/e))-abs(log(b/a))
        blocks[date, len(g)][int(step)].append(delta)
        if not step:
            continue
        boundary = c*d
        scores = [
            (hit(d-c,b-a), hit(d-c,1), hit(d-c,-1), hit(d-c,c-b), .5),
            tuple(abs(e-z)/MS for z in (max(15*MS, 2*c-d), c, d, (c+d)/2)),
            tuple(hit(f*f-boundary,z) for z in (d-c,c-d,e*e-boundary)),
        ]
        for j,v in enumerate(scores):
            panels[j][date].append(v)
            if (v[0] < v[1] if j != 1 else v[0] > v[1]):
                miss.setdefault(j+1,(line, show(v)))
    for (date,_), (negative,positive) in blocks.items():
        if positive and negative:
            z = (np.mean(positive), 0., np.mean(negative))
            panels[3][date].append(z)
            if z[0] < z[2]:
                miss.setdefault(4, (str(date), _+1, show(z)))
    if key:
        print(key, "examples H, line or date and length, scores", miss)
    return panels


def run(paths):
    for key, path in zip(HASHES,paths,strict=True):
        raw = read(key, path)
        kept = list(screen(raw, 2*MS))
        print("retained", len(kept), "inclusive", len(list(screen(raw, 2*MS+1))))
        for name, rows in [("main", kept), ("all",raw),
                           ("inclusive",list(screen(raw, 2*MS+1))),
                           ("seven",[r for r in kept if len(r[2])==6]),
                           ("longer",[r for r in kept if len(r[2])>6])]:
            p = summarize(rows, key if name=="main" else None)
            display(key, name, p, (1,-1,1,1))


if __name__ == "__main__":
    run(list(map(Path,sys.argv[1:4])))
