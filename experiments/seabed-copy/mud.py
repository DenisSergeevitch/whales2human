#!/usr/bin/env python3
"""The mud of the Gulf in two numbers: how heavy is it, and how fast is sound in it, both over the water?

    python3 mud.py steps.csv > mud.txt

For every pair of density and speed the equation gives a height for each angle, below zero when upside down. The pair with the smallest squares against the medians in steps of the angle wins. Its loss is that of fine silt.
Where the height goes through zero, at the turn-over angle t, the equation ties the two numbers together: sin² t = (1/speed² - 1) / (density² - 1). So the turn-over alone gives the speed for each density.
Ranges: 90%, by drawing the recordings again and again.
"""
import sys, warnings
import numpy as np
from equation import handbook, loose
from forecast import KEPT, read, turnover

warnings.simplefilter("ignore")
GULF = "S1", "S1 moved", "S3", "S3 moved", "S6", "S9", "S9 moved"
DENSITY, SPEED, A = np.arange(1.02, 2.001, .02), np.arange(.95, 1.0501, .0025), np.arange(0, 90.5, .5)
R = np.array([[loose(A, r, n, handbook(6.5)[2]).real for n in SPEED] for r in DENSITY])


def fit(Q):
    S = {}
    for q in Q:
        if q["turned"] == q["turned"]: S.setdefault(int(np.log(max(np.sin(np.radians(q["angle"])), .02)) / .3), []).append(q)
    a = np.rint(2 * np.array([np.median([q["angle"] for q in v]) for v in S.values()])).astype(int); h = np.array([np.median([q["height"] / KEPT * np.cos(np.radians(q["turned"])) for q in v]) for v in S.values()]); w = np.sqrt([len(v) for v in S.values()])
    e = ((R[:, :, a] - h) ** 2 * w).sum(2) / w.sum(); i, j = np.unravel_index(np.argmin(e), e.shape); return DENSITY[i], SPEED[j], np.sqrt(e[i, j])


if __name__ == "__main__":
    X = read(sys.argv[1]); rng = np.random.default_rng(1); print("place     steps   density over water    speed over water      misfit | turn-over, degrees | speed that goes with it for a density of 1.15, 1.3, 1.45, 1.6")
    for p in [*GULF, "all seven"]:
        Q = [q for q in X if q["place"] == p or (p == "all seven" and q["place"] in GULF)]; F = sorted({q["recording"] for q in Q}); r, n, e = fit(Q); t = turnover(Q)[0]; B, T = [], []
        for _ in range(300): Z = [q for f in rng.choice(F, len(F)) for q in Q if q["recording"] == f]; B.append(fit(Z)[:2]); T.append(turnover(Z)[0])
        B = np.quantile(B, [.05, .95], 0); T = np.nanquantile(T, [.05, .95]); print(f"{p:9s} {len(Q):5d}   {r:5.2f} ({B[0, 0]:.2f} to {B[1, 0]:.2f})   {n:6.4f} ({B[0, 1]:.4f} to {B[1, 1]:.4f}) {e:6.3f} | {t:4.1f} ({T[0]:4.1f} to {T[1]:4.1f}) | " + " ".join(f"{1 / np.sqrt(1 + np.sin(np.radians(t)) ** 2 * (d * d - 1)):.4f}" for d in (1.15, 1.3, 1.45, 1.6)))
