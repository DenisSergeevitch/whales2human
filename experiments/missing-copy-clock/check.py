"""Recount with integer ticks (10^18 per second), direct lookups and an empty-gap test."""
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal
from itertools import pairwise
from pathlib import Path

import numpy as np
from scipy.io import loadmat

data = Path(sys.argv[1])
M = 10**18


def ticks(s):
    v = Decimal(s) * M
    if int(v) != v:
        raise ValueError("Increase precision")
    return int(v)


def rows(name):
    with open(name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def checked(name, sha):
    path = data / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(name)
    return path


def full(relative):
    # Every centre in [-5,5] must be within one second of a click.
    return bool(relative and relative[0] <= -4*M and relative[-1] >= 4*M
                and all(y-x <= 2*M for x, y in pairwise(relative)))


assert full(list(range(-4*M, 5*M, 2*M)))
assert not full([-5*M, 0, 5*M])
assert not full([-4*M, -2*M, 1, 2*M, 4*M])

wear = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
        for r in rows("experiments/behaviour-labels/deployments.csv") if "sw15_100" in r["tag"]}
clicks = defaultdict(set)
with checked("pair.txt", "8b254a42317c6517e977df828acb88cb8f25a11411685fd27f90df82408bb8b7").open() as f:
    for _, sec, label, _ in csv.reader(f, delimiter=" "):
        clicks[label].add(ticks(sec))

calls = defaultdict(list)
for number, r in enumerate(rows(checked("retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")), 2):
    if r["Tag"] in {"sw100a", "sw100b"}:
        key = "sw15_" + r["Tag"][2:]
        gaps = [Decimal(r["ICI"+str(j)]) for j in range(1, int(Decimal(r["nClicks"])))]
        calls[key].append((ticks(r["TsTo"]), number, r["Focal"] == "1.0", gaps))

p, ok = {}, {}
for tag, digest in zip(sorted(wear), ["7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
                                     "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b"]):
    mat = loadmat(checked(f"S06/{tag}prh10.mat", digest), squeeze_me=True, variable_names=["fs","p"])
    assert mat["fs"] == 10
    p[tag] = mat["p"]
    elapsed = np.arange(len(p[tag])) / 10
    start, stop = wear[tag]
    valid = (elapsed >= start) & (elapsed < stop) & np.isfinite(p[tag])
    for fault in rows("experiments/pressure-faults/faults.csv"):
        if fault["tag"] == tag:
            valid &= (elapsed < float(fault["start_s"])-1) | (elapsed > float(fault["end_s"])+1)
    ok[tag] = np.where(valid, p[tag], np.nan)

all_points = []
lines = []
for sender, receiver, direction in (("sw15_100a","sw15_100b",1), ("sw15_100b","sw15_100a",-1)):
    last = -10**15
    for s, n, focal, ici in sorted(calls[sender]):
        if not focal:
            continue
        if s-last > 60*M:
            bout = sender[-1] + str(n)
        last = s
        t = s-direction*2751*M
        i, j = round(Decimal(s)*10/M), round(Decimal(t)*10/M)
        # Directly check the stronger cohort. Its size must equal the parent count.
        if not (600 <= i < len(ok[sender])-300 and 650 <= j < len(ok[receiver])-350):
            continue
        if not np.isfinite(ok[sender][i-600:i+301]).all() or not np.isfinite(ok[receiver][j-650:j+351]).all():
            continue
        if p[sender][i] < 5 or min(p[receiver][j-50:j+51]) < 5:
            continue
        if any((not own and abs(u-t) <= 6*M) or
               (own and abs(u-t) <= 7*M and len(ici) == len(g) and ici and min(ici+g) > 0
                and max(abs(x-y) for x,y in zip(ici,g)) <= Decimal(".002"))
               for u, _, own, g in calls[receiver]):
            continue
        def around(h, direction=direction, t=t, receiver=receiver):
            return sorted(direction*(u+h*M-t) for u in clicks[receiver] if abs(u+h*M-t) <= 6*M)

        points = around(0)
        all_points.append(points)
        def hit(x, points=points):
            return any(abs(u-x) <= M for u in points)

        lines.append((n, bout, int(abs(p[sender][i]-p[receiver][j]) < 100), 1, int(hit(0)),
                      "all" if full(points) else "partial" if points else "none",
                      int(all(map(hit, [-5*M,0,5*M]))), int(full(around(-60))), int(full(around(60)))))

for line in lines:
    print(*line)
# Independently probe exact edge and half a tick to either side.
probes = {-5*M, 5*M} | {u+d for pp in all_points for u in pp for d in (-M, M)}
counts = [sum(any(abs(2*u-x) <= 2*M for u in pp) for pp in all_points)
          for edge in probes for x in (2*edge-1, 2*edge, 2*edge+1) if abs(x) <= 10*M]
print("stable", len(lines), "robust", sum(r[5]=="all" for r in lines), "common", min(counts), max(counts))
