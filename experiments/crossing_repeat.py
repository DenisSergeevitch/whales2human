"""Masked method B. Find repeated waveform lags without the operator's key."""
import csv
from pathlib import Path
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfiltfilt

RATE = 120000
MS = RATE // 1000


def pcm(path):
    with wave.open(str(path), "rb") as w:
        if w.getparams()[:4] != (2, 2, RATE, 80*MS):
            raise ValueError("Expected 80 ms of stereo 120 kHz PCM16")
        return np.frombuffer(w.readframes(80*MS), "<i2").reshape(-1, 2).astype(float)


def filtered(x, low, high):
    return sosfiltfilt(butter(4, [low, high], fs=RATE, btype="bandpass", output="sos"), x, axis=0)


def winner(x):
    # Each lag has two different means and norms on its overlapping support.
    lags = np.arange(180, 1201)
    n = len(x)-lags
    sums = np.r_[0., np.cumsum(x)]
    squares = np.r_[0., np.cumsum(x*x)]
    ab = np.correlate(x, x, mode="full")[len(x)-1+lags]
    left, right = sums[n], sums[-1]-sums[lags]
    den = np.sqrt(np.maximum(0, squares[n]-left**2/n) *
                  np.maximum(0, squares[-1]-squares[lags]-right**2/n))
    score = np.divide(abs(ab-left*right/n), den, where=den > 0, out=np.zeros_like(den))
    k = int(np.argmax(score))
    margin = score[k]-max(score[abs(lags-lags[k]) > 12])
    return int(lags[k]), float(score[k]), float(margin)


def analyze(x):
    results, means = [], []
    for lo, hi in [(3000, 30000), (2000, 20000)]:
        y = filtered(x, lo, hi)[28*MS:52*MS]
        peaks = [winner(channel) for channel in y.T]
        results.extend(v for peak in peaks for v in peak)
        a, b = [p[0] for p in peaks]
        if abs(a-b) <= 12 and all(r >= .25 and margin >= .05 for _, r, margin in peaks):
            means.append((a+b)/2)
    reliable = len(means) == 2 and abs(means[1]-means[0]) <= 12
    return [*results, means[0]/MS if reliable else ""]


def measure(folder, output):
    files = sorted(folder.glob("*.wav"))
    if len(files) != 26:
        raise ValueError("Expected all 26 windows")
    fields = [f"{band}_{side}_{value}" for band in ("main", "alt")
              for side in ("L", "R") for value in ("frames", "r", "margin")]
    with output.open("x", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["id", *fields, "spacing_ms"])
        for path in files:
            writer.writerow([path.stem, *analyze(pcm(path))])


if __name__ == "__main__":
    measure(*map(Path, sys.argv[1:]))
