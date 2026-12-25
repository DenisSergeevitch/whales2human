"""The checks named in the plan. checks.py S06 retag.csv"""
import sys
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import leaving as v  # noqa: E402

tags = v.load(sys.argv[1], sys.argv[2])


def line(name, r):
    d, u = v.count(r)
    print(f"  {name:26s} {len(r):2d} dives, down {sum(x[1] for x in r):2d}, up {sum(x[2] for x in r):2d}; only down {d}, only up {u}, p {v.sign(d, d + u):.4f}")


r = v.rows(tags)
line("as planned", r)
line("codas of the wearer", v.rows(tags, who=1))
line("codas of others", v.rows(tags, who=0))
for m in (60., 180.):
    line(f"windows of {m:.0f} s", v.rows(tags, last=m))
for z in (2., 10.):
    line(f"line at {z:.0f} m", v.rows(tags, wet=z))
days = sorted({x[0][:8] for x in r})
for d in days:
    line(f"without {d}", [x for x in r if x[0][:8] != d])
diff = np.array([np.mean([x[1] - x[2] for x in r if x[0][:8] == d]) for d in days])
flips = np.array(list(product((-1, 1), repeat=len(diff)))) @ diff
print(f"  dates as units: mean difference {diff.mean():+.2f}, two-sided p {(np.abs(flips) >= abs(diff.sum()) - 1e-9).mean():.3f} (lowest possible {2 / 2 ** len(diff):.3f})")
