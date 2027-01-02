"""How often does the rule by the ends call one whale two? Made after the score, no vote.

    python3 one_whale.py NAME=tracks.pkl [...]          tracks as for ends.py. one-whale.txt

One track is one whale as far as our program can tell. A silence is cut out of it: the end of its first part and the start of its second part are placed as in ends.py,
and the rule asks whether a whale could have swum from the one to the other. The first part ends where the silence of 1 to 2, 2 to 4 or 4 to 8 minutes has the most track around it."""
import pickle
import sys

import numpy as np

import ends
from again import FAST, A

NAMES = {n: s for s, v in A.SEASONS.items() for n in v}
rng, rows = np.random.default_rng(4), []
for s in sys.argv[1:]:
    name, path = s.split("=")
    for f, v in enumerate(pickle.load(open(path, "rb"))["files"].values()):
        for w in v[0]:
            if ends.hunting(w) is None:
                continue
            p, a = w["paired"], np.radians(w["az"])
            t, x, y = w["t"][p], (w["r"] * np.cos(a))[p], (w["r"] * np.sin(a))[p]
            o = np.argsort(t)
            t, x, y = t[o], x[o], y[o]
            for k, (lo, hi) in enumerate(((60, 120), (120, 240), (240, 480))):
                gap = rng.uniform(lo, hi)
                cut = t[0] + (t[-1] - t[0] - gap) / 2
                m, n = t <= cut, t >= cut + gap
                if cut - t[0] < ends.LONG or m.sum() < ends.FEWEST or n.sum() < ends.FEWEST:
                    continue
                e, b = ends.place(t[m][::-1], x[m][::-1], y[m][::-1]), ends.place(t[n], x[n], y[n])
                way = np.hypot(e[0] - b[0], e[1] - b[1])
                rows.append((NAMES[name] == "test", k, way - FAST * (b[3] - e[2] + 1), way / (b[3] - e[2]), float(np.median(w["r"][p])), name.startswith("ble508")))
r = np.array(rows, float)
for test, say in ((1, "test seasons"), (0, "development")):
    for k, gap in enumerate(("1 to 2", "2 to 4", "4 to 8")):
        q = r[(r[:, 0] == test) & (r[:, 1] == k)]
        print(f"{say}, {gap} min cut out: {len(q)} tracks. One whale called two: " + ", ".join(f"{np.mean(q[:, 2] > z):.1%} with {z} m to spare" for z in (0, 150, 300, 600)) + f". Middle speed over ground {np.median(q[:, 3]):.1f} m/s")
print("\nspare way with which one whale is called two in 1%, by distance, both spans of seasons apart (m):")
for test, say in ((1, "test"), (0, "development")):
    q = r[r[:, 0] == test]
    print(f"  {say}: " + ", ".join(f"{lo} to {lo + 500} m away {max(np.percentile(q[m, 2], 99), 0):.0f} ({m.sum()})" for lo in range(0, 4000, 500) if (m := (q[:, 4] >= lo) & (q[:, 4] < lo + 500)).sum()))
print()
q = r[r[:, 0] == 1]
for lo, hi in ((0, 1000), (1000, 2000), (2000, 3000), (3000, 4000)):
    m = (q[:, 4] >= lo) & (q[:, 4] < hi)
    print(f"  test seasons, {lo} to {hi} m away: {np.mean(q[m, 2] > 300):.1%} of {m.sum()} with 300 m to spare")
