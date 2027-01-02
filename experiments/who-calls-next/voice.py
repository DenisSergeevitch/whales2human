#!/usr/bin/env python3
"""The row of pulses of a call, and how alike two calls are (rules A and B of plan.md).

    python3 voice.py make KEEP calls.csv voices.csv RATE      from the click shapes that the reader kept, RATE thinned samples a second (50000 in the Pacific, 49342 in the Gulf)
                                                              KEEP: the folder with a folder for each deployment, or several with commas between them

voices.csv has two strings for each call, one from its odd clicks and one from its even ones: the height of the row at 128 delays from 1.5 to 6.58 ms in steps of .04 ms, one letter each, A for 0 or less, then .05 for each step.
"""
import csv, pathlib, sys
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import hilbert

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
DELAYS = 1.5 + .04 * np.arange(128)                      # ms
BEFORE, AFTER, PULSE, EDGE, LAGS, SMOOTH, AROUND = 20, 400, 80, 12, 340, 5, 81
TAPER = np.ones(PULSE); TAPER[:EDGE] = np.hanning(2 * EDGE)[:EDGE]; TAPER[-EDGE:] = np.hanning(2 * EDGE)[EDGE:]


def align(shapes):
    """420 samples of each click, its main pulse at sample 20."""
    x = np.asarray(shapes, float); k = np.abs(x[:, 24:96]).argmax(1) + 24; return np.stack([np.pad(v, (0, BEFORE + AFTER))[j - BEFORE:j + AFTER] for v, j in zip(x, k)])


def match(y):
    """Each click against its own main pulse, at delays of 0 to 339 samples, 1 at delay 0."""
    n = 1024; m = np.fft.irfft(np.fft.rfft(y, n, axis=1) * np.conj(np.fft.rfft(y[:, :PULSE] * TAPER, n, axis=1)), n, axis=1)[:, :LAGS]; return m / np.maximum(np.abs(m[:, :1]), 1e-9)


def row(m, rate):
    """The row of pulses: mean over the clicks, envelope, natural logarithm, less its own mean over 81 samples."""
    e = np.log(uniform_filter1d(np.abs(hilbert(m.mean(0))), SMOOTH) + 1e-3); return np.interp(DELAYS, np.arange(LAGS) / rate * 1e3, e - uniform_filter1d(e, AROUND, mode="nearest"))


def rows(shapes, rate): m = match(align(shapes)); return row(m[::2], rate), row(m[1::2], rate)


def write(r): return "".join(LETTERS[k] for k in np.clip(np.round(r / .05), 0, 63).astype(int))


def unit(X): X = X - X.mean(-1, keepdims=True); return X / np.sqrt((X ** 2).sum(-1, keepdims=True) + 1e-9)


AT = np.full(128, 0); AT[[ord(c) for c in LETTERS]] = np.arange(64)
def read(strings): return unit(AT[np.frombuffer("".join(strings).encode(), "u1").reshape(len(strings), -1)] * .05)


def alike(O, E, i, j):
    """Mean of two products: the odd clicks of one call with the even clicks of the other, both ways."""
    return ((O[i] * E[j]).sum(-1) + (E[i] * O[j]).sum(-1)) / 2


def make(keep, calls, out, rate):
    by, lost = {}, 0
    for r in csv.DictReader(open(calls)): by.setdefault((r["deployment"], r["file"], int(float(r["start"]) // 240)), []).append(r)
    with open(out, "w", newline="") as f:
        W = csv.writer(f, lineterminator="\n"); W.writerow(["deployment", "file", "start", "odd", "even"])
        for (d, n, k), C in sorted(by.items()):
            z = np.load(next(p for p in (pathlib.Path(x) / d / f"{n}_{k:02d}.npz" for x in keep.split(",")) if p.exists())); t = z["t"] + float(z["t0"]); w = z["w"]
            for r in C:
                T = float(r["start"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3; i = np.array([np.abs(t - x).argmin() for x in T])
                if np.abs(t[i] - T).max() > .003 or len(set(i)) < len(i): lost += 1; continue
                a, b = rows(w[i], float(rate)); W.writerow([d, n, r["start"], write(a), write(b)])
    print(sum(map(len, by.values())) - lost, "calls with a voice,", lost, "whose clicks were not kept")


if __name__ == "__main__":
    if sys.argv[1:2] == ["make"]: make(*sys.argv[2:6])
    else: sys.exit(__doc__)
