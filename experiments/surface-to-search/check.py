"""Recount from the original tables after audit.py verifies the hashes.
Separate joins and interval counts. Same repository pressure repairs.
Includes post hoc diagnostics specific to the only contributing tag pair.
"""
from bisect import bisect_left
import csv
from itertools import pairwise
from math import floor
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

PAIRS = [("119a", "119b", 1870.17), ("061b", "061c", 3833.84),
         ("078a", "078b", 1224.22), ("078a", "078c", 2466.84),
         ("078b", "078c", 1242.62), ("090a", "090b", 1449.72),
         ("091a", "091b", 2000.24)]


def depths(folder):
    z = {}
    with open(ROOT / "experiments/behaviour-labels/deployments.csv") as f:
        for r in csv.DictReader(f):
            tag = r["tag"][-4:]
            if not any(tag in pair[:2] for pair in PAIRS):
                continue
            m = s06.loadmat(str(folder / (r["tag"] + "prh10.mat")),
                            variable_names=["p", "fs"], repair=["faults", "end"])
            p = m["p"].flatten()
            assert m["fs"].item() == 10
            lo, hi = int(r["on_whale_s"]), int(r["off_whale_s"])
            z[tag] = {i: p[10*i] for i in range(lo, min(hi, (len(p)-1)//10))
                      if (tag != "078c" or i < 16346) and (tag != "091a" or i >= 6503)
                      and np.isfinite(p[10*i])}
    return z


def recount(table, z):
    with open(table) as f:
        rows = list(csv.DictReader(f))
    totals = np.zeros(4, int)
    deep = []
    for x, y, lag in PAIRS:
        for a, b, delay in [(x, y, lag), (y, x, -lag)]:
            times = []
            for r in rows:
                if r["Tag"] != "sw"+a or float(r["Focal"] or 0) != 1:
                    continue
                totals[0] += 1
                n, t, d = int(float(r["nClicks"])), float(r["TsTo"]), float(r["Duration"])
                if not 3 <= n <= 41 or not 0 < d <= 5:
                    continue
                if any(float(r[f"ICI{i}"]) < .015 for i in range(1, n)):
                    continue
                if any(z[a].get(i, 999) > 10 for i in range(int(t), int(t+d)+1)):
                    continue
                totals[1] += 1
                u = floor(t+d-delay) + 4
                if not all(i in z[b] for i in range(u-70, u)):
                    continue
                totals[2] += 1
                if min(z[b][u-10], z[b][u-1]) >= 200:
                    totals[3] += 1
                    assert (a, b) == ("061b", "061c")
                    times.append((u, t-delay))
            deep.extend(times)
    print("own surface history deep", *totals)
    print("061c coda rows", sum(r["Tag"] == "sw061c" for r in rows))
    return sorted(deep)


def detail(path, z, projections):
    times = [u for u, _ in projections]
    clicks = set()
    with open(path) as f:
        for line in f:
            if '"sw15_061c"' in line:
                clicks.add(float(line.split()[1]))
    k = sorted(clicks)

    def count(t, fast=False, width=30):
        span = k[bisect_left(k, t):bisect_left(k, t+width)]
        return sum((b-a <= .25 if fast else .25 < b-a <= 2) for a, b in pairwise(span))

    def age(t):
        j = t - 1
        while j in z and z[j] > 10:
            j -= 1
        return t-j if j in z and j < t-1 else None

    dives = {t-age(t) for t in times if count(t-40) >= 20 and age(t)}
    print("search views, dives", sum(count(t-40) >= 20 and bool(age(t)) for t in times), len(dives))
    t = min(times)
    onset = floor(min(v for _, v in projections))
    for delta in (-2, 0, 2):
        edge = onset + delta
        print("onset shift, counts in four preceding 5 s bins", delta,
              *(count(v, width=5) for v in range(edge-20, edge, 5)))
    print("counts in 10 s bins from -40 to +30 including guard",
          *(count(v, width=10) for v in range(t-40, t+30, 10)))
    for shift in (-2, -1, 0, 1, 2):
        windows = [t+shift+offset for offset in (-70, -40, 0)]
        print("offset, Q P future, fast", shift, *(count(w) for w in windows),
              *(count(w, True) for w in windows))
    print("full follow-up", all(i in z for i in range(t, t+30)) and any(t+30 <= v < max(z)+1 for v in k))
    changes = [count(u) - count(u-40) for u in times]
    print("all projections decrease tie increase", sum(d < 0 for d in changes),
          changes.count(0), sum(d > 0 for d in changes))
    possible = [s + age(t) for s in z if z[s] <= 10 < z.get(s+1, 0)
                and s + age(t) != t and s + age(t) - 70 in z
                and s + age(t) - 1 in z and age(s + age(t)) == age(t)]
    print("other dives still down at age", len(possible))
    for label, ok in [
        ("deep", lambda u: min(z[u-1], z[u-10]) >= 200),
        ("search", lambda u: count(u-40) >= 20),
        ("depth", lambda u: abs(z[u-1] - z[t-1]) <= 100),
        ("motion", lambda u: abs(z[u-1]-z[u-31] - (z[t-1]-z[t-31])) <= 15),
        ("pace", lambda u: abs(count(u-40)-count(t-40)) <= 10),
    ]:
        possible = list(filter(ok, possible))
        print(label, len(possible))
        if label == "search" and possible:
            print("other dives shallower deeper", sum(z[u-1] < z[t-1] for u in possible),
                  sum(z[u-1] > z[t-1] for u in possible))
            complete = [u for u in possible if u+29 in z and any(u+30 <= v < max(z)+1 for v in k)]
            print("age only, complete and mean D,L", len(complete),
                  np.mean([(count(u)-count(u-40), count(u-40)-count(u-70))
                           for u in complete], axis=0))


if __name__ == "__main__":
    table, clicks, folder = map(Path, sys.argv[1:])
    pressure = depths(folder)
    detail(clicks, pressure["061c"], recount(table, pressure))
