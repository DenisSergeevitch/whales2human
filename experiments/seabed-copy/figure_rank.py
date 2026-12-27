#!/usr/bin/env python3
"""The twelve places by the height at 22 degrees or more, and what is known of their ground.

    python3 figure_rank.py ground.csv forecast.csv forecast_clean.csv rank.png                          needs matplotlib
    python3 figure_rank.py ground.csv forecast_mended.csv forecast.csv rank_mended.png "the first count, before two slips were mended"

Filled: the first table. Open: the second one, by default the first count without the steps that may be the whale's own second pulse (second_pulse.py). Lines: 90% ranges of the first table.
"""
import csv, sys
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from compare import TWELVE
from figure_sound import BACK, BLUE, GRID, INK, LINE, SOFT

NAME = {"PHR B": "Pearl and Hermes B", "PHR A": "Pearl and Hermes A"}
ISLANDS = "PHR B", "PHR A", "Saipan", "Kona", "Wake"
NOTE = {"PHR B": "rock dredged 10 and 12 km away", "Saipan": "rock dredged 2 km away", "Kona": "out of place: a world map says sediment, but is\nunsure. The ship's sonar at the spot says hard", "PHR A": "out of place: rock dredged 4 km away.\nThe ship's sonar at the spot says rather soft", "Wake": "out of place: rock on photos within 10 km.\nNo sonar map reaches the spot"}

if __name__ == "__main__":
    known = {r["place"]: r["word"] for r in csv.DictReader(open(sys.argv[1])) if r["decides"] == "yes"}; A, B = [{r["place"]: {k: float(r[k]) for k in ("steep", "steep_low", "steep_high")} for r in csv.DictReader(open(f))} for f in sys.argv[2:4]]; P = sorted(TWELVE, key=lambda p: A[p]["steep"]); OPEN = sys.argv[5] if sys.argv[5:] else "without the whale's own second pulse"; X = max(.385, max(a["steep_high"] for a in A.values()) + .02)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12}); f, ax = plt.subplots(figsize=(10.4, 7.6), dpi=125); f.patch.set_facecolor(BACK); ax.set_facecolor(BACK); [ax.spines[s].set_visible(False) for s in ax.spines]; ax.tick_params(colors=SOFT, length=0)
    for i, p in enumerate(P):
        a, b, rock = A[p], B[p], known[p] == "rock"; c, m = (INK, "s") if rock else (BLUE, "o"); ax.plot([a["steep_low"], a["steep_high"]], [i, i], color=c, lw=2, alpha=.35, solid_capstyle="round"); ax.plot(b["steep"], i, m, mfc="none", mec=c, mew=1.7, ms=13); ax.plot(a["steep"], i, m, mfc=c, mec=BACK, mew=.8, ms=9.5)
        ax.text(-.008, i, NAME.get(p, p if p in ISLANDS else f"Gulf, {p}"), ha="right", va="center", color=INK, fontweight="bold" if p in ISLANDS else "normal")
        if p in NOTE: ax.text(X, i, NOTE[p], ha="left", va="center", color=INK if "\n" in NOTE[p] else SOFT, fontsize=10.8, linespacing=1.25)
    ax.set_yticks([]); ax.set_xlim(0, .72); ax.set_ylim(-.7, len(P) - .3); ax.set_xticks([0, .1, .2, .3]); ax.set_xticklabels(["0", "0.1", "0.2", "0.3"]); [ax.plot([v, v], [-.7, len(P) - .4], color=LINE if v == 0 else GRID, lw=1.1 if v == 0 else .8, zorder=0) for v in (0, .1, .2, .3)]
    ax.set_xlabel("height of the copy / click at 22 degrees or more", color=SOFT, x=.26); H = [plt.Line2D([], [], ls="none", marker="s", mfc=INK, mec=BACK, ms=10), plt.Line2D([], [], ls="none", marker="o", mfc=BLUE, mec=BACK, ms=10), plt.Line2D([], [], ls="none", marker="o", mfc="none", mec=SOFT, mew=1.7, ms=12)]
    f.legend(H, ["known as rock", "known as mud or sediment", "open: " + OPEN], loc="upper left", bbox_to_anchor=(.03, .995), ncol=3, frameon=False, fontsize=11.5, labelcolor=INK, handletextpad=.4, columnspacing=1.8); f.tight_layout(rect=(0, 0, 1, .955)); f.savefig(sys.argv[4], facecolor=BACK)
