"""Figure and station-day table of the side-by-side page.

    python3 formation_figure.py formation OUT.png --dev A.pkl [...] --test B.pkl [...]
    python3 formation_figure.py ranks     OUT.csv --test B.pkl [...]"""
import argparse

import numpy as np

from figures import DEV, GRID, INK, TEST, plt
from formation import course, pair_minutes, score
from heading import read


def formation(dev, test, out):
    fig, ax = plt.subplots(1, 2, figsize=(9.2, 4.6), dpi=170, gridspec_kw=dict(wspace=0.12))
    for x, files, colour, title in ((ax[0], dev, DEV, "2018-2019, exploratory"), (ax[1], test, TEST, "2019-2020, plan fixed first")):
        files = [f for f in files if len(f["v"]) > 1]
        rows = pair_minutes(files)
        u = np.array([course(f["v"]) for f in files])[rows[:, 0].astype(int)]
        g = np.hypot(*u.T) > 0.4
        e = u[g] / np.hypot(*u[g].T)[:, None]
        ahead = (rows[g, 1:3] * e).sum(1) / 1000
        side = (rows[g, 1] * e[:, 1] - rows[g, 2] * e[:, 0]) / 1000
        lim = 3
        for k in (45, 135):
            x.plot([-lim * 1.5, lim * 1.5], np.array([-lim * 1.5, lim * 1.5]) * (1 if k == 45 else -1), color=GRID, lw=1, zorder=0)
        x.scatter(np.r_[side, -side], np.r_[ahead, -ahead], s=13, color=colour, alpha=0.4, lw=0, zorder=2)
        x.annotate("", (0, 2.75), (0, 1.75), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.8), zorder=5)
        x.text(0.12, 2.5, "group's course", fontsize=9)
        x.plot(0, 0, "o", color=INK, ms=7, mec="white", mew=1.5, zorder=5)
        share = (abs(side) > abs(ahead)).mean()
        x.set_title(f"{title}\n{share:.0%} of neighbours abeam (chance 50%)", loc="left", fontsize=10)
        x.set_xlim(-lim, lim)
        x.set_ylim(-lim, lim)
        x.set_aspect("equal")
        x.set_xlabel("Across the course, km")
        x.tick_params(length=0)
    ax[0].set_ylabel("Along the course, km")
    fig.savefig(out, bbox_inches="tight", facecolor="white")


def ranks(test, out):
    """one row per station-day of the side-by-side score"""
    test = [f for f in test if len(f["v"]) > 1]
    rows = pair_minutes(test)
    day = np.array([test[int(i)]["day"] for i in rows[:, 0]])
    value, weight = score(rows, np.array([course(f["v"]) for f in test]))
    with open(out, "w") as f:
        f.write("station_day,recordings,pair_minutes,weight,score\n")
        for d in sorted(set(day)):
            m = day == d
            w = weight[m].sum()
            f.write(f"{d},{len(set(rows[m, 0]))},{m.sum()},{w:.3f},{f'{value[m].sum() / w:.3f}' if w > 0 else ''}\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("which", choices=["formation", "ranks"])
    p.add_argument("out")
    p.add_argument("--dev", nargs="+", default=[])
    p.add_argument("--test", nargs="+", default=[])
    a = p.parse_args()
    dev, test = ([f for q in x for f in read(q)] for x in (a.dev, a.test))
    if a.which == "formation":
        formation(dev, test, a.out)
    else:
        ranks(test, a.out)


if __name__ == "__main__":
    main()
