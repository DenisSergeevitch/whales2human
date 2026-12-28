"""python3 figure.py tracks-2024.csv.gz shared-course-pacific.png: the score of 2024 against turned whales, and the score by the angle between two whales."""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                              # noqa: E402
import numpy as np                                                           # noqa: E402

import after as X                                                            # noqa: E402
import runs_needed as R                                                      # noqa: E402
import together as T                                                         # noqa: E402

BLUE, GREY, INK, SOFT = "#2a78d6", "#c9c8c2", "#0b0b0b", "#52514e"


def bins(files):
    out = []
    for lo, hi in ((12, 20), (20, 30), (30, 45), (45, 60), (60, 90), (90, 180.1)):
        old, X.far.pairs = X.apart(lo, hi)
        g = R.pairs(files)
        X.far.pairs = old
        N, M = np.array([q[0].sum() for q in g]), np.array([abs(q[0]).sum() for q in g])
        b = np.random.default_rng(5).integers(len(g), size=(10000, len(g)))
        out.append((f"{lo}–{hi:.0f}°", N.sum() / M.sum(), *np.percentile(N[b].sum(1) / M[b].sum(1), [2.5, 97.5]), sum(len(q[0]) for q in g)))
    return out


def main(table, path):
    files = T.read(table)
    g = R.pairs(files)
    m = sum(abs(q[0]).sum() for q in g)
    R.rng = np.random.default_rng(2)
    turned, y = sum(R.turned(q, 10000) for q in g) / m, sum(q[0].sum() for q in g) / m
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
    f, (a, b) = plt.subplots(1, 2, figsize=(10.4, 4.5), gridspec_kw=dict(wspace=0.24, left=0.05, right=0.985, top=0.79, bottom=0.15))
    a.hist(turned, bins=np.arange(-0.3, 0.32, 0.02), color=GREY, edgecolor="white", linewidth=1)
    a.axvline(y, color=BLUE, lw=2.2)
    top = a.get_ylim()[1]
    a.set_ylim(0, top * 1.08)
    a.text(y - 0.012, top * 0.98, f"heard: {y:+.2f}", color=INK, ha="right", weight="bold")
    a.text(-0.29, top * 0.98, "whales turned round\nat random, 10,000 times", color=SOFT, va="top")
    a.set_yticks([])
    a.set_xlabel("likeness of course, all pairs of 2024")
    a.set_title(f"Planned test: chance reaches it in {(turned >= y - 1e-9).mean():.2%}", loc="left", fontsize=10.5)
    r = bins(files)
    x = np.arange(len(r))
    b.axhline(0, color=SOFT, lw=1)
    for k, (lab, v, lo, hi, n) in enumerate(r):
        c = BLUE if k < 3 else "#8a8983"
        b.plot([k, k], [lo, hi], color=c, lw=2)
        b.plot(k, v, "o", color=c, ms=8, mec="white", mew=1.5)
        b.text(k + 0.12, v, f"{v:+.2f}", color=INK, va="center")
    b.set_xticks(x, [f"{q[0]}\n{q[4]} pairs" for q in r])
    b.set_xlim(-0.5, len(r) - 0.3)
    b.set_xlabel("angle between the two whales, seen from the recorder")
    b.set_title("Looked at afterwards: clear only up to 45 degrees apart", loc="left", fontsize=10.5)
    b.grid(axis="y", color="#e8e7e2", lw=0.8)
    b.set_axisbelow(True)
    for q in (a, b):
        for s in ("top", "right", "left"):
            q.spines[s].set_visible(False)
        q.spines["bottom"].set_color("#b5b4ae")
        q.tick_params(length=0)
    f.text(0.05, 0.93, "Off western Canada too, sperm whales heard at once tend to swim one way", fontsize=13, weight="bold")
    f.text(0.05, 0.875, "Four recorders of Ocean Networks Canada, 2024: 430 pairs of 287 whales on 46 runs of dates. +1 is always the same way, 0 no relation. Bars on the right: 95%.", fontsize=8.6, color=SOFT)
    f.savefig(path, dpi=170, facecolor="white")


if __name__ == "__main__":
    main(*sys.argv[1:3])
