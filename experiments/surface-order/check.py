"""Recount acoustic and shallow opportunities without importing score.py."""
import csv
import hashlib
import itertools
import sys
from collections import Counter
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "tools"))
import s06

folder = Path(sys.argv[1])
pins = (root / "experiments/inputs.sha256").read_text().splitlines()


def source(name):
    file = folder / name
    digest = hashlib.sha256(file.read_bytes()).hexdigest()
    if not any(row.split() == [digest, name] for row in pins):
        raise ValueError(name)
    return file


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


records = rows(source("retag.csv"))
bounds = {r["tag"][-4:]: r for r in rows(root / "experiments/behaviour-labels/deployments.csv")}
candidates = []
stays = {}
date_counts = Counter()
for tag in sorted({r["Tag"][2:] for r in records} - {"133b"}):
    lines = [i for i, r in enumerate(records) if r["Tag"] == "sw"+tag]
    starts = {i: float(records[i]["TsTo"]) for i in lines}
    ends = {i: starts[i]+float(records[i]["Duration"] or 0) for i in lines}
    n = {i: int(float(records[i]["nClicks"])) for i in lines}
    good = set()
    for i in lines:
        r = records[i]
        if (float(r["Focal"]) or float(r["Whale"]) < 2 or not r["Bout"]
                or not 3 <= n[i] <= 41 or (tag == "061b" and i+2 in (52, 53, 129, 130))):
            continue
        gaps = [float(r[f"ICI{k}"] or 0) for k in range(1, n[i])]
        if min(gaps) >= .015 and abs(sum(gaps)-float(r["Duration"] or 0)) <= .01:
            good.add(i)
    order = sorted(lines, key=starts.get)
    depth = None
    for j in sorted(good):
        t = int(ends[j])+2
        history = [i for i in order if starts[i] < t
                   and records[i]["Bout"] == records[j]["Bout"]
                   and records[i]["Whale"] == records[j]["Whale"]]
        if len(history) < 2 or history[-1] != j:
            continue
        i = history[-2]
        if i not in good or n[i] == n[j] or starts[i] < t-60:
            continue
        if any(k != h and starts[k] < t and starts[k] <= ends[h]+.010
               and starts[h]-.010 <= ends[k] for h in (i, j) for k in lines):
            continue
        candidates.append(j+2)
        b = bounds[tag]
        if depth is None:
            file = source("S06/"+b["tag"]+"prh10.mat")
            data = s06.loadmat(file, repair=("end", "faults"), variable_names=["fs", "p"])
            if float(data["fs"].squeeze()) != 10:
                raise ValueError("Check file roster")
            p = data["p"].astype(float).flatten()
            depth = p[:len(p)//10*10].reshape(-1, 10).mean(axis=1)
        if t-120 < int(b["on_whale_s"]) or t+151 > min(len(depth), int(b["off_whale_s"])):
            continue
        if tag == "078c" and t+151 > 16346 or tag == "091a" and t-120 < 6432 < t+151:
            continue
        s = int(starts[i])-1
        if (not np.isfinite(depth[t-120:t+151]).all() or np.any(depth[s:t] > 10)
                or depth[s]-depth[s-10] >= 1 or depth[t-1]-depth[t-11] >= 1):
            continue
        exit_counts = np.convolve((depth[t:t+129] > 10).astype(int), np.ones(10), mode="valid")
        stays[j+2] = (tag, t, sorted([n[i], n[j]]), n[i] > n[j], max(exit_counts) < 10)
        date_counts[tag[:3]] += 1

print("candidates", len(candidates), "windows", len(stays), "dates", sorted(date_counts.items()))
print("exits", sorted(k for k, v in stays.items() if not v[-1]))
same = [(i, j) for i, j in itertools.combinations(stays, 2) if stays[i][2] == stays[j][2]]
rev = [(i, j) for i, j in same if stays[i][3] != stays[j][3]]
print("same composition", len(same), "reversed", rev)
gap = [(i, j) for i, j in same if stays[i][0] == stays[j][0]
       and abs(stays[i][1]-stays[j][1]) >= 271]
print("disjoint before order", gap)
assert len(candidates) == 141 and len(stays) == 14
assert rev == [(1273, 1275)] and abs(stays[1273][1]-stays[1275][1]) == 4
assert gap == [(2313, 2554)] and stays[2313][-1] and stays[2554][-1]
assert sorted(k for k, v in stays.items() if not v[-1]) == [1746, 1749, 2452]
