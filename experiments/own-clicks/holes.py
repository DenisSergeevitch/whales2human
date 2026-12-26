"""A second look at the holes of a quick row: did clicks go unheard there?

A hole is a gap much wider than the pace on both sides of it (words.py). The pace asks for clicks in it, at equal distances. Here the nine own clicks nearest in time are laid over the sound
(matched filters of second.py: likeness with the third best of them, here with all the sound of the place, the noise too), and the best likeness within 15 in 100 of the pace around each of these
places is held against the same around the places halfway between them. If the first are better by .10 or more on average, the clicks are put in. A hole without that stays as it is.
"""
import numpy as np
from scipy.signal import fftconvolve
import second, words as W

PART, BANK, MORE = .15, 9, .10                    # part of the pace on either side of a place; own clicks laid over the sound; likeness by which the places have to be better
N = second.BEFORE + second.BEHIND


def best(y, i, h, bank):
    """the best likeness within h samples of sample i, and where"""
    z = y[i - h - second.BEFORE:i + h + second.BEHIND]; e = np.sqrt(np.maximum(fftconvolve(z ** 2, np.ones(N), "valid"), 1e-30)); L = np.array([np.abs(fftconvolve(z, u[::-1], "valid")) / e for u in bank]); top = L.max(1); q = np.argsort(top)[-second.VOTES]
    return float(top[q]), i - h + int(L[q].argmax())


def mend(y, fs, t0, noise, t, db, H):
    """y: sound of about 50 kHz, first sample at t0. t, db, H: times, levels and hidden places (ear.hidden) of a row. The same with the unheard clicks put in, and for every hole: number of the gap, clicks asked for, likeness there and halfway between"""
    v = W.filled(t); y = np.asarray(y, float); notes, add, H = [], [], [list(h) for h in H]
    if len(v) == len(t): return t, db, H, notes
    P = np.round((t - t0) * fs).astype(int); P = [None if p < 60 or p > len(y) - N - 60 else p - 25 + int(np.argmax(np.abs(y[p - 25:p + 26]))) for p in P]; unit = {}
    for k in range(len(t) - 1):
        on = v[(v > t[k] + 1e-6) & (v < t[k + 1] - 1e-6)]
        if not len(on): continue
        m = (t[k + 1] - t[k]) / (len(on) + 1); off = t[k] + m * (np.arange(len(on) + 1) + .5); h = int(round(PART * m * fs)); at = lambda q: int(round((q - t0) * fs)); near = [i for i in np.argsort(np.minimum(np.abs(t - t[k]), np.abs(t - t[k + 1]))) if P[i] is not None][:BANK]
        if len(near) < BANK or at(t[k]) < N or at(t[k + 1]) > len(y) - N: continue
        for i in near: unit.setdefault(i, second.cut(y, P[i]))
        bank = [unit[i] for i in near]; A = [best(y, at(q), h, bank) for q in on]; B = [best(y, at(q), h, bank) for q in off]; a, b = np.mean([x for x, _ in A]), np.mean([x for x, _ in B]); notes.append((k + 1, len(on), round(float(a), 3), round(float(b), 3)))
        if a - b >= MORE:
            H[k] = []
            for _, j in A: j = j - 10 + int(np.argmax(np.abs(y[j - 10:j + 11]))); add.append((t0 + j / fs, 10 * np.log10(max(1e-3, (y[j - 5:j + 5] ** 2).mean() / noise)), k))
    if not add: return t, db, H, notes
    o = np.argsort(np.r_[t, [q for q, *_ in add]]); H = [H[i] if i < len(H) else [] for i in o if i < len(H) or i >= len(t)]; return np.r_[t, [q for q, *_ in add]][o], np.r_[db, [d for _, d, _ in add]][o], H, notes
