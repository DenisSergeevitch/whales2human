#!/usr/bin/env python3
"""One piece of sound from each place before and after its echoes were taken out, as the line finder sees it.

    python3 before_after.py FOLDER hours.csv OUT.png [PROCESSES]      FOLDER: the tables of read_steps.py. Reads about 60 MB of each chosen recording again

Which piece? At each place the clean recording that stands in the middle when they are put in order by the share of lines that are gone (the lower one of two), so neither the best nor the worst. The piece is the one that was cleaned for the count.
The picture: time from left to right, the delay behind the clicks from top to bottom. Dark where more sound than usual follows the clicks. A whale's echo is a line. The clicks themselves are not drawn, they would stand at 0.
"""
import csv, pathlib, sys
from multiprocessing import get_context
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.ndimage import gaussian_filter

FOLDER, HOURS, OUT = sys.argv[1:4]; PROCESSES = int(sys.argv[4]) if sys.argv[4:] else 4; sys.argv = [sys.argv[0], FOLDER]
import count_steps as c
import places
import leaving as l, read_hours as rh, whale as w
import read_steps as rs, remover as rm
from keep_clicks import PIECE
from read_islands import runs
from whales import echo_of, lines

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666", "axes.edgecolor": "#c4c4c4"})
RAMP = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#d5e5fb", "#8db9f0", "#257de0", "#0d3c78"]); NAMES = {"PHR A": "Pearl and Hermes A", "PHR B north": "Pearl and Hermes B, north", "PHR B south": "Pearl and Hermes B, south", "Wake east": "Wake, east", "Wake west": "Wake, west", "Ladd": "Ladd Seamount"}


def chosen():
    """place -> recording, piece, lines, lines gone."""
    R = [r for r in c.table("recordings") if not r["error"]]; place = {r["recording"]: r["place"] for r in R}; n = c.group(c.table("lines"), "recording"); size = {(r["deployment"], r["file"]): int(r["bytes"]) for r in csv.DictReader(open(HOURS))}; o = {}
    clean = {k for k, v in n.items() if (a := sum(q["sense"] == "1" for q in v)) >= c.LINES and sum(q["sense"] == "-1" for q in v) <= c.TURNED * a}; G = c.group([r for r in c.table("cleaned") if r["recording"] in clean], "recording")
    for p in c.ORDER:
        S = sorted((sum(int(q["new"]) for q in v) / len(v), k) for k, v in G.items() if place[k] == p)
        if S: _, k = S[(len(S) - 1) // 2]; r = next(r for r in R if r["recording"] == k); o[p] = r["file"], size[r["deployment"], r["file"]], int(G[k][0]["piece"]), len(G[k]), sum(int(q["new"]) for q in G[k]), k
    return o


def seen(z):
    """The table of the finder: every five seconds and two milliseconds, how much more sound than usual follows the clicks."""
    A, N = l.table(dict(L=z["L"], t=z["t"], s=z["s"]), len(z["L"]) / l.FB, 1); return gaussian_filter((A / np.maximum(N, 1)).T, (1., 1.))


def look(j):
    p, (name, size, piece, n, gone, k) = j; S = [(s, min(s + PIECE, b, w.length(name))) for a, b, _ in runs(name) for s in np.arange(a, min(b, w.length(name)) - 20, PIECE)]; x, _ = rh.cut(name, size, *S[piece])
    return p, k, n, gone, seen(w.clicks(x)), seen(rm.out_of_hunting(x, w, lines, echo_of, rs.find)[1])


def main():
    D = {q[0]: q[1:] for q in get_context("fork").Pool(PROCESSES).imap_unordered(look, chosen().items())}; P = [p for p in c.ORDER if p in D]; m = 5; rows = -(-len(P) // m); H = .55 + 4.2 * rows; f = plt.figure(figsize=(12.6, H), facecolor="white"); G = f.add_gridspec(rows, m, left=.055, right=.99, bottom=.5 / H, top=1 - .5 / H, wspace=.07, hspace=.27)
    for i, p in enumerate(P):
        k, n, gone, A, B = D[p]; top = max(.35, float(np.percentile(A[25:], 99.7))); g = G[i // m, i % m].subgridspec(2, 1, hspace=.17); X = [f.add_subplot(g[j]) for j in (0, 1)]; print(p, k, n, "lines,", gone, "gone")
        for a, M, word in ((X[0], A, "before"), (X[1], B, f"after: {gone} of {n} lines gone")):
            a.imshow(M, origin="upper", aspect="auto", extent=[0, M.shape[1] * l.COLUMN / 60, l.FAR, 0], cmap=RAMP, vmin=0, vmax=top, interpolation="nearest"); a.set_title(word, loc="left", fontsize=9, color="#666666", pad=3); a.tick_params(length=2, labelbottom=a is X[1], labelleft=i % m == 0)
            if i % m == 0: a.set_ylabel("ms after the click")
        X[0].text(0, 1.13, NAMES.get(p, p), transform=X[0].transAxes, fontsize=10, weight="bold", va="bottom"); X[1].set_xlabel("minutes")
    f.savefig(OUT, dpi=170)


if __name__ == "__main__": main()
