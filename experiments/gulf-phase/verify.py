"""Reconstruct the frozen comparison using scalar bins and augmented least squares."""
import csv
import sys
from collections import defaultdict
from math import log1p
from pathlib import Path

import numpy as np


def rows(group, name):
    with (Path(sys.argv[1]) / group / (name + ".csv")).open() as stream:
        yield from csv.DictReader(stream)


def panel(group, blocked):
    pieces, moments = defaultdict(list), defaultdict(dict)
    for r in rows(group, "pieces"):
        pieces[r["encounter"]].append((int(r["at"]), float(r["way"])))
    for r in rows(group, "moments"):
        m = int(r["moment"])
        if r["past_whole"] == "1" and m in (0, -1800, -1620, -1440, -1260, -1080):
            moments[r["encounter"]][m] = r["net"]
    covered, samples = set(), []
    for r in rows(group, "encounters"):
        clock = float(r["clock"])
        span = {int((clock + d) // 86400) for d in (-4080, 4320)}
        covered.update(span)
        key = r["encounter"]
        times = moments[key]
        if span & blocked or 0 not in times or len(times) < 4:
            continue
        clicks = list(map(int, r["clicks"].split()))
        for m in sorted(times):
            bins = [[] for _ in range(6)]
            age = 36.5
            for t, slope in pieces[key]:
                i = (m - 30 - t) // 360
                if 0 <= i < 6:
                    bins[i].append(slope)
                    if slope <= -.3:
                        age = min(age, (m - t) / 60)
            x = []
            for i, slopes in enumerate(bins):
                hi = (m + 4080 - 30) // 30 - 12 * i
                n = len(slopes)
                x.extend([sum(v <= -.3 for v in slopes) / (n + 3),
                          sum(v >= .3 for v in slopes) / (n + 3),
                          log1p(n), log1p(sum(clicks[hi-12:hi]))])
            drop = x[7] - x[3]
            x.extend([age, drop, age * drop, int(m == 0)])
            w = .5 if m == 0 else .5 / (len(times) - 1)
            samples.append((clock // 86400, x, times[m], w, m == min(times)))
    day, features, outcome, weight, placebo = map(np.array, zip(*samples))
    return covered, day, features, outcome, weight, placebo


dates, _, X, y, w, _ = panel("known", set())
_, days, Z, obs, v, flag = panel("new", dates)
a, b = [m[m[:, -1] == 1, -4:-2] for m in (X, Z)]
inside = ((a.min(0) <= b) & (b <= a.max(0))).all(1).sum()
unique = np.unique(days)
print("train, test, test dates, joint support", len(a), len(b), len(unique), inside)
if min(len(a), len(b)) < 30 or len(unique) < 20 or inside < .8 * len(b):
    sys.exit(0)

w /= w.sum()
mu = w @ X
sd = np.sqrt(w @ ((X - mu) ** 2))
sd[np.ptp(X, axis=0) == 0] = 1
sw = np.sqrt(w)
target = y.astype(float)
center = w @ target
loss = []
for k in (27, 28):
    design = ((X - mu) / sd)[:, :k] * sw[:, None]
    coeff = np.linalg.lstsq(np.vstack([design, np.sqrt(.1) * np.eye(k)]),
                            np.r_[sw * (target - center), np.zeros(k)], rcond=None)[0]
    for shifted in range(k - 26):
        test = Z.copy()
        if shifted:
            test[:, -1] = flag
        pred = center + ((test - mu) / sd)[:, :k] @ coeff
        sq = (pred - obs.astype(float)) ** 2
        loss.append([np.average(sq[days == d], weights=v[days == d]) for d in unique])

base, actual, shifted = np.array(loss)
diff = base - actual
draw = np.random.default_rng(4386).choice(diff, size=(10000, len(diff))).mean(axis=1)
removed = (diff.sum() - diff) / (len(diff) - 1)
print("baseline, selected, shifted MSE", *(f"{np.mean(s):.12f}" for s in loss))
print("relative gain, difference, lower bootstrap, omission min and max",
      *(f"{x:.12f}" for x in (diff.mean() / base.mean(), diff.mean(),
                             np.quantile(draw, .025), removed.min(), removed.max())))
