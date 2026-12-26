"""Sound of a piece as four hydrophones hear it: the side a click comes from, and how well the four add up for that side.

The four hydrophones of an ADEON lander stand on three arms of half a metre at right angles, hydrophone 3 in the corner. So every direction gives three delays, and a direction is found by trying them all."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))       # clicks.py and rulers.py of the first plan
from clicks import A, B, DEAF, Sound, fine, read, unit      # noqa: E402,F401

REACH = 100                             # samples of 96 kHz: the largest delay between two hydrophones that is looked for, about 1 ms
AIM = 8                                 # the delays come from the last eight clicks
ARM, HALF, L = 31.8, 72, 66             # an arm in samples; half of the window for a direction, 0.75 ms; the largest delay that the arms allow
PAIRS = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]


def sphere(n=1500):
    k = np.arange(n) + .5
    phi, z = np.pi * (1 + 5 ** .5) * k, 1 - 2 * k / n
    r = np.sqrt(1 - z * z)
    return np.c_[r * np.cos(phi), r * np.sin(phi), z]


GRID = sphere()                         # directions, spread evenly, about 5 degrees from each other
DELAY = np.zeros((len(GRID), 4))
DELAY[:, [0, 1, 3]] = ARM * GRID
INDEX = np.array([np.round(DELAY[:, j] - DELAY[:, i]).astype(int) + L for i, j in PAIRS])
ROWS = np.arange(6)[:, None]


def direction(delays):
    """Unit vector from the delays against hydrophone 1."""
    v = (np.array(delays, float) - delays[2])[[0, 1, 3]]
    return v / max(np.linalg.norm(v), 1e-9)


class Four(Sound):
    behind = 0                          # how far the loudest millisecond lies behind the place of a click, in samples (listen)

    def loud(self, k):
        """How loud a click is: the size of its window. The one measure of height in all these programs."""
        w = self.window(k)
        return float(np.sqrt((w * w).sum()))

    def aim(self, places):
        """Delays of the four hydrophones against the first, in samples, from the last eight clicks."""
        kept = self.__dict__.setdefault("_pairs", {})
        for k in places[-AIM:]:
            if k not in kept:
                a = self.y[0, k - 96:k + 192]
                kept[k] = np.array([np.correlate(self.y[c, k - 96 - REACH:k + 192 + REACH], a, "valid") for c in (1, 2, 3)]) / max(float((a * a).sum()), 1e-9)
        return [0] + [int(i) - REACH for i in sum(kept[k] for k in places[-AIM:]).argmax(1)]

    def beam_at(self, delays, k):
        """Energy that adds up for these delays in the loudest millisecond near a click, and where that millisecond lies."""
        w = sum(self.y[c, k - 108 + d:k + 144 + d].astype(float) for c, d in enumerate(delays))
        t = np.r_[0, np.cumsum(w * w)] / 4
        t = t[96:] - t[:-96]
        i = int(np.argmax(t))
        return float(t[i]), i - 60

    def listen(self, middle):
        d = self.aim(middle)
        self.behind = int(np.median([self.beam_at(d, k)[1] for k in middle[-24:]]))

    def judge(self, at, u):
        """A burst at `at` and a whale in direction u: the angle between the whale and the best direction (degrees), how much worse the whale's direction is (dB), how much of a plane wave the burst is at best and from the whale (1: perfect, 0.25: noise)."""
        a, b = at - HALF - 34, at + HALF + 34
        c = np.array([np.correlate(self.y[j, a - L:b + L], self.y[i, a:b], "valid") for i, j in PAIRS])
        e = float((self.y[:, a:b].astype(float) ** 2).sum())
        p = np.maximum((e + 2 * c[ROWS, INDEX].sum(0)) / (4 * e + 1e-12), 1e-6)
        i, cosine = int(np.argmax(p)), GRID @ u
        near = p[cosine > .99027].max()             # within 8 degrees of the whale
        return float(np.degrees(np.arccos(np.clip(cosine[i], -1, 1)))), float(10 * np.log10(near / p[i])), float(p[i]), float(near)


def series(path, start, end, gap):
    """start and end of the series in the piece (s) and its median gap in the middle (s), all from the list. Returns the sound and the borders of the middle third."""
    share, least, most = DEAF
    s = Four(fine(read(path)), int(np.clip(share * gap, least, most) * Four.rate))
    return s, int((start + (end - start) / 3) * s.rate), int((start + 2 * (end - start) / 3) * s.rate)
