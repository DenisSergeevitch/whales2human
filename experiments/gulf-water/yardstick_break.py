"""Two attacks on the answer to the tide of yardstick.py, after the score, no vote: a recorder that leans with the tide, and intervals drawn in other ways.

    python3 yardstick_break.py RECORDER=NORTH:SWAPPED [...]

A mast that leans by a small angle turns the bearing of a sound that comes in from a height above the horizon by lean x tan(height) x sin(bearing - direction of the lean).
The lean follows the current, downstream or across, without delay, and the sound is turned, not the recorder, which only changes the sign.
Codex took every delay and direction and the full rotation and has up to 0.009 per km at 20 degrees (https://github.com/abarsegov/whales2human/blob/851798b6a1f1406c3a278ad7f7cbc3e0428ee68e/experiments/tide-compass.md).
Here the lean is greatest with the current. We put that turn into the bearings of the real whales, one height for all, and fit it as the score does."""
import json
import sys

import numpy as np

import yardstick as Y

F, tr, name = json.load(open(Y.FRAMES)), Y.tracks(), {v: k for k, v in Y.KEY.items()}
MINUTE = 1 / 60                                                                       # hours
parts = {}
for g, v in (x.split("=") for x in sys.argv[1:]):
    (site, unit), (north, swapped) = name[g], v.split(":")
    h, b, d, e = tr[site, unit]
    f = F[f"{site}/{unit}"]
    b, d, t = Y.compass(b, f, float(north), swapped), d * Y.sense(f, swapped), Y.tide(Y.PLACE[site[:5]], "mean")
    a = np.radians(b)
    row = []
    for height in (5, 10, 20):
        for way in (0, 90):                                                           # lean downstream, or across the stream
            def turn(x):
                w = Y.water(t, x)                                                     # east, north in m/s. One degree of lean for each 0.1 m/s
                east, north_ = (w[:, 0], w[:, 1]) if way == 0 else (-w[:, 1], w[:, 0])
                return 10 * (east * np.cos(a) - north_ * np.sin(a)) * np.tan(np.radians(height))
            slope = (turn(h + MINUTE) - turn(h - MINUTE)) / 2                         # degrees a minute
            row.append(Y.fit(h, b, slope, e, Y.water(t, h))[0])
    real = Y.fit(h, b, d, e, Y.water(t, h))[0]
    w = np.hypot(*Y.water(t, h).T)
    parts.setdefault(Y.PLACE[site[:5]], []).append((h, b, d, e, Y.water(t, h)))
    print(f"{g}: real answer {real:+.3f} per km. A lean of 1 degree for each 0.1 m/s ({w.mean() * 10:.1f} degrees in the middle, {np.percentile(w, 95) * 10:.1f} at most) gives:")
    print("    " + ", ".join(f"height {k} {'down' if way == 0 else 'across'} {x:+.4f}" for (k, way), x in zip([(k, w_) for k in (5, 10, 20) for w_ in (0, 90)], row)))


def blocks(h, kind):
    if kind == "runs of dates":
        day = (h // 24).astype(int)
        u = np.unique(day)
        return np.cumsum(np.r_[0, np.diff(u) > 1])[np.searchsorted(u, day)]
    return np.unique(h // kind, return_inverse=True)[1]


rng = np.random.default_rng(5)
print("Jordan Basin, interval drawn by")
for kind, label in ((24, "days"), ("runs of dates",) * 2, (168, "weeks, as planned"), (336, "two weeks"), (672, "four weeks")):
    draws, n = [], []
    for h, b, d, e, f in parts["jordan"]:
        k = blocks(h, kind)
        n.append(k.max() + 1)
        draws.append([Y.fit(h, b, d, e, f, np.bincount(rng.integers(n[-1], size=n[-1]), minlength=n[-1])[k].astype(float))[0] for _ in range(4000)])
    x = np.array(draws)
    w = 1 / x.std(1) ** 2
    x = w @ x / w.sum()
    lo, hi = np.percentile(x, [2.5, 97.5])
    print(f"    {label:18s} {'+'.join(map(str, n)):>6s} units: {lo:+.3f} to {hi:+.3f}, below 0 in {np.mean(x < 0):.1%}")
