"""Do the bearings of two whales heard at once tremble together? Then the frame or the water moves the picture, and not the whales.

    python3 jitter.py TABLE.csv.gz          # table of together.py write

From each track its steady drift and bend (second degree) are taken out over the time both are heard. What is left are the small steps between windows, in degrees. Two whales far apart have no
reason to share them. A frame that shakes gives both the same, at any angle between them. Water that bends the sound gives it to whales on one side only. Windows overlap by half, so whole
runs of dates are drawn again for the error. Beside it: the same with the second whale moved by two to five windows, and with trembling planted in both."""
import sys

import numpy as np

import together as T

far = T.far


def rest(x):
    t = (x[:, 0] - x[:, 0].mean()) / 300
    return x[:, 1] - np.polyval(np.polyfit(t, x[:, 1], 2), t)


def pairs(files, shift=0, plant=0.0, rng=None):
    """per pair: run-of-dates key, degrees apart, sum of products, sum of squares of both"""
    out = []
    for (rec, day), w in files.items():
        for i in range(len(w)):
            for j in range(i):
                a, b = w[i], w[j]
                gap = abs(float(far.turn(np.mean(a[:, 1]) - np.mean(b[:, 1]))))
                if gap < far.APART:
                    continue
                if shift:
                    b = np.column_stack([b[:, 0] + shift * far.STEP, b[:, 1]])
                t = np.intersect1d(a[:, 0], b[:, 0])
                if len(t) < 7:
                    continue
                p, q = (np.column_stack([t, x[np.searchsorted(x[:, 0], t), 1]]) for x in (a, b))
                if plant:
                    s = rng.normal(0, plant, len(t))
                    p[:, 1] += s
                    q[:, 1] += s
                p, q = rest(p), rest(q)
                p, q = np.clip(p, -1, 1), np.clip(q, -1, 1)
                out.append((day, gap, p @ q, p @ p, q @ q, len(t)))
    return out


def say(name, o, lo=0, hi=181):
    o = [x for x in o if lo <= x[1] < hi]
    if len(o) < 5:
        return print(f"{name:34s} {len(o)} pairs, too few")
    day = np.array([x[0] for x in o])
    v = np.array([x[1:] for x in o], float)
    d = np.unique(day, return_inverse=True)[1]
    P = [np.bincount(d, v[:, k]) for k in (1, 2, 3, 4)]
    f = lambda m: (m @ P[0]) / np.sqrt((m @ P[1]) * (m @ P[2]))   # noqa: E731
    rng, n = np.random.default_rng(0), d.max() + 1
    b = np.array([f(np.bincount(rng.integers(n, size=n), minlength=n).astype(float)) for _ in range(4000)])
    one = np.ones(n)
    shared = one @ P[0] / (one @ P[3])
    print(f"{name:34s} correlation {f(one):+.3f} ({np.percentile(b, 2.5):+.3f} to {np.percentile(b, 97.5):+.3f}), {len(o)} pairs on {n} dates, trembling of one whale {np.sqrt((one @ P[1]) / (one @ P[3])):.3f} degrees, shared {np.sign(shared) * np.sqrt(abs(shared)):+.3f}")


if __name__ == "__main__":
    F = T.read(sys.argv[1])
    o = pairs(F)
    for name, lo, hi in (("all pairs", 0, 181), ("less than 60 degrees apart", 0, 60), ("60 to 120", 60, 120), ("more than 120", 120, 181)):
        say(name, o, lo, hi)
    say("second whale moved by 2 to 5 windows", [x for s in (2, 3, 4, 5) for x in pairs(F, s)])
    for p in (0.05, 0.1, 0.2):
        say(f"planted trembling of {p} degrees", pairs(F, plant=p, rng=np.random.default_rng(1)))
