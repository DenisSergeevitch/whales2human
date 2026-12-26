"""Figures and the station-day table of the shared-course page.

    python3 figures.py heading OUT.png --dev A.pkl [...] --test B.pkl [...]
    python3 figures.py days    OUT.csv --test B.pkl [...]
    python3 figures.py depth   OUT.png --dev A.pkl [...] --test B.pkl [...]
    python3 figures.py bahamas OUT.png --audio FOLDER"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import depth_checks  # noqa: E402
import vertical  # noqa: E402
from bahamas import CHANNEL, LATE, chains, clicks, grid, join, peaks, segment  # noqa: E402
from heading import FULL, OWN, between_files, boot, forecasts, pair_windows, read  # noqa: E402

INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
TEST, DEV = "#257de0", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": SOFT, "text.color": INK,
                     "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False})


def points(ax, x, rows, colour, label):
    """rows of (value, interval)"""
    y = np.array([r[0] for r in rows])
    e = np.array([r[1] for r in rows]).T
    ax.vlines(x, e[0], e[1], color=colour, lw=2, zorder=3)
    ax.plot(x, y, "o", color=colour, ms=7, mec="white", mew=1.5, label=label, zorder=4)


def heading(dev, test, out):
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 3.7), dpi=170, gridspec_kw=dict(wspace=0.28))
    edges = np.array([0, 30, 60, 90, 120, 180])
    for files, colour, label, dx in ((dev, DEV, "2018-2019, exploratory", -2.2), (test, TEST, "2019-2020, plan fixed first", 2.2)):
        day, z = pair_windows(files)
        w, y, c = z[:, 2], z[:, 1], z[:, 0]
        ang = np.degrees(np.arccos(np.clip(c, -1, 1)))
        s = boot(day, w * c * y, w * c * c)[0]
        rows = [boot(day[m], (w * y)[m], w[m])[:2] for lo, hi in zip(edges[:-1], edges[1:]) for m in [(ang >= lo) & (ang < hi)]]
        points(a, (edges[:-1] + edges[1:]) / 2 + dx, rows, colour, label)
        q = np.linspace(0, 180, 100)
        a.plot(q, s * np.cos(np.radians(q)), color=colour, lw=1.5, alpha=0.6)
        d2, z2 = between_files(files)
        rows = [boot(day, w * c * y, w * c * c)[:2]]
        for lo, hi in ((0, 1.5), (1.5, 4), (4, 12), (12, 24), (24, 48)):
            m = (z2[:, 0] >= lo) & (z2[:, 0] < hi)
            rows.append(boot(d2[m], z2[m, 1], z2[m, 2])[:2])
        points(b, np.arange(6) + dx / 25, rows, colour, label)
    a.set_title("Whales on one side drift the same way,\non opposite sides opposite ways", loc="left", fontsize=10)
    a.set_xlabel("Angle between two whales seen from the lander, degrees")
    a.set_ylabel("Mean product of sideways speeds, m²/s²")
    a.set_xticks([0, 45, 90, 135, 180])
    a.set_ylim(-0.55, 0.45)
    a.legend(frameon=False, loc="upper right", fontsize=8.5, borderaxespad=0)
    b.set_title("The shared course fades within hours", loc="left", fontsize=10)
    b.set_xticks(range(6), ["same\nminute", "to\n1.5 h", "1.5-4 h", "4-12 h", "12-24 h", "24-48 h"])
    b.set_ylabel("Shared velocity, m²/s² per component")
    b.set_xlabel("Time between the two whales")
    for x in (a, b):
        x.axhline(0, color=SOFT, lw=1, zorder=1)
        x.grid(axis="y", color=GRID, lw=0.8, zorder=0)
        x.tick_params(length=0)
    fig.savefig(out, bbox_inches="tight", facecolor="white")


def depth(dev, test, out):
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 3.7), dpi=170, gridspec_kw=dict(wspace=0.28))
    edges = np.array([-600, -300, -150, -50, 50, 150, 300, 600])
    for paths, colour, label, dx in ((dev, DEV, "2018-2019, exploratory", -1), (test, TEST, "2019-2020, plan fixed first", 1)):
        files = vertical.load(paths)
        scale = vertical.standard(files)
        day, z = vertical.together(files, scale)
        rows = [boot(day, z[:, 0], np.ones(len(z)))[:2]]
        day, z = vertical.apart_in_time(files, scale)
        for lo, hi in ((0, 1), (1, 2), (2, 4), (4, 12)):
            m = (z[:, 0] >= lo) & (z[:, 0] < hi)
            rows.append(boot(day[m], z[m, 1], np.ones(m.sum()))[:2])
        points(a, np.arange(5) + 0.09 * dx, rows, colour, label)
        day, z = depth_checks.forecasts(files, True)
        x, y, deeper = z[:, 3:9], z[:, 10], 500 * (z[:, 12] - z[:, 6])
        extra = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
        part = [(deeper >= lo) & (deeper < hi) for lo, hi in zip(edges[:-1], edges[1:])]
        points(b, (edges[:-1] + edges[1:]) / 2 + 9 * dx, [boot(day[m], extra[m], np.ones(m.sum()))[:2] for m in part], colour, label)
    a.set_title("Whales hunt at similar depths\nin the same minute", loc="left", fontsize=10)
    a.set_xticks(range(5), ["same\nminute", "to 1 h", "1-2 h", "2-4 h", "4-12 h"])
    a.axvline(0.5, color=GRID, lw=1, zorder=0)
    a.set_xlabel("Time apart. Later it may be the same whale")
    a.set_ylabel("Correlation of depths")
    a.legend(frameon=False, loc="upper right", fontsize=8.5)
    b.set_title("Drift towards the neighbours' depth:\nweak and not settled", loc="left", fontsize=10)
    b.set_xlabel("Neighbours are deeper by, m")
    b.set_ylabel("Extra downward speed in the next 2 min, m/s")
    for x in (a, b):
        x.axhline(0, color=SOFT, lw=1, zorder=1)
        x.grid(axis="y", color=GRID, lw=0.8, zorder=0)
        x.tick_params(length=0)
    fig.savefig(out, bbox_inches="tight", facecolor="white")


def bahamas(folder, out):
    times = [clicks(folder, c) - late for c, late in zip(CHANNEL, LATE)]
    whales = join([segment(times, p) for s, p in chains(peaks(times, *grid()), 8) if s >= 16])
    whales = [w for w in whales if len(w) > 5]
    mid = np.concatenate(whales)[:, 1:3].mean(0)
    fig, ax = plt.subplots(figsize=(5.6, 5.4), dpi=170)
    for w in whales:
        x, y = [np.polyval(np.polyfit(w[:, 0], w[:, k], 1), w[[0, -1], 0]) / 1000 - mid[k - 1] / 1000 for k in (1, 2)]
        long = w[-1, 0] - w[0, 0] >= 600
        ax.plot(*(w[:, 1:3] - mid).T / 1000, "o", ms=4, mew=0, color=TEST, alpha=0.45)
        ax.annotate("", (x[1], y[1]), (x[0], y[0]), arrowprops=dict(arrowstyle="-|>", color=INK if long else SOFT, lw=1.8 if long else 1.2))
        if w[-1, 0] - w[0, 0] > 300:
            ax.text(x[0] + 0.15, y[0] - 0.12, f"{(w[-1, 0] - w[0, 0]) / 60:.0f} min", fontsize=8.5, color=INK if long else SOFT)
    ax.set_aspect("equal")
    ax.margins(0.12)
    ax.set_title("Three whales, 1 to 5 km apart, one course at 1 m/s\nBahamas, 25 March 2002", loc="left", fontsize=10)
    ax.set_xlabel("km")
    ax.set_ylabel("km")
    ax.grid(color=GRID, lw=0.8, zorder=0)
    ax.tick_params(length=0)
    fig.savefig(out, bbox_inches="tight", facecolor="white")


def days(test, out):
    """one row per station-day: weight and value of the common velocity, forecasts and their gain"""
    day, z = pair_windows(test)
    fday, x = forecasts(test)
    own = (x[:, 3] - x[:, 1:3] @ np.array(OWN)) ** 2
    full = (x[:, 3] - x[:, :3] @ np.array(FULL)) ** 2
    with open(out, "w") as f:
        f.write("station_day,pair_windows,weight,common_velocity_m2_s2,forecasts,squared_error_own,squared_error_neighbours\n")
        for d in sorted(set(day) | set(fday)):
            m, q = day == d, fday == d
            weight = (z[m, 2] * z[m, 0] ** 2).sum()
            value = f"{(z[m, 2] * z[m, 0] * z[m, 1]).sum() / weight:.4f}" if m.any() else ""
            f.write(f"{d},{m.sum()},{weight:.2f},{value},{q.sum()},{own[q].sum():.3f},{full[q].sum():.3f}\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("which", choices=["heading", "days", "depth", "bahamas"])
    p.add_argument("out")
    p.add_argument("--dev", nargs="+", default=[])
    p.add_argument("--test", nargs="+", default=[])
    p.add_argument("--audio", help="folder with the 2002 Bahamas files")
    a = p.parse_args()
    if a.which == "depth":
        return depth(a.dev, a.test, a.out)
    dev, test = ([f for q in x for f in read(q)] for x in (a.dev, a.test))
    if a.which == "heading":
        heading(dev, test, a.out)
    elif a.which == "days":
        days(test, a.out)
    else:
        bahamas(a.audio, a.out)


if __name__ == "__main__":
    main()
