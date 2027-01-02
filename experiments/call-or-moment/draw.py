#!/usr/bin/env python3
"""The pool: hours with whales and far from every known mark, drawn by lot for every encounter. Nothing about echoes is read.

For each of the 160 encounters three blocks of three recordings in a row. Same place (same deployment first), middle hour within 2 h of the hour of the call and 45 days of its day of the year, a clean train of clicks in the middle recording by the table of T-2666, every recording at least 6 h from every mark of a coda in the tables of T-2871, T-3248, T-4386, T-1765 and #5546, recordings that follow each other within 5 s, no recording twice."""
import csv, gzip, hashlib, sys, subprocess, io
import numpy as np
from front import REPO
X = REPO / "experiments"; DATA = sys.argv[1]
SEED = int(hashlib.sha256(b"T-4386 pool, 2 January 2027").hexdigest()[:12], 16); g = np.random.default_rng(SEED)
place = lambda d: {"dep03_s1": "S1m", "dep03_s3": "S3m", "dep04_s3": "S3m", "dep03_s9": "S9m", "dep04_s9": "S9m"}.get(d, d[6:8])
A = {}
for r in csv.DictReader(open(DATA + "/all.csv")): A.setdefault(r["deployment"], []).append((float(r["clock"]), r["file"]))
K = {}
names = ["gulf-fast-start/calls.csv", "gulf-fast-start/whole.csv", "gulf-fast-start/practice-calls.csv", "gulf-mended/gulf-fast-start/calls.csv", "gulf-mended/gulf-fast-start/whole.csv", "group-turns/calls.csv"]
for n in names:
    for r in csv.DictReader(open(X / n)): K.setdefault(r["deployment"], []).append(float(r["clock"]))
cases = list(csv.DictReader(open(DATA + "/cases.csv")))
for r in cases: K.setdefault(r["deployment"], []).append(float(r["clock"]))
K = {d: np.sort(v) for d, v in K.items()}
train = {}
for r in csv.DictReader(gzip.open(X / "deep-gulf/trains.csv.gz", "rt")): k = (r["recorder"], r["file"]); v = train.get(k, (0., 0)); train[k] = max(v[0], float(r["level"])), max(v[1], int(r["all_clicks"]))
LEVEL, MANY = 22., 450                                           # second draw: near whales, by the table of T-2666
S, LOUD = {}, set()                                                           # possible blocks by place
LONG = 3599.96
for d, F in A.items():
    for i in range(1, len(F) - 1):
        c, f = F[i]
        if (d, f[-21:-5]) not in train: continue
        if abs(F[i - 1][0] + LONG - c) > 5 or abs(c + LONG - F[i + 1][0]) > 5: continue
        k = K.get(d, np.array([-1e18]))
        if len(k) and ((k > F[i - 1][0] - 21600) & (k < F[i + 1][0] + 3600 + 21600)).any(): continue
        S.setdefault(place(d), []).append((d, i, c)); near_whale = train[d, f[-21:-5]]; LOUD.update({(d, i)} if near_whale[0] >= LEVEL and near_whale[1] >= MANY else set())
used = set(); rows = []; short = 0
day = lambda c: (c / 86400 + 0) % 365.25; hour = lambda c: c / 3600 % 24
for q in g.permutation(len(cases)):
    r = cases[q]; c = float(r["clock"]); P = S.get(place(r["deployment"]), []); n = 0; dates = set()
    k = [p for p in P if min(abs(hour(p[2] + 1800) - hour(c)), 24 - abs(hour(p[2] + 1800) - hour(c))) <= 2 and min(abs(day(p[2]) - day(c)), 365.25 - abs(day(p[2]) - day(c))) <= 45]
    k = [k[i] for i in g.permutation(len(k))]; k.sort(key=lambda p: p[0] != r["deployment"])
    for d, i, t in k:
        if n == 3: break
        if int(t // 86400) in dates or {(d, i - 1), (d, i), (d, i + 1)} & used: continue
        used |= {(d, i - 1), (d, i), (d, i + 1)}; dates.add(int(t // 86400)); n += 1
        rows.append([len(rows), q, d, *[A[d][j][1] for j in (i - 1, i, i + 1)]])
    short += n < 3
# Second draw (note of 06:30 UTC in plan.md): the first block of every case stays, and so do blocks already read; in place of the others come two blocks with near whales for every case.
old = rows; first = {}; keep = []
for r in old:
    if r[1] not in first: first[r[1]] = r; keep.append(r)
    elif r[0] < 45: keep.append(r)
index = {f: (d, i) for d, F in A.items() for i, (_, f) in enumerate(F)}; used = {index[x] for r in keep for x in r[3:]}; rows = keep; n_old = len(keep); g2 = np.random.default_rng(SEED + 1); number = len(old); short = 0
for q in g2.permutation(len(cases)):
    r = cases[q]; c = float(r["clock"]); n = 0; dates = {int(A[x[2]][index[x[4]][1]][0] // 86400) for x in rows if x[1] == q}
    k = [p for p in S.get(place(r["deployment"]), []) if (p[0], p[1]) in LOUD and min(abs(hour(p[2] + 1800) - hour(c)), 24 - abs(hour(p[2] + 1800) - hour(c))) <= 2 and min(abs(day(p[2]) - day(c)), 365.25 - abs(day(p[2]) - day(c))) <= 45]
    k = [k[i] for i in g2.permutation(len(k))]; k.sort(key=lambda p: p[0] != r["deployment"])
    for d, i, t in k:
        if n == 2: break
        if int(t // 86400) in dates or {(d, i - 1), (d, i), (d, i + 1)} & used: continue
        used |= {(d, i - 1), (d, i), (d, i + 1)}; dates.add(int(t // 86400)); n += 1; rows.append([number, q, d, *[A[d][j][1] for j in (i - 1, i, i + 1)]]); number += 1
    short += n < 2
print("near-whale hours possible", len(LOUD), "| kept", n_old, "| added", len(rows) - n_old)
with open(DATA + "/pool.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow("block case deployment before middle after".split()); W.writerows(rows)
with open(DATA + "/pool-files.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["file"]); W.writerows([x] for r in rows for x in r[3:])
print("possible", {p: len(v) for p, v in S.items()}, "| blocks", len(rows), "| cases with fewer than three:", short, "| dates", len({(r[2], r[4][-21:-13]) for r in rows}))
