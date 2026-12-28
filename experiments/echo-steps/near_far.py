#!/usr/bin/env python3
"""How far is the distance of step 3 borne out? After the count and after the review of @sergey-nechaev (#4244), so it has no vote.

    python3 near_far.py new        (known for the rehearsal)

The whales of step 3 in three ranges of the distance that the echo gives, compared within a place: against the tones that the water swallows, and against how loud the clicks arrive (loudness above the noise plus the noise of the middle piece of the recording). The limit of 3 km is the one that T-2975 had set for the Gulf. Ranges: 95 of 100 draws of whole recordings.
Then step 4 once more: the days of a recorder keep their order and their series is only turned round, because wind and waves change slowly.
"""
import sys
from collections import Counter
import numpy as np
import count_steps as c

R = [r for r in c.table("recordings") if not r["error"]]; G = c.group(c.table("lines"), "recording"); place = {r["recording"]: r["place"] for r in R}; n = {k: Counter(q["sense"] for q in G[k]) for k in place}; clean = {k for k, v in n.items() if v["1"] >= c.LINES and v["-1"] <= c.TURNED * v["1"]}
noise = {k: float(np.median([float(q["noise_db"]) for q in v])) for k, v in c.group(c.table("pieces"), "recording").items()}; W = c.whales_away(clean, place); km, tones, loud = (np.array([x[i] for x in W]) for i in (2, 3, 4)); here = np.array([x[4] + noise[x[0]] for x in W]); g = np.unique([x[1] for x in W], return_inverse=True)[1]; rec = np.array([x[0] for x in W])
print(f"DISTANCE, {sys.argv[1]}: distance by the echo against the tones, and against how loud the clicks arrive")
for lo, hi in ((0, 99), (0, 3), (3, 99), (3, 8), (8, 99)):
    i = np.flatnonzero((km > lo) & (km <= hi)); names = sorted(set(rec[i])); at = [i[rec[i] == k] for k in names]; o = [c.drawn(names, lambda q, y=y: (lambda k: c.tie(km[k], y[k], np.unique(g[k], return_inverse=True)[1]))(np.concatenate([at[j] for j in q])), runs=2000) for y in (tones, here)]
    print(f"   {lo} to {hi if hi < 99 else '..'} km: {len(i):3d} whales in {len(names)} recordings, middle {np.median(km[i]):.1f} km, tones {o[0][0]:+.2f} ({o[0][1]:+.2f} to {o[0][2]:+.2f}), arriving {o[1][0]:+.2f} ({o[1][1]:+.2f} to {o[1][2]:+.2f}), middle {np.median(here[i]):.1f} dB")
X = sorted(c.tails_and_wind(clean, place), key=lambda x: (x["dep"], x["rec"][-15:])); a = lambda k: np.array([x[k] for x in X]); h = np.unique(a("dep"), return_inverse=True)[1]; rng = np.random.default_rng(5); print(f"\nWAVES: {len(X)} recordings of {h.max() + 1} recorders, their days in order and turned round")
for what in ("wind", "height"):
    p, q = c.centred(c.rankdata(a("tail")), h), c.centred(c.rankdata(a(what)), h); s = np.zeros(200000)
    for k in range(h.max() + 1): i = np.flatnonzero(h == k); s += np.array([np.roll(q[i], j) @ p[i] for j in range(len(i))])[rng.integers(0, len(i), len(s))]
    print(f"   {what}: {c.tie(a('tail'), a(what), h):+.2f}, chance {(1 + np.sum(s >= p @ q - 1e-9)) / (1 + len(s)):.5f}")
