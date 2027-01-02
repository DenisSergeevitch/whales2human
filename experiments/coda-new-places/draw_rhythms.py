#!/usr/bin/env python3
"""python3 draw_rhythms.py OUT.png DominicaCodas.csv"""
import sys
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from rhythms import table, RULES
O = table(sys.argv[2]); HOME = {"slows at the end": ("Blake Escarpment", 8), "gets faster": ("Gulf of Mexico", 6), "even, pause, one more": ("Gulf of Mexico", 5)}
P = ["Blake Escarpment", "Gulf of Mexico", "Dominica, clan EC1", "Dominica, clan EC2", "Pearl and Hermes Reef B", "Ladd Seamount"]
F, A = plt.subplots(3, 2, figsize=(13, 9), gridspec_kw=dict(width_ratios=[1.5, 1], hspace=.5, wspace=.42), facecolor="white")
for (name, f, ns), (a, b) in zip(RULES, A):
    home, n = HOME[name]; K = [g for p, m, g, _ in O if p == home and m == n and f(g)]; pick = np.random.default_rng(2).permutation(len(K))[:14]
    for j, i in enumerate(pick): t = np.r_[0, np.cumsum(K[i])]; a.plot(t, [j] * n, "o", color="#9aa3ad", ms=4)
    m = np.median(K, 0); t = np.r_[0, np.cumsum(m)]; a.plot(t, [-2.2] * n, "o", color="#2a78d6", ms=9)
    for x, g in zip((t[1:] + t[:-1]) / 2, m): a.text(x, -4.4, f"{1e3 * g:.0f}", ha="center", va="center", fontsize=9, color="#333")
    a.set_ylim(-5.4, 14); a.set_xlim(-.05, 1.55); a.set_yticks([]); a.set_title(f"{name.capitalize()}: {n} clicks, {home}", loc="left", fontsize=12, fontweight="bold")
    slow = name == "slows at the end"; V = []
    for p in P: X = [g for q, k, g, _ in O if q == p and k in ns and (not slow or np.median(g) >= .09)]; V.append((p, sum(bool(f(g)) for g in X), len(X)))
    y = np.arange(len(P))[::-1]; s = [100 * c / k for _, c, k in V]; b.barh(y, s, .58, color="#2a78d6"); b.set_yticks(y, P, fontsize=9); b.set_xlim(0, max(s) * 1.5)
    for yy, v, (_, c, k) in zip(y, s, V): b.text(v + max(s) * .02, yy, f"{v:.1f}  ({c} of {k})", va="center", fontsize=9)
    b.set_title(f"of 100 codas with {' to '.join(map(str, sorted({min(ns), max(ns)})))} clicks" + (" and a middle gap of 90 ms or more" if slow else ""), loc="left", fontsize=10)
    for x in (a, b): [x.spines[q].set_visible(False) for q in ("top", "right", "left")]; x.tick_params(left=False)
F.text(.125, .035, "Seconds from the first click. Grey: single codas drawn by lot. Blue: the middle one, its gaps in thousandths of a second.", fontsize=10)
F.savefig(sys.argv[1], dpi=110, bbox_inches="tight", metadata={"Software": None})
