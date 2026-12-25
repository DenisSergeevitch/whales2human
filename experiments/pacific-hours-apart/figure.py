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
np.seterr(invalid="ignore")
T, F = C.Table(sys.argv[1]), C.Table(sys.argv[1])
m = F.y < np.log(.8)
for k, v in list(vars(F).items()):
    if isinstance(v, np.ndarray):
        setattr(F, k, v[m])
F.rec, F.week = np.unique(F.dep, return_inverse=True)[1], np.unique(F.week, return_inverse=True)[1]
fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw=dict(width_ratios=(1, 1.35)))
P = np.exp(T.y)
a.hist(P[P < .8], np.arange(.35, .81, .05), color="#1f5f8b"), a.hist(P[P >= .8], np.arange(.8, 1.21, .05), color="#c9803a")
a.set_xlabel("seconds between clicks"), a.set_ylabel("pieces of 20 s")
a.set_title("Two kinds of whales: most click twice a second,\nsome once, probably large males", fontsize=10)
bins = ((.4, .9), (.9, 1.6), (1.6, 3.1), (3.1, 6.1), (6.1, 12), (12, 24), (24, 72), (72, 240))
for t, c, d, n in ((T, "#777777", -.1, "all whales"), (F, "#1f5f8b", .1, "only paces below 0.8 s (after the score)")):
    r = np.array([C.like(t, t.usual(t.y), t.pairs(w)) for w in bins])
    b.errorbar(np.arange(len(bins)) + d, r[:, 0], [r[:, 0] - r[:, 1], r[:, 2] - r[:, 0]], fmt="o-", lw=1, color=c, capsize=3, label=n)
b.axvspan(.5, 2.5, color="#e8e2d0", zorder=0, lw=0), b.axhline(0, color="k", lw=.8)
b.text(1.5, .72, "planned test", ha="center", fontsize=8), b.set_ylim(-.15, .78)
b.set_xticks(range(len(bins)), [f"{x:g} to\n{y:g} h" for x, y in bins], fontsize=8)
b.set_ylabel("likeness (1 same pace, 0 strangers)"), b.legend(frameon=False, fontsize=8, loc="upper right")
b.set_title("How alike are two pieces heard at one place this far apart?", fontsize=10)
for x in (a, b):
    x.spines[["top", "right"]].set_visible(False)
fig.tight_layout(), fig.savefig(sys.argv[2], dpi=120)
