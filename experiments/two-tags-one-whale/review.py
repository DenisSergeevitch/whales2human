"""Chosen in review, after the score. review.py DIR

1. How often the error alone gives a median as large as the Dominica one, for three sizes of the constant (248 alone, 5 m between tags, 250).
2. A fixed place of the tag on the body does not shift every dive alike: depth plus offset times sine of pitch, one offset per tag,
   up to 2.5 m each way. The point is @abarsegov's (comment on #1514); this is our own count. It says nothing about where the tags sat.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import same_whale as w  # noqa: E402

folder = Path(sys.argv[1])
w.check(folder)
minute, clicks = w.minutes(folder / "Supplementary_data.Rdata"), w.cs.read(folder / "clall.txt")
a, b = "sw19_248a", "sw19_248b"
slip = w.CLOCK - (w.start(clicks[b], minute[b])[0] - w.start(clicks[a], minute[a])[0])
v = w.lags(w.edge(*minute[a]), w.edge(minute[b][0] + slip, minute[b][1]))[w.DEV:, 1]
u = w.lags(w.edge(*minute["sw19_250a"]), w.edge(*minute["sw19_250b"]))[:, 1]
wide, tags = np.std(v, ddof=1), w.pressure(folder / "S06")
rng = np.random.default_rng(w.SEED)
print(f"the error alone, {wide:.2f} s from dive to dive, 1,000,000 draws")
for surface in (10., 2.):
    r = w.together(tags, surface)
    names, at = np.unique([k for k, _ in r], return_inverse=True)
    real = np.median([abs(x) for _, x in r])
    for name, size in (("248 alone", abs(np.median(v))), ("5 m between the tags", 5 * .73), ("250", abs(np.median(u)))):
        hit = 0
        for _ in range(100):
            err = rng.uniform(-size, size, (10_000, len(names)))[:, at] + rng.normal(0, wide, (10_000, len(at)))
            hit += (np.median(np.abs(err), 1) >= real).sum()
        print(f"  last above {surface:.0f} m, constant up to {size:.2f} s ({name}): a median of {real:.1f} s or more in {hit / 1e6:.3%}")

grid = np.arange(-2.5, 2.51, .25)
print("a fixed place on the body, up to 2.5 m each way on each tag, last above 10 m")
signs = events = 0
for date, letters in w.PAIRS.items():
    left = {}
    for k in letters:
        tag = date + k
        pitch = np.sin(loadmat(folder / "S06" / f"{tag}prh10.mat", variable_names=["pitch"])["pitch"].ravel())
        p, fs = tags[tag]
        left[k] = [w.gone(tag, p + o * pitch, fs, w.UP) for o in grid]
    for i, x in enumerate(letters):
        for y in letters[i + 1:]:
            mid = len(grid) // 2
            base = w.lags(left[x][mid], left[y][mid])
            base = base[np.abs(base[:, 1]) < 60]
            if not len(base):
                continue
            near = lambda t, at: t[np.abs(t[:, None] - at).argmin(0)]      # the same departures, whatever the offset
            first, second = base[:, 0], base.sum(1)
            lag = np.array([[near(q, second) - near(p, first) for q in left[y]] for p in left[x]])
            same = (np.sign(lag) == np.sign(base[:, 1])).all((0, 1))
            signs, events = signs + same.sum(), events + len(same)
            text = f"  {date[2:]}{x}{y}: {len(base)} departures, same whale first at every offset in {same.sum()}"
            if len(base) > 1:
                sd = np.std(lag, axis=2, ddof=1)
                far = lag - base[:, 1]
                k = np.unravel_index(np.std(far, axis=2).argmax(), sd.shape)
                text += (f"; standard deviation {sd[mid, mid]:.2f} s, from {sd.min():.2f} to {sd.max():.2f}"
                         f"; one pair of offsets ({grid[k[0]]:+.1f}, {grid[k[1]]:+.1f} m) moves its lags by {far[k].min():+.1f} to {far[k].max():+.1f} s")
            print(text)
print(f"  the same whale first at every offset in {signs} of {events}")
