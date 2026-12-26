"""Optional figure for the report. Redraw from the two pinned tables."""
from pathlib import Path
import runpy

from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
run = runpy.run_path(str(HERE / "run.py"))
groups = run["data"]["table"]()
ink, muted, line, red = "#142d42", "#466071", "#006b74", "#ac4027"
fig = Figure(figsize=(11.8, 6.4), dpi=125)
fig.subplots_adjust(left=.085, bottom=.185, right=.965, top=.73, wspace=.16)
fig.text(.034, .91, "No single cutoff reaches both targets", size=21, color=ink, weight="bold")
fig.text(.036, .852, "The shaded corner requires at least 75% correct matches and at most 10% false acceptances.",
         size=12, color=muted)
for ax, far in zip(fig.subplots(1, 2), (False, True)):
    rows, _ = run["collect"](groups, far)
    n = len(rows)
    panel = "Distant receiver" if far else "Later minute"
    ax.set_title(f"{panel}   /   {n} queries", loc="left", color=ink, size=13, pad=13, weight="bold")
    ax.set(xlim=(0, 100), ylim=(0, 100), xticks=[0, 10, 25, 50, 75, 100], yticks=range(0, 101, 25))
    ax.tick_params(colors=muted, labelsize=10, length=0, pad=7)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#d9e3e8", linewidth=.8)
    ax.add_patch(Rectangle((0, 75), 10, 25, facecolor="#fde7ad", zorder=1.8))
    ax.axvline(10, color=muted, dashes=(3, 3), lw=1)
    # For each observed false count, the highest attainable correct count.
    best = {}
    for radius in sorted({-1} | {x for r in rows for x in r["pulse"]}):
        _, correct, false, *_ = run["scores"](rows, radius=radius)
        best[false] = correct
    scale = 100/n
    ax.step([f*scale for f in best], [v*scale for v in best.values()], where="post",
            color=line, lw=2.5)
    _, good, bad, *_ = run["scores"](rows)
    _, cap, used, *_ = run["limit"](rows, "pulse")[1]
    for x, y, caption, offset, color in [
        (10, cap*scale, f"At the 10% limit\n{cap}/{n} correct", (19, -10), line),
        (bad*scale, good*scale, f"At 0.100 ms\n{good}/{n} correct", (22, -32), red),
    ]:
        ax.scatter(x, y, s=76, color=color, edgecolor="white", linewidth=1.5, zorder=4)
        ax.annotate(caption, (x, y), xytext=offset, textcoords="offset points", color=color,
                    fontsize=10.5, weight="bold", va="center")
    assert best[used] == cap
fig.text(.016, .46, "Correct matches (%)", size=11, color=ink, rotation=90, va="center")
fig.text(.524, .082, "False acceptances allowed when the matching direction was removed (%)",
         ha="center", size=11, color=ink)
fig.text(.524, .025, "Curves show the best attainable recovery at each error budget.   •   T-2686 tables, WhaleSonic S09",
         ha="center", size=9.5, color=muted)
fig.savefig(HERE / "tradeoff.png", metadata={"Software": "Matplotlib"})
