"""What does the measure of crowd.py give for the array whales of T-2564, whose answer is known? See plan.md.

    python3 arrays.py

Even tracks only. Two minutes of each hour are kept, as at the deep recorders. A whale clicking then is a train."""
import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "crowd-pace"), str(HERE.parent / "gulf-pace")]
import dolphins  # noqa: E402
from crowd import GULF, NEW, slope  # noqa: E402

warnings.simplefilter("ignore")
G = dolphins.Even(GULF, NEW)
k = np.flatnonzero(G.good)
y = np.array([np.median(G.p[i]) for i in k])
site, first, last, day = G.site[k], G.first[k], G.last[k], G.day[k]
whole = np.array([((site == site[i]) & (np.arange(len(k)) != i) & (first < last[i] + 1800) & (last > first[i] - 1800)).sum() for i in range(len(k))])
r = slope(y, whole, site, day)
print(f"others within half an hour, as in T-2564: {r[0]:+.1f}% ({r[1]:+.1f} to {r[2]:+.1f}), {r[3]} whales, {r[4]} days")
got = []
for start in range(0, 3600, 300):
    a, b = np.floor((first - start) / 3600).astype(int), np.floor((last - start) / 3600).astype(int)
    who, hour = [], []
    for i in range(len(k)):
        for h in range(a[i], b[i] + 1):
            t = h * 3600 + start
            if first[i] < t + 120 and last[i] > t:
                who.append(i), hour.append(h)
    who, hour = np.array(who), np.array(hour)
    n = np.array([((site[who] == site[w]) & (hour != h) & (abs(hour - h) <= 3)).sum() for w, h in zip(who, hour)])
    # as above without hours in which this same whale is heard
    m = np.array([((site[who] == site[w]) & (hour != h) & (abs(hour - h) <= 3) & (who != w)).sum() for w, h in zip(who, hour)])
    got.append([*slope(y[who], n, site[who], day[who], reps=1000)[:4], slope(y[who], m, site[who], day[who], reps=10)[0]])
got = np.array(got)
print(f"trains in the hours around, two minutes of each, mean of {len(got)} starts: {got[:, 0].mean():+.1f}% ({got[:, 1].mean():+.1f} to {got[:, 2].mean():+.1f}), single starts {got[:, 0].min():+.1f} to {got[:, 0].max():+.1f}, about {got[:, 3].mean():.0f} trains; the whale itself never counted {got[:, 4].mean():+.1f}%")
