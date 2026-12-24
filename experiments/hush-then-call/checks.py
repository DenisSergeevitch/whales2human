"""The checks named in the plan. checks.py clall.txt retag.csv"""
import sys
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hush as h  # noqa: E402

clicks, codas = h.load(sys.argv[1], sys.argv[2], h.NEW)


def line(name, r):
    print(f"  {name:28s}", end="")
    h.show(r)


line("as planned", h.rows(clicks, codas))
line("codas of the wearer", h.rows(clicks, codas, who=1))
line("codas of others", h.rows(clicks, codas, who=0))
for s in (-60, -30, 30, 60):
    line(f"estimate moved by {s:+d} s", h.rows(clicks, codas, shift=s))
line("windows of one minute", h.rows(clicks, codas, far=90))
line("windows of three minutes", h.rows(clicks, codas, far=210))
r = h.rows(clicks, codas)
for d in h.by_date(r):
    line(f"without {d}", [x for x in r if x[0][:8] != d])
diff = np.array([(a - b) / n for a, b, n in h.by_date(r).values()])
flips = np.array(list(product((-1, 1), repeat=len(diff)))) @ diff
print(f"  dates as units: mean difference {diff.mean():+.2f}, one-sided p {(flips >= diff.sum() - 1e-9).mean():.3f} (lowest possible {1 / 2 ** len(diff):.3f})")
rng, tags = np.random.default_rng(20261222), [t for t, _, _ in r]
before = after = 0
n = 2000
for t in tags:
    c = codas[t][:, 0]
    d = rng.uniform(c[0] - 600, c[-1] + 600, n)
    before += np.mean(np.searchsorted(c, d - 30, "right") > np.searchsorted(c, d - 150, "right"))
    after += np.mean(np.searchsorted(c, d + 150, "right") > np.searchsorted(c, d + 30, "right"))
print(f"  at random times within the same hours: before {before:.1f}, after {after:.1f} of {len(tags)}")
