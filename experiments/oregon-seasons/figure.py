"""The picture of README.md: python3 figure.py OUT.png, from slots-files.csv, monterey.csv, judged.csv and judged-rest.csv"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

import tell  # noqa: E402
from fetch import outside  # noqa: E402

INK, OREGON, MONTEREY = "#334155", "#1f5fa8", "#c2410c"


if __name__ == "__main__":
    q = tell.heard()[1]
    k = pd.concat([pd.read_csv(tell.HERE / f) for f in ("judged.csv", "judged-rest.csv")])
    k = k[(k.yes == 1) & (k.a == "sperm whale") & (k.b == "sperm whale")]
    seen = set(zip(k.date, k.time))
    oregon, both = tell.shares(q), tell.shares(q.assign(yes=[int(x in seen) for x in zip(q.date, q.time)]))
    days = q.drop_duplicates("date").set_index("date").season
    monterey = 100 * pd.read_csv(tell.HERE / "monterey.csv").set_index("date").yes[days.index].groupby(days).mean()
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#94a3b8", "xtick.color": INK, "ytick.color": INK})
    fig, axes = plt.subplots(1, 3, figsize=(10, 5), sharey=True)
    for a, pair in zip(axes, tell.PAIRS):
        lines = [
            *a.plot([0, 1], monterey[list(pair)], "o-", color=MONTEREY, lw=2.5, ms=8, label="Off Monterey, 37° north: days with sperm whales"),
            *a.plot([0, 1], oregon[list(pair)], "o-", color=OREGON, lw=2.5, ms=8, label="Off Oregon, 44° north: recordings marked by the program"),
            *a.plot([0, 1], both[list(pair)], "o--", color=OREGON, lw=1.5, ms=5, alpha=0.6, label="those of them in which both AI reviewers see sperm whales"),
        ]
        for v, colour in ((monterey, MONTEREY), (oregon, OREGON)):
            for x, season in enumerate(pair):
                a.annotate(f"{v[season]:.0f}%", (x, v[season]), (12 if x else -12, 0), textcoords="offset points", ha="left" if x else "right", va="center", color=colour, fontweight="bold")
        a.set(xlim=(-0.45, 1.45), ylim=(0, 75), yticks=[0, 25, 50, 75])
        a.set_xticks([0, 1], [f"Oct to Dec\n{pair[0][:4]}", f"Apr to Jun\n{pair[1][:4]}"])
        a.grid(axis="y", color="#e2e8f0", lw=0.8)
        a.set_axisbelow(True)
        a.tick_params(length=0)
    fig.legend(handles=lines, loc="upper left", frameon=False, fontsize=11)
    fig.tight_layout(w_pad=1.5, rect=(0, 0, 1, 0.84))
    fig.savefig(outside(sys.argv[1]), dpi=110)
