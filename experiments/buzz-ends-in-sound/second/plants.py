"""Ends whose rhythm is known, planted into the place of a real end, for the program that hears the side.

The last 12 clicks are cut out, and clicks are added at the times of another rhythm, never pasted over what sounds there. Every click is as loud as the one it replaces, less the noise that lies in its window, times `levels`."""
import numpy as np

from four import A, B, unit
from scene import shape

CUT = 12


def voice(s, places):
    """The mean click of a whale in the first hydrophone, from 1 ms before to 4 ms after, energy 1."""
    w = np.mean([s.y[0, k - 96:k + 384] / s.loud(k) for k in places[-CUT:]], 0)
    return w / np.sqrt((w * w).sum())


def turned(v, rng):
    """The same voice as it could sound after the whale has turned its head: a short random filter, half of the time upside down."""
    f = rng.normal(size=40) * np.exp(-np.arange(40) / rng.uniform(4, 16)) * rng.uniform(.2, 1.)
    f[0] = 1.
    w = np.convolve(v, f * rng.choice([-1, 1]))[:len(v)]
    return w / np.sqrt((w * w).sum())


def from_side(s, places, v, long):
    """A voice as it would arrive from the side of this whale, in a window of all four hydrophones."""
    d, w = s.aim(places), np.zeros((4, A + long))
    share = np.mean([np.sqrt((s.window(k) ** 2).sum(1)) / s.loud(k) for k in places[-CUT:]], 0)
    top = int(np.argmax(np.abs(v)))
    for c in range(4):
        j = np.arange(A + long) - A - d[c] - s.behind + top
        ok = (j >= 0) & (j < len(v))
        w[c, ok] = v[j[ok]] * share[c]
    return w


def plant(s, places, gaps, rng, way, v=None, odd=2, levels=None, end=None):
    """way: mean (every click has the mean shape of the twelve), neighbours (the mean of itself and the clicks beside it), strange (the last `odd` clicks sound with the voice v from the side of this whale), drift (the voice changes to v step by step over the last four). end: the last click of the series, if `places` stop before it (middles.py). Returns the sound and the places of the planted clicks."""
    rate, y, ms = s.rate, s.y.copy(), s.rate // 1000
    at = np.array(places)
    old, new = at[-CUT:], at[-CUT - 1] + np.round(np.cumsum(gaps) * rate).astype(int)
    ramp = np.linspace(0, 1, int(.3 * ms))
    # holes: from 1 ms before a click to 8 ms after it, but not more than 0.8 of the gap, filled with sound from the 0.9 s after the end
    end = at[-1] if end is None else end
    quiet = end + 20 * ms
    room = max(1, min(s.n - B, end + 900 * ms) - quiet - 12 * ms)
    for k, gap in zip(old, np.diff(np.r_[old, old[-1] + rate])):
        long = int(max(1.6 * ms, min(8 * ms, .8 * gap)))
        j = quiet + rng.integers(room) + ms
        w = np.ones(ms + long)
        w[:len(ramp)], w[-len(ramp):] = ramp, ramp[::-1]
        y[:, k - ms:k + long] = y[:, k - ms:k + long] * (1 - w) + s.y[:, j - ms:j + long] * w
    # clicks: from 0.6 ms before to 4 ms after, but not more than half of the shortest new gap
    long = int(min(.004, .5 * min(gaps)) * rate)
    edge = np.ones(A + long)
    edge[:len(ramp) // 2], edge[-len(ramp):] = np.linspace(0, 1, len(ramp) // 2), ramp[::-1]
    size = lambda w: max(float(np.sqrt((w[:, :A + B] ** 2).sum())), 1e-9)
    loud = np.array([s.loud(k) for k in old])
    clean = np.median([float((shape(s, places[len(places) - CUT + i - 5:len(places) - CUT + i]) * unit(s.window(k))).sum()) for i, k in enumerate(old)])      # without the noise that lies in the window
    loud = np.clip(loud, np.median(loud) / 4, np.median(loud) * 4) * max(clean, .3)
    own = [s.y[:, k - A:k + long] / size(s.y[:, k - A:k + long]) for k in old]
    if v is not None:
        other = from_side(s, places[:-CUT], v, long)
        other = other / size(other)
    beside = 1 if way == "neighbours" else CUT
    for i, j in enumerate(new):
        w = np.mean(own[max(0, i - beside):i + beside + 1], 0)
        w = w / size(w)
        share = float(i >= CUT - odd) if way == "strange" else max(0., (i - CUT + 5) / 4) if way == "drift" else 0.
        if share:
            w = (1 - share) * w + share * other
            w = w / size(w)
        if j + long < s.n:
            y[:, j - A:j + long] += (w * loud[i] * (10 ** (levels[i] / 20) if levels is not None else 1.) * edge).astype(np.float32)
    z = type(s)(y, s.deaf)
    z.behind = s.behind
    return z, new
