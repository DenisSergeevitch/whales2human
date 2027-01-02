#!/usr/bin/env python3
"""Every whale of step 3 and every recording of step 4, one dot each: python3 pictures.py FOLDER counted.csv OUT

distance.png  each whale: how far away its echo puts it, and how much duller its clicks are. The line falls as the books say, 5.1 dB a km, through the middle of the whales up to 2 km
waves.png     each recording: the wind of its hours and the tail of the echo. Only recorders with two recordings or more, as in the count
"""
import pathlib, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

FOLDER, COUNTED, OUT = sys.argv[1:4]; sys.argv = [sys.argv[0], FOLDER, COUNTED]
import count_steps as c

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": "#c4c4c4", "axes.linewidth": .8, "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666"})
BLUE, ORANGE, SOFT, PALE = "#257de0", "#f47230", "#666666", "#c9c9c9"; BOOKS = -5.1
NAMES = {"PHR A": "Pearl and Hermes A", "PHR B north": "Pearl and Hermes B, north", "PHR B south": "Pearl and Hermes B, south", "Wake east": "Wake, east", "Wake west": "Wake, west", "Ladd": "Ladd Seamount"}


def tidy(a):
    a.grid(color="#ececec", lw=.7); a.set_axisbelow(True)
    for s in ("top", "right"): a.spines[s].set_visible(False)


def panels(P, wide=5, high=2.6):
    n = -(-len(P) // wide); H = .95 + high * n; f, X = plt.subplots(n, wide, figsize=(12.6, H), sharex=True, sharey=True, squeeze=False, facecolor="white"); f.subplots_adjust(.055, .62 / H, .99, 1 - .33 / H, wspace=.08, hspace=.24)
    for a in X.flat[len(P):]: a.axis("off")
    for a, p in zip(X.flat, P): tidy(a); a.set_title(NAMES.get(p, p), loc="left", fontsize=10, weight="bold", pad=5)
    return f, X


def main():
    R = [r for r in c.table("recordings") if not r["error"]]; place = {r["recording"]: r["place"] for r in R}; L = c.group(c.table("lines"), "recording"); clean = {k for k, v in L.items() if (a := sum(q["sense"] == "1" for q in v)) >= c.LINES and sum(q["sense"] == "-1" for q in v) <= c.TURNED * a}
    W = c.whales_away(clean, place); P = [p for p in c.ORDER if any(x[1] == p for x in W)]; f, X = panels(P); top = np.ceil(max(x[3] for x in W) / 5) * 5; low = np.floor(min(x[3] for x in W) / 5) * 5
    for a, p in zip(X.flat, P):
        d, y = (np.array([x[i] for x in W if x[1] == p]) for i in (2, 3)); near = d <= c.NEAR
        if near.sum() >= 3: g = np.linspace(.25, 3.5, 60); z = np.median(y[near] - BOOKS * d[near]); a.plot(g, z + BOOKS * g, color=ORANGE, lw=1.6, zorder=2)
        a.plot(d, y, "o", ms=5.5, color=BLUE, alpha=.75, mec="white", mew=.6, zorder=3); a.set(xscale="log", xlim=(.25, 20), ylim=(low, top)); a.set_xticks([.3, 1, 3, 10], ["0.3", "1", "3", "10"]); a.minorticks_off()
        a.text(.98, .97, f"{len(d)} whales" + (f", {c.tie(d, y, np.zeros(len(d), int)):+.2f}" if len(d) > 3 else ""), transform=a.transAxes, ha="right", va="top", fontsize=8.5, color=SOFT)
    f.supxlabel("km to the whale, by the delay of its echo", fontsize=9.5, color=SOFT, y=.012); f.supylabel("25 to 40 kHz less 10 to 16 kHz, dB", fontsize=9.5, color=SOFT, x=.008); f.savefig(pathlib.Path(OUT) / "distance.png", dpi=170); print("distance.png", len(W), "whales,", len(P), "places")

    X4 = c.tails_and_wind(clean, place); D = sorted({x["dep"] for x in X4}, key=lambda d: (c.ORDER.index(next(x["place"] for x in X4 if x["dep"] == d)), d)); f, X = panels(D, 6, 2.2); t = np.exp([x["tail"] for x in X4])
    for a, d in zip(X.flat, D):
        q = [x for x in X4 if x["dep"] == d]; w, y = np.array([x["wind"] for x in q]), np.exp([x["tail"] for x in q]); a.plot(w, y, "o", ms=6, color=BLUE, alpha=.8, mec="white", mew=.6, zorder=3); a.set(yscale="log", xlim=(0, 15), ylim=(min(t) * .8, max(t) * 1.25)); a.set_xticks([0, 5, 10]); a.set_yticks([2, 4, 8, 16], ["2", "4", "8", "16"]); a.minorticks_off()
        a.set_title(NAMES.get(q[0]["place"], q[0]["place"]).replace("Pearl and Hermes", "P&H").replace(",", "") + f", recorder {d[-2:]}", loc="left", fontsize=8.5, weight="bold", pad=4); a.text(.98, .04, f"{len(q)} recordings" + (f", {c.tie(w, y, np.zeros(len(q), int)):+.2f}" if len(q) > 3 else ""), transform=a.transAxes, ha="right", va="bottom", fontsize=8, color=SOFT)
    f.supxlabel("wind of the same hours, m/s", fontsize=9.5, color=SOFT, y=.012); f.supylabel("tail of an echo 200 ms after its click, ms", fontsize=9.5, color=SOFT, x=.008); f.savefig(pathlib.Path(OUT) / "waves.png", dpi=170); print("waves.png", len(X4), "recordings,", len(D), "recorders")


if __name__ == "__main__": main()
