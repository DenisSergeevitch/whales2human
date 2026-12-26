"""T-3326. Use only a field recording and two sample positions for the recurrence test."""

import hashlib
from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy.signal import find_peaks

HZ = 16000


@lru_cache(maxsize=2)
def sound(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"input changed: {path}")
    samples, hz = sf.read(path, dtype="float32", always_2d=True)
    if hz != HZ or samples.shape[1] != 4:
        raise ValueError("unexpected recording")
    channel = samples[:, 2]
    dx = np.diff(channel, prepend=0.0)
    return channel.copy(), np.convolve(dx * dx, np.ones(8), mode="same")


def pick(en, t):
    return int(t - 32 + np.argmax(en[t - 32 : t + 33]))


def recurrence(audio, t, u):
    """No tracks, bearings, flanks, second recorder or echo flags."""
    x, en = audio
    if u - t < 128 or t < 32 or u + 32 >= len(en):
        raise ValueError("require two ordered, separated windows")
    a, b = pick(en, t), pick(en, u)
    start, stop = max(0, t - 4 * HZ), min(len(x), u + 4 * HZ)
    noise = np.median(en[start:stop:4])
    if noise <= 0:
        raise ValueError("no noise estimate")
    peaks = start + find_peaks(en[start:stop], height=32 * noise, distance=128)[0]
    pa = peaks[(np.abs(peaks - a) >= 4800) & (np.abs(peaks - a) <= 48000) & (np.abs(peaks - b) >= 480)]
    pb = peaks[(np.abs(peaks - b) >= 4800) & (np.abs(peaks - b) <= 48000) & (np.abs(peaks - a) >= 480)]
    diff = (pb - b)[None, :] - (pa - a)[:, None]

    def count(shift):
        hits = np.where(np.abs(diff - shift) <= 24)[0]
        return len(hits) if (pa[hits] < a).any() and (pa[hits] > a).any() else 0

    db = lambda p: round(10 * np.log10(en[p] / noise), 3)
    return (a, b, db(a), db(b), count(0), count(800), count(1600))


def raw_times(audio, moments):
    x, en = audio
    observed = []
    for t in moments:
        if t is None or t < 384 or t + 384 >= len(en):
            return None
        p = pick(en, t)
        background = np.median(np.r_[en[t - 384 : t - 128], en[t + 128 : t + 384]])
        if np.max(np.abs(x[t - 32 : t + 33])) >= 0.999 or background <= 0 or en[p] < 16 * background:
            return None
        observed.append(p)
    return tuple(observed)
