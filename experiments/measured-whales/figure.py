#!/usr/bin/env python3
"""The two pictures of the page.

    python3 figure.py distances OUT.png    every whale that one microphone heard: its distance by its echoes against its distance by arrival times
    python3 figure.py depths OUT.png       the depth of four whales by the surface echo at each microphone, and by arrival times
"""
import sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
import count as c

INK, SOFT, BLUE, ORANGE, GRID, BAND = "#0b0b0b", "#6b6a63", "#2a78d6", "#eb6834", "#ececea", "#f1f0ec"
PLACE = {"A 5": (-9, 7, "right"), "E 0": (0, 9, "center"), "E 2": (-3, -17, "center"), "A 4": (-5, -16, "right"), "B 1": (-9, 5, "right"), "B 0": (-9, 4, "right"), "F 1": (7, -9, "left"), "B 2": (7, -8, "left"), "A 0": (9, -5, "left")}    # where the name of a dot goes, in points from the dot, if not to the right
SAME = {"A 5": "A 5, A 6, A 7", "A 6": "", "A 7": ""}    # three dots that lie on each other share one name
LOOK = dict(A=("o", "#257de0"), B=("s", "#00b894"), C=("^", "#6a4ce2"), E=("D", "#f47230"), F=("v", "#191919")); THEIRS = dict(P=("1", "4"), Q=("5",), R=("3",), S=("0",))    # the judge's numbers for the four whales


def save(fig, out): fig.savefig(out, facecolor="white"); plt.close(fig); Image.open(out).convert("RGB").quantize(128).save(out)


def load():
    W = c.table(c.HERE / "every_whale.csv"); D = [r for r in c.table(c.HERE / "depth.csv") if r["day"] == "test"]; o = []
    for w in W:
        m, i = w["microphone"], w["whale"]; u = c.TEST[m][4]; Q = [r for r in D if (r["microphone"], r["whale_of_the_ear"]) == (m, i)]; mid = lambda k: float(np.median([float(r[k]) for r in Q])); counts = w["counts"] == "1"
        true, heard = (float(w["distance_true"]), float(w["distance"])) if counts else (mid("distance"), mid("ear_distance")); o.append((f"{m} {i}", counts, float(w["score"]) >= c.GOOD, true / 1e3, heard / 1e3, float(np.median(c.guess(np.array([float(r["echo"]) for r in Q]), u, c.DEEP))) / 1e3))
    return o


