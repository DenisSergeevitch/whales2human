"""Follows the clicks of one whale through a piece of sound by the shape of the click. It knows nothing about rhythm: no gap is ever compared with another one.

A piece has four channels, 16 kHz, and holds one fast series, from 3 s before it to 5 s after it (fetch.py). All settings are here."""
import wave

import numpy as np

LOW, HIGH, UP = 2500., 7800., 6         # Hz, zero phase, gain of a fourth-order Butterworth filter at both ends; then six times finer sampling, 96 kHz
A, B = 58, 86                           # samples before and after the point where a click stands: 0.6 and 0.9 ms
SPLIT = .2785                           # s: a longer gap ends a series, as in the buzz tables
DEAF = .5, .006, .016                   # after a click the program is deaf for half the median gap of the middle, but at least 6 and at most 16 ms
RANGE = 10 ** (12 / 20)                 # a click is at most 12 dB louder or weaker than the median of the last five
LAST = 5                                # the shape is the mean of the last five clicks
TENTH, LESS, FLOOR, TOP = .1, .2, .55, .9   # limit of likeness: what nine in ten clicks of the middle reach, less 0.2, but between 0.55 and 0.9


def read(path):
    w = wave.open(str(path))
    assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (16000, 4, 3), path
    q = np.frombuffer(w.readframes(w.getnframes()), "u1").reshape(-1, 3).astype(np.int32)
    return ((q[:, 0] | q[:, 1] << 8 | q[:, 2] << 16) << 8 >> 8).astype(float).reshape(-1, 4).T


def fine(x):
    """Band filter and finer sampling in one step."""
    n = x.shape[1] // 2 * 2
    f = np.fft.rfftfreq(n, 1 / 16000)
    gain = 1 / np.sqrt(1 + (LOW / np.maximum(f, 1e-6)) ** 8) / np.sqrt(1 + (f / HIGH) ** 8)
    return np.fft.irfft(np.fft.rfft(x[:, :n]) * gain, n * UP) * UP


def unit(v):
    return v / (np.sqrt((v * v).sum()) + 1e-12)


