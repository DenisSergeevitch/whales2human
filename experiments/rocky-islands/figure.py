#!/usr/bin/env python3
"""The pictures places.png, course.png, both.png and sonar.png from the tables beside this program: python3 figure.py counted.csv courses.csv FOLDER [sonar.csv known_three.csv]"""
import csv, pathlib, sys
from collections import defaultdict
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import islands
import rules
from rules import column, rest
from verdict import NUMBERS, PLACE, RECORDINGS, load, rule2, strengths, units

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#c4c4c4", "axes.linewidth": .8, "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666"})
BLUE, ORANGE, INK, SOFT, PALE = "#257de0", "#f47230", "#191919", "#666666", "#b9d5f6"
NAMES = {"PHR A": "Pearl and\nHermes A", "PHR B": "Pearl and\nHermes B", "PHR B north": "Pearl and\nHermes B,\nnorth", "PHR B south": "Pearl and\nHermes B,\nsouth", "Wake east": "Wake,\neast", "Wake west": "Wake,\nwest"}


def tidy(a):
    a.grid(color="#ececec", lw=.7); a.set_axisbelow(True)
    for s in ("top", "right"): a.spines[s].set_visible(False)


def middles(R, k):
    """place, hydrophone: its recordings, the angle taken out, moved back to the usual height of the number."""
    y = rest(R, column(R, k)) + np.median(column(R, k)); A = defaultdict(lambda: defaultdict(list)); [A[r["place"], r["hydrophone"]][r["recording"]].append(v) for r, v in zip(R, y)]; return {u: np.array([np.median(v) for v in x.values()]) for u, x in A.items()}


def places(R, out):
    """A column for each hydrophone, side by side for each place."""
    M = {k: middles(R, k) for k in ("all_db", "stretch")}; U = {k: units(R, k) for k in M}; order = sorted({p for p, _ in M["all_db"]}, key=lambda p: (-np.median([np.median(v) for (q, _), v in M["all_db"].items() if q == p]), p)); f, A = plt.subplots(2, 1, figsize=(12.4, 7.4), sharex=True, facecolor="white"); f.subplots_adjust(.062, .1, .99, .845, hspace=.1)
    for a, k in zip(A, M):
        x = 0; ticks = []
        for p in order:
            H = sorted(h for q, h in M[k] if q == p); full = [np.median(M[k][p, h]) for h in H if len(M[k][p, h]) >= RECORDINGS]
            if full: a.plot([x - .45, x + len(H) - .55], [np.median(full)] * 2, color=ORANGE, lw=2, zorder=2, solid_capstyle="butt")
            for i, h in enumerate(H): v = M[k][p, h]; e = len(v) >= RECORDINGS; a.plot(np.full(len(v), x + i) + np.linspace(-.18, .18, len(v))[np.argsort(np.argsort(v * 1.7 % 1))], v, "o", color=PALE, ms=4, mec="white", mew=.4, zorder=3); a.plot(x + i, np.median(v), "o", color=BLUE if e else "white", ms=8.5, mec="white" if e else BLUE, mew=1.2, zorder=4); ticks.append((x + i, h))
            if a is A[0]: a.text(x + (len(H) - 1) / 2, 1.02, NAMES.get(p, p), transform=a.get_xaxis_transform(), ha="center", va="bottom", fontsize=9.5, weight="bold", linespacing=1.05)
            x += max(len(H), 2.2) + .6 if len(H) == 1 else len(H) + .8; a.axvline(x - .85, color="#dcdcdc", lw=.8, zorder=1)
        tidy(a); a.grid(axis="x", visible=False)
    A[1].set_xticks([t for t, _ in ticks], [h for _, h in ticks], fontsize=8.5); A[1].set_xlim(-.7, x - .9); A[0].set_ylabel("what comes back, in dB of the click"); A[1].set_ylabel("the stretch: share that comes late"); A[1].set_ylim(-.04, 1.1); A[1].set_yticks([0, .25, .5, .75, 1]); f.supxlabel("number of the hydrophone", fontsize=10, color=SOFT, y=.012)
    f.legend([Line2D([], [], marker="o", ls="", color=BLUE, ms=8.5, mec="white"), Line2D([], [], marker="o", ls="", mfc="white", mec=BLUE, mew=1.2, ms=8), Line2D([], [], marker="o", ls="", color=PALE, ms=5), Line2D([], [], color=ORANGE, lw=2)], ["a hydrophone, middle of its recordings", "with fewer than three recordings, does not count", "a recording", "middle of the place"], loc="upper left", bbox_to_anchor=(.05, 1.), ncol=4, frameon=False, fontsize=10, handletextpad=.5, columnspacing=1.8); f.savefig(out / "places.png", dpi=170); plt.close(f)


