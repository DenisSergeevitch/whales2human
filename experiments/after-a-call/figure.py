#!/usr/bin/env python3
"""The picture on the page.

    KEEP=folder python3 figure.py OUT.png [0 TABLE TITLE]   top: a quarter of an hour to each side of the first call of a bout in a training encounter, with the whales that are followed
                                                 bottom: the four counts, as a share of what they would be if every listener answered
"""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.ndimage import gaussian_filter
import listeners as L

INK, GREY, HAIR, BLUE, ORANGE = "#191919", "#666666", "#e3e3e3", "#257de0", "#f47230"
EXAMPLE = "20190117_041506@1876.5875"                              # the call that begins the bout in the top picture
SHOWN, TOP = 15., 420.                                             # minutes to each side; ms
TEXT = {"hush": "falls silent for 30 s", "turn": "turns by .4 ms/s, up or down", "rise": "comes up by .4 ms/s more", "over": "ends its hunt within 10 minutes"}


def example(a, call):
    e, _, C = next(x for x in L.encounters() if any(L.key(r) == call for r in x[2])); s = next(r["clock"] for r in C if L.key(r) == call); a0 = C[0]["clock"] - L.AROUND; T, holes = L.kept(C, a0, C[-1]["clock"] + L.AROUND - a0); V, H, k = L.around(T, holes, int((s - a0) / L.l.COLUMN)); n = int(SHOWN * 60 / L.l.COLUMN)
    ramp = LinearSegmentedColormap.from_list("b", ["#ffffff", "#cfe2fa", "#7fb2ee", "#257de0", "#0e3f7a"]); a.imshow(gaussian_filter(V[k - n:k + n].T, (.7, .9)), origin="upper", aspect="auto", extent=[-SHOWN, SHOWN, V.shape[1] * L.l.BIN, 0], cmap=ramp, vmin=.35, vmax=1.9, interpolation="nearest")
    a.axvline(0, color=ORANGE, lw=1.6); a.text(-.2, TOP - 8, "a whale begins to call", color=INK, ha="right", va="bottom", bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    for h in H: a.plot([0], [h[-1, 1] * L.l.BIN], "o", mfc="white", mec=ORANGE, ms=8, mew=2)
    for r in C:
        if 0 < r["clock"] - s < SHOWN * 60: a.plot([(r["clock"] - s) / 60] * 2, [0, 9], color=ORANGE, lw=1.2)
    a.set_ylim(TOP, 0); a.set_xlim(-SHOWN, SHOWN); a.set_ylabel("echo delay (ms), longer = deeper"); a.set_xlabel(f"minutes from the call, recorder {L.PLACES[C[0]['deployment']]['place']}, {np.datetime64(int(s), 's').item():%-d %B %Y} (training)"); a.set_title(f"{len(H)} whales are followed up to the call, each by the line of its echo", loc="left", fontsize=11, fontweight="bold", color=INK)
    for k in a.spines.values(): k.set_visible(False)


def shares(a, R, title):
    M = L.by_moment(R); of = lambda what: [m for m in M if m[0]["what"] == what]
    for y, (j, n) in zip((3, 2, 1, 0), enumerate(L.NAMES)):
        D = L.compare([m for m in of("bout") if float(m[0]["quiet"]) >= (L.LONG_QUIET if n == "over" else L.QUIET)], of("quiet"), j); m, (lo, hi) = np.mean([d for _, d in D]) / L.FULL[n], np.sort(L.limits(D) / L.FULL[n]); a.plot([lo, hi], [y, y], color=BLUE, lw=2, solid_capstyle="round"); a.scatter([m], [y], s=60, color=BLUE, edgecolor="white", linewidth=1.5, zorder=3); a.text(.46, y, f"{TEXT[n]} ({len(D)} calls)", ha="left", va="center", color=INK)
    for x, t in ((0, "as without a call"), (1, "every listener answers")): a.plot([x, x], [-.6, 3.6], color=GREY, lw=1.2, ls=(0, (6, 4)), zorder=1); a.text(x, 3.7, t, ha="center", va="bottom", color=GREY, fontsize=9)
    a.set_xlim(-.4, 1.12); a.set_ylim(-.6, 4.1); a.set_yticks([]); a.xaxis.set_major_formatter(lambda x, _: f"{x:.0%}"); a.set_xlabel("share of the listeners that would have to answer to give this number, 95% limits"); a.set_title(title, loc="left", fontsize=11, fontweight="bold", color=INK, pad=14)
    for k in ("left", "right", "top"): a.spines[k].set_visible(False)


def main(out, which="0", table="listeners.csv", title="What the listeners do after the call"):
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY, "axes.edgecolor": HAIR}); fig, (a, b) = plt.subplots(2, 1, figsize=(9, 8), gridspec_kw=dict(height_ratios=[4.6, 2.6])); no = {r["call"] for r in L.read("looks.csv") if r["eye"] == "not"}
    example(a, EXAMPLE); shares(b, [r for r in L.read(table) if r["training"] == which and r["call"] not in no], title); fig.tight_layout(); fig.savefig(out, dpi=130, facecolor="white")


if __name__ == "__main__": main(*sys.argv[1:])