class Sound:
    """Sound of a piece. A click is (place in samples, height, likeness)."""
    rate = 16000 * UP

    def __init__(self, y, deaf, limit=.7):
        self.y, self.n, self.deaf, self.limit = np.ascontiguousarray(y, np.float32), y.shape[1], deaf, limit
        self.sum = np.r_[0, np.cumsum((self.y.astype(float) ** 2).sum(0))]

    def window(self, k):
        return self.y[:, k - A:k + B]

    def shape(self, clicks):
        """Mean of the last clicks, each at the same strength."""
        return unit(sum(unit(self.window(k)) for k, _, _ in clicks[-LAST:]))

    def compare(self, shape, a, b):
        """For every place from a to b: how high the shape stands there, and its likeness, one correlation over all four channels (1 is the same shape)."""
        a, b = max(a, A), min(b, self.n - B)
        if b <= a:
            return a, np.zeros(0), np.zeros(0)
        shape = np.asarray(shape, np.float32)
        if b - a > 20000:                                    # the same sum by FFT
            size = 1 << int(np.ceil(np.log2(b - a + 2 * (A + B))))
            high = np.fft.irfft((np.fft.rfft(self.y[:, a - A:b + B - 1], size) * np.conj(np.fft.rfft(shape, size))).sum(0), size)[:b - a]
        else:
            high = sum(np.correlate(self.y[c, a - A:b + B - 1], shape[c], "valid") for c in range(4))
        return a, high, high / np.sqrt(np.maximum(self.sum[a + B:b + B] - self.sum[a - A:b - A], 1e-12))

    def places(self, shape, a, b, limit, low, high, most=10 ** 9):
        """Clicks of this shape from a to b, one after the other: the first place that is alike and high enough, then the highest such place within the deaf time after it."""
        a, h, like = self.compare(shape, a, b)
        ok, out, i = np.flatnonzero((like >= limit) & (h >= low) & (h <= high)), [], 0
        while i < len(ok) and len(out) < most:
            near = ok[i:np.searchsorted(ok, ok[i] + self.deaf)]
            k = near[np.argmax(h[near])]
            out.append((int(a + k), float(h[k]), float(like[k])))
            i = np.searchsorted(ok, k + self.deaf)
        return out

    def first(self, a, b):
        """The most frequent shape from a to b. Up to 400 of the loudest moments, about 40 of them tried; the one with most places alike to 0.6 is kept, and four times the mean of its places replaces it."""
        e = self.sum[a + B:b + B] - self.sum[a - A:b - A]
        free, loud, half = np.ones(len(e), bool), [], self.deaf // 2
        for i in np.argsort(e)[::-1]:
            if free[i]:
                loud.append(int(a + i))
                free[max(0, i - half):i + half] = False
                if len(loud) == 400:
                    break
        best = []
        for k in loud[::max(1, len(loud) // 40)]:
            own = np.sqrt((self.window(k) ** 2).sum())
            got = self.places(unit(self.window(k)), a, b, .6, own / 4, own * 4)
            best = got if len(got) > len(best) else best
        for _ in range(4):
            if best:
                m = np.median([h for _, h, _ in best])
                best = self.places(unit(sum(unit(self.window(k)) for k, _, _ in best)), a, b, .7, m / 4, m * 4)
        return best

    def settle(self, middle):
        """The limit of likeness for this series, from the clicks of its middle: each is compared with the mean of up to five before it."""
        like = [float((self.shape(middle[:i]) * unit(self.window(middle[i][0]))).sum()) for i in range(4, len(middle))]
        self.limit = float(np.clip(np.quantile(like, TENTH) - LESS, FLOOR, TOP))

    def next(self, clicks, reach=SPLIT, top=RANGE):
        """The next click within `reach` seconds, or None."""
        k, m = clicks[-1][0], np.median([h for _, h, _ in clicks[-5:]])
        got = self.places(self.shape(clicks), k + self.deaf, k + int(reach * self.rate), self.limit, m / RANGE, m * top, 1)
        return got[0] if got else None

    def follow(self, clicks):
        clicks = list(clicks)
        while (c := self.next(clicks)):
            clicks.append(c)
        return clicks

    def silent(self, clicks):
        """No click of this shape for 1 s after the last one. Louder ones count too, those more than 12 dB weaker than the last five do not."""
        return clicks[-1][0] + int(1.05 * self.rate) < self.n and self.next(clicks, 1., np.inf) is None

    def open(self, clicks):
        """Share of the places between the last six clicks at which a copy of the last click, as high as the last six, is found if it is added there. Every 3 ms, outside the deaf time of the clicks.
        The copied click is left out of the shape, or it would be compared with itself. Returns the share (0 if there is no place at all) and the places where the copy is not found."""
        at = np.array([k for k, _, _ in clicks])
        m, shape = np.median([h for _, h, _ in clicks[-6:]]), self.shape(clicks[:-1])
        copy, low = self.window(at[-1]) / clicks[-1][1] * m, np.median([h for _, h, _ in clicks[-5:]])
        found, hidden, r = 0, [], int(.0008 * self.rate)
        for k in range(at[-6] + self.deaf, at[-1], int(.003 * self.rate)):
            if np.abs(at - k).min() < self.deaf:
                continue
            y = self.y[:, k - A - 2 * r:k + B + 2 * r].astype(float)
            y[:, 2 * r:2 * r + A + B] += copy
            if Sound(y, self.deaf).places(shape, 2 * r + A - r, 2 * r + A + r, self.limit, low / RANGE, low * RANGE, 1):
                found += 1
            else:
                hidden.append(k)
        return found / max(1, found + len(hidden)), hidden


def series(path, start, end, gap):
    """start and end of the series in the piece (s) and its median gap in the middle (s), all from the list. Returns the sound and the borders of the middle third."""
    share, least, most = DEAF
    s = Sound(fine(read(path)), int(np.clip(share * gap, least, most) * Sound.rate))
    return s, int((start + (end - start) / 3) * s.rate), int((start + 2 * (end - start) / 3) * s.rate)


def pace(clicks):
    """Median gap in seconds."""
    return float(np.median(np.diff([k for k, _, _ in clicks]))) / Sound.rate


def steady(places):
    """Each of the last four gaps is longer than the one before."""
    return len(places) >= 6 and bool((np.diff(np.diff(places)[-5:]) > 0).all())
