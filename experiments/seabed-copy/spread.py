#!/usr/bin/env python3
"""How firm is the number of the test? The recordings of every place are drawn again by lot, as many as there are, and the twelve places are ranked anew. 2,000 times.

    python3 spread.py ground.csv steps.csv [more tables of steps ...] > spread.txt

Added on 26 December 2026, after the test. compare.py asks how often chance does as well. This one asks how far the answer moves if other recordings of the same places had been heard.
"""
import csv, sys
import numpy as np
from compare import HARD, TWELVE, alike

if __name__ == "__main__":
    known = {r["place"]: r["word"] for r in csv.DictReader(open(sys.argv[1])) if r["decides"] == "yes"}; h = [HARD[known[p]] for p in TWELVE]
    print("rank correlation of the height at 22 degrees or more with the known ground, twelve places\n\ntable                      the test   drawn again: middle   90% of the draws   below .3, a no by the plan   recordings behind each place")
    for f in sys.argv[2:]:
        D = {p: {} for p in TWELVE}; rng = np.random.default_rng(1); B = []
        for r in csv.DictReader(open(f)):
            if float(r["angle"]) >= 22 and r["place"] in D: D[r["place"]].setdefault(r["recording"], []).append(float(r["height"]))
        K = [[D[p][q] for q in sorted(D[p])] for p in TWELVE]; test = alike([np.median(np.concatenate(k)) for k in K], h)
        for _ in range(2000): B.append(alike([np.median(np.concatenate([k[i] for i in rng.integers(0, len(k), len(k))])) for k in K], h))
        print(f"{f:26s} {test:+8.2f} {np.median(B):+16.2f} {np.quantile(B, .05):+16.2f} to {np.quantile(B, .95):+.2f} {100 * np.mean(np.array(B) < .3):15.0f} of 100 draws      " + ", ".join(f"{p} {len(k)}" for p, k in sorted(zip(TWELVE, K), key=lambda x: (len(x[1]), x[0]))))
