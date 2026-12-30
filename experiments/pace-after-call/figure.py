#!/usr/bin/env python3
"""figure.py count.txt PICTURE.png : draws every line of what `pace.py again` printed, with its 95% limits. Needs matplotlib."""
import pathlib, re, sys
if "--help" in sys.argv or len(sys.argv) < 3: raise SystemExit(__doc__)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

text = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"); LINE = re.compile(r"^  (after the calls|at the same places half a minute earlier|there with as many clicks missing as after the calls): ([+-][\d.]+)% \(([+-][\d.]+)% to ([+-][\d.]+)%\).*?; (\d+) calls", re.M); G = {}
for part in text.split("\n\n"):
    L = LINE.findall(part)
    if len(L) in (2, 3): G[part.strip().splitlines()[0].split(":")[0].split(",")[0]] = [tuple(map(float, x[1:4])) + (int(x[4]),) for x in L]
read = {float(a): float(b) for a, b in re.findall(r"A slowing by ([\d.]+)%, which this count reads as \+([\d.]+)%", text)}
name = lambda start: next(k for k in G if k.startswith(start))
own = [("THE COUNT", "**all calls**"), ("calls with fast", "calls with fast clicks"), ("slower calls", "slower calls"), ("without encounter", "without the encounter\nthat weighs most"), ("without the", "without callers that\nhunted themselves"), ("encounters less", "neighbouring encounters\ntaken as one"), ("listeners of", "listeners of 22 dB\nor more"), ("only changes", "without changes\nbeyond 6%")]
other = [("with the cut", "large changes count in full,\nas in T-3198"), ("without rows", "without rows of clicks")]

ink, soft, after, grid, mark = "#191919", "#666666", "#257de0", "#e4e7eb", "#f47230"; plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 9, "text.color": ink, "axes.labelcolor": soft, "xtick.color": soft, "ytick.color": ink})
fig, axes = plt.subplots(2, 1, figsize=(8.2, 7.7), sharex=True, gridspec_kw=dict(height_ratios=[len(own), len(other) + .15]))
for a, rows, title in zip(axes, (own, other), ("The count, and the same count on parts of the calls", "Two other ways to measure the change")):
    for i, (start, label) in enumerate(rows):
        (x, lo, hi, n), (u, ulo, uhi, m) = G[name(start)][:2]; big = start == "THE COUNT"
        a.plot([ulo, uhi], [i + .17] * 2, color=soft, lw=1.6, solid_capstyle="round", zorder=2); a.plot(u, i + .17, "o", ms=7, mfc="white", mec=soft, mew=1.5, zorder=3)
        a.plot([lo, hi], [i - .17] * 2, color=after, lw=2.6 if big else 2, solid_capstyle="round", zorder=2); a.plot(x, i - .17, "o", ms=10 if big else 8, color=after, mec="white", mew=1, zorder=4)
    a.set_yticks(range(len(rows)), [l.strip("*") for _, l in rows]); a.set_ylim(len(rows) - .5, -.62); a.axvline(0, color="#c3c8ce", lw=1, zorder=1); a.tick_params(length=0); a.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color=ink, pad=16 if a is axes[0] else 8)
    for s in ("top", "right", "left"): a.spines[s].set_visible(False)
    a.spines["bottom"].set_color(grid)
axes[0].get_yticklabels()[0].set_fontweight("bold"); axes[0].spines["bottom"].set_visible(False)
for size, x in read.items():
    axes[0].axvline(x, color=mark, lw=1.3, ls=(0, (4, 3)), zorder=1); axes[0].annotate(f"all slow down by {size:g}%", (x, 1), xycoords=("data", "axes fraction"), xytext=(0, 3), textcoords="offset points", ha="right" if size < 2 else "left", fontsize=8.2, color=soft)
span = max(abs(v) for q in G.values() for w in q for v in w[:3]); axes[1].set_xlim(-max(3, span + .3), max(3, span + .3)); axes[1].xaxis.set_major_formatter(lambda v, _: f"{v:+g}%".replace("-", "−") if v else "0"); axes[1].set_xlabel("change of the click pace within 15 s: − faster, + slower. Bars: 95% limits")
fig.legend([plt.Line2D([], [], marker="o", ms=8, color=after, lw=2), plt.Line2D([], [], marker="o", ms=7, mfc="white", mec=soft, mew=1.5, color=soft, lw=1.6), plt.Line2D([], [], color=mark, lw=1.3, ls=(0, (4, 3)))], ["after the calls", "half a minute earlier, no call", "what the count would read"], loc="lower center", ncol=3, frameon=False, fontsize=9); fig.tight_layout(rect=(0, .045, 1, 1)); fig.savefig(sys.argv[2], dpi=170)
