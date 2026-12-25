"""Draws hours-apart.png from pieces.csv.   python3 -I figure.py pieces.csv hours-apart.png"""
import importlib.util
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

spec = importlib.util.spec_from_file_location("score", Path(__file__).resolve().parent / "score.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
T = C.Table(sys.argv[1])
z, p = T.usual(T.y), T.pairs(C.NEAR)
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=(1.25, 1)))
bins = ((.4, .9), (.9, 1.6), (1.6, 3.1), (3.1, 6.1), (6.1, 12), (12, 24), (24, 72), (72, 240))
for k, w in enumerate(bins):
    q = T.pairs(w)
    if len(set(T.week[q[0]])) >= 5:
        r = C.like(T, z, q)
        a.errorbar(k, r[0], [[r[0] - r[1]], [r[2] - r[0]]], fmt="o", color="#1f5f8b" if .9 <= w[0] < 3 else "#8aa9bd", capsize=3)
a.axhline(0, color="k", lw=.8)
a.axhspan(.15, .22, color="#e0a030", alpha=.25, lw=0, label="Gulf of Mexico, 0.5 to 3.1 h (T-2666)")
a.set_xticks(range(len(bins)), [f"{x:g}–{y:g}" for x, y in bins], fontsize=8)
a.set_xlabel("hours between the two pieces"), a.set_ylabel("likeness of pace (1 same, 0 strangers)"), a.legend(frameon=False, fontsize=8)
a.set_title("How alike are two whales' paces?", fontsize=10)
S = sorted(set(T.place[p[0]]), key=lambda g: -(T.place[p[0]] == g).sum())
for k, g in enumerate(S):
    q = tuple(v[T.place[p[0]] == g] for v in p)
    n = len(set(T.week[q[0]]))
    if n >= 5:
        r = C.like(T, z, q)
        b.errorbar(r[0], k, xerr=[[r[0] - r[1]], [r[2] - r[0]]], fmt="o", color="#1f5f8b", capsize=3)
    b.text(1.02, k, f"{len(q[0])} pairs, {n} wk", transform=b.get_yaxis_transform(), va="center", fontsize=8)
b.axvline(0, color="k", lw=.8)
b.set_yticks(range(len(S)), S), b.invert_yaxis(), b.set_xlabel("likeness, 0.9 to 3.1 h apart"), b.set_title("By place", fontsize=10)
for x in (a, b):
    x.spines[["top", "right"]].set_visible(False)
fig.tight_layout(), fig.savefig(sys.argv[2], dpi=130)
