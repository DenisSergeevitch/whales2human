"""The teacher of the networks: follows the clicks of one whale by fixed rules, by shape (clicks.py) or by side. It only serves to find where the last clicks of a series lie, so that ends of known rhythm can be planted there for learning.

A click from the whale's side reaches the four hydrophones with the same small delays as the clicks before it. If the four are shifted by these delays, it adds up, whatever its shape is.
So the next click is the first moment that is alike enough, or that comes from this side and is about as loud."""
import numpy as np

from four import AIM, DEAF, REACH, Sound, fine, read
from clicks import RANGE, SPLIT

HALF = 48                               # half of a window of 1 ms
SIDE = .1, 1., 5.                       # a click comes from this side if it adds up as well as nine in ten of the middle, less 1 dB, but at least 5 dB (0 dB is noise)
QUIET, LOUD = 10 ** (-8 / 10), 10 ** (12 / 10)      # in energy, against the median of the last five


class Teacher(Sound):
    def aim(self, clicks):
        """Delays of hydrophones 2 to 4 against hydrophone 1, in samples, from the last eight clicks."""
        kept = self.__dict__.setdefault("_pairs", {})
        for k, _, _ in clicks[-AIM:]:
            if k not in kept:
                a = self.y[0, k - 96:k + 192]
                kept[k] = np.array([np.correlate(self.y[c, k - 96 - REACH:k + 192 + REACH], a, "valid") for c in (1, 2, 3)]) / max(float((a * a).sum()), 1e-9)
        return [0] + [int(i) - REACH for i in sum(kept[k] for k, _, _ in clicks[-AIM:]).argmax(1)]

    def beam(self, delays, a, b):
        """For every place from a to b: energy that adds up, and how many dB it stands above the rest (0 for noise)."""
        a, b = max(a, 400), min(b, self.n - 400)
        if b <= a:
            return a, np.zeros(0), np.zeros(0)
        w = np.array([self.y[c, a - HALF + d:b + HALF + d] for c, d in enumerate(delays)], float)
        together = w.sum(0) ** 2 / 4
        rest = ((w * w).sum(0) - together) / 3
        t, r = (np.r_[0, np.cumsum(v)] for v in (together, rest))
        t, r = t[2 * HALF:] - t[:-2 * HALF], np.maximum(r[2 * HALF:] - r[:-2 * HALF], 1e-12)
        return a, t[:b - a], 10 * np.log10(np.maximum(t[:b - a], 1e-12) / r[:b - a])

    def at(self, delays, k):
        """The loudest millisecond from this side near a click: energy, dB, distance from the click in samples."""
        kept, key = self.__dict__.setdefault("_loud", {}), (k, *delays)
        if key not in kept:
            a, t, q = self.beam(delays, k - 60, k + 96)
            i = int(np.argmax(t))
            kept[key] = float(t[i]), float(q[i]), a + i - k
        return kept[key]

    def listen(self, middle):
        """The limit for the side, from the clicks of the middle, and how far the loudest millisecond lies behind the place of a click."""
        d = self.aim(middle)
        z = np.array([self.at(d, k) for k, _, _ in middle[-24:]])
        part, less, least = SIDE
        self.side, self.behind = max(least, float(np.quantile(z[:, 1], part)) - less), int(np.median(z[:, 2]))

    def next(self, clicks, reach=SPLIT, top=RANGE):
        """The next click by shape or by side, whichever comes first. If both name one within the deaf time, the place by shape counts."""
        if clicks[-1][0] + 500 >= self.n:
            return None
        shape = Sound.next(self, clicks, reach, top)
        k, delays = clicks[-1][0], self.aim(clicks)
        level = np.median([self.at(delays, c[0])[0] for c in clicks[-5:]])
        end = k + int(reach * self.rate) if shape is None else shape[0] - self.deaf
        a, t, q = self.beam(delays, k + self.deaf + self.behind, end + self.behind)
        ok = np.flatnonzero((q >= self.side) & (t >= level * QUIET) & (t <= level * LOUD))
        if not len(ok):
            return shape
        near = ok[:np.searchsorted(ok, ok[0] + self.deaf)]
        place = int(a + near[np.argmax(t[near])]) - self.behind
        h = float((self.shape(clicks) * self.window(place)).sum())
        return place, max(abs(h), 1e-9), 0.


def places(path, start, end, gap):
    """All clicks of a series from its middle third on, as places in samples of 96 kHz."""
    share, least, most = DEAF
    s = Teacher(fine(read(path)), int(np.clip(share * gap, least, most) * Teacher.rate))
    middle = s.first(int((start + (end - start) / 3) * s.rate), int((start + 2 * (end - start) / 3) * s.rate))
    s.settle(middle)
    s.listen(middle)
    return [k for k, _, _ in s.follow(middle)]
