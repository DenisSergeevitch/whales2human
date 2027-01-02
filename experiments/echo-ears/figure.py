#!/usr/bin/env python3
"""The three pictures of the page, from the tables in this folder alone: python3 figure.py"""
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import after, count, ears
from count import HERE, table

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#c4c4c4", "axes.linewidth": .8, "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666", "svg.hashsalt": "echo-ears"})
BLUE, ORANGE, GREEN, INK, SOFT = "#257de0", "#f47230", "#00b894", "#191919", "#666666"


def tidy(*axes):
    for a in axes:
        a.grid(color="#ececec", lw=.7); a.set_axisbelow(True)
        for s in ("top", "right"): a.spines[s].set_visible(False)


def microphone(a, name, east, north, dx=.17, dy=.02, ha="left", word=""): a.plot(east / 1e3, north / 1e3, "^", color=INK, ms=9, zorder=5); a.text(east / 1e3 + dx, north / 1e3 + dy, word + name, va="center", ha=ha, fontsize=10 if word else 11, weight="normal" if word else "bold")


def test():
    R = [r for r in table(HERE / "places_test.csv") if r["microphones"] == "GHI"]; P, _ = count.judge(np.arange(600, 1481, 5.)); ways = {"full sound, depth searched": (ORANGE, "full sound, echoes left in"), "echoes taken out, depth told": (GREEN, "echoes taken out at each microphone (depth told)"), "echoes as ears": (BLUE, "echoes used as extra ears")}
    f = plt.figure(figsize=(11.4, 6.1), facecolor="white"); a = f.add_axes([.06, .10, .41, .74]); b = f.add_axes([.575, .10, .405, .74]); a.plot(P[:, 0] / 1e3, -P[:, 1] / 1e3, color="#c4c4c4", lw=9, solid_capstyle="round", zorder=1)          # the archive gives these north values with a minus, so the whale swims south
    for how, (colour, _) in ways.items(): q = np.array([[float(r["s"]), float(r["east"]), float(r["north"]), float(r["off"] or "nan")] for r in R if r["how"] == how]); a.plot(q[:, 1] / 1e3, -q[:, 2] / 1e3, "o", color=colour, ms=5.5, mec="white", mew=.7, zorder=3); b.plot(q[:, 0] / 60, q[:, 3], "o", color=colour, ms=6.5, mec="white", mew=.8, zorder=3)
    place = lambda m: (count.MICROPHONES[m][2], -count.MICROPHONES[m][3])
    for m in "GH": microphone(a, m, *place(m), word="microphone ")
    microphone(a, "I", *place("I"), dx=0, dy=.28, ha="center", word="microphone "); a.annotate("the judge: the way that White\nand others published in 2006", (10.75, -16.45), (11.35, -17.25), color=SOFT, fontsize=9, arrowprops=dict(arrowstyle="-", color="#9c9c9c", lw=.8), va="center")
    a.set(xlim=(8.2, 15.3), ylim=(-17.8, -11.3), aspect="equal", xlabel="east, km", ylabel="north, km"); a.set_title("Seen from above", loc="left", fontsize=11.5, pad=9)
    b.set_yscale("log"); b.set_ylim(8, 4500); b.set_yticks([10, 30, 100, 300, 1000, 3000]); b.set_yticklabels(["10 m", "30", "100", "300", "1,000", "3,000"]); b.minorticks_off(); b.set_xlim(10, 25); b.set_xticks([10, 15, 20, 25]); b.set_xlabel("minute of the recording"); tidy(a, b)
    b.axvspan(23.27, 25, color="#f3f3f3", zorder=0); b.text(24.14, 12.6, "from here\n1 second\nof H is lost", ha="center", va="center", color=SOFT, fontsize=8)
    for x in (14.92, 19.92): b.axvline(x, color="#f0f0f0", lw=9, zorder=0)
    b.text(17.42, 2850, "grey: gaps in our reading\nof the published line", ha="center", va="center", color=SOFT, fontsize=8.5); b.set_title("Distance from the published way, every moment", loc="left", fontsize=11.5, pad=9)
    f.legend([Line2D([], [], marker="o", ls="", color=c, ms=8, mec="white") for c, _ in ways.values()], [t for _, t in ways.values()], loc="upper left", bbox_to_anchor=(.052, .985), ncol=3, frameon=False, fontsize=10.5, handletextpad=.3, columnspacing=1.8); f.savefig(HERE / "test.png", dpi=170); plt.close(f)


