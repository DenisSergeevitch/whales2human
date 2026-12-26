"""Draw the weekly gains directly from the committed weekly summary."""
from pathlib import Path
import re
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
rows = [r.split() for r in (here / 'output.txt').read_text().splitlines()
        if re.match(r'\d{4}-\d\d-\d\d ', r)][:25]  # weeks precede the date breakdown
x, y = [int(r[1]) for r in rows], [float(r[-1]) for r in rows]
assert sum(x) == 1528 and len(set(r[0] for r in rows)) == 25
ink, slate, better, worse = '#112e40', '#49647a', '#00756c', '#b54121'
fig, ax = plt.subplots(figsize=(8.8, 4.65))
fig.subplots_adjust(left=.105, right=.96, bottom=.18, top=.76)
fig.text(.052, .902, f'Adding phase helped in {sum(s > 0 for s in y)} of {len(y)} weeks',
         color=ink, size=17, weight='bold')
fig.text(.052, .827, 'Mean squared error saved (ms²)   ·   One point per week   ·   Above zero is better',
         color=slate, size=11)
ax.set_xscale('log')
ax.set_xlim(.80, 695)
ax.set_ylim(-102, 34)
ax.set_yticks([-100, -75, -50, -25, 0, 25])
ticks = [1, 2, 5, 10, 20, 50, 100, 200, 500]
ax.set_xticks(ticks, ticks)
ax.minorticks_off()
ax.grid(axis='y', color='#e0e6e9', lw=.8)
ax.axhline(0, lw=1, color=ink)
ax.set_axisbelow(True)
ax.spines[:].set_visible(False)
ax.tick_params(colors=slate, length=0, pad=6, labelsize=10)
ax.set_xlabel('Forecasts that week (log scale)', color=slate, size=10, labelpad=9)
for take, mark, color in [(True, 'o', better), (False, 'v', worse)]:
    ix = [i for i, s in enumerate(y) if (s > 0) == take]
    ax.scatter([x[i] for i in ix], [y[i] for i in ix], marker=mark, color=color,
               edgecolors='white', s=58, linewidths=.8, zorder=5)
avg = sum(y) / len(y)
ax.axhline(avg, lw=1.1, ls=(0, (3, 3)), color=slate)
ax.text(610, avg-10, f'Weekly mean   {avg:.1f}', ha='right', va='top', color=ink, size=10)
i = x.index(max(x))
ax.annotate(f'{x[i]} forecasts', xy=(x[i], y[i]), xytext=(425, 21), ha='center',
            color=ink, size=10, arrowprops=dict(arrowstyle='-', color=ink, shrinkB=6))
fig.savefig(here / 'weeks.png', dpi=155)
