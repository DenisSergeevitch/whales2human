#!/usr/bin/env python3
"""Layers under the sea floor: what comes back after the first return?

    python3 layers.py layers.csv ways.pkl [ways.pkl ...] > layers.txt

A layer z metres down sends its copy (10 + z) / 10 times as late as the sea floor does, at every angle, if sound is about as fast in the mud as in the water. So the courses of all whales of a place can be laid over each other on the scale of depth.
For every whale and step of the angle: energy in slices of .25 m, over that of the first return. Then the mean over all of a place, each no more than 2, and how many of them stand 3 times over their noise there.
"""
import csv, pickle, sys, warnings
import numpy as np
import region
from first_return import GOOD, STEPS, X, course, first
from pairs import axis
from way import ZERO, smooth

Z = np.arange(-1.5, 9.01, .25)
warnings.simplefilter("ignore")

if __name__ == "__main__":
    W = [w for f in sys.argv[2:] for w in pickle.load(open(f, "rb")) if w["score"] >= GOOD and w["tries"] < 3]; G = {}; rng = np.random.default_rng(1)
    for w in W:
        D = axis(w["rate"])[2]; w["still"] = np.maximum(np.quantile(np.array([smooth(m["E"][ZERO]) for m in w["M"]]), .4, 0), 0); seen = np.nonzero(w["each"] > 0)[0]
        for a, b in zip(STEPS[:-1], STEPS[1:]):
            k = [i for i in seen if a <= w["D"][i] < b]
            if len(k) < 3 or a < 1.8: continue                                      # at flatter angles a metre is less than a tenth of a millisecond
            y, g = course(w, k, D); s = first(y, g); h = region.mic(w["place"]); at = np.log(1 + Z / h) + s; e = np.interp(at, X, y, left=np.nan, right=np.nan); n = np.interp(at, X, g, left=np.nan, right=np.nan); top = np.interp(s, X, y); far = np.exp(at) * np.median(w["D"][k]) > 19.; e[far] = np.nan; G.setdefault(w["place"], []).append((w["file"], np.clip(e / top, -.5, 2), e > 3 * n, np.isfinite(e)))
    with open(sys.argv[1], "w", newline="") as f:
        o = csv.writer(f); o.writerow(["place", "metres_down", "energy_over_first", "low", "high", "share_that_stands_out", "steps"])
        for p, Q in sorted(G.items()):
            if len(Q) < 5: continue
            E, S, N = np.array([q[1] for q in Q]), np.array([q[2] for q in Q]), np.array([q[3] for q in Q]); F = np.array([q[0] for q in Q]); u = np.unique(F); mean = lambda i: np.nanmean(E[i], 0); m = mean(np.arange(len(Q))); B = np.array([mean(np.concatenate([np.flatnonzero(F == x) for x in rng.choice(u, len(u))])) for _ in range(300)]); lo, hi = np.nanquantile(B, [.05, .95], 0); c = S.sum(0) / np.maximum(N.sum(0), 1)
            for i, z in enumerate(Z): o.writerow([p, f"{z:.2f}", *(f"{v:.3f}" for v in (m[i], lo[i], hi[i], c[i])), int(N[:, i].sum())])
            k = [i for i in range(1, len(Z) - 1) if Z[i] >= .75 and m[i] >= m[i - 1] and m[i] > m[i + 1] and lo[i] > .5 * max(.02, np.median(m[Z < -.5])) and c[i] >= .25]; print(f"{p:9s} {len(Q):3d} steps of {len(u):2d} recordings | " + ("; ".join(f"{Z[i]:.2f} m down: {m[i]:.2f} ({lo[i]:.2f} to {hi[i]:.2f}) of the first return's energy, stands out in {c[i]:.0%}" for i in k) or "no layer that stands out in a quarter of the steps") + f" | before the sea floor (-1.5 to -.5 m): {np.nanmean(m[Z < -.4]):.2f}")