def whales():
    W = after.saved(); G = np.array([[float(r[k]) for k in ("s", "east", "north", "depth")] for r in table(HERE / "mixture.csv")]); f = plt.figure(figsize=(11.8, 6.2), facecolor="white"); a = f.add_axes([.052, .095, .43, .745]); b = f.add_axes([.552, .095, .43, .745])
    for x in (a, b):
        for F in W if x is a else W[:1]: t = np.arange(*F["knots"][[0, -1]], 5.); P = ears.at(F, t) / 1e3; x.plot(P[:, 0], P[:, 1], color=BLUE, lw=2.6, solid_capstyle="round", zorder=3); x.annotate("", P[-1, :2], P[-6, :2], arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=2.6, shrinkA=0, shrinkB=0, mutation_scale=15), zorder=3)
        x.plot(G[:, 1] / 1e3, G[:, 2] / 1e3, color=ORANGE, lw=3.3, solid_capstyle="round", zorder=4)
    U = [r for r in table(HERE / "tracker.csv") if r["sound"] == "full sound"]
    for x in (a, b): x.plot([float(r["east"]) / 1e3 for r in U], [float(r["north"]) / 1e3 for r in U], "o", ms=5 if x is a else 7.5, mfc="none", mec="#8a8a8a", mew=.9, zorder=2)
    for name, x, y in (("whale 1 at B, C and F alone", 11.75, .62), ("whale 1 at A, B and E alone", 11.05, 10.05)): a.text(x, y, name, fontsize=8.5, color=SOFT, va="center")
    for x, y, s, ha in ((13.95, 6.42, "whale 1", "left"), (18.55, 7.5, "whale 2", "left"), (17.62, 6.35, "whale 3", "left"), (17.05, 8.2, "whale 4", "right")): a.text(x, y, s, ha=ha, va="center")
    for m, v in after.SEVERAL.items(): microphone(a, m, *v[2:4])
    a.add_patch(Rectangle((12.45, 5.95), 1.42, 1.02, fill=False, ec=SOFT, lw=.9, ls=(0, (4, 3)), zorder=2)); a.text(12.45, 5.78, "enlarged at the right", fontsize=8.5, color=SOFT, va="top"); a.set(xlim=(9.9, 19.9), ylim=(-.1, 10.5), aspect="equal"); a.set_title("Four whales and five microphones, 25 March 2002, seen from above", loc="left", fontsize=10.5, pad=8)
    b.annotate("whale 1, about 640 m deep,\n14 m from table 1 of the Toulon team", (13.45, 6.52), (13.22, 6.88), fontsize=9.5, va="center", arrowprops=dict(arrowstyle="-", color="#9c9c9c", lw=.8))
    b.annotate("the place that comes out when the echo of\nwhale 1 at A is taken for a straight click:\n120 to 170 m deep. Table 2 of the Toulon team,\na fifth whale, runs 17 m beside this line", (12.93, 6.36), (12.61, 6.10), fontsize=9.5, va="center", arrowprops=dict(arrowstyle="-", color="#9c9c9c", lw=.8))
    b.set(xlim=(12.55, 13.87), ylim=(5.98, 6.98), aspect="equal"); b.set_title("Enlarged: whale 1, and a whale that is not there", loc="left", fontsize=10.5, pad=8); tidy(a, b)
    for x in (a, b): x.set_xlabel("east, km"); x.set_ylabel("north, km")
    f.legend([Line2D([], [], color=BLUE, lw=3), Line2D([], [], marker="o", ls="", mfc="none", mec="#8a8a8a", ms=7), Line2D([], [], color=ORANGE, lw=3.4)], ["echoes used as extra ears", "the usual way (tracker of T-1254, full sound)", "echo at A with straight clicks at B, C and F, 688 to 947 s"], loc="upper left", bbox_to_anchor=(.045, .99), ncol=3, frameon=False, fontsize=10, handletextpad=.6, columnspacing=2); f.savefig(HERE / "whales.png", dpi=170); plt.close(f)


