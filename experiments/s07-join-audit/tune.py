"""Detector tuning on positive-control clips only (PLAN.md, 'Detector').

usage: python3 -I tune.py D OUT_DIR      (writes OUT_DIR/tune.csv)
Tuning set = odd-numbered PC clips (44.1k mono, 120k); held-out = even PC clips.
Objective per grid point = mean[joined row supported] - mean[decoy supported],
supported = anchored f >= 0.8 (first click within 0.5 s +- 5 ms, scales 0.99/1/1.01).
"""
import csv
import itertools
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (PAD, block, best_anchored, detect, envelopes, inputs, inventory,
                    load_dc, load_map, pattern, read_wav)

S07, DCF = inputs(sys.argv[1])
OUT = os.path.join(sys.argv[2], "tune.csv")
dc = load_dc(DCF)
inv = inventory(S07)
jm = load_map()
pcs = sorted(c for c in jm if block(c, inv) in ("44.1k mono", "120k") and dc[jm[c]]["ok"] and dc[jm[c]]["n"] >= 3)
byn = {}
for ln, r in dc.items():
    if r["ok"]:
        byn.setdefault(r["n"], []).append(ln)

K, REL, SEP, TOL = (6, 10, 15), (0.05, 0.1, 0.2), (5, 10, 20), (0.002, 0.003)
grid = list(itertools.product(K, REL, SEP, TOL))
acc = {(g, half): [0, 0, 0] for g in grid for half in ("odd", "even")}  # n, join, decoy
for c in pcs:
    row = dc[jm[c]]
    rng = random.Random(7 * 100000 + c)
    pool = [ln for ln in byn[row["n"]] if dc[ln]["date"] != row["date"]]
    dec = dc[rng.choice(pool)]
    x, fs = read_wav(f"{S07}/{c}.wav")
    e = envelopes(x, fs, 0.5)
    half = "odd" if c % 2 else "even"
    pj, pd = pattern(row["ici"]), pattern(dec["ici"])
    for k, rel in itertools.product(K, REL):
        for sep in SEP:
            dets = [detect(e[:, ch], fs, k, sep, rel)[0] for ch in range(e.shape[1])]
            for tol in TOL:
                fj = max(best_anchored(d, pj, PAD, 0.005, 0.00025, tol, (0.99, 1.0, 1.01))[0] for d in dets) / row["n"]
                fd = max(best_anchored(d, pd, PAD, 0.005, 0.00025, tol, (0.99, 1.0, 1.01))[0] for d in dets) / dec["n"]
                a = acc[((k, rel, sep, tol), half)]
                a[0] += 1
                a[1] += fj >= 0.8
                a[2] += fd >= 0.8
rows = []
for g in grid:
    o, e_ = acc[(g, "odd")], acc[(g, "even")]
    rows.append(dict(k=g[0], rel=g[1], sep_ms=g[2], tol_ms=g[3] * 1000,
                     odd_n=o[0], odd_join=round(o[1] / o[0], 4), odd_decoy=round(o[2] / o[0], 4),
                     odd_obj=round((o[1] - o[2]) / o[0], 4),
                     even_n=e_[0], even_join=round(e_[1] / e_[0], 4), even_decoy=round(e_[2] / e_[0], 4),
                     even_obj=round((e_[1] - e_[2]) / e_[0], 4)))
# selection: max odd objective; ties -> larger k, larger sep, smaller tol
best = max(rows, key=lambda r: (r["odd_obj"], r["k"], r["sep_ms"], -r["tol_ms"]))
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]) + ["chosen"])
    w.writeheader()
    for r in rows:
        w.writerow(dict(r, chosen=int(r is best)))
print("PC clips", len(pcs), "odd", sum(c % 2 for c in pcs))
print("chosen", {k: best[k] for k in ("k", "rel", "sep_ms", "tol_ms")},
      "odd", best["odd_join"], best["odd_decoy"], "even", best["even_join"], best["even_decoy"])
for r in sorted(rows, key=lambda r: -r["odd_obj"])[:8]:
    print(r)
