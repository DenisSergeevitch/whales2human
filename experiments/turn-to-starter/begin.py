"""Any direction in which steady clicks begin after a quiet time, from the single clicks of T-2986, tracked there or not. No course of any whale is read.

    python3 begin.py CLICKS OUT.csv [RECORDER ...]"""
import csv, sys, pathlib
import numpy as np
from numba import njit
from tracks import recordings, unit, mean, angle

NEAR, CLOSE, NEED, STEADY = 6.0, 4.0, 20, 10     # degrees kept free before; degrees around the first click after; clicks and steady intervals in the first minute


@njit(cache=True)
def counts(t, u, c6, c4):
    """for each click: clicks within 6 degrees in the 60 and in the 120 s before, within 4 degrees in the 60 s after"""
    n = len(t); a60, a120, b = np.zeros(n, np.int64), np.zeros(n, np.int64), np.zeros(n, np.int64)
    for i in range(n):
        j = i - 1
        while j >= 0 and t[i] - t[j] <= 120:
            if u[i, 0] * u[j, 0] + u[i, 1] * u[j, 1] + u[i, 2] * u[j, 2] > c6:
                a120[i] += 1
                if t[i] - t[j] <= 60: a60[i] += 1
                if a60[i] > 3: break
            j -= 1
        if a60[i] > 3: continue
        j = i
        while j < n and t[j] - t[i] < 60:
            if u[i, 0] * u[j, 0] + u[i, 1] * u[j, 1] + u[i, 2] * u[j, 2] > c4: b[i] += 1
            j += 1
    return a60, a120, b


def steady(t):
    """intervals of 0.35 to 2 s that differ from the one before by less than a fifth, as in far.py"""
    d = np.diff(t); d = d[d > .12] if len(d) else d
    if len(d) < 2: return 0, np.nan
    k = (d[1:] > .35) & (d[1:] < 2) & (d[:-1] > .35) & (d[:-1] < 2) & (abs(d[1:] / d[:-1] - 1) < .2)
    return int(k.sum()), float(np.median(d[1:][k])) if k.any() else np.nan


def begins(t, u, w, loud, slow):
    a60, a120, b = counts(t, u, np.cos(np.radians(NEAR)), np.cos(np.radians(CLOSE))); taken = []
    for i in np.flatnonzero((t >= 60) & (a60 <= 3) & (b >= NEED)):
        if any(t[i] - c < 60 and angle(u[i], g) < 10 for c, g in taken): continue
        m = (t >= t[i]) & (t < t[i] + 60); m[m] = angle(u[m], u[i]) < CLOSE; g = mean(u[m]); s, pace = steady(t[m])
        if s < STEADY or not pace < 1.4: continue
        taken.append((t[i], g)); listeners = 0
        for j in np.unique(w[w >= 0]):
            if j in slow: continue
            v = w == j
            if all((v & (abs(t - x) <= 10)).sum() >= 5 for x in (t[i] - 60, t[i], t[i] + 60)) and angle(mean(u[v & (abs(t - t[i]) <= 10)]), g) >= 15: listeners += 1
        yield t[i], g, int(m.sum()), s, pace, float(np.median(loud[m])), int(a60[i]), int(a120[i]) if t[i] >= 120 else -1, listeners


if __name__ == "__main__":
    clicks = pathlib.Path(sys.argv[1]); out = csv.writer(open(sys.argv[2], "w"), lineterminator="\n"); out.writerow("recorder recording kind begin bearing height clicks steady pace loud before60 before120 listeners seconds".split())
    for p in sorted(clicks.glob("*.parquet")):
        if sys.argv[3:] and p.stem not in sys.argv[3:]: continue
        n = 0
        for rec, t, u, w, l, slow, kind in recordings(clicks, p.stem):
            for c, g, m, s, pace, loud, x, y, k in begins(t, u, w, l, slow):
                out.writerow([p.stem, rec, kind, f"{c:.2f}", f"{np.degrees(np.arctan2(g[1], g[0])):.1f}", f"{np.degrees(np.arcsin(g[2])):.1f}", m, s, f"{pace:.3f}", f"{loud:.1f}", x, y, k, f"{t[-1]:.0f}"]); n += 1
        print(p.stem, n, flush=True)
