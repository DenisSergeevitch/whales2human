#!/usr/bin/env python3
"""Echo lines without a list of clicks: whatever is loud leads, and we add up what sounds 20 ms to some hundred ms later (delaygram, one column for 2.5 s). Then one minute of it is added up along slanted lines, and the mass of what stands out is summed by its way (flow).

flow() gives for every 15 s the mass that sinks, that rises and all of it.
"""
import numpy as np
from numba import njit
from scipy.ndimage import median_filter
RATE = 197368 // 4 / 12
LAG = 4                                                          # steps in one bin of delay, .9729 ms
BIN = LAG / RATE * 1e3
COLUMN = 2.5                                                     # s
LOUD, MORE, TOP = 14., 6., 14.                                   # dB over the noise: what may lead, how much more still counts, and the most that counts of what follows
FIRST = 20.                                                      # ms
WAYS = np.round(np.arange(-3, 3.01, .1), 1)                      # ms a second
ARM = 12                                                         # columns to either side: one minute
EVERY = 6                                                        # one value in 15 s
CAP = 3.
LEAST = 6.                                                       # score of a ridge
NEAR = 15                                                        # bins: no two ridges nearer than this at one time
TURN, NEARER = .3, 2. / 1000.                                    # ms a second; 1/s: swimming straight nearer with 2 m/s from 1,000 m on


def delaygram(env, last, back=False):
    """env in quarter dB, last: latest delay in ms -> columns x bins, about normal where there is no echo; bin j is the delay (j + .5) * BIN. back: the same with time turned round, where no echo can be."""
    nb = int(last / BIN) + 12; n = int(round(COLUMN * RATE)); reach = nb * LAG; m = (len(env) - reach) // n; size = 1 << int(np.ceil(np.log2(n + reach + 1))); j0 = int(FIRST / BIN); x = env / np.float32(4.)
    if back: x = x[::-1]
    Z = np.zeros((m, nb), "f4"); part = np.zeros(m)
    for i in range(m):
        a = i * n; u = np.clip(x[a:a + n] - LOUD, 0, MORE); part[i] = (u > 0).sum()
        if part[i] == 0: continue
        v = np.minimum(x[a:a + n + reach], TOP); v = v - v.mean(); c = np.fft.irfft(np.conj(np.fft.rfft(u, size)) * np.fft.rfft(v, size), size)[:reach].reshape(nb, LAG).mean(1)[j0:]
        c = c - median_filter(c, 41, mode="nearest"); s = np.median(np.abs(c)) * 1.4826
        if s > 0: Z[i, j0:] = np.clip(c / s, -CAP, CAP)
    return (Z[::-1] if back else Z), part


@njit(cache=True, fastmath=True)
def _stack(Z, full, ways, arm, shift, every, j0):
    m, nb = Z.shape; c = np.arange(arm, m - arm, every); B = np.full((len(c), nb), np.float32(-9.)); W = np.zeros((len(c), nb), np.float32)
    for q in range(len(c)):
        i = c[q]; n = full[i - arm:i + arm + 1].sum()
        if n < 2 * arm // 3: continue
        r = 1. / np.sqrt(n)
        for w in range(len(ways)):
            for j in range(j0, nb):
                e = ways[w] * arm * shift
                if min(j - e, j + e) < j0 or max(j - e, j + e) >= nb - 1: continue
                s = 0.
                for k in range(-arm, arm + 1): s += Z[i + k, int(j + ways[w] * k * shift + .5)]
                if s * r > B[q, j]: B[q, j] = s * r; W[q, j] = ways[w]
    return B, W


def ridges(Z, part): return _stack(Z, (part > 0).astype(np.int64), WAYS, ARM, COLUMN / BIN, EVERY, int(FIRST / BIN))


@njit(cache=True)
def _peaks(B, W, least, near):
    o = []
    for q in range(len(B)):
        for j in range(B.shape[1]):
            if B[q, j] < least: continue
            ok = True
            for k in range(max(0, j - near), min(B.shape[1], j + near + 1)):
                if B[q, k] > B[q, j] or (B[q, k] == B[q, j] and k < j): ok = False; break
            if ok: o.append((float(q), (j + .5) * BIN, float(W[q, j]), float(B[q, j])))
    return o


def lines(env, last, back=False, least=None):
    """Every ridge, one value in 15 s: time of the middle of its minute in s from the start of env, delay in ms, way in ms/s, score."""
    Z, p = delaygram(env, last, back); B, W = ridges(Z, p); o = np.array(_peaks(B, W, LEAST if least is None else least, NEAR)).reshape(-1, 4); o[:, 0] = centre(o[:, 0])
    if back: o[:, 2] *= 1
    return o


def net(w, k): return float(((w >= TURN - 1e-4).sum() - (w <= -TURN + 1e-4).sum()) / (len(w) + k))


def centre(i): return (ARM + .5 + np.asarray(i) * EVERY) * COLUMN
