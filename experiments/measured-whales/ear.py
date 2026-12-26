#!/usr/bin/env python3
"""One microphone on the sea floor, nothing else: which clicks are of one whale, how far away is it, how deep?

    whales(x, depth_of_the_microphone) -> list of whales, each a list of its minutes

A click reaches the microphone three times: straight, off the ground under the microphone a moment later, and off the surface much later.
The delay of the surface echo is the same for all clicks from one place, so it sorts the clicks of several whales. The delay of the ground's copy tells the angle. Both together tell distance and depth.

This is the way of T-2975 (../distil-echoes and ../seabed-copy of #2975 and #2959) for recordings with 48,000 samples a second. New here:
  - surface echoes up to 1.6 s after the click (there .4 s), because these microphones lie 1,650 m deep;
  - the whale's own later pulses are told from the ground's copy by the surface echo. They follow it as they follow the click. The copy at the angle of the straight way follows the click alone;
  - a click has one surface echo. Of two whales that share more than half of their clicks the one with fewer clicks goes.
"""
import numpy as np
from numba import njit
from scipy.fft import fft, ifft, irfft, rfft
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfilt, sosfreqz

FS, STEP = 48000, 12; FB = FS // STEP                       # samples a second; samples in a step of the level (.25 ms); steps a second
CLICK, CAP, LOUDER = 14., 40., 3.                           # dB over the noise: a click; the most that a level counts; a click this much louder than ours hides what lies under it
SHORTEST, LONGEST = 25, 1600                                # ms: delays of the surface echo that are searched
COLUMN, PIECE, MOST = 5., 12, 2.5                           # s in a column; columns in a line of one minute; the most that one column can add
WAYS = np.arange(-20, 21) / 20.; LINE, NEXT = 7., 12        # ms a second: drifts of the echo; least score of a line; ms to the next line
WRONG = (-47, -39, -31, -23, -17, 17, 23, 31, 39, 47, 55, 63)       # ms beside the echo, where nothing should be
PURE, OWN, FEW = .5, 8, 4                                   # least share of own clicks in a line; least number of them; least minutes of a whale
F0, BAND = 11000., (3000, 22000)                            # Hz: middle of the clicks; band in which clicks are compared
PRE, POST, LAST, NF = .25e-3, .6e-3, 20e-3, 8192            # s of the click before and after its peak; s after it that are searched; length of the transform
NEAR, VS, D0, D1 = 3., np.arange(-.36, .361, .06), .6, 19.4 # s between two clicks that are compared; ms a minute: drifts of the copy; ms: delays of the copy that are searched
C0, FAST, HEIGHT = 1500., 4., 4.5                           # m/s: sound; faster than any whale; m: height of these microphones over the ground, "4-5 meters" (Ward and others 2008)
SURE = 8.                                                   # least strength of the whale's own later pulse before it is taken off
RATE = FS / 2; K = round(.05 * RATE / 1e3); DEL = int(D0 * RATE / 1e3) / RATE * 1e3 + K / RATE * 1e3 * (np.arange(int((D1 - D0) / .05)) + .5); ZERO = len(VS) // 2      # rate of the likeness; samples in a step of the delay; middles of the steps, ms
_f = np.fft.rfftfreq(NF, 1 / FS); _H = (np.abs(sosfreqz(butter(4, BAND, btype="band", fs=FS, output="sos"), 2 * np.pi * _f / FS)[1]) ** 2).astype("f4")


# ---------------------------------------------------------------- clicks and their surface echoes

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
    """Every line of a surface echo: middle (min), delay ms and drift ms/s of the echo, the clicks that have it, and the share of them that is truly the whale's."""
    y, L = levels(x); k = clicks(L); s, t = L[k], k / FB; B, W = best(after(L, k, s, LONGEST), t, int(len(L) / FB / COLUMN), WAYS); E = 10 ** (L.astype("f8") / 10); out = []
    for mid, ms, way, score in lines(B, W):
        a, b = np.searchsorted(t, [mid - 30, mid + 30]); q = np.nonzero(echo_of(E, t[a:b], mid, ms, way) >= 2.)[0] + a
        if len(q) < OWN: continue
        chance = np.mean([np.mean(echo_of(E, t[a:b], mid, ms + d, way) >= 2.) for d in WRONG if ms + d >= 14]); pure = max((len(q) - chance * (b - a)) / max(1 - chance, .1), 0) / len(q)
        if pure >= PURE and len(q) * pure >= OWN: out.append(dict(mid=mid / 60, ms=ms, way=way, score=score, n=len(q), pure=pure, u=(t[q] - mid) / 60, at=t[q], k=k[q], loud=float(np.median(s[q]))))
    return out, y, L


