"""Second calculation for the second plan, no shared code. Usage: stir_check.py S06_DIR

Rank correlation of the movement of 090a and 090b, second by second, inside their common rests,
against the same with one record turned. No threshold for a stir. Starts and ends come from pressure
and the long axis of the accelerometer.
"""
import glob
import os
import sys

import numpy as np
import scipy.io
import scipy.stats

rng = np.random.default_rng(5)


def tag(name):
    m = scipy.io.loadmat(glob.glob(os.path.join(sys.argv[1], f"sw??_{name}prh*.mat"))[0], variable_names=["p", "Aw", "fs"])
    fs = int(round(float(m["fs"][0][0])))
    n = len(m["p"]) // fs
    a = np.nan_to_num(m["Aw"][:n * fs]).reshape(n, fs, 3)
    move = np.abs(np.diff(a, axis=1)).sum(2).max(1)  # strongest step inside the second
    lean = np.abs(np.median(a[:, :, 0], 1))
    return m["p"][:n * fs:fs, 0], np.convolve(lean, np.ones(61) / 61, "same"), move


(p1, l1, m1), (p2, l2, m2) = tag("090a"), tag("090b")
s = 1450
n = min(len(p1) - s, len(p2))
both = (l1[s:s + n] > .8) & (l2[:n] > .8) & (p1[s:s + n] > 2) & (p1[s:s + n] < 40) & (p2[:n] > 2) & (p2[:n] < 40)
edge = np.flatnonzero(np.diff(np.r_[0, both.astype(int), 0]))
spans = [(a + 60, b - 60) for a, b in zip(edge[::2], edge[1::2]) if b - a > 300]
score = lambda turn: np.average([scipy.stats.spearmanr(m1[s + a:s + b], np.roll(m2[a:b], t))[0] for (a, b), t in zip(spans, turn)], weights=[b - a for a, b in spans])
best = {lag: score([lag] * len(spans)) for lag in range(-3, 4)}
fake = np.array([max(score(q + lag) for lag in range(-3, 4)) for q in [np.array([rng.integers(20, b - a - 20) for a, b in spans]) for _ in range(500)]])
print(f"common rests {len(spans)}, {sum(b - a for a, b in spans) / 60:.0f} min; best link of movement within 3 s {max(best.values()):+.3f}, with one record turned {fake.mean():+.3f} (95% up to {np.quantile(fake, .95):+.3f}), p {(1 + np.sum(fake >= max(best.values()))) / 501:.4f}")

# after the two programs disagreed: is the link one of seconds or of slow change?
print("link by lag in s:", ", ".join(f"{lag:+d} {score([lag] * len(spans)):+.3f}" for lag in (-90, -60, -30, -15, -8, -4, -2, 0, 2, 4, 8, 15, 30, 60, 90)))


def flat(m, a, b):
    """Ranks minus their running mean over 61 s."""
    r = scipy.stats.rankdata(m[a:b])
    k = np.ones(61)
    return r - np.convolve(r, k, "same") / np.convolve(np.ones(len(r)), k, "same")


rows = [(flat(m1, s + a, s + b), flat(m2, a, b)) for a, b in spans]
fast = lambda turn: np.average([np.corrcoef(x, np.roll(y, t))[0, 1] for (x, y), t in zip(rows, turn)], weights=[len(x) for x, _ in rows])
now = max(fast([q] * len(rows)) for q in range(-3, 4))
fake = np.array([max(fast(q + lag) for lag in range(-3, 4)) for q in [np.array([rng.integers(20, len(x) - 20) for x, _ in rows]) for _ in range(1000)]])
print(f"slow change removed: best link within 3 s {now:+.3f}, turned {fake.mean():+.3f} (95% up to {np.quantile(fake, .95):+.3f}), p {(1 + np.sum(fake >= now)) / 1001:.4f}")
print("same by lag:", ", ".join(f"{lag:+d} {fast([lag] * len(rows)):+.3f}" for lag in range(-10, 11)))
print("by rest, lag 0:", ", ".join(f"{np.corrcoef(x, y)[0, 1]:+.2f} ({len(x)} s)" for x, y in rows))
