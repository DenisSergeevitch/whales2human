#!/usr/bin/env python3
"""How sure is the test? Recordings are drawn again by lot from the known ones of each place, with the places as far apart as they seem, or closer together.

    python3 power.py earlier.csv > power.txt
"""
import sys
import numpy as np
from rules import MAIN, chance, column, enough, load, middles, rest

R = load(sys.argv[1]); rng = np.random.default_rng(1); print("share of 200 tries with a chance of .025 or less, for", " and ".join(n for _, n in MAIN))
for apart in (1., .5):
    for m in (6, 10, 14):
        hit = []
        for k, _ in MAIN:
            p, _, v = middles(R, rest(R, column(R, k))); p, v = enough(p, v); w = v - (1 - apart) * np.array([np.mean(v[p == q]) - np.mean(v) for q in p]); P = np.repeat(sorted(set(p)), m); hit.append(np.mean([chance(P, np.concatenate([rng.choice(w[p == q], m) for q in sorted(set(p))]), 400, int(rng.integers(1 << 30))) <= .025 for _ in range(200)]))
        print(f"places {'as far apart as they seem' if apart == 1 else 'half as far apart'}, {m:2d} recordings each: " + " and ".join(f"{h:.2f}" for h in hit))
