"""Recount after score.py verifies files. No imports from the scorer."""

import csv
import sys
from bisect import bisect_left
from math import acos, degrees, inf
from pathlib import Path

import numpy as np
from scipy.io import loadmat

data = Path(sys.argv[1])
tags = [
    "106b",
    "114b",
    "119a",
    "061b",
    "078a",
    "085a",
    "090a",
    "091b",
    "097a",
    "100b",
    "103a",
    "115b",
    "133a",
]
with (data / "S19A/dswp-2014-2016-retagged-maor-2025.csv").open() as source:
    table = list(enumerate(csv.DictReader(source), 2))
wear = Path(__file__).resolve().parents[1] / "behaviour-labels/deployments.csv"


def rotation(block):
    u, v = block[:10].sum(axis=0), block[-10:].sum(axis=0)
    return degrees(acos(np.clip(u @ v / np.linalg.norm(u) / np.linalg.norm(v), -1, 1)))


samples = []
for record in csv.DictReader(wear.open()):
    tag = record["tag"][-4:]
    if tag not in tags:
        continue
    signals = loadmat(data / "S06" / (record["tag"] + "prh10.mat"), variable_names=["M", "p"])
    p, m = signals["p"].ravel(), signals["M"]
    seconds = np.arange(len(p)) / 10
    seq = sorted(
        [(i, c) for i, c in table if c["Tag"][2:] == tag], key=lambda x: float(x[1]["TsTo"])
    )
    lines, rows = zip(*seq)
    t = [float(c["TsTo"]) for c in rows]
    own = [c["Focal"] == "1.0" for c in rows]
    label = [(c["Bout"], c["Whale"]) for c in rows]
    gaps = [[float(c.get(f"ICI{k}") or 0) for k in range(1, int(c["nClicks"]))] for c in rows]
    end = [s + sum(g) for s, g in zip(t, gaps)]
    for j, s in enumerate(t):
        if not own[j] or t.count(s) > 1:
            continue
        lo = bisect_left(t, s - 60)
        if any(
            label[k][0] != label[j][0]
            or not rows[k]["Focal"]
            or min(gaps[k]) < 0.015
            or t.count(t[k]) != 1
            for k in range(lo, j + 1)
        ):
            continue
        if max(end[lo:j], default=-inf) >= s:
            continue
        focal = [k for k in range(j - 1, lo - 1, -1) if own[k]]
        other = [k for k in range(lo, j) if not own[k]]
        if len(focal) < 2 or not other:
            continue
        partner = label[other[-1]]
        b = [k for k in other if label[k] == partner]
        waits = [t[k] - end[k - 1] for k in b if k > lo and own[k - 1] and t[k] > end[k - 1]]
        if len(waits) < 2 or end[focal[0]] <= end[focal[1]]:
            continue
        r = np.mean(waits[-2:])
        h = np.mean(np.diff([end[focal[1]], end[focal[0]], end[j]])) / 2
        if min(r, h) <= 0 or max(r, h) > 10:
            continue
        issue = end[j] + max(r, h)
        if s - 60 < max(5, int(record["on_whale_s"])) or issue + 10 > int(record["off_whale_s"]):
            continue
        i = seconds.searchsorted(issue)
        if p[seconds.searchsorted(s) : i].min() < 5:
            continue
        assert np.isfinite(m[i - 300 : i + 100]).all() and np.isfinite(p[i - 300 : i + 100]).all()
        candidates = [k for k in range(j + 1, len(t)) if label[k] == partner and not own[k]]
        tests = [
            all(times[k] > end[j] + d for k in candidates) for times in (t, end) for d in (r, h)
        ]
        features = [
            rotation(m[i - 100 : i]),
            np.average(p[i - 100 : i]),
            p[i - 1] - p[i - 100],
            len(focal),
            len(b),
            len(other) - len(b),
            r,
            h,
            sum(gaps[j]),
        ]
        samples.append((tag, lines[j], features, rotation(m[i : i + 100]), tests))

days, ids, X, Y, flags = map(np.array, zip(*samples))
losses = []
for tag in tags:
    test = days == tag
    if not test.any():
        continue
    train = X[~test]
    z = (X - train.mean(0)) / np.where(train.std(0) > 0, train.std(0), 1)
    design = np.column_stack((np.ones(len(z)), z))
    aug = np.vstack((design[~test], np.sqrt(10) * np.eye(design.shape[1])[1:]))
    coef = np.linalg.lstsq(aug, np.r_[Y[~test], np.zeros(z.shape[1])], rcond=None)[0]
    residual = Y[test] - design[test] @ coef
    losses.append(np.mean((residual[:, None] - 5 * flags[test]) ** 2, axis=0))
print("N, days, misses (R H, post hoc ends R H)", len(Y), len(losses), flags.sum(0))
print("disagreeing lines", sorted(ids[flags[:, 0] != flags[:, 1]].tolist()))
print("MSE", np.mean(losses, axis=0))
