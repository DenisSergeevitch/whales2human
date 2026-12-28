#!/usr/bin/env python3
"""The figure of the page: python3 figure.py figure.png     needs matplotlib and the tables beside it"""
import csv
import pathlib
import sys
from collections import defaultdict
from multiprocessing import Pool

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import compare as c
import length

HERE = pathlib.Path(__file__).resolve().parent
INK, SOFT, LINE, GRID, BLUE, ORANGE, BACK = "#0b0b0b", "#52514e", "#c3c2b7", "#e1e0d9", "#2a78d6", "#c2570c", "#fcfcfb"


def read(name):
    return list(csv.DictReader(open(HERE / name)))


def dress(a, title, sub, x, y):
    a.set_facecolor(BACK)
    for s in ("top", "right", "left"):
        a.spines[s].set_visible(False)
    a.spines["bottom"].set_color(LINE)
    a.tick_params(colors=SOFT, length=0)
    a.grid(axis="y", color=GRID, lw=.7)
    a.set_axisbelow(True)
    a.set_title(title, loc="left", fontsize=14.5, fontweight="bold", color=INK, pad=44)
    a.text(0, 1.035, sub, transform=a.transAxes, color=SOFT, fontsize=11, linespacing=1.35)
    a.set_xlabel(x, color=SOFT)
    a.set_ylabel(y, color=SOFT)


def name(a, text, at, to, color):
    a.annotate(text, at, to, color=color, fontweight="bold", arrowprops=dict(arrowstyle="-", color=color, lw=.8))


def days(rows, names):
    U = c.join(rows, names)
    g = np.array([u["deployment"] for u in U])
    k = np.array([np.sum(g == q) > 1 for q in g])
    return {n: np.array([u[n] for u, q in zip(U, k) if q]) for n in names}, np.unique(g[k], return_inverse=True)[1]


plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
f, A = plt.subplots(3, 1, figsize=(8.4, 14.4), dpi=130, gridspec_kw=dict(height_ratios=[1, 1.05, .95]))
f.patch.set_facecolor(BACK)

S = defaultdict(list)
for r in read("shapes.csv"):
    S[r["sea"]].append([float(r[k]) for k in ("ms", "low", "middle", "high", "days", "height")])
S = {k: np.array(v).T for k, v in S.items()}
for sea, color in (("calm", BLUE), ("rough", ORANGE)):
    x, lo, m, hi = S[sea][:4]
    A[0].fill_between(x, 100 * lo, 100 * hi, color=color, alpha=.13, lw=0)
    A[0].plot(x, 100 * m, color=color, lw=2.2)
at = lambda sea, x: 100 * np.interp(x, S[sea][0], S[sea][2])
name(A[0], f"rough sea, waves of {S['rough'][5, 0]:.1f} m", (7.7, at("rough", 7.7)), (9.2, 62), ORANGE)
name(A[0], f"calm sea, waves of {S['calm'][5, 0]:.1f} m", (3.3, at("calm", 3.3)), (5.2, 86), BLUE)
A[0].set(xlim=(-2.5, 20), ylim=(0, 112), xticks=range(0, 21, 5), yticks=[0, 50, 100])
dress(A[0], "1. Rough water gives the echo a longer tail", f"Echoes of whale clicks off the sea surface, in the {S['calm'][4, 0]:.0f} calmest and the {S['rough'][4, 0]:.0f}\nroughest of 83 encounters. Bands: the middle half of them",
      "milliseconds after the echo begins", "loudness, % of the peak")

weather, lags = {r["call"]: r for r in read("weather.csv")}, defaultdict(dict)
for r in read("lags.csv"):
    lags[r["call"]][int(r["hours"])] = r
H = sorted(next(iter(lags.values())))
rows = [{**r, "wind": weather[r["call"]]["wind"], **{f"{k}{h}": lags[r["call"]][h][k] for h in H for k in ("wind", "height")}} for r in read("waves.csv")]
x, g = days(rows, ["value", "wind"] + [f"{k}{h}" for h in H for k in ("wind", "height")])
winds, deep = np.array(length.WINDS), 1365                                          # m, the microphone of the middle day
with Pool() as pool:
    band = {whale: length.grid(pool, whale, deep, length.far(whale, deep, 200.)) for whale in (300, 900)}
A[1].fill_between(winds, band[300], band[900], color=INK, alpha=.1, lw=0)
for whale, there, to in ((300, 7.8, (6.2, 3.0)), (900, 7.3, (5.2, 10.6))):
    A[1].plot(winds, band[whale], color=INK, lw=1.4)
    name(A[1], f"computed, whale {whale} m deep", (there, np.interp(there, winds, band[whale])), to, INK)
A[1].plot(x["wind"], np.exp(x["value"]), "o", ms=8, color=BLUE, mec=BACK, mew=1.2, alpha=.9)
A[1].set(xlim=(0, 10.2), ylim=(0, 12))
dress(A[1], "2. It is nearly as long as physics says", f"Each dot is one recorder day, {len(g)} on {g.max() + 1} recorders. The lines come from the measured\nslopes of the sea (Cox and Munk 1954), nothing is fitted to the dots",
      "wind from the weather record, m/s", "length of the tail, ms")

t = np.array(H) / 24
near = np.abs(t) <= 4.01
R = {k: np.array([c.tie(x["value"], x[f"{k}{h}"], g) for h in H]) for k in ("wind", "height")}
A[2].axhline(0, color=LINE, lw=1)
A[2].axvline(0, color=LINE, lw=1)
A[2].plot(t[near], R["wind"][near], color=BLUE, lw=2.2)
A[2].plot(t[near], R["height"][near], color=ORANGE, lw=2.2)
name(A[2], "height of the waves", (.15, R["height"][H.index(3)]), (.75, .82), ORANGE)
name(A[2], "wind", (-.25, R["wind"][H.index(-6)]), (-1.35, .82), BLUE)
A[2].set(xlim=(-4, 4), ylim=(-.15, .95), xticks=range(-4, 5), yticks=[0, .5])
A[2].set_xticklabels([{-4: "4 days\nearlier", 0: "same\nhour", 4: "4 days\nlater"}.get(q, str(abs(q))) for q in range(-4, 5)])
A[2].set_yticklabels(["0", "0.5"])
dress(A[2], "3. The sea of the last hours fits best", "How well tail and weather go together, 1 = fully, 0 = not at all,\nif we take the weather of other hours and days", "weather taken so long before or after the whales were heard", "agreement")

f.tight_layout(h_pad=2.6)
f.savefig(sys.argv[1], facecolor=BACK)
