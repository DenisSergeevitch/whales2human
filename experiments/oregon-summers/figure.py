"""python3 figure.py OUT.png: the days of the five summers, from files.csv. A day has a mark or a large whale if any recording read on it has"""

import sys

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import summers  # noqa: E402

INK, QUIET, LARGE = "#334155", "#94a3b8", "#1f5fa8"


def main(out):
    f = pd.read_csv(summers.HERE / "files.csv")
    d = f.groupby(["year", "date"])[["heard", "large"]].max().reset_index()
    d["day"] = (pd.to_datetime(d.date) - pd.to_datetime(d.year.astype(str) + "-07-01")).dt.days + 1  # 1 is the first of July. The windows of leap years begin on the same dates
    fig, a = plt.subplots(figsize=(9, 3.6))
    rows = {y: n for n, y in enumerate(sorted(d.year.unique()))}
    d["row"] = d.year.map(rows)
    for k, kind in (
        (d.heard == 0, dict(marker="_", color=QUIET, s=45, label="a day with sound, no mark")),
        ((d.heard == 1) & (d.large == 0), dict(marker="o", facecolor="white", edgecolor=LARGE, linewidth=1.8, s=70, label="marked by the program, none measured as large")),
        (d.large == 1, dict(marker="o", color=LARGE, s=80, label="clicks that fit 14.5 to 18.3 m")),
    ):
        a.scatter(d.day[k], d.row[k], zorder=3, **kind)
    a.set(yticks=list(rows.values()), yticklabels=list(rows), ylim=(len(rows) - 0.5, -0.6), xticks=[5, 10, 15, 18, 33, 38, 43, 46], xticklabels=["5 July", "10", "15", "18", "2 August", "7", "12", "15"], xlim=(3.5, 47.5))
    a.axvspan(19, 32, color="#e2e8f0", alpha=0.6, lw=0)
    a.text(25.5, 2, "not looked at", ha="center", va="center", color="#64748b", fontsize=10)
    a.tick_params(length=0, colors=INK)
    for s in a.spines.values():
        s.set_visible(False)
    fig.legend(loc="lower center", ncols=3, frameon=False, fontsize=9, columnspacing=1.6, handletextpad=0.3, labelcolor=INK)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(summers.outside(out), dpi=110)


if __name__ == "__main__":
    main(sys.argv[1])
