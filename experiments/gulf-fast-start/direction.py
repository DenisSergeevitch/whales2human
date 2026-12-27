#!/usr/bin/env python3
"""Which way does a caller go whose echo was heard? The echo delay of the clicks around the call, along straight lines through its own echo.

    python3 direction.py calls.csv ways.csv        for every readable call with an echo
"""
import csv, sys, warnings
import numpy as np
from numba import njit
from multiprocessing import Pool
import whale as w
from score import load, readable, heard, strong, delay, key, DEPTH

warnings.simplefilter("ignore")
STEPS, CAP, NEAR_DB = 4, 64., 8.         # steps of the level in one bin, quarter dB, dB
WIDTH = STEPS / w.FB                     # .973 ms
SPEEDS = np.round(np.arange(-2.5, 2.501, .1), 2)
ROUND, MOST, LEAST, SCORE, OWN = 45., 300, 15, 6., .004


@njit(cache=True)
def values(L, T, S, t, s, n, sign):
    """Level n bins after (or before) every click, less that of the bins around; nothing next to other clicks."""
    R = np.full((len(T), n), np.nan)
    for q in range(len(T)):
        raw = np.full(n + 30, np.nan)
        for j in range(n + 30):
            a = int(round(T[q] * w_fb + sign * j * STEPS - STEPS / 2.))
            if a >= 0 and a + STEPS <= len(L):
                x = 0.
                for k in range(STEPS): x += min(float(L[a + k]), CAP)
                raw[j] = x / STEPS
        for m in range(len(t)):
            d = (t[m] - T[q]) * sign
            if abs(d) < .0035 or abs(d) > (n + 40) * w_width or s[m] < S[q] - NEAR_DB: continue
            k = int(round(d / w_width)); u, v = (k - 2, k + 8) if sign > 0 else (k - 8, k + 2)
            for j in range(max(0, u), min(n + 30, v)): raw[j] = np.nan
        for j in range(2, n):
            if raw[j] != raw[j]: continue
            b = 0.; c = 0
            for k in range(max(2, j - 14), j - 3):
                if raw[k] == raw[k]: b += raw[k]; c += 1
            for k in range(j + 6, j + 20):
                if raw[k] == raw[k]: b += raw[k]; c += 1
            if c >= 8: R[q, j] = raw[j] - b / c
    return R


w_fb, w_width = w.FB, WIDTH


def lines(R, dt, near):
    """Best line that starts within near = (first, last) bin at the time of the call: score, speed, delay."""
    sd = np.sqrt(np.nanmean(R[:, 4:] ** 2)); best = (-9., 0., 0.)
    for v in SPEEDS:
        S = np.full(near[1] - near[0] + 3, np.nan)
        for y, j in enumerate(range(near[0] - 1, near[1] + 2)):
            k = j + np.round(v * dt / (WIDTH * 1e3)).astype(int); ok = (k >= 4) & (k < R.shape[1]); x = R[np.flatnonzero(ok), k[ok]]; x = x[np.isfinite(x)]
            if len(x) >= max(3, .3 * len(dt)): S[y] = x.sum() / np.sqrt(len(x)) / sd
        for y in range(1, len(S) - 1):
            q = S[y - 1:y + 2]
            if np.isfinite(q).any() and np.nanmean(q) * 3 ** .5 > best[0]: best = (float(np.nanmean(q) * 3 ** .5), float(v), (near[0] - 1 + y) * WIDTH * 1e3)
    return best


def steep(depth): return .2 if depth < 1000 else .3          # ms/s, from here on a caller goes down


def way(z, middle, level, ms, depth, loud):
    """z: sound around the call, clicks in the clock of the recording; the middle of the call is at middle. With a loud echo nothing is left out next to other clicks, or the echo would be."""
    t, s = z["t"], z["s"].astype("f8"); q = np.flatnonzero((np.abs(t - middle) <= ROUND) & (s >= level - NEAR_DB))
    if len(q) < LEAST: return dict(way="cannot tell", clicks=len(q))
    if len(q) > MOST: q = q[np.linspace(0, len(q) - 1, MOST).astype(int)]
    n = int((ms + 2.6 * ROUND) / 1e3 / WIDTH) + 4; near = (int(round((ms - 3) / 1e3 / WIDTH)), int(round((ms + 3) / 1e3 / WIDTH)))

    def read(q):
        o = {}
        for name, sign in (("", 1), ("back_", -1)): x, v, d = lines(values(z["L"], t[q] - z["at"], s[q] + 99 * loud, t - z["at"], s, n, sign), t[q] - middle, near); o.update({name + "score": round(x, 1), name + "speed": v, name + "ms": round(d, 1)})
        return o

    o = read(q); limit = SCORE
    if o["score"] >= SCORE and o["back_score"] >= SCORE:                 # an echo as loud as a click is in the list of clicks and finds its own click before it
        u = t[q] - (o["back_ms"] + o["back_speed"] * (t[q] - middle)) / 1e3; a = t[s >= level - NEAR_DB]; j = np.searchsorted(a, u); alone = np.minimum(np.abs(a[np.minimum(j, len(a) - 1)] - u), np.abs(a[np.maximum(j - 1, 0)] - u)) > OWN
        if alone.sum() < LEAST: return dict(o, way="cannot tell", clicks=int(alone.sum()))
        q = q[alone]; o = read(q); limit = max(SCORE, o["score"] / 2)
    return dict(o, clicks=len(q), way="cannot tell" if o["score"] < SCORE or o["back_score"] >= limit else "down" if o["speed"] >= steep(depth) - .01 else "up" if o["speed"] <= .01 - steep(depth) else "level")


def one(a):
    name, size, r = a; T = r["start"] + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3; x, t0 = w.sound(name, size, max(0., T.mean() - ROUND - 1), min(w.length(name), T.mean() + ROUND + 1.5)); z = w.clicks(x); z["at"] = t0; z["t"] = z["t"] + t0
    return dict(way(z, T.mean(), r["level"], delay(r), DEPTH[r["deployment"]], strong(r)), call=key(r), deployment=r["deployment"], kind=r["kind"], own_ms=delay(r), loud=int(strong(r)))


COLUMNS = "call deployment kind own_ms loud way clicks score speed ms back_score back_speed back_ms".split()


def main(table, out):
    V = sorted((r for r in load(table) if readable(r) and heard(r)), key=key); names = {(d, w.stamp(n)): (n, s) for d in {r["deployment"] for r in V} for n, s, _ in w.recordings(d)}
    with Pool(6) as p: D = p.map(one, [(*names[r["deployment"], r["file"]], r) for r in V], chunksize=1)
    with open(out, "w", newline="") as f: W = csv.DictWriter(f, COLUMNS, restval="", lineterminator="\n"); W.writeheader(); W.writerows(D)
    print(len(D), "readable calls with an echo")


if __name__ == "__main__": main(*sys.argv[1:3])
