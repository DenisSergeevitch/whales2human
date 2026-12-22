"""Analytic projection bounds and an independent S130 recount."""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sparring_tempo import PLOTS, read, times


def bounds(x, r):
    """Use median = max of pair minima = min of pair maxima.

    In each adjacent pair the shared click can balance both gaps up to
    half their combined span. Other gaps have independent endpoints.
    The final time enters monotonically. No optimisation library.
    """
    d = np.diff(x)
    upper, lower = [], []
    for i, j in combinations(range(3), 2):
        high = min(d[i], d[j])+2*r
        low = max(d[i], d[j])-2*r
        if j == i+1:
            high = min(high, (d[i]+d[j])/2+r)
            low = max(low, (d[i]+d[j])/2-r)
        upper.append(high)
        lower.append(low)
    return x[-1]-r+min(lower), x[-1]+r+max(upper)


def recount_a(arrays, r, u, pixel, stop, scene):
    _, _, (_, t0), _, _ = PLOTS[scene]
    old_step = np.diff(times(scene, np.array([0, 1])))[0]
    scores = np.zeros(3, int)
    prior = np.zeros(4, int)
    for t in range(1500*u, stop-500*u+1, 250*u):
        histories = [x[max(0, i-4):i] for x in arrays for i in [np.searchsorted(x, t, "right")]]
        if any(len(x) != 4 or x[0] < r or t-x[-1] > 600*u-r or
               min(np.diff(x)) < 50*u+2*r or max(np.diff(x)) > 600*u-2*r for x in histories):
            continue
        if r and any(np.any((t-r < a) & (a <= t+r)) for a in arrays):
            continue
        pool = sorted((z, k) for k, xs in enumerate(histories) for z in xs)[-3:]
        marks = np.array([v for v, k in pool])
        repeat = pool[1][1] == pool[2][1]
        if min(np.diff(t0+marks/(1000*u))) > old_step:
            prior[:2] += [1, repeat]
        if min(np.diff(marks)) <= pixel:
            continue
        prior[2:] += [1, repeat]
        limits = [bounds(x, r) for x in histories]
        i = int(limits[0][0] > limits[1][1])
        j = 1-i
        if limits[i][1] >= limits[j][0]:
            continue
        new = i
        if repeat and pool[-1][1] == i:
            if limits[j][1]-limits[i][0] < 50*u:
                new = j
            elif limits[j][0]-limits[i][1] < 50*u:
                continue
        upcoming = [min(x[x > t], default=2*stop) for x in arrays]
        if min(upcoming)+r <= t+500*u and abs(upcoming[1]-upcoming[0]) > 2*r:
            scores += [1, upcoming[i] < upcoming[j], new != i]
    if not r:
        print("seconds and exact columns, support and repeats", *prior)
    print("A n, hits and changes", *scores)


def recount_b(arrays, r, u, stop):
    losses = np.zeros((100, 2))
    counts = np.zeros(4, int)
    for b, a in (arrays, arrays[::-1]):
        gaps = np.diff(b)
        events = []
        for j in range(4, len(b)-1):
            past = sorted(gaps[j-4:j])
            if (b[j]+r+600*u > stop or b[j-4] < r or b[j+1]+r > stop or
                    past[0] < 50*u+2*r or past[3] > 600*u-2*r):
                continue
            # Four times the nominal gap excess. A gap can move by
            # 2r and the 1.5-median threshold by another 3r.
            excess = 4*gaps[j]-3*(past[1]+past[2])
            if -20*r < excess <= 20*r:
                continue
            events.append((j, int(excess > 0)))
        idx, y = np.asarray(events).T
        p = (np.cumsum(y)-y+1)/(2+np.arange(len(y)))
        for k in range(100):
            moved = (a+stop*k//100) % stop
            delta = b[idx, None]-moved
            ok = ((delta > 0) & (delta+2*r <= 600*u) & (moved >= r)).any(axis=1)
            if r:
                ok &= (np.abs(delta) > 2*r).all(axis=1)
            nearest = np.min(np.where(delta > 0, abs(b[idx-1, None]-moved), stop), axis=1)
            near = ok & (nearest+2*r <= 40*u)
            far = ok & (nearest-2*r >= 80*u)
            if k == 0:
                counts += [near.sum(), far.sum(), y[near].sum(), y[far].sum()]
            valid = near | far
            errors = np.stack((p, np.minimum(1, p+.1*near)))-y
            losses[k] += np.sum(errors[:, valid]**2, axis=1)
    gain = losses[:, 0]-losses[:, 1]
    print("B near/far, long near/far", *counts, "Brier", losses[0]/sum(counts[:2]),
          "beaten", sum(gain[1:]+1e-12 < gain[0]))


def main():
    marks = read(Path(sys.argv[1]))
    for scene in [3, 8]:
        _, _, (x0, a), (x1, b), _ = PLOTS[scene]
        u = int(2*(x1-x0))
        pixel = (b-a)*2000
        stop = (b-a)*1000*u
        arrays = [np.rint((times(scene, xs)-a)*1000*u).astype(np.int64)
                  for xs in marks[scene].values()]
        arrays = [xs[(xs >= 0) & (xs <= stop)] for xs in arrays]
        print("minimum worst-case lag for a robust switch, ms", 3*pixel/u)
        for r in [0, pixel//2]:
            print("scene", scene, "rounding", bool(r))
            recount_a(arrays, r, u, pixel, stop, scene)
            recount_b(arrays, r, u, stop)


if __name__ == "__main__":
    main()
