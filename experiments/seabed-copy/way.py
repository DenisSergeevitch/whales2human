#!/usr/bin/env python3
"""The way of the bottom's copy through the minutes of each whale.

    python3 way.py ways.pkl sets/*.pkl          files of one region only

Each minute gives every delay and drift a score: +8.5 at best where a copy stands far over the noise, -3.5 where there is none. The way that collects most is the copy, if it goes no faster than a whale can swim (4 m/s).
What stays at the same delay for a whale is not the bottom but the whale: the later pulses of its own click, which come 2.2 to 4.8 ms after the first. They are taken off, and a way that looks like them is closed and the search repeated.
"""
import pathlib, pickle, sys
import numpy as np
from numba import njit
import region
from pairs import VS, axis

ZERO, C0, FAST = len(VS) // 2, 1500., 4.
smooth = lambda x: np.convolve(np.pad(x, 1, "edge"), np.ones(3) / 3, "valid")
def noise(m): return np.convolve(np.pad(m["N"], 7, "edge"), np.ones(15) / 15, "valid")


@njit(cache=True)
def best(S, T, V, D, near):
    m, nv, nd = S.shape; W = S[0].copy(); B = np.zeros((m, nv, nd), np.int32); step = D[1] - D[0]
    for k in range(1, m):
        dt = T[k] - T[k - 1]; X = np.full((nv, nd), -1e9); q = near * (1 + dt / 2); r = int(q / step + 1.5)
        for v in range(nv):
            for d in range(nd):
                b = -1e9; w = 0
                for u in range(max(0, v - 3), min(nv, v + 4)):
                    c = (D[d] - (V[u] + V[v]) / 2 * dt - D[0]) / step; i0 = int(np.floor(c + .5))
                    for i in range(max(0, i0 - r), min(nd, i0 + r + 1)):
                        s = W[u, i] - 1. * (abs(i - c) * step / q) ** 2 - .3 * abs(u - v)
                        if s > b: b = s; w = u * nd + i
                if b > -1e8: X[v, d] = b + S[k, v, d]; B[k, v, d] = w
        W = X
    a = int(np.argmax(W)); out = np.zeros(m, np.int64); s = W.ravel()[a]
    for k in range(m - 1, -1, -1):
        out[k] = a
        if k: a = B[k].ravel()[a]
    return s, out


def fast(ms, way, depth, height, D):
    """Which delay and drift would need a whale faster than 4 m/s, or one above the surface? Delay of the copy: angle. With the delay of the surface echo: distance and depth."""
    zr = depth - height; g = 2e3 * height / C0; s0 = D / g; tau = ms / 1e3
    def at(s, t): R = (4 * zr ** 2 - (C0 * t) ** 2) / (2 * C0 * t + 4 * zr * s); return R * np.sqrt(np.maximum(1 - s ** 2, 0)), zr - R * s
    x0, z0 = at(np.minimum(s0, 1.), tau); o = np.ones((len(VS), len(D)), bool)
    for a, v in enumerate(VS): x1, z1 = at(np.minimum(s0 + v / g, 1.), tau + way * 60 / 1e3); o[a] = (np.hypot(x1 - x0, z1 - z0) / 60 > FAST) | (z0 < -60) | (z0 > depth + 60) | (s0 > 1.03)
    return o


def table(M, depth, height, D, off=()):
    E = np.array([np.array([smooth(v) for v in m["E"]]) for m in M]); N = np.array([noise(m) for m in M]); still = np.maximum(np.quantile(E[:, ZERO], .4, 0), 0)
    T = (E - still[None, None]) / (N / np.sqrt(3) * 1.2 + .6 * still[None])[:, None]; L = np.where(T > 0, np.minimum(T ** 2 / 2, 12.), 0) - 3.5
    for i, m in enumerate(M): L[i][fast(m["ms"], m["way"], depth, height, D)] = -8.
    for w in off:
        for i in range(len(M)): L[i][:, np.abs(D - w[i]) < .35] = -3.5
    return L


def follow(L, M, D):
    s, a = best(L.astype("f8"), np.array([m["mid"] for m in M]), VS, D, .06); d, v = a % len(D), a // len(D); return dict(D=D[d], v=v, score=s / len(M), each=L[np.arange(len(M)), v, d])


def own_pulse(w): k = w["each"] > 0; d = w["D"][k]; return len(d) < 3 or (d.min() > 2.2 and d.max() < 4.8 and np.ptp(d) < .8)


def whale(M, depth, height, D):
    off = []
    for t in range(3):
        w = follow(table(M, depth, height, D, off), M, D)
        if not own_pulse(w): return dict(w, tries=t)
        off.append(w["D"])
    return dict(w, tries=3)


if __name__ == "__main__":
    out = []
    for f in sys.argv[2:]:
        z = pickle.load(open(f, "rb")); D = axis(z["rate"])[2]; p = region.place(f)
        for i, M in enumerate(z["whales"]): out.append(dict(whale(M, region.depth(f), region.mic(p), D), place=p, file=pathlib.Path(f).stem, whale=i, rate=z["rate"], M=M))
    pickle.dump(out, open(sys.argv[1], "wb"))
    for p in sorted({w["place"] for w in out}): s = [w["score"] for w in out if w["place"] == p]; print(f"{p:9s} {len(s):3d} whales, {sum(len(w['M']) for w in out if w['place'] == p):4d} minutes, score of the way (quartiles) {np.round(np.quantile(s, [.25, .5, .75]), 1)}")
