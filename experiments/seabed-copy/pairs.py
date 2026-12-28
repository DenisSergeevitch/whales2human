#!/usr/bin/env python3
"""What do two neighbouring clicks of one whale have in common?

    python3 pairs.py SETS clicks/*.npz          files of one region only

The likeness of two clicks at most 3 s apart is multiplied, delay by delay, and the mean is taken over all pairs of a minute. Noise and the clicks of other whales are different each time and drop out.
The copy off the bottom stays, even off a rough bottom, because the whale has hardly moved. It is also tried with a drift of the delay within the minute, from -.36 to .36 ms a minute.
SETS/<file>.pkl: for each whale its minutes, with E (drift x delay): energy that comes back, as a share of the click's own, for each ms of delay; N: its noise.
"""
import os, pathlib, pickle, sys, time
import numpy as np
from numba import njit
import region
from whales import F0, GULF, chains, minutes

NEAR, VS, FIRST, LAST = 3., np.arange(-.36, .361, .06), .6, 19.4                # s; ms a minute; ms


def axis(rate): k = round(.05 * rate / 1e3); return k, k / rate * 1e3, int(FIRST * rate / 1e3) / rate * 1e3 + k / rate * 1e3 * (np.arange(int((LAST - FIRST) / .05)) + .5)      # samples in a step, ms, middles in ms


@njit(cache=True, fastmath=True)
def common(sec, u, c, rate, vs, near, j0, k, nd):
    n = len(sec); m = nd * k; S = np.zeros((len(vs), nd), np.float32); P = np.zeros(nd, np.float32); q = 2j * np.pi * F0 / rate; D = np.zeros((n, m), np.complex64); pairs = 0
    for a in range(len(vs)):
        for i in range(n):
            o = u[i] * vs[a] * rate / 1e3; s = int(np.floor(o)); f = o - s; g = np.complex64((1 - f) * np.exp(q * f)); h = np.complex64(f * np.exp(-q * (1 - f)))
            for j in range(m): b = min(max(j0 + j + s, 0), c.shape[1] - 2); D[i, j] = g * c[i, b] + h * c[i, b + 1]
        acc = np.zeros(m, np.complex64); lo = 0; pairs = 0
        for i in range(n):
            while sec[i] - sec[lo] > near:
                for j in range(m): acc[j] -= D[lo, j]
                lo += 1
            pairs += i - lo
            for j in range(m): S[a, j // k] += (acc[j].conjugate() * D[i, j]).real; acc[j] += D[i, j]
    for i in range(n):
        for j in range(m): P[j // k] += abs(c[i, j0 + j]) ** 2
    return S / (max(pairs, 1) * k), pairs, P / (n * k)


def shares(x, c, rate):
    """E and N of one minute. Clicks of other whales that pass by chance take away from every pair: hence the square of the share of own clicks."""
    sec = np.asarray(x["at"], float); o = np.argsort(sec); k, _, D = axis(rate); S, n, P = common(sec[o], x["u"][o].astype("f8"), c[o].astype("c8"), rate, VS, NEAR, int(FIRST * rate / 1e3), k, len(D))
    m = int(.3 * rate / 1e3); own = float(2 * (np.abs(c[:, :m]) ** 2).mean(0).sum() / rate * 1e3); p = x["pure"]; return S / own / p ** 2, P / own / np.sqrt(2 * max(n, 1)) / p ** 2


def one(f):
    X, rate = minutes(f); out = []
    for c in chains(X):
        M = []
        for j in c: E, N = shares(X[j], X[j]["c"], rate); M.append(dict(E=E.astype("f4"), N=N.astype("f4"), index=j, **{k: X[j][k] for k in ("pure", "n", "mid", "ms", "way", "loud")}))
        out.append(M)
    return out, rate


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for f in sys.argv[2:]:
        p = out / (pathlib.Path(f).stem + ".pkl"); t = time.time()
        if p.exists(): continue
        W, rate = one(f); pickle.dump(dict(rate=rate, whales=W), open(p, "wb")); print(p.stem, len(W), "whales", sum(map(len, W)), "minutes", round(time.time() - t), "s", flush=True)
