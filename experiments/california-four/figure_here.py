#!/usr/bin/env python3
"""The picture of the page, from the tables: python3 figure_here.py LIST FOLDER OUT.png"""
import collections, pathlib, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import count_here as c

F = pathlib.Path(sys.argv[2]) / "mended"; T = [r for r in c.table(sys.argv[1]) if r["kind"] == "whales"]; name = lambda r: "p_" + r["deployment"] + "_20" + "_".join(r["file"].split("/")[-1].split(".")[0].split("_")[-2:]); place = {name(r): r["place"] for r in T}; L = [r for r in c.table(F / "islands-said.csv.gz") if r["recording"] in place]
n = collections.Counter(place.values()); H, S, N = (collections.Counter() for _ in range(3))
for f in ("old", "new"):
    q = [r for r in L if r["finder"] == f]
    for h in c.halves(q): H[f, place[h["recording"]]] += 1
    for r in q: N[f, place[r["recording"]]] += 1; S[f, place[r["recording"]]] += c.sure(r)
P = sorted(n, key=lambda p: -H["new", p]); INK, SOFT, GRID, COL = "#1f1f1c", "#6b6a64", "#e4e3de", dict(old="#8a8983", new="#2a6fbb"); plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.edgecolor": GRID})
fig, A = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True, facecolor="white")
for a, title, v, fmt in ((A[0], "Half-minutes with a confirmed echo", lambda f, p: H[f, p], "{:.0f}"), (A[1], "Of 100 lines, how many are confirmed", lambda f, p: 100 * S[f, p] / N[f, p], "{:.0f}")):
    top = max(v(f, p) for f in COL for p in P)
    for i, p in enumerate(P):
        x = {f: v(f, p) for f in COL}; a.plot([x["old"], x["new"]], [i, i], color=GRID, lw=3, zorder=1); near = min(x, key=x.get)
        for f in COL: a.scatter(x[f], i, s=75, color=COL[f], edgecolor="white", linewidth=1.5, zorder=3); a.annotate(fmt.format(x[f]), (x[f], i), xytext=(-9 if f == near else 9, 0), textcoords="offset points", ha="right" if f == near else "left", va="center", fontsize=9, color=SOFT)
    a.set_xlim(-.09 * top, 1.12 * top); a.set_title(title, loc="left", fontsize=11, fontweight="bold"); a.grid(axis="x", color=GRID, lw=.8); a.set_axisbelow(True); [s.set_visible(False) for s in a.spines.values()]; a.tick_params(length=0, colors=SOFT)
A[1].axvline(50, color=INK, lw=1, ls=(0, (4, 3))); A[1].annotate("50 asked of all\nplaces together", (50, 1.32), xytext=(4, 0), textcoords="offset points", fontsize=8.5, color=SOFT, va="bottom")
A[0].set_yticks(range(len(P)), [f"{p.replace('SOCAL ', 'Site ')} ({n[p]} recordings)" if n[p] > 1 else f"{p.replace('SOCAL ', 'Site ')} (1 recording)" for p in P], color=INK); A[0].set_ylim(len(P) - .4, -.6)
fig.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=COL[f], ms=8, label=t) for f, t in (("old", "version 3"), ("new", "mended version 4"))], loc="lower left", ncol=2, frameon=False, bbox_to_anchor=(.12, -.01)); fig.tight_layout(rect=(0, .06, 1, 1)); fig.savefig(sys.argv[3], dpi=170, metadata={"Software": None})
