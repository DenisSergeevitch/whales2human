#!/usr/bin/env python3
"""Draws planted.png: the estimate of the real whales beside the sets of whales that never met, without a push and with planted ones.

  figure.py        reads results/gate.csv and results/score.txt, needs numpy and matplotlib
"""
import argparse, csv, pathlib, re
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROWS = [("0.0", "all", "No push"), ("0.69", "all", "0.73 ms, every whale"), ("1.03", "all", "1.1 ms, every whale"), ("1.41", "all", "1.5 ms, every whale"), ("2.06", "all", "2.2 ms, every whale"),
        ("2.06", "nearest", "2.2 ms, only the nearest"), ("2.06", "all lasting", "2.2 ms, interval stays changed")]
INK, SOFT, GRID, NONE, PUSH, REAL = "#191919", "#666666", "#e6e6e6", "#8c8c8c", "#257de0", "#f47230"


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    sets = list(csv.DictReader(open(HERE / "results/gate.csv"))); real = float(re.search(r"^all: .*? ([+-][\d.]+) ms2", (HERE / "results/score.txt").read_text(), re.M)[1]); rng = np.random.default_rng(1)
    plt.rcParams.update({"font.family": "sans-serif", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK}); fig, ax = plt.subplots(figsize=(9, 4.9), dpi=160)
    for y, (push, who, name) in enumerate(ROWS):
        x = np.array([float(r["all_estimate"]) for r in sets if r["push_in_table_ms"] == push and r["who"] == who]); ax.scatter(x, y + rng.uniform(-.24, .24, len(x)), s=30, color=NONE if push == "0.0" else PUSH, edgecolor="white", linewidth=.6, zorder=3)
    ax.axvline(real, color=REAL, lw=2, zorder=4); ax.text(real + .06, -.72, f"the real whales, +{real:.2f}", color=INK, fontsize=11, fontweight="bold", va="center")
    ax.set_yticks(range(len(ROWS)), [f"{name}" for *_, name in ROWS]); ax.set_ylim(len(ROWS) - .45, -1.05); ax.set_xlim(-.8, 4.4); ax.set_xlabel("Estimate of the squared push, ms²"); ax.xaxis.grid(True, color=GRID, lw=.8, zorder=0); ax.tick_params(length=0)
    for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID); fig.suptitle("A push of 2.2 ms would have stood out", x=.012, y=.975, ha="left", fontsize=14, fontweight="bold"); fig.text(.012, .905, "Each dot is a set about as large as the real one, of whales that never met, without a push or with a planted one", ha="left", color=SOFT, fontsize=10.5)
    fig.subplots_adjust(left=.285, right=.985, top=.865, bottom=.12); fig.savefig(HERE / "planted.png")


if __name__ == "__main__": main()
