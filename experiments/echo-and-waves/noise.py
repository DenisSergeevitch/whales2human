#!/usr/bin/env python3
"""How loud is the sea itself around every encounter? A second gauge of the wind, made of sound like the first, but not of whales.

    python3 noise.py waves.csv noise.csv        reads five times 6 s of every encounter from the archive, 25 minutes apart

The middle value of the energy between 2.5 and 20 kHz, in dB. The gain of a recorder is not known, so only days of one recorder can be compared.
"""
import csv
import datetime as dt
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "gulf-fast-start"))
import whale as w


def loudness(dep, moment):
    F = w.recordings(dep)
    C = np.array([w.clock(n) for n, _, _ in F])
    i = int(np.searchsorted(C, moment, side="right")) - 1
    if i < 0:
        return np.nan
    name, size, _ = F[i]
    a = moment - C[i]
    if a + 6 > w.length(name):
        return np.nan
    x, _ = w.sound(name, size, a, a + 6)
    if len(x) < w.FS:
        return np.nan
    y = w._thin(x, w.THIN, w.Q)
    w._high(y, w.HIGH)
    return 10 * np.log10(np.median(w._energy(y, w.BIN)[2000::7]))


def one(r):
    t = dt.datetime.fromisoformat(r["time"]).replace(tzinfo=dt.timezone.utc).timestamp()
    v = [loudness(r["deployment"], t + 60 * m) for m in (-50, -25, 0, 25, 50)]
    return dict(call=r["call"], noise=round(float(np.nanmedian(v)), 2), pieces=int(np.isfinite(v).sum()))


if __name__ == "__main__":
    with Pool(8) as pool:
        out = pool.map(one, csv.DictReader(open(sys.argv[1])), chunksize=1)
    with open(sys.argv[2], "w", newline="") as f:
        d = csv.DictWriter(f, list(out[0]), lineterminator="\n")
        d.writeheader()
        d.writerows(out)
    print(len(out), "encounters,", sum(o["pieces"] for o in out), "stretches of 6 s")
