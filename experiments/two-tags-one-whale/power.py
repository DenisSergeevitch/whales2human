"""What lag would the score see? One Dominica whale at a time, truth zero, sampled the way the two Norway pairs are. power.py DIR

No lag between two whales is computed. Rules: plan.md
"""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.stats import chi2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import same_whale as w  # noqa: E402

w.check(Path(sys.argv[1]))
rng = np.random.default_rng(w.SEED)
error, each = {True: [], False: []}, []
for f in sorted((Path(sys.argv[1]) / "S06").glob("sw1*prh10.mat")):
    if f.name[:9] in ("sw15_078c", "sw15_091a"):         # their records skip seconds
        continue
    m = loadmat(f, variable_names=["p", "fs", "pitch"])
    p, fs = m["p"].ravel().astype(float), float(m["fs"].ravel()[0])
    ok = np.isfinite(p)
    p = np.interp(np.arange(len(p)), np.flatnonzero(ok), p[ok])
    pitch = np.degrees(m["pitch"].ravel())
    up, deep = np.flatnonzero(p < 10), np.flatnonzero((p[1:] >= 200) & (p[:-1] < 200)) + 1
    for i in np.unique(up[np.maximum(np.searchsorted(up, deep) - 1, 0)]):
        q, v = slice(i, i + int(5 * fs)), (p[min(i + int(5 * fs), len(p) - 1)] - p[i]) / 5
        level = np.nanmedian(pitch[max(0, i - int(120 * fs)):max(1, i - int(20 * fs))])
        if v > .2:
            each.append(np.sin(np.radians(abs(np.nanmedian(pitch[q]) - level))) / v)
    for phase in range(0, 60, 10):
        t = [np.arange(phase + s, len(p) / fs - 1, 60) for s in (0, 35.2)]
        z = [p[(x * fs).astype(int)] for x in t]
        for down in error:
            error[down] += list(w.lags(*(w.edge(x, y, 0, down) for x, y in zip(t, z)))[:, 1])
each = np.array(each)
print(f"seconds of lag at 10 m for each metre between the tags along the body: median {np.nanmedian(each):.2f}, middle half {np.nanquantile(each, .25):.2f} to {np.nanquantile(each, .75):.2f} ({len(each)} departures)")


def seen(pool, n, lag, tries=1000):
    """Share of tries in which the 95% bootstrap range of the median leaves out zero."""
    hit = 0
    for _ in range(tries):
        x = rng.choice(pool, n) + lag
        low, high = np.quantile(np.median(rng.choice(x, (299, n)), 1), (.025, .975))
        hit += low > 0 or high < 0
    return hit / tries


for down, n in ((True, 23), (False, 22)):
    e = np.array(error[down])
    print(f"minute grids 35.2 s apart, {'leaving' if down else 'coming up'}: {len(e)} cases, median {np.median(e):+.2f} s, half within {np.median(np.abs(e)):.1f} s, nine in ten within {np.quantile(np.abs(e), .9):.1f} s")
    print(f"  {n} events see a lag of " + ", ".join(f"{x} s in {seen(e - np.median(e), n, x):.0%}" for x in (0, 1, 1.5, 2, 2.5, 3, 4)))
print("248, 6 departures with .25 s from dive to dive: " + ", ".join(f"{x} s in {seen(rng.normal(0, .25, 9999), 6, x):.0%}" for x in (0, .2, .3, .4, .5)))
print("how well n pairs of tags fix the spread of the constant between pairs (95% range, as a multiple): " +
      ", ".join(f"{n}: {np.sqrt(n / chi2.ppf(.975, n)):.2f} to {np.sqrt(n / chi2.ppf(.025, n)):.1f}" for n in (2, 3, 4, 6, 10)))