def panel(ax, P, k, title, small):
    x = np.array([0, 9.4]); ax.fill_between(x, .8 * x, 1.2 * x, color=BAND, lw=0, zorder=0); ax.plot(x, x, color=SOFT, lw=1, zorder=1)
    for v in range(0, 9, 2): ax.axhline(v, color=GRID, lw=.8, zorder=0); ax.axvline(v, color=GRID, lw=.8, zorder=0)
    for name, counts, sure, true, *y in P:
        v = y[k]; colour = BLUE if abs(v / true - 1) <= .2 else ORANGE; ax.plot(true, v, "o" if sure else "v", ms=9, mfc=colour if counts else "white", mec="white" if counts else colour, mew=.8 if counts else 1.8, zorder=3)
        if k == 0: dx, dy, ha = PLACE.get(name, (8, -3, "left")); ax.annotate(SAME.get(name, name), (true, v), (dx, dy), textcoords="offset points", fontsize=8.8, color=SOFT, ha=ha, zorder=4)
    off = [abs(y[k] / t - 1) for _, n, s, t, *y in P if n]; ax.set_xlim(0, 8.6); ax.set_ylim(0, 8.6); ax.set_aspect("equal"); [s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(colors=SOFT, labelsize=10, length=0); ax.set_xticks(range(0, 9, 2)); ax.set_yticks(range(0, 9, 2))
    ax.set_xlabel("km, by the arrival times at all five microphones", fontsize=10.5, color=SOFT); ax.text(0, 1.075, title, transform=ax.transAxes, fontsize=13, fontweight="bold", color=INK); ax.text(0, 1.025, small.format(sum(o <= .2 for o in off), len(off)), transform=ax.transAxes, fontsize=10.5, color=INK)


def distances(out):
    P = load(); fig, ax = plt.subplots(1, 2, figsize=(13.6, 8.2), dpi=110); fig.subplots_adjust(.05, .15, .985, .80, wspace=.12)
    fig.text(.03, .945, "How far away is the whale? One microphone against five", fontsize=17, fontweight="bold", color=INK)
    panel(ax[0], P, 0, "Both echoes, off the ground and off the surface", "within 20 in 100: {} of the {} that count"); panel(ax[1], P, 1, "The surface echo alone, every whale taken to be 700 m deep", "within 20 in 100: {} of the {} that count"); ax[0].set_ylabel("km, by one microphone alone", fontsize=10.5, color=SOFT)
    a = fig.add_axes([0, 0, 1, .085]); a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
    for x, m, f, colour, words in ((.045, "o", 1, BLUE, "counts by our plan"), (.205, "o", 0, BLUE, "judged only after the count"), (.415, "o", 0, ORANGE, "wrong by more than 20 in 100"), (.64, "v", 0, ORANGE, "the program itself was not sure"), (.86, None, 0, BAND, "20 in 100")):
        if m: a.plot(x, .5, m, ms=9, mfc=colour if f else "white", mec="white" if f else colour, mew=.8 if f else 1.8)
        else: a.add_patch(plt.Rectangle((x - .012, .3), .024, .4, color=BAND, lw=0))
        a.text(x + .017, .5, words, fontsize=11, color=INK, va="center")
    save(fig, out)


def depths(out):
    D = [r for r in c.table(c.HERE / "depth.csv") if r["day"] == "test"]; J = c.table(c.HERE / "places.csv"); fig, ax = plt.subplots(1, 4, figsize=(13.6, 6.2), dpi=110, sharey=True); fig.subplots_adjust(.06, .1, .985, .71, wspace=.08)
    fig.text(.015, .935, "How deep is the whale? The surface echo says the same at every microphone", fontsize=17, fontweight="bold", color=INK)
    for a, w in zip(ax, "PQRS"):
        for v in range(0, 1601, 400): a.axhline(v, color=GRID, lw=.8, zorder=0)
        a.plot([float(r["s"]) / 60 for r in J if r["whale"] in THEIRS[w]], [float(r["depth"]) for r in J if r["whale"] in THEIRS[w]], "x", ms=5.5, color="#a9a8a1", mew=1.3, zorder=1); far = []
        for m, (mark, colour) in LOOK.items():
            Q = [r for r in D if r["whale"] == w and r["microphone"] == m]
            if Q: a.plot([float(r["s"]) / 60 for r in Q], [float(r["depth"]) for r in Q], mark, ms=6.5, mfc="none", mec=colour, mew=1.6, zorder=3); k = [float(r["distance"]) / 1e3 for r in Q]; far.append(f"{m} " + " to ".join(dict.fromkeys(f"{v:.1f}" for v in (min(k), max(k)))))
        a.set_xlim(-.6, 20.6); a.set_ylim(1650, 0); a.set_xticks(range(0, 21, 5)); a.set_yticks(range(0, 1601, 400)); [s.set_visible(False) for s in a.spines.values()]; a.tick_params(colors=SOFT, labelsize=10, length=0); a.set_xlabel("minutes", fontsize=10.5, color=SOFT)
        a.text(0, 1.17, f"Whale {w}", transform=a.transAxes, fontsize=13, fontweight="bold", color=INK); a.text(0, 1.025, "km away: " + ", ".join(far[:2]) + (",\n" + ", ".join(far[2:]) if far[2:] else "\n"), transform=a.transAxes, fontsize=9, color=SOFT, va="bottom", linespacing=1.3)
    ax[0].set_ylabel("m deep", fontsize=10.5, color=SOFT); a = fig.add_axes([0, .855, 1, .06]); a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off"); x = .025
    for m, (mark, colour) in LOOK.items(): a.plot(x, .5, mark, ms=7.5, mfc="none", mec=colour, mew=1.7); a.text(x + .011, .5, f"microphone {m}", fontsize=11, color=INK, va="center"); x += .125
    a.plot(x, .5, "x", ms=6.5, color="#a9a8a1", mew=1.5); a.text(x + .011, .5, "the judge, by arrival times alone", fontsize=11, color=INK, va="center"); save(fig, out)


if __name__ == "__main__": dict(distances=distances, depths=depths)[sys.argv[1]](sys.argv[2])
