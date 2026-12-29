#!/usr/bin/env python3
"""figure.py score.txt PICTURE.png : draws the days of both questions from what `turns.py score` printed. Needs matplotlib."""
import pathlib, re, sys
if "--help" in sys.argv or len(sys.argv) < 3: raise SystemExit(__doc__)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

text = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"); parts = re.split(r"\n(?=\d\. |both together)", "\n" + text)
DAY, MEAN = re.compile(r"^    (sw\d\d_\d{3})\s+(\d+)\s+([+-][\d.]+)\s+([+-][\d.]+)$", re.M), re.compile(r"one moment from every cycle .*?seen ([+-][\d.]+), foretold ([+-][\d.]+)")
panels = []
for number, title in (("1. ", "1. The caller, after its own call"), ("2. ", "2. A whale whose tag recorded another's call")):
    part = next(p.strip() for p in parts if p.strip().startswith(number)); days = sorted(((d, int(n), float(s), float(f)) for d, n, s, f in DAY.findall(part)), key=lambda r: r[2] - r[3]); panels.append((title, tuple(map(float, MEAN.search(part).groups())), days))

ink, soft, seen, grid = "#1f2328", "#6e7781", "#2a78d6", "#e4e7eb"; plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 9, "text.color": ink, "axes.labelcolor": soft, "xtick.color": soft, "ytick.color": ink})
rows = max(len(p[2]) for p in panels); fig, axes = plt.subplots(1, 2, figsize=(9.4, 1.5 + .25 * rows), sharex=True)
for a, (title, mean, days) in zip(axes, panels):
    for i, (s, f) in enumerate([mean] + [d[2:] for d in days]):
        y = i if i == 0 else i + .6; a.plot([f, s], [y, y], color=seen if s >= f else soft, lw=2.4 if i == 0 else 1.4, alpha=.9, solid_capstyle="round", zorder=2)
        a.plot(f, y, "o", ms=8 if i == 0 else 7, mfc="white", mec=soft, mew=1.5, zorder=3); a.plot(s, y, "o", ms=9 if i == 0 else 8, color=seen, mec="white", mew=1, zorder=4)
    a.set_yticks([0] + [i + 1.6 for i in range(len(days))], [f"mean of {len(days)} days"] + [f"20{d[2:4]}, day {int(d[5:])} · {n} call{'s' * (n > 1)}" for d, n, _, _ in days]); a.get_yticklabels()[0].set_fontweight("bold")
    a.set_ylim(-1, rows + 1.4); a.set_xlim(-1.03, 1.03); a.axvline(0, color=grid, lw=1, zorder=1); a.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color=ink); a.tick_params(length=0); a.set_xlabel("net way 6 to 18 minutes later: −1 only up, +1 only down")
    for side in ("top", "right", "left"): a.spines[side].set_visible(False)
    a.spines["bottom"].set_color(grid)
keys = [plt.Line2D([], [], marker="o", ls="", ms=7, mfc="white", mec=soft, mew=1.5), plt.Line2D([], [], marker="o", ls="", ms=8, color=seen)]
fig.legend(keys, ["what the moment foretells, without a call", "seen after the call"], loc="lower center", ncol=2, frameon=False, fontsize=9); fig.tight_layout(rect=(0, .06, 1, 1)); fig.savefig(sys.argv[2], dpi=170)
