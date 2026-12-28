#!/usr/bin/env python3
"""Draws steps.png: how often each length of a gap stands in the Pacific table, on the coarse days and on all other days, for gaps of 150 to 250 ms.

  figure.py TABLE        TABLE is pacific_coda_data.csv of S02. Needs matplotlib"""
import pathlib, sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import coarse

INK, SOFT, BAR, LOW, HIGH = "#1f2430", "#5d6675", "#2a78d6", 150, 250


def main():
    if len(sys.argv) != 2 or sys.argv[1] == "--help": return print(__doc__)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    head, rows = coarse.read(sys.argv[1]); flags, gaps, when = coarse.coarse(head, rows); clicks = head.index("nclicks"); found = {True: Counter(), False: Counter()}
    for r, flag in zip(rows, flags):
        d = coarse.day(r[when])
        if d is None or not flag and coarse.FIRST <= d <= coarse.LAST: continue                 # fine rows of the coarse months are in neither picture
        found[flag].update(round(1000 * float(r[i])) for i in gaps[:int(float(r[clicks])) - 1] if r[i] not in ("", "NA") and float(r[i]) > 0)
    plt.rcParams.update({"font.family": "sans-serif", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": "#c9ced6"})
    fig, axes = plt.subplots(2, 1, figsize=(8.6, 4.9), sharex=True, gridspec_kw=dict(hspace=.42))
    for ax, flag, name in zip(axes, (True, False), ("21 days from June 1992 to April 1993: almost only nine lengths", "All other days: every length")):
        x = range(LOW, HIGH + 1); ax.bar(x, [found[flag][k] for k in x], width=.8, color=BAR, linewidth=0); ax.set_title(name, loc="left", fontsize=12.5, fontweight="bold", color=INK, pad=8)
        ax.spines[["top", "right", "left"]].set_visible(False); ax.tick_params(length=0); ax.yaxis.grid(True, color="#e6e9ee", linewidth=.8); ax.set_axisbelow(True); ax.locator_params(axis="y", nbins=4); ax.set_xlim(LOW - 1, HIGH + 1); ax.set_ylabel("gaps")
        if flag: [ax.annotate(f"{k}", (k, found[flag][k]), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=10, color=SOFT) for k in x if found[flag][k] > 200]
        if flag: ax.set_ylim(0, 1.18 * max(found[flag][k] for k in x))
    axes[1].set_xticks([150, 175, 200, 225, 250]); axes[1].set_xlabel("time between two clicks, in ms")
    fig.savefig(HERE / "steps.png", dpi=130, bbox_inches="tight", facecolor="white"); print({flag: sum(found[flag][k] for k in range(LOW, HIGH + 1)) for flag in found}, "gaps drawn")


if __name__ == "__main__": main()
