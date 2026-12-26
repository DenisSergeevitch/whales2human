#!/usr/bin/env python3
"""Every whale that was followed for three minutes or more: how far away its echoes put it, and how many of its high tones the water has swallowed.

    python3 draw_distance.py minutes.csv.gz OUT.png "title" [every_distance.csv]

Left: the distance from the echo off the sea surface alone, every whale taken to be 430 m deep. Right: from both echoes, nothing taken for granted; whales without a way of the ground's copy are missing there.
A dot off the middle line on the left gets a reason. "Higher up": brighter than its distance says, and both echoes put the whale above 300 m, so it is nearer than we took it to be.
"""
import csv, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
import judge

INK, SOFT = "#0b0b0b", "#6b6a63"
WIDE, FEW, HIGH = 6., 30, 300.                          # dB off the middle line; clicks; m
G = [("line", f"within {WIDE:.0f} dB of the middle line", "#2a78d6"), ("higher", "brighter: both echoes put it higher up, so nearer", "#1baf7a"), ("few", f"off the line, fewer than {FEW} clicks", "#9a988f"), ("bright", "brighter, not explained", "#e34948"), ("dull", "duller: it may face away", "#eda100")]


def panel(ax, d, y, g, title, below):
    o = np.argsort(d); ax.plot(d[o], judge.middle(y, d)[o], color=INK, lw=1.4, zorder=2)
    for h, name, q in G: k = g == h; ax.scatter(d[k], y[k], s=26, color=q, edgecolor="white", lw=.6, zorder=3)
    ax.set_xscale("log"); t = [.2, .5, 1, 2, 5, 10]; ax.set_xticks(t, [f"{v:g}" for v in t]); ax.minorticks_off(); ax.set_xlim(.12, 20); ax.set_xlabel(below, color=SOFT); ax.grid(color="#ececea", lw=.8); ax.set_axisbelow(True); ax.tick_params(colors=SOFT); ax.set_title(title, loc="left", fontsize=11.5, fontweight="bold", color=INK); [s.set_visible(False) for s in ax.spines.values()]


def main(path, out, title, table=None):
    W = {}; [W.setdefault((r["deployment"], r["file"], r["whale"]), []).append(r) for r in csv.DictReader(judge.text(path)) if r["bands"]]; W = {k: M for k, M in W.items() if len(M) >= 3}; X = judge.tones([r for M in W.values() for r in M], 4, 2); K = list(W); assert len(X) == len(K)
    d, y = np.array([x[1] for x in X]), np.array([x[2] for x in X]); n = np.array([sum(int(m["clicks"]) for m in W[k]) for k in K]); off = y - judge.middle(y, d); c = judge.corr(X); z, near = np.full(len(K), np.nan), np.full(len(K), np.nan)
    for i, k in enumerate(K):
        if W[k][0]["way_right"] != "": a = judge.both(np.array([float(m["surface"]) for m in W[k]]), np.array([float(m["way_right"]) for m in W[k]]), judge.DEPTH[k[0]]); near[i], z[i] = np.median(a[0]) / 1e3, np.median(a[1])
    g = np.where(np.abs(off) <= WIDE, "line", np.where((off > 0) & (z < HIGH), "higher", np.where(n < FEW, "few", np.where(off > 0, "bright", "dull")))); two = np.isfinite(near); back = np.full(len(K), np.nan); back[two] = y[two] - judge.middle(y[two], near[two])
    if table:
        with open(table, "w", newline="") as f: T = csv.writer(f, lineterminator="\n"); T.writerow("deployment file whale minutes clicks km tones_db off_line_db group km_both depth_both off_line_both_db".split()); say = lambda v, q: "" if np.isnan(v) else round(float(v), q); T.writerows([*k, len(W[k]), m, round(a, 3), round(b, 2), round(e, 2), h, say(p, 3), say(q, 0), say(r, 2)] for k, m, a, b, e, h, p, q, r in zip(K, n, d, y, off, g, near, z, back))
    fig, ax = plt.subplots(1, 2, figsize=(13, 7.6), dpi=110, sharey=True); panel(ax[0], d, y, g, f"From the surface echo alone: {len(d)} whales", "km from the microphone, every whale taken to be 430 m deep"); panel(ax[1], near[two], y[two], g[two], f"From both echoes: {two.sum()} whales", "km from the microphone, nothing taken for granted"); ax[0].set_ylabel("dB, tones from 25 to 40 kHz less those from 10 to 16 kHz", color=SOFT)
    fig.subplots_adjust(left=.065, right=.985, top=.84, bottom=.235, wspace=.05); fig.text(.012, .965, title, fontsize=14, fontweight="bold", color=INK, va="center"); fig.text(.012, .925, "Each dot is one whale. Sea water swallows high tones, more on a longer way. So if the echoes tell the distance, the dots must fall to the right.", fontsize=10.2, color=INK, va="center"); fig.text(.62, .142, "left", fontsize=9.5, color=SOFT, ha="right"); fig.text(.80, .142, "still 6 dB off on the right", fontsize=9.5, color=SOFT, ha="right")
    for i, (h, name, q) in enumerate(G): yy = .115 - .024 * i; k = g == h; fig.text(.075, yy, "●", fontsize=11, color=q, va="center"); fig.text(.092, yy, name, fontsize=9.8, color=INK, va="center"); fig.text(.62, yy, str(int(k.sum())), fontsize=9.8, color=INK, va="center", ha="right"); fig.text(.80, yy, f"{int((np.abs(back[k & two]) > WIDE).sum())} of {int((k & two).sum())}", fontsize=9.8, color=INK, va="center", ha="right")
    fig.savefig(out, facecolor="white"); plt.close(fig); Image.open(out).convert("RGB").quantize(256).save(out); r = lambda a, b: float(np.corrcoef(judge.rank(a), judge.rank(b))[0, 1]); print(len(d), "whales, rank", f"{c[0]:+.2f} ({c[1]:+.2f} to {c[2]:+.2f})", {h: int((g == h).sum()) for h, _, _ in G}, "| both echoes:", int(two.sum()), "whales, rank", f"{r(near[two], y[two]):+.2f}, the same whales by the surface echo alone {r(d[two], y[two]):+.2f}; more than {WIDE:.0f} dB off: {int((np.abs(off[two]) > WIDE).sum())} before, {int((np.abs(back[two]) > WIDE).sum())} after")


if __name__ == "__main__": main(*sys.argv[1:])
