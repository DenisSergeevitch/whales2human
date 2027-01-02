#!/usr/bin/env python3
"""The figure of the page.  draw.py OUT FIGURE.png"""
import pathlib
import sys

import matplotlib
import numpy as np

import after
import ticks

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DOUBLE, USUAL, INK, SOFT = "#257de0", "#f47230", "#191919", "#666666"


def draw(out, target):
    out = pathlib.Path(out); d = after.load(out, "virginia,listed"); new = after.load(out, "fresh"); rows = ticks.read(out / "virginia-all.csv")
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": "#cccccc", "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left", "axes.titlesize": 11})
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.4))
    a = ax[0, 0]; pick = lambda f, n: sorted([r for r in d if f(r)], key=lambda r: r["noise"])[:n]
    for i, (r, c) in enumerate([(r, DOUBLE) for r in pick(lambda r: r["role"] == "slow" and ticks.double(r), 3)] + [(r, USUAL) for r in pick(lambda r: r["role"] == "usual" and not ticks.double(r), 3)]):
        m = r["mean"][100:420] / abs(r["mean"]).max(); a.plot(np.arange(len(m)) / 16 - 3.75, m - 1.7 * i, color=c, lw=1.2); a.text(16.4, -1.7 * i + 0.15, f"{r['recording'][6:8]}.{r['recording'][4:6]}.{r['recording'][:4]}", color=SOFT, fontsize=8, ha="right")
    a.set(title="Mean click of six trains: slow (top), usual (bottom)", xlabel="milliseconds", yticks=[], xlim=(-3.75, 16.5)); a.spines["left"].set_visible(False)
    a = ax[0, 1]
    for low, high, c, name in ((1.5, 3, DOUBLE, "slow, 1.5 to 3 s"), (0.35, 1.4, USUAL, "usual, 0.35 to 1.4 s")):
        h = [(int(r["recording"][9:11]) - 4) % 24 for r in rows if low <= r["interval"] < high]; n = np.histogram(h, np.arange(25))[0] / len(h) * 100; n = np.roll(n, 12); a.step(np.arange(25), np.r_[n, n[-1]], where="post", color=c, lw=2, label=f"{name} ({len(h):,} trains)")
    a.set(title="When they come", xlabel="hour of the day, summer time (UTC less 4 h)", ylabel="% of trains", xticks=range(0, 25, 4), xticklabels=[12, 16, 20, 0, 4, 8, 12], ylim=(0, 17)); a.legend(frameon=False, fontsize=9, loc="upper left")
    for a, (n, depth) in zip(ax[1], after.DEPTH.items()):
        x = [r for r in new if r["recorder"] == n and ticks.double(r)]; c, mid = after.curve(x); late, early = 2000 * depth / after.SPEED, 1000 * (np.hypot(2 * depth, after.AWAY) - after.AWAY) / after.SPEED
        a.axvspan(early, late, color="#e4e4e4", lw=0); a.plot(mid, (c - np.median(c)) * 1e4, color=DOUBLE, lw=2); a.set(title=f"{depth} m deep: sound after the click, {len(x)} new trains", xlabel="milliseconds after the click", ylabel="energy, ten-thousandths of the click", ylim=(-1, 2.2)); a.text(early - 6, 2.1, "due here if the caller\nis on the floor,\n0 to 40 m away", color=SOFT, fontsize=8.5, ha="right", va="top")
    plt.tight_layout(); plt.savefig(target, dpi=110)


if __name__ == "__main__":
    draw(*sys.argv[1:])
