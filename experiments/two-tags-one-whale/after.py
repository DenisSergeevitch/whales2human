"""Chosen after the score. Where do the 5 s of 250 come from, and how much does one dive weigh? after.py DIR

250a has a depth at every click. Lay the minute depths of 250b on it directly: no drawing back, no staggered minutes.
Prints medians over many minutes only.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import same_whale as w  # noqa: E402

folder = Path(sys.argv[1])
minute, clicks = w.minutes(folder / "Supplementary_data.Rdata"), w.cs.read(folder / "clall.txt")
a, b = "sw19_250a", "sw19_250b"
v = w.lags(w.edge(*minute[a]), w.edge(*minute[b]))
half = len(v) // 2
print(f"250 at 10 m, drawn back: first half {np.median(v[:half, 1]):+.1f} s, second half {np.median(v[half:, 1]):+.1f} s, b later in {(v[:, 1] > 0).sum()} of {len(v)}")
phase = (v[:, 0] - minute[a][0][0]) % 60
for name, k in (("a sampled first after leaving", phase >= 35.2), ("b sampled first", phase < 35.2)):
    print(f"  {name}: {k.sum()}, median {np.median(v[k, 1]):+.1f} s")


def fine(x, y, move):
    """Lag of y's minute samples behind x's second-by-second depth, while x clicks and moves steadily."""
    s, z = clicks[x]
    s = s + w.start(clicks[x], minute[x])[0]
    t, d = minute[y][0] + move, minute[y][1]
    out = []
    for q, e in zip(t, d):
        i, j = np.searchsorted(s, (q - 25, q + 25))
        if j - i < 20 or np.diff(s[i:j]).max() > 3 or s[i] > q - 20 or s[j - 1] < q + 20:
            continue
        rate, at = np.polyfit(s[i:j] - q, z[i:j], 1)
        if abs(rate) > .7 and np.abs(np.polyval((rate, at), s[i:j] - q) - z[i:j]).max() < 3:
            out.append((q, e, rate, (at - e) / rate))
    return np.array(out)


p, q = (w.start(clicks[t], minute[t])[0] for t in ("sw19_248a", "sw19_248b"))
slip = w.CLOCK - (q - p)
for x, y, move in ((a, b, 0), ("sw19_248a", "sw19_248b", slip)):
    r = fine(x, y, move)
    print(f"{y[5:]} minutes on {x[5:]} depths by the second")
    for low, high in ((0, 200), (200, 400), (400, 800), (800, 2000)):
        got = []
        for sign, name in ((1, "down"), (-1, "up")):
            k = (r[:, 1] >= low) & (r[:, 1] < high) & (np.sign(r[:, 2]) == sign)
            got.append(f"{name} {np.median(r[k, 3]):+.1f} s ({k.sum()} minutes)" if k.sum() >= 5 else f"{name} too few ({k.sum()})")
        print(f"  {low} to {high} m: " + ", ".join(got))
v = w.lags(w.edge(*minute["sw19_248a"]), w.edge(minute["sw19_248b"][0] + slip, minute["sw19_248b"][1]))[:, 1][w.DEV:]
k = np.arange(len(v)) != np.abs(v - np.median(v)).argmax()
print(f"248 without its one outlying departure: {k.sum()}, median {np.median(v[k]):+.2f} s, spread {np.std(v[k], ddof=1):.2f} s instead of {np.std(v, ddof=1):.2f}")
drawn = w.lags(w.edge(*minute[a]), w.edge(*minute[b]))
r = fine(a, b, 0)
r = r[(r[:, 2] > 0) & (r[:, 1] < 400)]
same = [(d, np.median(r[(r[:, 0] > t) & (r[:, 0] < t + 400), 3])) for t, d in drawn if ((r[:, 0] > t) & (r[:, 0] < t + 400)).any()]
x, y = np.array(same).T
print(f"250, the same {len(x)} descents both ways: drawn back to 10 m {np.median(x):+.1f} s, by the second above 400 m {np.median(y):+.1f} s (middle half {np.quantile(y, .25):+.1f} to {np.quantile(y, .75):+.1f})")


def later(t, z):
    """Drawn back from the second and third deeper minute instead of the first two: seconds by which the answer moves."""
    out = []
    for e in w.edge(t, z):
        i = np.searchsorted(t, e)
        if i + 2 < len(z) and z[i + 2] > z[i + 1] > z[i] > w.UP:
            rate = (z[i + 2] - z[i + 1]) / 60
            out.append(t[i + 1] - (z[i + 1] - w.UP) / rate - e)
    return np.array(out)


for tag in ("sw19_248a", "sw19_248b", a, b):
    m = later(*minute[tag])
    print(f"  one tag alone, {tag[5:]}: drawn back from one minute deeper the moment moves by {np.median(m):+.1f} s (middle half {np.quantile(m, .25):+.1f} to {np.quantile(m, .75):+.1f}, {len(m)} descents)")
size = abs(np.median(drawn[:, 1]))
print(f"limit without the outlying departure: {size + 2 * np.std(v[k], ddof=1):.1f} s instead of {size + 2 * np.std(v, ddof=1):.1f}")
known = abs(np.median(v))
print(f"limit from 248 alone: {known + 2 * np.std(v, ddof=1):.1f} s, without the outlying departure {known + 2 * np.std(v[k], ddof=1):.1f} s")
for surface in (10., 2.):
    r = w.together(w.pressure(folder / "S06"), surface)
    names = sorted({n for n, _ in r})
    print(f"Dominica, last above {surface:.0f} m, standard deviation inside one pair of tags: " + ", ".join(f"{n} {np.std(g, ddof=1):.1f} s" for n in names if len(g := [x for m, x in r if m == n]) > 1))
