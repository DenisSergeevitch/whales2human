"""python3 company_figure.py company.png"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import company as C

INK, SOFT, DOT, MID = "#1f2328", "#59636e", "#257de0", "#f5702a"
p = C.pairs(C.TEST)
rng = np.random.default_rng(0)
fig, axes = plt.subplots(1, 2, figsize=(8, 3.6), dpi=200)
for ax, k, scale, title, unit, wide in ((axes[0], "pace", 100, "Time between clicks", "%", 80), (axes[1], "level", 1, "Level received at the recorder", "dB", 14)):
    who = np.unique(p["whale"], return_inverse=True)[1]
    one = np.bincount(who, p["share"] * p[k]) * scale                         # one dot per whale in company
    lim = C.LIMIT[k] * scale
    ax.axvspan(-lim, lim, color="#eaeef2", zorder=0)
    ax.axvline(0, color="#afb8c1", lw=1, zorder=1)
    ax.plot(np.clip(one, -wide, wide), rng.uniform(0, 1, len(one)), "o", ms=4, mfc=DOT, mec="white", mew=.4, alpha=.65, zorder=2)
    e, q = C.change(p[k], p["share"], p["week"])
    ax.hlines(1.28, q[0] * scale, q[1] * scale, color=MID, lw=3, zorder=3)
    ax.plot(e * scale, 1.28, "o", ms=9, mfc=MID, mec="white", mew=1.5, zorder=4)
    ax.text(q[1] * scale + wide * .06, 1.28, f"{e * scale:+.1f}{unit if unit == '%' else ' dB'}", va="center", color=INK, fontsize=10, fontweight="bold")
    ax.set_title(title, color=INK, fontsize=11, fontweight="bold", loc="left")
    ax.set(xlim=(-wide * 1.05, wide * 1.05), ylim=(-.08, 1.5), yticks=[])
    if k == "pace":                                                          # the axis is a logarithm: half and double are equally far
        t, lab = 100 * np.log([.5, .75, 1, 4 / 3, 2]), ["-50%", "-25%", "0", "+33%", "+100%"]
    else:
        t = np.linspace(-wide, wide, 5)
        lab = [f"{x:+.0f} dB" if x else "0" for x in t]
    ax.set_xticks(t, lab, color=SOFT, fontsize=9)
    ax.set_xlabel(("faster" if k == "pace" else "weaker") + " in company    ·    " + ("slower" if k == "pace" else "stronger") + " in company", color=SOFT, fontsize=9)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
fig.tight_layout(w_pad=2.5)
fig.savefig(sys.argv[1])
print(len(one), "whales")
