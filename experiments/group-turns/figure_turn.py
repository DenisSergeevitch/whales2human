#!/usr/bin/env python3
"""The picture of the page. python3 figure_turn.py KNOWN NEW OUT.png     KNOWN, NEW: folders with the tables of turn.py"""
import sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import turn as T
from score import PLACES

BLUE, GREY, INK, SOFT = "#2a78d6", "#8a8984", "#0b0b0b", "#52514e"


def curve(folder):
    """Mean net way of the 12 minutes that begin 6 minutes after each moment, with 95% limits from encounters drawn by lot"""
    A = T.table(folder, "net"); M = sorted([0, *map(int, T.OTHERS)]); V = np.array([[v if not m else (o[list(q).index(m)] if m in q else np.nan) for m in M] for v, o, q in A.values()]); g = np.random.default_rng(3); b = np.array([np.nanmean(V[g.integers(0, len(V), len(V))], 0) for _ in range(4000)]); return np.array(M) / 60, np.nanmean(V, 0), np.percentile(b, 2.5, 0), np.percentile(b, 97.5, 0), len(V)


def gap(A): d = np.array([v - o.mean() for v, o, _ in A.values()]); b = np.random.default_rng(2).choice(d, (20000, len(d))).mean(1); return d.mean(), *np.percentile(b, [2.5, 97.5]), len(d)


known, new, out = sys.argv[1:]; plt.rcParams.update({"font.size": 11, "axes.edgecolor": "#c3c2b7", "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT}); fig, (p, q) = plt.subplots(1, 2, figsize=(13, 5.2), dpi=130, gridspec_kw=dict(width_ratios=[1.35, 1]))
for folder, colour, name, shift in ((known, GREY, "known sound", -.35), (new, BLUE, "new sound", .35)):
    x, y, a, b, n = curve(folder); i = list(x).index(0); p.plot(x[:i], y[:i], color=colour, lw=2); p.plot(x[i + 1:], y[i + 1:], color=colour, lw=2, label=f"{name}, {n} encounters"); p.errorbar(x[i] + shift, y[i], [[y[i] - a[i]], [b[i] - y[i]]], fmt="o", ms=9, color=colour, lw=2)
p.axhline(0, color="#c3c2b7", lw=1); p.axvline(0, color="#c3c2b7", lw=1, ls=":"); p.set_xlabel("moment, minutes from the call"); p.set_ylabel("net way of the lines 6 to 18 minutes after it"); p.set_title("After the call (dots) and after other moments (lines)", loc="left", fontsize=12); p.legend(frameon=False, loc="upper left"); lo, hi = p.get_ylim(); p.set_ylim(lo - .03, hi + .05); p.text(.995, .02, "up: more lines sink    down: more lines rise", transform=p.transAxes, ha="right", fontsize=9.5, color=SOFT)
place = lambda folder: {r["encounter"]: PLACES[r["deployment"]]["place"] for r in T.read(folder)}; K, N, k, n = T.table(known, "net"), T.table(new, "net"), place(known), place(new); names = [("all", None)] + [(s, s) for s in sorted(set(k.values()) | set(n.values()))]
for i, (name, s) in enumerate(names):
    for A, w, colour, up in ((K, k, GREY, -.14), (N, n, BLUE, .14)):
        B = {c: v for c, v in A.items() if s is None or w[c] == s}
        if B: m, a, b, z = gap(B); (q.plot([a, b], [i + up] * 2, color=colour, lw=2) if z > 2 else None); q.plot(m, i + up, "o", ms=9 if s is None else 7, color=colour); q.text(1.01, i + up, f"{z}", transform=q.get_yaxis_transform(), va="center", fontsize=9, color=SOFT)
q.axvline(0, color="#c3c2b7", lw=1); q.set_yticks(range(len(names)), [x for x, _ in names]); q.invert_yaxis(); q.set_xlabel("net way after the call less that after other moments"); q.set_title("Every place (right: encounters)", loc="left", fontsize=12)
for a in (p, q): a.spines[["top", "right"]].set_visible(False); a.grid(alpha=.25)
plt.tight_layout(); plt.savefig(out)
