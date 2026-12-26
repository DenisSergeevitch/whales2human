#!/usr/bin/env python3
"""What comes back from below the sea floor: python3 figure_layers.py layers.csv layers.png          needs matplotlib

Shade: energy that comes back from this depth, over that of the first return (layers.py). A sketch: rough ground to the side of the spot also sends late sound.
"""
import csv, sys
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from figure_rank import ISLANDS, NAME
from figure_sound import BACK, INK, SOFT

ROWS = "S6", "S3", "S9", "S1", "S3 moved", "S1 moved", None, "Wake", "PHR A", "Kona", "PHR B", "Saipan"

if __name__ == "__main__":
    T = {}; [T.setdefault(r["place"], []).append([float(r[k]) for k in ("metres_down", "energy_over_first")]) for r in csv.DictReader(open(sys.argv[1]))]; T = {p: np.array(v).T for p, v in T.items()}
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12}); f, ax = plt.subplots(figsize=(10.4, 5.9), dpi=125); f.patch.set_facecolor(BACK); ax.set_facecolor(BACK); [ax.spines[s].set_visible(False) for s in ax.spines]; ax.tick_params(colors=SOFT, length=0); M = LinearSegmentedColormap.from_list("blue", ["#f3f6fb", "#a9c8f0", "#2a78d6", "#0c3567"])
    for i, p in enumerate(ROWS):
        if p is None: continue
        z, m = T[p]; y = len(ROWS) - i; j = z >= 0; im = ax.imshow(np.clip(m[j], 0, None)[None], extent=(-.125, 9.125, y - .36, y + .36), aspect="auto", cmap=M, vmin=0, vmax=.5, interpolation="nearest")
        ax.text(-.3, y, NAME.get(p, p if p in ISLANDS else f"Gulf, {p}"), ha="right", va="center", color=INK, fontweight="bold" if p in ISLANDS else "normal")
    ax.set_xlim(-.2, 9.2); ax.set_ylim(.4, len(ROWS) + .6); ax.set_yticks([]); ax.set_xticks(range(10)); ax.set_xlabel("metres under the sea floor", color=SOFT); b = f.colorbar(im, ax=ax, fraction=.03, pad=.02, ticks=[0, .25, .5]); b.outline.set_visible(False); b.ax.tick_params(colors=SOFT, length=0); b.ax.set_yticklabels(["nothing", "a quarter", "half or more"]); b.set_label("energy, over that of the first return", color=SOFT); f.tight_layout(); f.savefig(sys.argv[2], facecolor=BACK)