def chains(X, far=2.6, echo=5., least=FEW):
    """The minutes joined to whales by their surface echo alone (as ../seabed-copy/whales.py)."""
    M, D, V = (np.array([x[k] for x in X]) for k in ("mid", "ms", "way")); o = np.argsort(M, kind="stable"); used = np.zeros(len(M), bool); out = []
    for a in o:
        if used[a]: continue
        c = [a]; used[a] = True
        while True:
            j = c[-1]; k = [i for i in o if not used[i] and .45 <= M[i] - M[j] <= far]
            if not k: break
            e = np.array([abs(D[i] - D[j] - (V[i] + V[j]) / 2 * 60 * (M[i] - M[j])) / (1 + M[i] - M[j]) + .5 * (M[i] - M[j]) for i in k]); q = int(np.argmin(e))
            if e[q] > echo: break
            c.append(k[q]); used[k[q]] = True
        if len(c) >= least: out.append(c)
    return out


# ---------------------------------------------------------------- the copy off the ground

def turn(x, p, few=400):
    """Likeness of each click with the 20 ms after it, as a complex number at every second sample (as ../seabed-copy/likeness.py)."""
    a0 = int(PRE * FS); m = a0 + int(POST * FS); n = int(LAST * FS); pad = 700; O = []
    for i in range(0, len(p), few):
        g = p[i:i + few]; S = irfft(rfft(x[g[:, None] + np.arange(-pad, NF - pad)], axis=1) * _H, NF, axis=1)
        q = pad - 20 + np.argmax(np.abs(S[:, pad - 20:pad + 21]), 1); Y = S[np.arange(len(g))[:, None], q[:, None] + np.arange(-a0, m - a0 + n)]; T = Y[:, :m]
        C = np.conj(fft(T, NF, axis=1)) * fft(Y, NF, axis=1); C[:, NF // 2:] = 0; C[:, 1:NF // 2] *= 2; O.append((ifft(C, NF, axis=1)[:, :n:2] / (T.astype("f8") ** 2).sum(1, keepdims=True)).astype("c8"))
    return np.concatenate(O)


@njit(cache=True, fastmath=True)
def common(sec, u, c, rate, vs, near, j0, k, nd):
    """What neighbouring clicks of a minute have in common, for every drift and delay (as ../seabed-copy/pairs.py)."""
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


def strength(x, c):
    """How far what the neighbours have in common stands over the noise, for every drift and delay."""
    sec = x["at"]; o = np.argsort(sec); S, n, P = common(sec[o], x["u"][o].astype("f8"), c[o].astype("c8"), RATE, VS, NEAR, int(D0 * RATE / 1e3), K, len(DEL)); N = np.convolve(np.pad(P / np.sqrt(2 * max(n, 1)), 7, "edge"), np.ones(15) / 15, "valid")
    T = np.array([np.convolve(np.pad(v, 1, "edge"), np.ones(3) / 3, "valid") for v in S]) / (N / np.sqrt(3) * 1.2 + 1e-12); k = int(1.2 / (DEL[1] - DEL[0])); return T - np.median(np.lib.stride_tricks.sliding_window_view(np.pad(T, ((0, 0), (k, k)), "edge"), 2 * k + 1, axis=1), -1)


def echo_places(x, L):
    """Sample of the loudest place of the surface echo of each click."""
    b = np.rint((x["at"] + (x["ms"] + x["way"] * (x["at"] - x["mid"] * 60)) / 1e3) * FB).astype(int); w = np.minimum(b[:, None] + np.arange(-6, 13), len(L) - 1); return w[np.arange(len(b)), np.argmax(L[w], 1)] * STEP + STEP // 2


def own_pulse(T, U):
    """The whale's own later pulse: a delay between 2.2 and 9 ms that stays through the minutes after the click (T) and after its surface echo (U), and has a partner at twice the delay. Delay and strength."""
    v = []
    for Z in (T, U): z = np.clip(Z[:, ZERO], -3, 6).mean(0); z = np.convolve(np.pad(z, 3, "edge"), np.ones(7) / 7, "valid"); r = z[(DEL > 2) & (DEL < 16)]; v.append(z / (1.4826 * np.median(np.abs(r - np.median(r)))))
    k = np.flatnonzero((DEL >= 2.2) & (DEL <= 9.)); two = np.array([v[0][np.abs(DEL - 2 * DEL[i]) <= .2].max() if 2 * DEL[i] < DEL[-1] - .2 else 0. for i in k]); s = np.minimum(v[0][k], 8) + np.minimum(v[1][k], 8) + .5 * np.clip(two, 0, 6); s[v[0][k] < 2] = -9; i = int(np.argmax(s)); return float(DEL[k[i]]), float(s[i])


@njit(cache=True)
def path(S, T, V, D, near):
    """The way through the minutes that collects most (as best() of ../seabed-copy/way.py)."""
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


def impossible(ms, way, u, height):
    """Which delay and drift of the copy would need a whale faster than 4 m/s, above the surface or in the ground? (as fast() of ../seabed-copy/way.py)"""
    g = 2e3 * height / C0; s0 = DEL / g; tau = ms / 1e3
    def at(s, t): R = (4 * u ** 2 - (C0 * t) ** 2) / (2 * C0 * t + 4 * u * s); return R * np.sqrt(np.maximum(1 - s ** 2, 0)), u - R * s
    x0, z0 = at(np.minimum(s0, 1.), tau); o = np.ones((len(VS), len(DEL)), bool)
    for a, v in enumerate(VS): x1, z1 = at(np.minimum(s0 + v / g, 1.), tau + way * 60 / 1e3); o[a] = (np.hypot(x1 - x0, z1 - z0) / 60 > FAST) | (z0 < -60) | (z0 > u + height + 60) | (s0 > 1.03)
    return o


def both(ms, copy, u, height=HEIGHT):
    """m from microphone to whale, and depth of the whale in m, from the delays of its two echoes in ms: both() of ../distil-echoes/judge.py in #2975."""
    s = np.clip(np.asarray(copy) / (2 * height / 1.5), .02, 1.); t = 1.5 * np.asarray(ms); r = (4 * u * u - t * t) / (2 * t + 4 * u * s); return r, u - r * s


def guess(ms, u, deep=430.):
    """m from microphone to whale by the surface echo alone, every whale taken to be 430 m deep: distance() of ../distil-echoes/judge.py in #2975."""
    t = 1.5 * np.asarray(ms); z = min(deep, .8 * u); return np.maximum((4 * u * z - t * t) / (2 * t), u - z)


def whales(x, u, height=HEIGHT, least=FEW):
    """All whales that one microphone at the depth u hears in the sound x."""
    X, y, L = minutes(x); C = [sorted(c, key=lambda j: X[j]["mid"]) for c in chains(X, least=least)]; ids = [np.unique(np.concatenate([X[j]["k"] for j in c])) for c in C]; order = sorted(range(len(C)), key=lambda i: -len(ids[i])); keep = []
    for i in order:
        if all(len(np.intersect1d(ids[i], ids[j])) <= .5 * len(ids[i]) for j in keep): keep.append(i)
    out = []
    for i in sorted(keep, key=lambda i: X[C[i][0]]["mid"]):
        M = [X[j] for j in C[i]]; T = np.array([strength(q, turn(y, q["k"] * STEP + STEP // 2)) for q in M]); U = np.array([strength(q, turn(y, echo_places(q, L))) for q in M]); own, sure = own_pulse(T, U); S = np.where(T > 0, np.minimum(T ** 2 / 2, 12.), 0) - 3.5
        for j, q in enumerate(M): S[j][impossible(q["ms"], q["way"], u, height)] = -8.
        if sure >= SURE: S[:, :, np.abs(DEL - own) < .35] = -3.5
        s, a = path(S.astype("f8"), np.array([q["mid"] for q in M]), VS, DEL, .06); D = DEL[a % len(DEL)]; r, z = both([q["ms"] for q in M], D, u, height)
        out.append(dict(minutes=[dict(q, copy=float(d), distance=float(a_), depth=float(b_), guess=float(guess(q["ms"], u))) for q, d, a_, b_ in zip(M, D, r, z)], own=own if sure >= SURE else None, sure=sure, score=s / len(M), clicks=np.unique(np.concatenate([q["at"] for q in M]))))
    return out
