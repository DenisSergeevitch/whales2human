"""The band limited energy detector of Raven Pro 1.6 as Oestreich and others 2024 used it, and their rule for a day with sperm whales

    from detector import NEW, OLD, finds, begin, whales
    start, length, noise = finds(sound, NEW)   # in frames, sound at 16,000 samples a second
    whales(begin(start, NEW)) > 0              # their yes or no for a day

NEW is the detector of their Table S3, OLD the one behind their tables of 2016. What the settings leave open was read off the authors' own tables.
"""

import numpy as np
from scipy import fft, signal

RATE = 16000
# A window has W samples and moves by hop, the bins lo to hi hold 1,400 to 4,000 Hz. Noise: blocks of B frames, windows moved by H frames. A find has short to long frames, and gap frames lie between two
NEW = dict(W=512, hop=26, lo=44, hi=128, B=1231, H=305, short=5, long=20, gap=20)
OLD = dict(W=256, hop=128, lo=22, hi=64, B=250, H=62, short=1, long=4, gap=4)


class Detector:
    """Takes the sound in pieces of any length. In single precision, as Raven seems to: in double precision one frame of 16,554 finds falls on the other side of the line"""

    def __init__(self, k, precision=np.float32):
        self.k, self.window = k, signal.windows.hann(k["W"], sym=False).astype(precision)
        self.sound, self.power, self.first, self.over, self.noise = np.empty(0, precision), np.empty(0), 0, [], []

    def push(self, sound):
        k, x = self.k, np.concatenate([self.sound, np.asarray(sound, self.sound.dtype)])
        n = max(0, (len(x) - k["W"]) // k["hop"] + 1)
        power = np.empty(n)
        if n:
            frames = np.lib.stride_tricks.sliding_window_view(x, k["W"])[:: k["hop"]]
            for i in range(0, n, 4096):
                X = fft.rfft(frames[i : min(n, i + 4096)] * self.window)[:, k["lo"] : k["hi"] + 1]
                power[i : i + len(X)] = (X.real**2 + X.imag**2).sum(1, dtype=float)
        self.sound, self.power = x[n * k["hop"] :].copy(), np.concatenate([self.power, power])
        self.blocks(False)

    def blocks(self, last):
        """The noise of a block is the 20th percentile of the last window that begins no later than the block. A frame counts if it is 5 dB over it"""
        k = self.k
        while (j := len(self.noise) * k["B"]) + (0 if last else k["B"]) < self.first + len(self.power) + (0 if last else 1):
            a, b = j // k["H"] * k["H"] - self.first, j - self.first
            level = np.percentile(self.power[a : a + k["B"]], 20)
            block = self.power[b : b + k["B"]]
            self.over.append(block >= level * 10**0.5)  # true also where the recording is all zeros: such a gap becomes one long find and is dropped, as in Raven
            self.noise.append(level)
        keep = len(self.noise) * k["B"] // k["H"] * k["H"]
        self.power, self.first = self.power[keep - self.first :].copy(), keep

    def end(self):
        """Frames over the noise, joined over gaps that are too short, kept if neither too short nor too long and filled to 70%"""
        self.blocks(True)
        k, over = self.k, np.concatenate(self.over)
        edge = np.flatnonzero(np.diff(np.r_[False, over, False]))
        a, z = edge[::2], edge[1::2]
        if not len(a):
            return a, a, np.array(self.noise)
        cut = np.flatnonzero(a[1:] - z[:-1] >= k["gap"])
        first, last = np.r_[0, cut + 1], np.r_[cut, len(a) - 1]
        start, length = a[first], z[last] - a[first]
        filled = np.add.reduceat(z - a, first) / length
        ok = (length >= k["short"]) & (length <= k["long"]) & (filled >= 0.7)
        return start[ok], length[ok], np.array(self.noise)


def finds(sound, k):
    d = Detector(k)
    d.push(sound)
    return d.end()


def begin(start, k):
    """Seconds as in the tables of Raven: the middle of the first frame"""
    return np.round((np.asarray(start) * k["hop"] + (k["W"] - 1) / 2) / RATE, 9)


def whales(seconds, times=6):
    """The rule of `presence.R`: how many distances between two finds, rounded to a quarter of a second, stand in a row of at least `times` equal ones between 0.5 and 2 s"""
    d = np.diff(seconds)
    d = np.round(np.where(d < 0.4, np.nan, d) / 0.25) * 0.25
    if not len(d):
        return 0
    at = np.flatnonzero(np.r_[True, d[1:] != d[:-1]])
    run = np.diff(np.r_[at, len(d)])
    run = np.repeat(run, run)
    return int(((run >= times) & (d >= 0.5) & (d <= 2)).sum())
