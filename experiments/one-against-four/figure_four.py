#!/usr/bin/env python3
"""The picture of the page, from the tables of read_four.py.    python3 figure_four.py FOLDER one-against-four.png"""
import sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import count_four as c

BLUE, ORANGE, INK, SOFT = "#257de0", "#f47230", "#191919", "#666666"
NAME = dict(BLE="Blake", SAV="Savannah", WIL="Wilmington", VAC="Virginia C.", HAT="Hatteras", CHB="Charleston B.")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": INK, "axes.edgecolor": "#bbbbbb", "axes.spines.top": False, "axes.spines.right": False})


def main(folder, out):
    d = c.Tables(folder); f, (a, b, e) = plt.subplots(1, 3, figsize=(13.5, 4.9)); one = lambda r: 1; yes = c.of("yes"); T, L = c.true_lines(d), c.true_lines(d, late=True); P = [p for p in NAME if sum(c.place(r) == p for r in T) >= 5]; y = np.arange(len(P))[::-1]
    for p, i in zip(P, y):
        s, w = (c.share([r for r in X if c.place(r) == p], yes, one, 2000) for X in (T, L)); a.plot([100 * s[1], 100 * s[2]], [i, i], color=BLUE, lw=2, solid_capstyle="round"); a.plot(100 * s[0], i, "o", color=BLUE, ms=9, mec="white", mew=1.5, label="at the delay of the line" if i == y[0] else None); w[4] >= 5 and a.plot(100 * w[0], i, "o", color=ORANGE, ms=9, mec="white", mew=1.5, label="100 ms later" if i == y[0] else None)
    a.set(yticks=y, yticklabels=[NAME[p] for p in P], xlim=(-3, 103), ylim=(-.6, len(P) - .1), xlabel="lines whose echo comes from straight above, of 100", title="Are the lines true?"); a.legend(loc="upper center", bbox_to_anchor=(.5, -.17), ncol=2, frameon=False)
    Q = [p for p in P if sum(float(r["echoes"]) for r in d.cleaned if c.place(r) == p) >= 50]; y = np.arange(len(Q))[::-1]
    for p, i in zip(Q, y):
        V = [r for r in d.cleaned if c.place(r) == p]; s, w = (c.share(V, c.of(k), c.of(n), 2) for k, n in (("echoes_new", "echoes"), ("straight_new", "straight")))
        b.barh([i + .19, i - .19], [100 * s[0], 100 * w[0]], .34, color=[BLUE, ORANGE]); b.text(100 * s[0] + 1.5, i + .19, f"{100 * s[0]:.0f}", va="center"); b.text(100 * w[0] + 1.5, i - .19, f"{100 * w[0]:.1f}", va="center")
    b.set(yticks=y, yticklabels=[NAME[p] for p in Q], xlim=(0, 100), xlabel="taken off the list of clicks, of 100", title="What does the remover take?"); b.barh([0], [0], color=BLUE, label="echoes"); b.barh([0], [0], color=ORANGE, label="straight clicks (should be 0)"); b.legend(loc="upper center", bbox_to_anchor=(.5, -.17), ncol=2, frameon=False)
    W = [r for r in c.distances(d) if c.place(r) in c.ASKED]; e.plot([.2, 16], [.2, 16], color="#999999", lw=1); e.fill_between([.2, 16], [.2 / 1.5, 16 / 1.5], [.3, 24], color="#eeeeee", lw=0); e.plot([r["four"] for r in W], [r["alone"] for r in W], "o", color=BLUE, ms=6, mec="white", mew=.8, alpha=.85)
    e.set(xscale="log", yscale="log", xlim=(.2, 16), ylim=(.2, 16), xticks=[.25, .5, 1, 2, 4, 8, 16], yticks=[.25, .5, 1, 2, 4, 8, 16], xticklabels=[".25", ".5", "1", "2", "4", "8", "16"], yticklabels=[".25", ".5", "1", "2", "4", "8", "16"], xlabel="km, four microphones", ylabel="km, one microphone", title="How far is the whale?"); e.minorticks_off(); e.text(.98, .03, "grey: within a factor of 1.5", transform=e.transAxes, color=SOFT, ha="right")
    for x in (a, b): x.grid(axis="x", color="#eeeeee"); x.set_axisbelow(True); x.tick_params(length=0)
    [x.title.set_fontweight("bold") for x in (a, b, e)]; f.tight_layout(w_pad=2.5); f.savefig(out, dpi=170)


if __name__ == "__main__": main(*sys.argv[1:])
