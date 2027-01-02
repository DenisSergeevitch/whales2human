#!/usr/bin/env python3
"""Follows the echo of one whale after the other through the sound, as a line of its delay (rules 2 to 5 of plan.md)."""
import pathlib, sys
import numpy as np
from numba import njit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "gulf-fast-start"))
import leaving as l
from after import LEAST, PIECE, WAYS, best

STEP, BIN, LOW, FINE = l.COLUMN, l.BIN, l.LOW, 4      # s, ms, first bin, parts of a bin
AHEAD, TAKE, CHECK, WIDE = 36, 12, 24, 60             # steps: looked ahead, taken, checked; bins to each side
BEND, GOOD, FAIR = .35, 1.45, 1.                      # price of a change of way, least mean of the steps checked and of those taken
CLOSED, SHORT, LINE, END = (-5, 12), 24, 36, 4        # bins closed around a line; steps of a line, of a listener; its last step is one of the last four


@njit(cache=True)
def values(A, N):
    """Sum over three bins over the root of their number, at most 2.5 to each side, zero where fewer than three clicks count."""
    nt, nd = A.shape; C = np.zeros((nt, nd), np.float32)
    for k in range(nt):
        for d in range(LOW, nd - 1):
            m = N[k, d - 1] + N[k, d] + N[k, d + 1]
            if m >= 3: C[k, d] = min(max((A[k, d - 1] + A[k, d] + A[k, d + 1]) / np.sqrt(m), -l_MOST), l_MOST)
    return C


l_MOST = l.MOST


@njit(cache=True)
def path(C, k0, x0, v0, sign, steps):
    """The best smooth way on from bin x0 at step k0 with way v0 (0 to 40 for -2 to 2 ms/s): bin and way of every step."""
    nt, nd = C.shape; P = 2 * WIDE * FINE + 1; base = int(round(x0 * FINE)) - WIDE * FINE; B = np.full((P, 41), -1e9); new = np.full((P, 41), -1e9); back = np.zeros((steps, P, 41), np.int8); B[WIDE * FINE, v0] = 0.; n = 0; lo = hi = WIDE * FINE
    for i in range(steps):
        k = k0 + sign * (i + 1)
        if k < 0 or k >= nt: break
        some = False; far = int(np.ceil(2. * STEP / BIN * FINE)); first, last = max(0, lo - far), min(P, hi + far + 1); new[first:last] = -1e9
        for v in range(max(0, v0 - i - 1), min(41, v0 + i + 2)):
            go = int(round((v - 20) * .1 * STEP / BIN * FINE)) * sign
            for p in range(max(first, lo + go), min(last, hi + go + 1)):
                d = (p + base + FINE // 2) // FINE
                if d < LOW or d >= nd - 1: continue
                top, u = -1e9, 0
                for a in range(max(0, v - 1), min(41, v + 2)):
                    y = B[p - go, a] - (BEND if a != v else 0.)
                    if y > top: top, u = y, a
                if top > -1e8: new[p, v] = top + C[k, d]; back[i, p, v] = u; some = True
        if not some: break
        B, new = new, B; new[lo:hi + 1] = -1e9; lo, hi, n = first, last - 1, i + 1
    X, V = np.zeros(n), np.zeros(n, np.int64)
    if n == 0: return X, V
    i = B.argmax(); p, v = i // 41, i % 41
    for i in range(n - 1, -1, -1): X[i] = (p + base) / FINE; V[i] = v; u = back[i, p, v]; p -= int(round((v - 20) * .1 * STEP / BIN * FINE)) * sign; v = u
    return X, V


def along(C, k, X): return C[k, np.clip(np.floor(X + .5).astype(int), 0, C.shape[1] - 1)]


def on(C, k, x, v, sign):
    """Goes on from a step for as long as the line is good: steps, bins, ways, values."""
    o = []
    while True:
        X, V = path(C, k, x, v, sign, AHEAD); n = min(TAKE, len(X))
        if n == 0: break
        q = k + sign * (np.arange(len(X)) + 1); c = along(C, q, X)
        if (len(X) >= CHECK and c[:CHECK].mean() < GOOD) or c[:n].mean() < FAIR: break
        o += list(zip(q[:n], X[:n], V[:n], c[:n])); k, x, v = int(q[n - 1]), float(X[n - 1]), int(V[n - 1])
        if n < TAKE: break
    return o


def lines(A, N):
    """Every line in the table, from the best straight minute on to both sides: arrays of step, bin, way, value."""
    C = values(A, N); B, W = best(A, N, WAYS); k, d = np.nonzero(B >= LEAST); closed = np.zeros(C.shape, bool); out = []
    for i in np.argsort(-B[k, d], kind="stable"):
        a, b, v = int(k[i]), int(d[i]), float(W[k[i], d[i]]); s = np.arange(a, a + PIECE); own = np.clip(np.floor(b + v * (s - a - (PIECE - 1) / 2) * STEP / BIN + .5).astype(int), 0, C.shape[1] - 1)
        if closed[s, own].sum() > 3: continue
        D = np.where(closed, 0., C).astype(np.float32); w = int(round(v / .1)) + 20; half = PIECE // 2; at = lambda x: b + v * x * STEP / BIN
        o = on(D, a + half, at(.5), w, -1)[::-1] + [(a + half, at(.5), w, along(D, np.array([a + half]), np.array([at(.5)]))[0])] + on(D, a + half, at(.5), w, 1)
        if len(o) < SHORT: closed[s, own] = True; continue
        o = np.array(o, float); r = np.floor(o[:, 1] + .5).astype(int)
        for x in range(*CLOSED): closed[o[:, 0].astype(int), np.clip(r + x, 0, C.shape[1] - 1)] = True
        out.append(o)
    return C, out


def listeners(A, N, k):
    """Lines that last until step k, found from the steps before it only."""
    return [o for o in lines(A[:k], N[:k])[1] if len(o) >= LINE and o[-1, 0] >= k - END]


def after(C, o, k):
    """The past of a listener and what its line does from step k on."""
    k0, x, v = int(o[-1, 0]), float(o[-1, 1]), int(o[-1, 2]); X, V = path(C, k0, x, v, 1, AHEAD + k - 1 - k0); X = X[k - 1 - k0:]; c = along(C, k + np.arange(len(X)), X); p = o[-min(30, len(o)):]; more = on(C, k0, x, v, 1)
    return dict(delay=x * BIN, age=(k - o[0, 0]) * STEP / 60, strength=o[-24:, 3].mean(), last=o[-6:, 3].mean(), before=(p[-1, 1] - p[0, 1]) * BIN / (p[-1, 0] - p[0, 0]) / STEP,
                next=c[:6].mean() if len(c) >= 24 else np.nan, way=(X[23] - X[0]) * BIN / 23 / STEP if len(X) >= 24 else np.nan, goes=max(0, (more[-1][0] if more else k0) - k + 1) * STEP / 60)
