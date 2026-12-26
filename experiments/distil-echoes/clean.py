#!/usr/bin/env python3
"""Writes a recording again without the echoes of its calls.

    python3 clean.py IN.wav calls.csv OUT.wav

calls.csv: columns start (s of the first click in this recording) and gaps (ms between the clicks, with blanks between them). Any list of calls of one microphone will do, echoes and all.
who.py names the calls that are the echo of an earlier one and tells their lag. Behind every click of the earlier call the sound is then pressed down, from .8 ms before that lag to 13 ms after it, tone by tone, to the noise of the 50 ms around it. The first 4 ms of a click of another call that falls into this window stay as they are.
13 ms, because nine tenths of an echo off the sea surface come within 11 to 13 ms (T-2891).
"""
import csv, sys
import numpy as np
from scipy.signal import istft, stft

BEFORE, TAIL, OWN, AROUND = .0008, .013, (-.0006, .004), .05          # s


def take_out(x, fs, clicks, lag, others=()):
    """x without what follows each of these clicks (s) after lag (s). Clicks of others (s) are left alone."""
    a = max(0, int((clicks[0] - .1) * fs)); b = min(len(x), int((clicks[-1] + lag + .15) * fs)); n = 4 * max(16, round(.0013 * fs / 4)); _, t, X = stft(x[a:b], fs, nperseg=n, noverlap=n - n // 4, padded=True); t = t + a / fs; P = np.abs(X) ** 2; loud = np.zeros(len(t), bool)
    for c in list(clicks) + [c + lag for c in clicks] + list(others): loud |= (t > c - .002) & (t < c + .02)
    for c in clicks:
        at = c + lag; inside = (t >= at - BEFORE) & (t <= at + TAIL)
        for o in others: inside &= ~((t >= o + OWN[0]) & (t <= o + OWN[1]))
        quiet = (np.abs(t - at) < AROUND + TAIL) & ~loud
        if quiet.sum() < 8: quiet = ~loud
        N = np.median(P[:, quiet], 1) / np.log(2); X[:, inside] *= np.minimum(1, np.sqrt(N[:, None] / np.maximum(P[:, inside], 1e-30)))
    y = istft(X, fs, nperseg=n, noverlap=n - n // 4)[1][:b - a]; out = x.copy(); out[a:a + len(y)] = y; return out


def jobs(C):
    """Which calls are echoes, and what to take out: for each echo the clicks of its call, those included that only the echo has kept, and the lag in s."""
    import who
    echo, J = set(), []
    for i, a in enumerate(C):
        for j in range(i + 1, len(C)):
            b = C[j]
            if b["t"][0] - a["t"][0] >= who.SOON: break
            kind, _, x = who.what(a, b)
            if kind != "copy" or abs(x) < .001 or i in echo or j in echo: continue
            first, second, x = (a, b, x) if x > 0 else (b, a, -x); more = [t for t in second["t"] - x if np.abs(first["t"] - t).min() > .002]; echo.add(j if first is a else i); J.append((np.sort(np.r_[first["t"], more]), x))
    return echo, J


def main(sound, table, out):
    import soundfile as sf
    x, fs = sf.read(sound, dtype="float64"); C = sorted((dict(t=float(r["start"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3) for r in csv.DictReader(open(table))), key=lambda c: c["t"][0]); echo, J = jobs(C); true = np.concatenate([c["t"] for k, c in enumerate(C) if k not in echo])
    for clicks, lag in J: x = take_out(x, fs, clicks, lag, [t for t in true if np.abs(clicks - t).min() > .002])
    sf.write(out, x, fs, subtype="FLOAT" if out.endswith(".wav") else None); print(len(C), "calls,", len(echo), "of them echoes, taken out")


if __name__ == "__main__": main(*sys.argv[1:])
