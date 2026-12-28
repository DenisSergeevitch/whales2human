#!/usr/bin/env python3
"""Every pair of calls that starts less than half a second apart, drawn click by click, with the reason for each.

    python3 draw_pairs.py pairs.csv OUT.png "title" [explained.csv]
"""
import csv, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

GROUND = {"phr_b": (19.3, 5.), "hawaii": (13.3, 12.), "dep": (13.3, 14.)}      # latest copy off the ground in ms; how many dB weaker than the click it is at least, as the first count of T-2959 had it (Pearl and Hermes B .29 of the click taken twice as high, Hawaii K .12, mud of the Gulf .2). The mended count has .18 (.08 to .31) at Pearl and Hermes B; the larger one stays, as the careful side
FIRST, LATER, INK, SOFT = "#2a78d6", "#eb6834", "#0b0b0b", "#6b6a63"
GROUPS = [("surface", "A call and its echo off the sea surface"), ("either", "A call and its echo, off the surface or off the ground"), ("listed twice", "The same call, listed twice by the finder"), ("part", "Some clicks at one lag, not all"), ("two", "Two rhythms, no common lag: two whales"), ("row", "One call after the end of the other")]


def reason(r):
    """Group and words for a pair, from its kind, its lag and how much weaker the later call is."""
    late, weak = next(v for k, v in GROUND.items() if r["deployment"].startswith(k)); lag = abs(float(r["lag_ms"])); down = (float(r["first_db"]) - float(r["second_db"])) * (-1 if float(r["lag_ms"]) < 0 else 1); n, m = int(r["at_one_lag"]), min(int(r["clicks_first"]), int(r["clicks_second"]))
    if r["kind"] == "copy":
        if lag < 1: return "listed twice", f"{n} of {m} clicks are the very same ones"
        loud = f"{down:.0f} dB weaker" if down >= .75 else f"{-down:.0f} dB louder" if down <= -.75 else "as loud"
        if lag > late: return "surface", f"{lag:.1f} ms later, too late for the ground, {loud}"
        if down < weak: return "surface", f"{lag:.1f} ms later, {loud}: too loud for this ground"
        return "either", f"{lag:.1f} ms later, {loud}"
    if r["kind"] == "part": return "part", f"{n} of {m} clicks at one lag of {lag:.1f} ms: an echo cut wrongly, or chance"
    if r["kind"] == "row": return "row", f"begins {float(r['apart_ms']):.0f} ms after the other"
    return "two", f"at most {n} of {m} clicks fit one lag"


def main(path, out, title, table=None):
    R = [dict(r, **dict(zip(("group", "reason"), reason(r)))) for r in csv.DictReader(open(path))]; rows = []
    for g, name in GROUPS:
        Q = sorted([r for r in R if r["group"] == g], key=lambda r: abs(float(r["lag_ms"])) if g in ("surface", "either") else float(r["apart_ms"]))
        if Q: rows += [(None, f"{name} ({len(Q)})")] + [(r, None) for r in Q]
    echo = {(r["deployment"], r["file"], round(float(r["start"]) + (0 if float(r["lag_ms"]) < 0 else float(r["apart_ms"]) / 1e3), 3)) for r in R if r["group"] in ("surface", "either")}
    for r in R:
        if r["group"] in ("two", "row", "part") and any((r["deployment"], r["file"], round(float(r["start"]) + x, 3)) in echo for x in (0., float(r["apart_ms"]) / 1e3)): r["reason"] += "; one is an echo from above"
    if table:
        with open(table, "w", newline="") as f: W = csv.DictWriter(f, "deployment file start apart_ms lag_ms first_db second_db group reason".split(), extrasaction="ignore", lineterminator="\n"); W.writeheader(); W.writerows(r for r, _ in rows if r)
    n = len(rows); fig, ax = plt.subplots(figsize=(13, .27 * n + 1.9), dpi=110); far = 1500
    for i, (r, head) in enumerate(rows):
        y = -i
        if head: ax.text(-20, y - .08, head, fontsize=10.5, fontweight="bold", color=INK, va="center"); continue
        a = np.r_[0, np.cumsum([float(g) for g in r["gaps_first"].split()])]; b = float(r["apart_ms"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps_second"].split()])]
        ax.plot([0, far], [y, y], color="#ececea", lw=.8, zorder=0)
        ax.scatter(a[a <= far], np.full((a <= far).sum(), y + .13), s=26, marker="|", color=FIRST, lw=2.2, zorder=3); ax.scatter(b[b <= far], np.full((b <= far).sum(), y - .15), s=26, marker="|", color=LATER, lw=2.2, zorder=3)
        ax.text(far + 20, y, r["reason"], fontsize=8.8, color=INK, va="center"); ax.text(-20, y, f"{r['deployment']}  {r['file'][-15:].split('.')[0]}  {float(r['start']):.0f} s", fontsize=8, color=SOFT, va="center", ha="right")
    ax.set_xlim(-20, far); ax.set_ylim(-n + .3, 1.2); ax.set_yticks([]); ax.set_xticks(range(0, far + 1, 250)); ax.tick_params(colors=SOFT, labelsize=9); ax.set_xlabel("ms after the first click", color=SOFT, fontsize=9.5)
    for s in ("top", "left", "right"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#c9c8c2"); fig.subplots_adjust(left=.2, right=.665, top=1 - 1.25 / (.27 * n + 1.9), bottom=.55 / (.27 * n + 1.9))
    h = .27 * n + 1.9; fig.text(.012, 1 - .33 / h, title, fontsize=14, fontweight="bold", color=INK, va="center"); fig.text(.012, 1 - .68 / h, "Each row is one pair of calls, each stroke one click.", fontsize=10.5, color=INK, va="center")
    fig.text(.012, 1 - .98 / h, "▌", fontsize=10, color=FIRST, va="center"); fig.text(.024, 1 - .98 / h, "the call that begins first", fontsize=10, color=INK, va="center"); fig.text(.19, 1 - .98 / h, "▌", fontsize=10, color=LATER, va="center"); fig.text(.202, 1 - .98 / h, "the later one. An echo repeats the row above it, moved a little to the right.", fontsize=10, color=INK, va="center")
    fig.savefig(out, facecolor="white"); plt.close(fig); Image.open(out).convert("RGB").quantize(64).save(out); print({g: sum(r["group"] == g for r in R) for g, _ in GROUPS})


if __name__ == "__main__": main(*sys.argv[1:])
