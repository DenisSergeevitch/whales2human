#!/usr/bin/env python3
"""One microphone on the sea floor: its clicks, and the surface echoes that belong together.

    peaks(x)     every loud peak, as the tracker of T-1254 takes them (../adeon/bahamas.py), in s
    minutes(x)   lines of surface echoes: for a minute of sound, how long after a click its echo comes, and the clicks that have it

The delay of the surface echo is the same for all clicks from one place, so it sorts the clicks of several whales.
levels() to minutes() are those of ear.py in the branch measured-whales, unchanged but for what is not needed here (there the way back to T-2975 and T-2959 is told).
"""
import numpy as np
from numba import njit
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, find_peaks, sosfilt, sosfiltfilt

FS, STEP = 48000, 12; FB = FS // STEP                       # samples a second; samples in a step of the level (.25 ms); steps a second
CLICK, CAP, LOUDER = 14., 40., 3.                           # dB over the noise: a click; the most that a level counts; a click this much louder than ours hides what lies under it
SHORTEST, LONGEST = 25, 1600                                # ms: delays of the surface echo that are searched
COLUMN, PIECE, MOST = 5., 12, 2.5                           # s in a column; columns in a line of one minute; the most that one column can add
WAYS = np.arange(-20, 21) / 20.; LINE, NEXT = 7., 12        # ms a second: drifts of the echo; least score of a line; ms to the next line
WRONG = (-47, -39, -31, -23, -17, 17, 23, 31, 39, 47, 55, 63)       # ms beside the echo, where nothing should be
PURE, OWN = .5, 8                                           # least share of own clicks in a line; least number of them


def peaks(x):
    """clicks() of ../adeon/bahamas.py for sound in the memory."""
    y = sosfiltfilt(butter(4, [3000, 15000], "band", fs=FS, output="sos"), x.astype("f4")); e = sosfiltfilt(butter(2, 400, fs=FS, output="sos"), y ** 2); n = len(e) // FS
    noise = np.repeat(np.median(e[:n * FS].reshape(n, FS), 1), FS); noise = np.r_[noise, np.full(len(e) - len(noise), noise[-1])]; return find_peaks(10 * np.log10(np.maximum(e, 1e-9) / np.maximum(noise, 1e-9)), height=10, distance=int(.02 * FS))[0] / FS


def levels(x):
    """The sound between 3 and 20 kHz, and its level over the noise of the second, every .25 ms."""
    y = sosfilt(butter(4, [3000, 20000], btype="band", fs=FS, output="sos"), x).astype("f4"); n = len(y) // STEP; e = (y[:n * STEP].reshape(-1, STEP) ** 2).mean(1)
    k = n // FB; b = np.median(e[:k * FB].reshape(k, FB), 1); b = np.r_[b, np.full((n - k * FB + FB - 1) // FB, b[-1])]; return y, np.clip(10 * np.log10(np.maximum(e / np.repeat(b, FB)[:n], 1e-3)), -10, 60).astype("f4")


