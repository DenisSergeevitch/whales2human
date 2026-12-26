#!/usr/bin/env python3
"""How long should the tail be, with nothing fitted? The echo off a sea of small mirrors, summed over the whole surface and measured with the fit of smear.py.

    python3 length.py > length.txt         about two minutes on four cores

Written after the test and without a vote. The equation of the plan holds for a steep echo and counts every mirror alike. Here every spot of the sea
around the mirror point counts: the tilt it would need, how many mirrors have it (Cox and Munk 1954, the sea without its finest ripples), its two distances
and its delay. That is the usual high-frequency sum over a rough surface (Barrick 1968, doi:10.1109/TAP.1968.1139220). Put in are the depth of the
microphone, the delay of the echo and the wind. The depth of the whale is not known, so it runs from 300 to 900 m.
"""
import csv
import os
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "gulf-fast-start")]
import compare as cmp
import smear as s
from score import DEPTH

C, STEP, LAST = 1500., .05, 60.                 # m/s; ms; ms
WHALES, WINDS = (300, 400, 500, 600, 700, 800, 900), (1, 2, 3, 4, 5, 6, 8, 10)


def far(whale, mike, ms):
    """How far away is a whale at this depth whose echo comes so many ms after the click?"""
    way = lambda r: (np.hypot(r, mike + whale) - np.hypot(r, mike - whale)) / C * 1e3
    r = np.geomspace(1, 6e4, 20000)
    w = way(r)
    return float(np.interp(-ms, -w, r)) if w[-1] < ms < w[0] else None


def curve(whale, mike, r, m, n=700):
    """Energy of the echo in steps of .05 ms after its shortest way, and all of it over that of a flat sea."""
    direct = np.hypot(r, whale + mike)
    up = (whale + mike) / direct
    wide = 5 * 2 * (whale * mike / (whale + mike) / up) * np.sqrt(m / 2)
    x = r * whale / (whale + mike) + np.linspace(-1, 1, n) * min(wide / up, 8000.)
    y = np.linspace(0, 1, n) * wide
    X, Y = np.meshgrid(x, y, indexing="ij")
    a, b = np.sqrt(X ** 2 + Y ** 2 + whale ** 2), np.sqrt((r - X) ** 2 + Y ** 2 + mike ** 2)
    down = whale / a + mike / b
    tilt = (((r - X) / b - X / a) ** 2 + (Y / a + Y / b) ** 2) / down ** 2
    part = np.exp(-tilt / m) / (np.pi * m) * (1 + tilt) ** 2 / 4 / (a * b) ** 2 * (x[1] - x[0]) * (y[1] - y[0]) * 2
    part[:, 0] /= 2
    ms = (a + b - direct) / C * 1e3
    return np.histogram(ms, np.arange(0, LAST, STEP), weights=part)[0], float(part.sum() * direct ** 2)


def measured(h):
    """What the fit of smear.py makes of this echo, and the mean delay of its energy."""
    t = (np.arange(len(h)) + .5) * STEP
    y = np.exp(-.5 * ((s.X[:, None] / s.FB * 1e3 - t[None]) / s.WIDE) ** 2) @ h
    return s.fit(y / y.max())["T"], float((t * h).sum() / h.sum())


def steep(wind): return .008 + .00156 * wind


def one(job):
    whale, mike, r, wind = job
    return measured(curve(whale, mike, r, steep(wind))[0])[0]


def grid(pool, whale, mike, r):
    """The tail in ms for every wind in WINDS."""
    return np.array(pool.map(one, [(whale, mike, r, u) for u in WINDS]))


def main():
    rows, wind = list(csv.DictReader(open(HERE / "waves.csv"))), {r["call"]: r["wind"] for r in csv.DictReader(open(HERE / "weather.csv"))}
    U = cmp.join([{**r, "wind": wind[r["call"]]} for r in rows], ("value", "wind"))
    group = np.array([u["deployment"] for u in U])
    keep = np.array([np.sum(group == g) > 1 for g in group])
    U, group = [u for u, k in zip(U, keep) if k], np.unique(group[keep], return_inverse=True)[1]
    seen, w = np.array([u["value"] for u in U]), np.array([u["wind"] for u in U])
    mike = np.array([DEPTH[u["deployment"]] - 10 for u in U])                  # the microphone hangs 10 m above the bottom
    m = np.log(steep(w))
    grows = lambda y: 2 ** float((cmp.centred(y, group) * cmp.centred(m, group)).sum() / (cmp.centred(m, group) ** 2).sum())
    print("A flat sea gives back the whole click, a rough one:", ", ".join(f"{curve(600, 1400, 5400, steep(u))[1]:.2f} at {u} m/s" for u in (2, 6, 10)))
    print(f"\n1. The tail of an echo 200 ms after its click, in the wind of the {len(U)} days")
    print(f"measured                        middle {np.exp(np.median(seen)):.1f} ms, two thirds of the days {np.exp(np.quantile(seen, 1 / 6)):.1f} to {np.exp(np.quantile(seen, 5 / 6)):.1f}; "
          f"when the steepness doubles, {grows(seen):.2f} times as long")
    with Pool(os.cpu_count()) as pool:
        for whale in WHALES:
            y, r = np.full(len(U), np.nan), {}
            for d in np.unique(mike):
                r[d] = far(whale, d, 200.) if whale < d - 50 else None
                if r[d]:
                    y[mike == d] = np.interp(w[mike == d], WINDS, np.log(grid(pool, whale, d, r[d])))
            ok = np.isfinite(y)
            g = lambda v: 2 ** float((cmp.centred(v[ok], group[ok]) * cmp.centred(m[ok], group[ok])).sum() / (cmp.centred(m[ok], group[ok]) ** 2).sum())
            print(f"computed, whales {whale} m deep     middle {np.exp(np.median(y[ok])):.1f} ms, two thirds {np.exp(np.quantile(y[ok], 1 / 6)):.1f} to {np.exp(np.quantile(y[ok], 5 / 6)):.1f}; {g(y):.2f} times; "
                  f"measured over computed {np.exp(np.median(seen[ok] - y[ok])):.2f}; {ok.sum()} days, whales {min(q for q in r.values() if q) / 1e3:.1f} to {max(q for q in r.values() if q) / 1e3:.1f} km away")
        print("\n2. Whales at one distance but not at one depth: the tail goes with the delay to the power")
        print("measured, within an encounter   .51")
        for km in (1, 2, 4, 6):
            x, y = [], []
            for whale in WHALES:
                d = 1400
                x.append(np.log((np.hypot(km * 1e3, d + whale) - np.hypot(km * 1e3, d - whale)) / C * 1e3))
                y.append(np.log(one((whale, d, km * 1e3, 4))))
            print(f"computed, {km} km away           {np.polyfit(x, y, 1)[0]:.2f}")


if __name__ == "__main__":
    main()
