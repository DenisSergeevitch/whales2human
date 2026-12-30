#!/usr/bin/env python3
"""Afterwards: do the two recordings with the most lines that were not confirmed tick in the sound itself? python3 two_heard.py > two_heard.txt      (reads 4 x 50 s of each from the archive)

The sounds of 6 to 14 dB: how many a second, and how well they stand on one clock of 45 to 55 a second (0 to 1; the best clock of this range is sought in each piece, so chance is given by the same search in as many times drawn at random, the highest of 100).
"""
import csv
import numpy as np
import places_here, read4 as r, finder4 as f
from after_here import TWO

w, rh = r.w, r.rh; w.PREFIX, w.BUCKET = places_here.HERE_; V = np.arange(45, 55, .005); g = np.random.default_rng(0)
def best(t): a = np.array([abs(np.exp(2j * np.pi * t * v).mean()) for v in V]); return a.max(), V[a.argmax()]
for q in csv.DictReader(open("test.csv")):
    k = f"p_{q['deployment']}_{w.stamp(q['file'])}"
    if k not in TWO: continue
    print(k)
    for a in (100, 700, 1300, 1900):
        x, _ = rh.cut(q["file"], int(q["bytes"]), a, a + 50); s = f.sounds(w.clicks(x)); t = s["t"][s["s"] < 14]
        if len(t) < 20: print(f"   from {a} s: {len(t)} sounds, too few"); continue
        b, v = best(t); print(f"   from {a} s: {len(t) / 50:.1f} a second; on a clock of {v:.2f} a second {b:.2f}, by chance at most {max(best(g.uniform(0, 50, len(t)))[0] for _ in range(100)):.2f}")
