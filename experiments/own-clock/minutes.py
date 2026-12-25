"""After the score: the forecast of own_clock.py fitted and judged with every minute alike in place of every date alike. minutes.py clall.txt
Dates alike let a date with one short hunt weigh as much as one with many hours. For rests between hunts this made a small clock look large (T-2907)."""
import sys

import numpy as np
import pandas as pd
from scipy.stats import t as student

import own_clock as c

d = c.moments(c.load(sys.argv[1])).reset_index(drop=True)
each_date = c.each_date
for name, m in (("all moments", d), ("still at the hunting depth", d[d.deep].reset_index(drop=True))):
    y = (m.left <= c.AHEAD).to_numpy(float)
    c.each_date = lambda x: np.ones(len(x))
    p, q = c.unseen(m, y, c.MODEL)
    g = pd.DataFrame({"d": m.date, "own": (p - y) ** 2, "ref": (q - y) ** 2}).groupby("d").sum().to_numpy()
    out, n = 1 - g[:, 0].sum() / g[:, 1].sum(), len(g)
    one = 1 - (g[:, 0].sum() - g[:, 0]) / (g[:, 1].sum() - g[:, 1])
    h = student.ppf(.975, n - 1) * np.sqrt((n - 1) / n * ((one - one.mean()) ** 2).sum())
    k = (m.sea == "Norway").to_numpy()
    print(f"{name}: error taken off {out:+.1%} (95% {out - h:+.1%} to {out + h:+.1%}), off Norway {1 - ((p - y)[k] ** 2).sum() / ((q - y)[k] ** 2).sum():+.0%}")
e = pd.cut(m.e, [9, 15, 20, 25, 30, 35, 40, 45, 50, 60, 999], labels="10-15 16-20 21-25 26-30 31-35 36-40 41-45 46-50 51-60 61+".split())
print("chance that the hunt ends within 10 min, still at depth, every minute alike: " + ", ".join(f"{a} {b:.2f}" for a, b in pd.Series(y).groupby(e, observed=True).mean().items()))
