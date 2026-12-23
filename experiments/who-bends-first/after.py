"""Chosen after the score: does the second whale catch up, and is it quicker than on its other dives? after.py S06"""
import sys
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corrected as c  # noqa: E402

w = c.w

tags = w.load(sys.argv[1])
rows, dives = w.shared(tags)
joint = [r for r in rows if r[4]]


def passed(tag, start, depth):
    """Seconds from the bend until the whale is below `depth` for the first time."""
    v = tags[tag]
    i = w.sample(tag, start, v["fs"])
    k = np.flatnonzero(v["p"][i:i + int(300 * v["fs"])] > depth)
    return k[0] / v["fs"] if len(k) else np.nan


pairs = []
for r in joint:
    a, b = sorted(zip(r[1], r[3]), key=lambda q: q[1][1])
    pairs.append((a, b))
used = {(t, v[1]) for p in pairs for t, v in p}
for depth in (10, 20, 50, 100):
    one = np.array([passed(a[0], a[1][1], depth) for a, _ in pairs])
    two = np.array([passed(b[0], b[1][1], depth) for _, b in pairs])
    lag = np.array([b[1][1] - a[1][1] for a, b in pairs])
    diff = one - two                                     # above 0: the second is quicker
    ok = np.isfinite(diff)
    signs = np.array(list(product((-1, 1), repeat=int(ok.sum()))))
    p = (np.abs(signs @ np.abs(diff[ok])) >= abs(diff[ok].sum()) - 1e-9).mean()
    own = []
    for (t, v), x in zip([b for _, b in pairs], two):
        rest = [passed(t, q[1], depth) for q in dives[t] if (t, q[1]) not in used]
        own.append(x - np.nanmedian(rest))
    print(f"  to {depth:3d} m: first {np.nanmedian(one):5.1f} s, second {np.nanmedian(two):5.1f} s, second quicker in {(diff > 0).sum()} of {ok.sum()}, two-sided p {p:.3f}; "
          f"in these pairs lag at the bend {np.median(lag[ok]):.1f} s, at this depth {np.median(np.abs((lag + two - one)[ok])):.1f} s, smaller in {(np.abs(lag + two - one)[ok] < lag[ok]).sum()}; second against its own other dives {np.nanmedian(own):+.1f} s")
