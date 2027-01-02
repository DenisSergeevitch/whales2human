"""How a row of clicks sounds, and how alike two rows sound.

A row gets two voices, one from its odd clicks and one from its even ones, as in T-3086 (../who-calls-next/voice.py). New here is what a voice is made of. The clicks are laid on top of each other,
and we ask at which delays this average click repeats itself. That shows the pulses inside the click, whose spacing goes with the size of the head, the echo off the ground, which goes with the place, and the pitch.
A voice has two parts of equal weight: the outline of these repeats at delays of 1.6 to 13.2 ms, and the repeats themselves, wave by wave, at .1 to 13.2 ms.
On the practice recorders this tells whales apart with less noise than the voices of T-3086, which end at 6.6 ms (see plan.md)."""
import numpy as np

BEFORE, WHOLE, FIT, SLIP = .001, .025, .012, .0006                   # s: sound before a click; sound kept; the part by which clicks are fitted on each other; how far they may be moved for that
MOST, LEAST = 20, 2                                                  # clicks for one voice
OUTLINE, WAVE, GRID = (.0016, .0132), (.0001, .0132), 25e-6          # s


def average(y, at, fs, rounds=3):
    """the average click of the clicks at samples `at` of the sound y, or None if there are too few"""
    a, n, m = int(BEFORE * fs), int(WHOLE * fs), int(SLIP * fs); at = at[(at > a + m) & (at < len(y) - n - m)]
    if len(at) < LEAST: return None
    Z = y[at[:, None] + np.arange(-a - m, n - a + m)].astype("f8"); Z /= np.sqrt((Z ** 2).sum(1, keepdims=True)) + 1e-12; h = int(FIT * fs); T = Z[np.argmax(np.abs(Z).max(1))][m:m + n]
    for _ in range(rounds):
        S = np.array([Z[:, m + s:m + s + h] @ T[:h] for s in range(-m, m + 1)]); T = np.mean([z[s:s + n] for z, s in zip(Z, S.argmax(0))], 0); T /= np.sqrt((T ** 2).sum()) + 1e-12
    return T.astype("f4")


def unit(x): return x / np.sqrt((x ** 2).sum() + 1e-12)


def voice(T, fs):
    """the voice that belongs to an average click: a list of numbers of length 1"""
    T = np.asarray(T, "f8"); a = np.fft.irfft(np.abs(np.fft.rfft(T, 2 * len(T))) ** 2)[:len(T)]; a = a / a[0]; i, j = int((OUTLINE[0] - 1e-4) * fs), int((OUTLINE[1] + 1e-4) * fs)
    A = a[i:j]; X = np.fft.fft(np.r_[A, np.zeros(len(A))]); m = len(X); X[m // 2 + 1:] = 0; X[1:m // 2] *= 2; e = np.abs(np.fft.ifft(X))[:len(A)]; k = np.hanning(9); e = np.interp(np.arange(*OUTLINE, GRID), np.arange(i, j) / fs, np.convolve(e, k / k.sum(), "same"))
    return np.r_[unit(e - e.mean()), unit(a[int(WAVE[0] * fs):int(WAVE[1] * fs)])] / np.sqrt(2)


def pair(y, t0, t, db, fs):
    """the average click of the odd and of the even clicks at times t (s), levels db (dB), of the sound y that begins at t0"""
    o = []
    for q in (slice(0, None, 2), slice(1, None, 2)): u, d = t[q], db[q]; o.append(average(y, np.round((np.sort(u[np.argsort(-d)[:MOST]]) - t0) * fs).astype(int), fs))
    return None if None in [None if x is None else 1 for x in o] else tuple(o)


def alike(a, b): return float(a[0] @ b[1] + a[1] @ b[0]) / 2         # odd clicks of one row with even clicks of the other, both ways


def clear(a): return max(0., float(a[0] @ a[1]))                     # how much the odd clicks of a row sound like its even ones
