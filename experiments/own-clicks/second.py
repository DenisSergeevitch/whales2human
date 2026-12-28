"""A second reader by another principle. It is told only when the first nine clicks of a call came, and walks on from there by itself.

ear.py picks arrivals by their energy, weighs seven signs and goes back and forth over the call. This one lays the last nine clicks of the call, one by one, over the sound that follows
(matched filters), takes the first place that is like at least three of them and about as loud as the last ones, and goes on until .6 s bring nothing. It knows nothing of other whales, of the
copies off the ground, or of W01.
"""
import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import fftconvolve

BEFORE, BEHIND = 20, 130                          # samples (about 50 kHz) of a click before and after its peak
BANK, LIKE, VOTES = 9, .76, 3                     # clicks laid over the sound; likeness with at least so many of them
LEAST, GAP = .022, .6                             # s to the next click
FAINTER, LOUDER = -12., 8.                        # dB against the middle of the last three clicks
NEAR, FLOOR = .004, 16.                           # s: a place is the best within that; energy of the matched part over the noise in one sample
EDGE, FAR, SAME, SHARED = .022, .45, .00175, 4    # s: an echo off the surface comes so much later, within this much each time, after so many of the nine
MOST = 400                                        # clicks at most


def cut(y, p): u = y[p - BEFORE:p + BEHIND]; return u / np.sqrt((u ** 2).sum())


def places(y, a, b, bank, hiss, fs):
    """places between samples a and b (peaks of clicks): where, likeness with the third best of the bank, level dB"""
    n = BEFORE + BEHIND; m = int(NEAR * fs); lo, hi = max(0, a - BEFORE - m), min(len(y), b + BEHIND + m); z = y[lo:hi]
    if len(z) < 2 * n: return np.zeros(0, int), np.zeros(0), np.zeros(0)
    X = np.array([np.abs(fftconvolve(z, u[::-1], "valid")) for u in bank]); E = np.maximum(fftconvolve(z ** 2, np.ones(n), "valid") - hiss * n, 1e-30); L = np.minimum(1, X / np.sqrt(np.maximum(E, X ** 2)))
    like = np.sort(maximum_filter1d(L, 9, axis=1), 0)[-VOTES]; amp = np.sort(maximum_filter1d(X, 9, axis=1), 0)[-VOTES]; top = np.flatnonzero((amp >= maximum_filter1d(amp, 2 * m + 1)) & (amp ** 2 > FLOOR * hiss)); at = top + lo + BEFORE
    k = (at >= a) & (at <= b); return at[k], like[top[k]], 20 * np.log10(np.maximum(amp[top[k]], 1e-15))


def follow(y, fs, t0, nine, hiss=None):
    """y: sound of about 50 kHz, first sample at t0. nine: times of the first nine clicks. hiss: power of the noise, if it is not to come from all of y. Gives the times of all clicks, the nine first"""
    y = np.asarray(y, float); P = []; b = np.abs(y[:len(y) // 1000 * 1000].reshape(-1, 1000)); hiss = float(np.median(np.median(b, 1)) / .6745) ** 2 if hiss is None else hiss
    for t in nine:
        j = int(round((t - t0) * fs)); lo = max(0, j - 25); P.append(lo + int(np.argmax(np.abs(y[lo:j + 26]))))
    if min(P) < BEFORE or max(P) >= len(y) - BEHIND: return np.array(nine)
    bank = [cut(y, p) for p in P]; own = list(P); loud = [20 * np.log10(max(1e-15, np.sort([abs((y[p - BEFORE:p + BEHIND] * u).sum()) for u in bank])[-VOTES])) for p in P]
    at, like, lev = places(y, P[0], P[-1] + int(FAR * fs), bank, hiss, fs); d, w = [], []
    for i, p in enumerate(P):                     # the echo off the surface
        for q in np.flatnonzero((at > p + EDGE * fs) & (at < p + FAR * fs) & (lev < loud[i] - 1.5) & (lev > loud[i] - 22) & (like >= .4)):
            if min(abs(at[q] - x) for x in P) > .002 * fs: d.append(at[q] - p); w.append(i)
    D = 0.
    if d: d, w = np.array(d), np.array(w); k = np.array([len(set(w[np.abs(d - x) <= SAME * fs / 1.4])) for x in d]); D = float(np.median(d[np.abs(d - d[k.argmax()]) <= SAME * fs / 1.4])) if k.max() >= SHARED else 0.
    while len(own) < MOST:
        ref = np.median(loud[-3:]); hit = None; at, like, lev = places(y, own[-1] + int(LEAST * fs), own[-1] + int(GAP * fs), bank[-BANK:], hiss, fs)
        for q in np.flatnonzero((like >= LIKE) & (lev >= ref + FAINTER) & (lev <= ref + LOUDER)):
            if D and any(abs(at[q] - p - D) <= SAME * fs and lev[q] < l - 1 for p, l in zip(own, loud)): continue
            hit = q; break
        if hit is None: break
        j = int(at[hit]); j = max(0, j - 10) + int(np.argmax(np.abs(y[max(0, j - 10):j + 11])))
        if j + BEHIND >= len(y): break
        own.append(j); loud.append(float(lev[hit])); bank.append(cut(y, j))
    return np.r_[np.array(nine), t0 + np.array(own[9:]) / fs]