def course(R, file, out):
    """The course of the echo at every place, a line for each hydrophone with three recordings or more. All of the energy from .2 ms before the first return to 2.2 ms after it is 1."""
    W = {(r["recording"], int(r["whale"])): r for r in R}; A = defaultdict(lambda: defaultdict(list)); G = csv.reader(open(file)); x = np.array([float(v) for v in next(G)[2:]]); k = (x > -.21) & (x < 2.21); q = (x > -.41) & (x < 2.21)
    for r in G:
        if w := W.get((r[0], int(r[1]))): A[w["place"], w["hydrophone"]][w["recording"]].append([float(v) for v in r[2:]])
    N = {u: np.mean([np.median(v, 0) for v in a.values()], 0) for u, a in A.items() if len(a) >= RECORDINGS}; N = {u: y / (y[k].sum() * .05) for u, y in N.items()}; M = defaultdict(list); [M[p].append(y) for (p, _), y in N.items()]; P = list(M)
    n = -(-len(P) // 5); tall = 1.35 + 2.6 * n; f, a = plt.subplots(n, 5, figsize=(12.4, tall), sharex=True, sharey=True, facecolor="white", squeeze=False); f.subplots_adjust(.058, .62 / tall, .99, 1 - .73 / tall, .08, .24); [b.set_visible(False) for b in a.flat[len(P):]]
    for b, p in zip(a.flat, P): b.fill_between(x[q], 0, np.mean([np.mean(M[o], 0) for o in P if o != p], 0)[q], color="#e3e3e3", lw=0, zorder=1); [b.plot(x[q], y[q], color=BLUE, lw=1.4, alpha=.75, zorder=3) for y in M[p]]; b.set_title(NAMES.get(p, p).replace("\n", " "), loc="left", fontsize=9.5, weight="bold", pad=5); b.set_title(f"{len(M[p])}", loc="right", fontsize=9, color=SOFT, pad=5); tidy(b)
    a[0, 0].set(xlim=(-.4, 2.2), ylim=(-.05, None)); f.supxlabel("milliseconds after the first return", fontsize=10, color=SOFT, y=.012); f.supylabel("share of the energy for each millisecond", fontsize=10, color=SOFT, x=.006)
    f.legend([Line2D([], [], color=BLUE, lw=1.8), Line2D([], [], color="#e3e3e3", lw=9)], ["a hydrophone at this place, mean of its recordings", "mean of the other places"], loc="upper left", bbox_to_anchor=(.05, .995), ncol=2, frameon=False, fontsize=10, columnspacing=2.2); f.savefig(out / "course.png", dpi=170); plt.close(f)


def both(R, out, beside={}):
    """The places of the islands and of the Gulf (../two-numbers) on one map of both numbers, beside what books expect of gravel, sand and mud for sound that comes in at 30 degrees."""
    def middle(Q):
        P, _, v = rules.middles(Q, rest(Q, column(Q, "all_db")) + np.median(column(Q, "all_db"))); P = np.array(P); w = rules.middles(Q, rest(Q, column(Q, "stretch")) + np.median(column(Q, "stretch")))[2]; return {p: (v[P == p], w[P == p]) for p in sorted(set(P)) if (P == p).sum() >= RECORDINGS}
    rng = np.random.default_rng(5); far = lambda v: np.quantile(np.median(v[rng.integers(0, len(v), (2000, len(v)))], 1), [.025, .975])
    B = [r for r in csv.DictReader(open(islands.HERE.parent / "two-numbers" / "books.csv")) if r["angle"] == "30"]; way = {s: np.array([[float(r["what_comes_back_db"]), float(r["stretch"])] for r in B if r["share_inside"] == s]) for s in ("0.001", "0.004")}; name = [r["ground"] for r in B if r["share_inside"] == "0.001"]
    f, a = plt.subplots(figsize=(9.4, 6.4), facecolor="white"); f.subplots_adjust(.082, .1, .985, .9); a.fill(*np.concatenate([way["0.001"], way["0.004"][::-1]]).T, color="#e9e9e9", lw=0, zorder=1); a.plot(*way["0.001"].T, color="#c0c0c0", lw=1.2, zorder=2)
    for (x, y), n in zip(way["0.001"], name):
        if n in ("gravel", "medium sand", "fine sand", "very fine sand", "coarse silt", "clay"): a.plot(x, y, "o", color="#9a9a9a", ms=4.5, mec="white", zorder=2); a.annotate(n, (x, y), xytext=(0, -13), textcoords="offset points", ha="center", fontsize=8.5, color=SOFT)
    for p, (v, w) in middle(rules.load(islands.HERE.parent / "two-numbers" / "whales.csv")).items(): a.plot(np.median(v), np.median(w), "o", color="white", ms=8, mec=BLUE, mew=1.5, zorder=3)
    for p, (v, w) in middle(R).items(): x, y = np.median(v), np.median(w); a.plot(far(v), [y, y], color=ORANGE, lw=1.1, alpha=.55, zorder=3); a.plot([x, x], far(w), color=ORANGE, lw=1.1, alpha=.55, zorder=3); a.plot(x, y, "o", color=ORANGE, ms=10.5, mec="white", mew=1.4, zorder=5); u, t = beside.get(p, (8, 6)); a.annotate(NAMES.get(p, p).replace("\n", " "), (x, y), xytext=(u, t), textcoords="offset points", ha="left" if u > 0 else "right", fontsize=9.5, weight="bold", zorder=6)
    tidy(a); a.set(xlim=(-37, 0), ylim=(0, 1), xlabel="what comes back, in decibels of the click", ylabel="the stretch: share that comes late")
    f.legend([Line2D([], [], marker="o", color=ORANGE, lw=1.2, ms=9, mec="white"), Line2D([], [], marker="o", ls="", mfc="white", mec=BLUE, mew=1.5, ms=8), Line2D([], [], marker="o", color="#9a9a9a", lw=1.5, ms=5, mec="white")], ["a place at an island, with its range", "a place in the Gulf (T-3821)", "what books expect, from gravel to clay"], loc="upper left", bbox_to_anchor=(.065, 1.), ncol=3, frameon=False, fontsize=10, handletextpad=.6, columnspacing=1.8); f.savefig(out / "both.png", dpi=170); plt.close(f)


def judge(R, K, sonar, out):
    """Each site: the strength of its ground in the ship's sonar, against both numbers. Lines: where the middle lies in 95 of 100 draws of its recordings. Rings: the known recordings, sites with three or more."""
    J = strengths(sonar); f, A = plt.subplots(1, 2, figsize=(12.4, 5.3), facecolor="white"); f.subplots_adjust(.062, .118, .99, .815, .17); rng = np.random.default_rng(5)
    def sites(Q, k, least): P, _, v = rules.middles([r | {"place": r["site"]} for r in Q], rest(Q, column(Q, k)) + np.median(column(Q, k))); P = np.array(P); return {p: v[P == p] for p in sorted(set(P)) if (P == p).sum() >= least}
    beside = {"all_db": {"Wake": (-9, -16), "Kona": (-10, 5), "PHR B": (-10, -6), "PHR A": (10, -6), "Saipan": (9, -15)}, "stretch": {"Wake": (-10, 6), "Kona": (-10, -14), "Saipan": (9, -15), "PHR B": (-10, -6), "PHR A": (10, -6)}}
    for a, (k, _), title in zip(A, NUMBERS, ("What comes back: not shown", "The stretch: a lead, no vote")):
        G = sites(R, k, PLACE); S, r, _, _ = rule2(R, k, J)
        for q, v in sites(K, k, RECORDINGS).items(): a.plot(J[q], np.median(v), "o", color="white", ms=8.5, mec=ORANGE, mew=1.5, zorder=3)
        for q in S: v = G[q]; far = np.quantile(np.median(v[rng.integers(0, len(v), (4000, len(v)))], 1), [.025, .975]); a.plot([J[q]] * 2, far, color=BLUE, lw=1.3, alpha=.55, zorder=2); a.plot(J[q], np.median(v), "o", color=BLUE, ms=11, mec="white", mew=1.5, zorder=4); u, w = beside[k].get(q, (9, 6)); a.annotate(NAMES.get(q, q), (J[q], np.median(v)), xytext=(u, w), textcoords="offset points", ha="left" if u > 0 else "right", fontsize=10, linespacing=1.05, zorder=5)
        tidy(a); a.set_xlim(-36, -20.2); a.set_title(title, loc="left", fontsize=11, weight="bold", pad=8); a.set_title(f"likeness of the two orders {r:+.2f}", loc="right", fontsize=9.5, color=SOFT, pad=8)
    A[0].set_ylabel("in decibels of the click"); A[1].set_ylabel("share of the echo that comes late"); A[1].set_ylim(-.04, 1.04); f.supxlabel("how strongly the ground answers the ship's sonar, in decibels (one scale for both ships)", fontsize=10, color=SOFT, y=.012)
    f.legend([Line2D([], [], marker="o", color=BLUE, lw=1.3, ms=10, mec="white"), Line2D([], [], marker="o", ls="", mfc="white", mec=ORANGE, mew=1.5, ms=8.5)], ["a site, middle of its new recordings, with its range", "the same from the known recordings"], loc="upper left", bbox_to_anchor=(.052, 1.), ncol=2, frameon=False, fontsize=10, handletextpad=.6, columnspacing=2.2); f.savefig(out / "sonar.png", dpi=170); plt.close(f)


if __name__ == "__main__":
    R, out = load(sys.argv[1]), pathlib.Path(sys.argv[3]); out.mkdir(exist_ok=True); places(R, out); course(R, sys.argv[2], out); both(R, out, {"Wake east": (-9, 7), "PHR B north": (-9, 16)})
    if sys.argv[4:]: judge(R, load(sys.argv[5]), sys.argv[4], out)