def clicks(L, near=16):
    """The loudest step within 4 ms, 14 dB or more over the noise."""
    k = np.flatnonzero((L >= CLICK) & (L == maximum_filter1d(L, 2 * near + 1))); k = k[np.r_[True, np.diff(k) > near]] if len(k) else k; return k[(k > 60) & (k < len(L) - (LONGEST + 60) * FB // 1000 - 800)]


@njit(cache=True)
def after(L, k, s, n):
    """Level 0 to n ms after every click, capped, less that of the ms around. Nothing under a louder click."""
    R = np.full((len(k), n), np.nan, np.float32); raw = np.zeros(n + 30)
    for q in range(len(k)):
        for j in range(n + 30):
            a = k[q] + j * 4 - 2; raw[j] = np.nan
            if a >= 0 and a + 4 <= len(L): raw[j] = (min(L[a], CAP) + min(L[a + 1], CAP) + min(L[a + 2], CAP) + min(L[a + 3], CAP)) / 4
        m = q + 1
        while m < len(k) and k[m] < k[q] + (n + 40) * 4:
            if s[m] >= s[q] + LOUDER:
                i = (k[m] - k[q]) // 4
                for j in range(max(0, i - 2), min(n + 30, i + 8)): raw[j] = np.nan
            m += 1
        for j in range(2, n):
            if raw[j] != raw[j]: continue
            b = 0.; c = 0
            for i in range(max(2, j - 14), j - 3):
                if raw[i] == raw[i]: b += raw[i]; c += 1
            for i in range(j + 6, j + 20):
                if raw[i] == raw[i]: b += raw[i]; c += 1
            if c >= 8: R[q, j] = raw[j] - b / c
    return R


@njit(cache=True)
def best(R, t, nt, ways):
    """For every start and every delay the best straight line of a minute: score and drift."""
    nd = R.shape[1]; A = np.zeros((nt, nd), np.float32); N = np.zeros((nt, nd), np.float32)
    for q in range(len(t)):
        k = int(t[q] / COLUMN)
        if 0 <= k < nt:
            for d in range(nd):
                if R[q, d] == R[q, d]: A[k, d] += R[q, d]; N[k, d] += 1.
    C = np.full((nt, nd), np.nan, np.float32); n = nt - PIECE + 1; B = np.full((n, nd), -9., np.float32); W = np.zeros((n, nd), np.float32)
    for k in range(nt):
        for d in range(SHORTEST, nd - 1):
            m = N[k, d - 1] + N[k, d] + N[k, d + 1]
            if m >= 3: C[k, d] = min(max((A[k, d - 1] + A[k, d] + A[k, d + 1]) / np.sqrt(m), -MOST), MOST)
    for k in range(n):
        for d in range(SHORTEST, nd - 1):
            for v in ways:
                p = 0.; m = 0
                for i in range(PIECE):
                    x = int(np.floor(d + v * (i - (PIECE - 1) / 2.) * COLUMN + .5))
                    if SHORTEST <= x < nd - 1 and C[k + i, x] == C[k + i, x]: p += C[k + i, x]; m += 1
                if m >= 8 and p / np.sqrt(m) > B[k, d]: B[k, d] = p / np.sqrt(m); W[k, d] = v
    return B, W


def lines(B, W):
    """Middle s, delay ms, drift ms/s and score of the lines, the best first, none that runs within 12 ms of a better one."""
    k, d = np.nonzero(B >= LINE); used, out = np.zeros(B.shape, bool), []
    for i in np.argsort(-B[k, d], kind="stable"):
        a, b, v = k[i], d[i], W[k[i], d[i]]
        if used[a, b]: continue
        out.append((a * COLUMN + PIECE * COLUMN / 2, float(b), float(v), float(B[a, b])))
        for j in range(max(0, a - 5), min(len(B), a + 6)): m = int(round(b + v * (j - a) * COLUMN)); used[j, max(0, m - NEXT):max(0, m + NEXT + 1)] = True
    return sorted(out)


def echo_of(E, t, mid, ms, way):
    """Is the surface echo of the line there after each click? Energy at its place over that just before it."""
    b = np.rint((t + (ms + way * (t - mid)) / 1e3) * FB).astype(int); X = lambda lo, hi: np.arange(int(lo * FB / 1e3), int(hi * FB / 1e3) + 1); ok = (b + X(-13, 0)[0] >= 0) & (b + X(0, 6)[-1] < len(E)); e, g = np.zeros(len(t)), np.ones(len(t))
    e[ok] = E[b[ok][:, None] + X(-1, 4)].mean(1); g[ok] = E[b[ok][:, None] + X(-13, -3)].mean(1); return e / g


def minutes(x):
    """Every line of a surface echo: middle (s), delay ms and drift ms/s of the echo, the clicks that have it, and the share of them that is truly the whale's."""
    y, L = levels(x); k = clicks(L); s, t = L[k], k / FB; B, W = best(after(L, k, s, LONGEST), t, int(len(L) / FB / COLUMN), WAYS); E = 10 ** (L.astype("f8") / 10); out = []
    for mid, ms, way, score in lines(B, W):
        a, b = np.searchsorted(t, [mid - 30, mid + 30]); q = np.nonzero(echo_of(E, t[a:b], mid, ms, way) >= 2.)[0] + a
        if len(q) < OWN: continue
        chance = np.mean([np.mean(echo_of(E, t[a:b], mid, ms + d, way) >= 2.) for d in WRONG if ms + d >= 14]); pure = max((len(q) - chance * (b - a)) / max(1 - chance, .1), 0) / len(q)
        if pure >= PURE and len(q) * pure >= OWN: out.append(dict(mid=mid, ms=ms, way=way, score=score, pure=pure, at=t[q]))
    return out
