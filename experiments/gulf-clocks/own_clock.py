"""Does the GPS time come from another clock than the depth? own_clock.py DIR   One tag at a time, written before plan.md was scored.

A fix needs the tag out of the water. So its time is set against that tag's own surfacings, day by day. Two clocks would drift apart.
DIR holds accessory.csv.zip and gps.csv. Also counts at which second of the minute the fixes fall.
"""
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import minimum_filter1d

D, WHO, WHEN = Path(sys.argv[1]), "individual-local-identifier", "timestamp"
SEC = lambda s: pd.to_datetime(s).to_numpy().astype("datetime64[ms]").astype("int64") // 1000
gps = pd.read_csv(D / "gps.csv", dtype={WHO: str})
gps["s"] = SEC(gps[WHEN])
z = zipfile.ZipFile(D / "accessory.csv.zip")
name = next(n for n in z.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n)
q = pd.concat(pd.read_csv(z.open(name), usecols=[WHO, WHEN, "bar:barometric-depth"], dtype={WHO: str}, chunksize=2_000_000))
shift, rng = np.arange(-60, 61), np.random.default_rng(1)


def edge(up, fixes):
    """seconds before a fix at which the tag has half risen to the surface"""
    p = np.array([up[fixes + s].mean() for s in shift])
    half = (p[:40].mean() + p[60:66].mean()) / 2
    i = np.flatnonzero(p[:62] < half)[-1]
    return shift[i] + (half - p[i]) / (p[i + 1] - p[i])


for w, k in q.groupby(WHO):
    t = SEC(k[WHEN])
    d = np.interp(np.arange(t[0], t[-1] + 1), t, -k["bar:barometric-depth"].to_numpy(float))
    up = (d - minimum_filter1d(d, 3601) <= 2).astype(float)
    s = np.sort(gps.s[gps[WHO] == w].to_numpy())
    f = s - t[0]
    f = f[(f > 100) & (f < len(d) - 100)]
    if len(f) < 250:
        continue
    parts = np.array_split(f, 6)
    e = np.array([edge(up, x) for x in parts])
    sd = np.array([np.std([edge(up, rng.choice(x, len(x))) for _ in range(200)]) for x in parts])
    slope, cov = np.polyfit([x.mean() / 86400 for x in parts], e, 1, w=1 / np.maximum(sd, .2), cov="unscaled")
    print(f"{w}: {len(d) / 86400:4.1f} days, {len(f)} fixes. Surfacing before the fix, s: {', '.join(f'{x:.1f}' for x in e)}. "
          f"Drift {slope[0]:+.2f} s a day (error {cov[0, 0] ** .5:.2f}). At second 0 to 4 of a minute {np.mean(s % 60 < 5):.0%} of fixes, evenly it would be 8%")
