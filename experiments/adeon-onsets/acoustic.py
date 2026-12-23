"""Fixed latency 4-channel click detector. No file-wise normalization or track fitting."""

import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, find_peaks, sosfilt

from fetch import fetch, inputs

FS = 16000
FRAME = 4000
LOOK = 256
PAIRS = list(combinations(range(4), 2))
DIFF = np.array([np.eye(4)[j] - np.eye(4)[i] for i, j in PAIRS])
# Source points towards the earlier arrival. Components X, Y, Z.
MAP = np.linalg.pinv(DIFF[:, [1, 3, 0]])
SHIFTS = [(0, 0, 0, 0), (0, 0, 0, 16592), (0, 16592, 34768, 54704)]


def direction(w):
    """Estimate six delays (samples) by partially whitened cross correlation."""
    n = len(w)
    z = np.fft.rfft(w * np.hanning(128)[None, :, None], axis=1)
    z[:, :14] = 0
    z[:, 60:] = 0
    z /= np.maximum(np.abs(z), 1e-10) ** 0.55
    z /= np.sqrt(np.sum(abs(z) ** 2, axis=1, keepdims=True) + 1e-20)
    i, j = np.array(PAIRS).T
    cc = np.fft.irfft(z[:, :, j] * z[:, :, i].conj(), n=512, axis=1) * 256
    v = cc[:, np.arange(-41, 42)]
    k = np.argmax(v[:, 1:-1], axis=1) + 1
    a, b, c = [v[np.arange(n)[:, None], k + d, np.arange(6)] for d in (-1, 0, 1)]
    delay = (k - 41 + 0.5 * (a - c) / (a - 2 * b + c - 1e-12)) / 4
    u = -delay @ MAP.T
    rms = np.sqrt(np.mean((delay + u @ DIFF[:, [1, 3, 0]].T) ** 2, axis=1))
    norm = np.linalg.norm(u, axis=1)
    return u, norm, rms, b.min(axis=1)


def detect(x, mode=0):
    # The shifted negative controls pad with zeros and discard startup.
    if mode:
        x = x.copy()
        for j, k in enumerate(SHIFTS[mode]):
            if k:
                x[k:, j] = x[:-k, j]
                x[:k, j] = 0
    filt = butter(3, [1900, 7400], fs=FS, btype="bandpass", output="sos").astype("f")
    h = sosfilt(filt, x, axis=0)
    amp = abs(h[:, 0])
    # Local maximum within ±8 ms. No peak-distance chaining.
    p = find_peaks(amp)[0]
    p = p[(p >= 5 * FS) & (p + LOOK < len(x))]
    p = p[amp[p] == maximum_filter1d(amp, 257)[p]]
    block = np.abs(h[: len(h) // FRAME * FRAME : 8, 0]).reshape(-1, FRAME // 8)
    floors = np.median(block, axis=1) / 0.67449 + 1e-10
    p = p[amp[p] >= 5.0 * floors[p // FRAME - 1]]
    p = p[((p // FRAME + 1) * FRAME + LOOK) <= len(x)]
    out = []
    for i in range(0, len(p), 512):
        peak = p[i : i + 512]
        idx = peak[:, None] + np.arange(-64, 64)
        w = h[idx]
        u, norm, rms, cc = direction(w)
        # Physical broad gate; retain lengths for calibration before tight cut.
        valid = (
            (cc >= 0.39)
            & (rms <= 0.34)
            & (norm > 3)
            & (norm < 8)
            & (abs(x[idx]).max(axis=(1, 2)) < 0.999)
        )
        if not valid.any():
            continue
        peak = peak[valid]
        raw = x[idx[valid], 0]
        energy = abs(np.fft.rfft(raw * np.hanning(128))) ** 2
        mid = energy[:, 8:37].mean(axis=1)
        high = energy[:, 52:63].mean(axis=1)
        low = energy[:, 2:5].mean(axis=1)
        ratio = 10 * np.log10((mid + 1e-20) / (high + 1e-20))
        rumble = 10 * np.log10((low + 1e-20) / (mid + 1e-20))
        out.append(
            np.column_stack(
                [
                    peak,
                    u[valid],
                    norm[valid],
                    rms[valid],
                    cc[valid],
                    amp[peak] / floors[peak // FRAME - 1],
                    ratio,
                    rumble,
                ]
            )
        )
    return np.vstack(out) if out else np.empty((0, 10))


def decode(f):
    info = sf.info(f)
    assert (info.channels, info.samplerate, info.subtype) == (4, 16000, "PCM_24")
    return sf.read(f, dtype="float32")[0]


def process(job):
    root, r, placebo = job
    name = Path(r["path"]).name
    f = root / name
    t0 = time.monotonic()
    fetch((root, r))
    x = decode(f)
    modes = 3 if placebo else 1
    a = {str(i): detect(x, i) for i in range(modes)}
    np.savez(root / (name + ".npz"), frames=len(x), **a)
    return (
        name,
        round(len(x) / FS, 3),
        [len(b) for b in a.values()],
        round(time.monotonic() - t0, 2),
    )


if __name__ == "__main__":
    root = Path(sys.argv[2])
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        jobs = [(root, r, sys.argv[1] == "train") for r in inputs(sys.argv[1])]
        for item in pool.map(process, jobs):
            print(*item, flush=True)