def echo():
    S, N = table(HERE / "shape.csv"), table(HERE / "seen.csv"); f = plt.figure(figsize=(11.6, 7.4), facecolor="white"); a = f.add_axes([.06, .09, .42, .76]); b = f.add_axes([.66, .09, .32, .76]); key = lambda r: (r["sound"], r["whale"], r["microphone"]); smooth = lambda y: np.convolve(np.pad(y, 1, "edge"), np.ones(3) / 3, "valid"); mean = {"click": [], "echo": []}
    for k in dict.fromkeys(map(key, S)):
        R = [r for r in S if key(r) == k]; x = np.array([float(r["ms"]) for r in R]) + .5
        for what, colour in (("click", "#b5b5b5"), ("echo", BLUE)): y = smooth(np.array([float(r[what]) for r in R])); y = y / y[(x > -10) & (x < 25)].max(); a.plot(x, y, color=colour, lw=.8, alpha=.45, zorder=2 if what == "click" else 3); mean[what].append(y)
    for what, colour in (("click", "#7a7a7a"), ("echo", BLUE)): a.plot(x, np.mean(mean[what], 0), color=colour, lw=3, zorder=4)
    a.set(xlim=(-20, 50), ylim=(-.35, 1.12), xlabel="ms after the time due"); a.set_yticks([0, .5, 1]); a.set_yticklabels(["noise", "half", "top"]); a.set_title("Level of a click and of its echo, each curve to its own top", loc="left", fontsize=10.5, pad=8)
    order = sorted(N, key=lambda r: (["minutes 0 to 10", "minutes 10 to 25", "25 March"].index(r["sound"]), r["whale"], r["microphone"])); y, ticks = 0, []
    for i, r in enumerate(order):
        if i and r["sound"] != order[i - 1]["sound"]: y -= .8
        u, h = float(r["usual_test"]), float(r["hump"]); b.plot([u, h], [y, y], color="#c4c4c4", lw=1.6, zorder=1); b.plot(u, y, "o", color=ORANGE, ms=7, mec="white", mew=.8, zorder=3); b.plot(h, y, "o", color=BLUE, ms=7, mec="white", mew=.8, zorder=4); ticks.append((y, ("the whale" if r["sound"] != "25 March" else f"whale {r['whale']}") + f" at {r['microphone']}")); y -= 1
    b.set_yticks([t for t, _ in ticks]); b.set_yticklabels([t for _, t in ticks], fontsize=8.5, color=INK); b.set_ylim(y + .3, 1); b.set(xlim=(-3, 104), xlabel="echoes seen, of 100 clicks"); b.tick_params(axis="y", length=0); b.set_title("How often is the echo seen?", loc="left", fontsize=10.5, pad=8); tidy(a, b); b.grid(axis="y", visible=False)
    for lab, i in (("one whale,\nmin 0–10", 1.5), ("one whale,\nmin 10–25", 5.8), ("four whales", 17.2)): b.text(-41, -i, lab, ha="center", va="center", rotation=90, fontsize=8.5, color=SOFT)
    f.legend([Line2D([], [], color="#7a7a7a", lw=3), Line2D([], [], color=BLUE, lw=3), Line2D([], [], marker="o", ls="", color=ORANGE, ms=8, mec="white"), Line2D([], [], marker="o", ls="", color=BLUE, ms=8, mec="white")], ["straight click (thin: each whale and microphone)", "echo off the surface", "test of our program", "looked for as a hump"], loc="upper left", bbox_to_anchor=(.05, .985), ncol=4, frameon=False, fontsize=10, handletextpad=.5, columnspacing=1.6); f.savefig(HERE / "echo.png", dpi=170); plt.close(f)


if __name__ == "__main__": test(); whales(); echo()
