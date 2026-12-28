#!/usr/bin/env python3
"""Heights of the copy against the angle, and the curves of the equation: python3 figure_sound.py steps.csv heights.png     needs matplotlib"""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from equation import handbook, loose
from forecast import KEPT, read

INK, SOFT, LINE, GRID, BLUE, ORANGE, BACK = "#0b0b0b", "#52514e", "#c3c2b7", "#e1e0d9", "#2a78d6", "#c2570c", "#fcfcfb"
PANELS = [("The Gulf of Mexico", "seven places, 440 to 2,150 m deep", ("S1", "S1 moved", "S3", "S3 moved", "S6", "S9", "S9 moved")),
          ("Pearl and Hermes B, Saipan, Kona", "flanks of islands in the Pacific, 630 to 1,170 m", ("PHR B", "Saipan", "Kona")),
          ("Wake, Pearl and Hermes A, Kauai, Tinian", "flanks of islands in the Pacific, 720 to 1,000 m", ("Wake", "PHR A", "Kauai", "Tinian"))]


def squeeze(y): return np.sign(y) * np.sqrt(np.abs(y))                       # so that small heights can be seen


if __name__ == "__main__":
    R = read(sys.argv[1]); plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11.5}); f, A = plt.subplots(3, 1, figsize=(8.6, 13.6), dpi=130, sharex=True); f.patch.set_facecolor(BACK); a = np.arange(2, 88.1, .5)
    for ax, (title, sub, places) in zip(A, PANELS):
        ax.set_facecolor(BACK); [ax.spines[s].set_visible(False) for s in ("top", "right", "left", "bottom")]; ax.tick_params(colors=SOFT, length=0); ax.axhline(0, color=LINE, lw=1.2)
        for name, y, color, at in (("mud", loose(a, *handbook(7.5)), BLUE, .045), ("fine sand", loose(a, *handbook(2.5)), ORANGE, .05)): ax.plot(a, squeeze(y.real), color=color, lw=2.4, alpha=.85); ax.text(86, squeeze(y.real[-1]) + at, name, color=color, fontweight="bold", ha="right")
        Q = [r for r in R if r["place"] in places and r["turned"] == r["turned"]]; ax.plot([r["angle"] for r in Q], squeeze(np.array([r["height"] / KEPT * np.cos(np.radians(r["turned"])) for r in Q])), "o", ms=6, mfc=INK, mec=BACK, mew=.8, alpha=.62)
        ticks = np.array([-.8, -.4, -.2, -.05, 0, .05, .2, .4, .8]); ax.set_yticks(squeeze(ticks)); ax.set_yticklabels([f"{abs(t):g}" for t in ticks]); ax.set_ylim(squeeze(-1.), squeeze(1.)); ax.set_xlim(0, 88); ax.grid(axis="y", color=GRID, lw=.7); ax.set_axisbelow(True)
        ax.set_title(title, loc="left", fontsize=14, fontweight="bold", color=INK, pad=26); ax.text(0, 1.03, f"{sub}. Each point is one whale at one angle, {len(Q)} points", transform=ax.transAxes, color=SOFT, fontsize=10.5); ax.text(87.5, .93, "right way up", color=SOFT, ha="right", va="top", fontsize=10); ax.text(87.5, -.93, "upside down", color=SOFT, ha="right", va="bottom", fontsize=10); ax.set_ylabel("height of the copy / click", color=SOFT)
    A[-1].set_xlabel("angle at which the sound meets the bottom, degrees (0 along it, 90 straight down)", color=SOFT); f.tight_layout(h_pad=2.); f.savefig(sys.argv[2], facecolor=BACK)
