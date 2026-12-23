"""Do whales begin their rest dives together? See plan.md.

Usage: python3 -I experiments/asleep/score.py S06_DIR --seen | --third
--third needs sw15_090cprh10.mat in S06_DIR. Needs NumPy, SciPy and pandas.
"""
import importlib.util
import itertools
import math
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("rest", pathlib.Path(__file__).with_name("rest.py"))
rest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rest)
folder = sys.argv[1]
rng = np.random.default_rng(1)
# seconds of the first tag = seconds of the second + offset
CLOCK = {("sw090a", "sw090b"): 1449.7, ("sw100a", "sw100b"): 2751.0, ("sw078a", "sw078b"): 1224.22}
NEAR = 30


def get(tag):
    z, pitch = rest.load(rest.find(folder, tag))
    return z, rest.rests(z, pitch)


def near(x, y):
    """Distance from each x to the nearest y."""
    return np.abs(np.asarray(x)[:, None] - np.asarray(y)).min(1) if len(y) else np.full(len(x), np.inf)


if "--seen" in sys.argv:
    total, nulls = [], []
    for (a, b), offset in CLOCK.items():
        (za, ra), (zb, rb) = get(a), get(b)
        x, y = ra.start.values.astype(float), rb.start.values + offset
        # only rest dives that fall while both tags record
        lo, hi = max(0, offset), min(len(za), len(zb) + offset)
        both = lambda s, e: s[(s > lo + 1200) & (s < hi - 1200)]
        x, y = both(x, None), both(y, None)
        lag = [float((y - s)[np.abs(y - s).argmin()]) for s in x]
        hits = np.sum(near(x, y) <= NEAR) + np.sum(near(y, x) <= NEAR)
        moves = np.r_[np.arange(180, 1201), -np.arange(180, 1201)]
        null = np.array([np.sum(near(x, y + m) <= NEAR) + np.sum(near(y + m, x) <= NEAR) for m in moves])
        total.append(hits)
        nulls.append(null)
        n = len(x) + len(y)
        print(f"{a} and {b}: rest dives {len(x)} and {len(y)} while both tags ran, in step {hits} of {n}, partner moved {null.mean():.2f} of {n} (at most {null.max()}), share of moves as good {np.mean(null >= hits):.4f}, starts apart {[round(v) for v in lag]} s")
    draws = np.sum([rng.choice(q, 20000) for q in nulls], 0)
    print(f"all pairs: in step {sum(total)}, moved {draws.mean():.2f}, p {(1 + np.sum(draws >= sum(total))) / 20001:.4f}")
    sys.exit()

(za, ra), (zb, rb), (zc, rc) = get("sw090a"), get("sw090b"), get("sw090c")
x, y, c = ra.start.values.astype(float), rb.start.values + CLOCK["sw090a", "sw090b"], rc.start.values.astype(float)
print("rest dives of 090c:", [(int(s), int(e), "head down" if d else "head up") for s, e, d in rc.values])
together = np.array([(s + y[np.abs(y - s).argmin()]) / 2 for s in x if np.abs(y - s).min() <= 60])


def best(c):
    """Largest number of matches with both whales over all offsets, and the middle of the best offsets."""
    tries = np.unique(np.round((together[:, None] - c).ravel()[:, None] + np.arange(-NEAR, NEAR + 1)).ravel())
    count = np.array([np.sum((near(c + o, x) <= NEAR) & (near(c + o, y) <= NEAR)) for o in tries])
    return count.max(), float(np.median(tries[count == count.max()]))


if len(c) < 2:
    sys.exit("no answer: fewer than two rest dives")
hits, offset = best(c)
gaps = np.diff(c)
orders = list(itertools.permutations(gaps)) if math.factorial(len(gaps)) <= 5040 else [rng.permutation(gaps) for _ in range(5000)]
null = np.array([best(np.r_[0, np.cumsum(g)])[0] for g in orders])
print(f"matches {hits} of {len(c)} at offset {offset:.0f} s, orders of the pauses {len(orders)}, as good {np.mean(null >= hits):.4f}, mean {null.mean():.2f}")
for name, other in (("090a", x), ("090b", y)):
    print(f"  starts of 090c minus those of {name}:", [round(float((s + offset) - other[np.abs(other - s - offset).argmin()])) for s in c])


def dives(z, r):
    """Starts of dives deeper than 100 m: last second above 5 m."""
    deep = z > 100
    out, i = [], 0
    while i < len(z):
        if deep[i]:
            up = np.flatnonzero(z[:i] < 5)
            if len(up):
                out.append(up[-1])
            later = np.flatnonzero(z[i:] < 5)
            i += later[0] if len(later) else len(z)
        i += 1
    return np.array(out, float)


da, db, dc = dives(za, ra), dives(zb, rb) + CLOCK["sw090a", "sw090b"], dives(zc, rc)
others = np.r_[da, db]
score = lambda o: np.mean(np.minimum(near(dc + o, others), 600))
wrong = np.array([score(offset + m) for m in np.r_[np.arange(180, 1201, 10), -np.arange(180, 1201, 10)]])
print(f"deep dives {len(da)}, {len(db)}, {len(dc)}: mean distance of 090c to the nearest dive of the others {score(offset):.0f} s, at moved offsets {wrong.mean():.0f} s, as good {np.mean(wrong <= score(offset)):.4f}; distances {[round(v) for v in near(dc + offset, others)]}")
