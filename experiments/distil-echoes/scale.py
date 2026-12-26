#!/usr/bin/env python3
"""Is the distance by the echo right in km, or only in order? The high tones must fall as fast as sea water swallows them.

    python3 scale.py minutes.csv.gz

Written after the count of rule 3, no rule. Distance: judge.distance, from the surface echo alone, every whale taken to be 430 m deep. Tones: the energy from 25 to 40 kHz less that from 10 to 16 kHz, in dB.
Slope: the median over pairs of whales more than .3 km apart, 95% limits by drawing days. Sea water: the equation of Francois and Garrison (1982, doi 10.1121/1.388673) at 8 degrees, 35 g of salt, 500 m and pH 8,
for a click whose spectrum falls by 0 to 12 dB an octave.
"""
import csv, sys
import numpy as np
import judge

PAIRS, DRAWS = 4000, 500


def water(f, t=8., salt=35., depth=500., ph=8.):
    """Loss in dB per km at f kHz: boric acid, magnesium sulphate, water."""
    c = 1412 + 3.21 * t + 1.19 * salt + .0167 * depth
    boric = 8.86 / c * 10 ** (.78 * ph - 5) * (g := 2.8 * np.sqrt(salt / 35) * 10 ** (4 - 1245 / (t + 273))) * f ** 2 / (g ** 2 + f ** 2)
    magnesium = 21.44 * salt / c * (1 + .025 * t) * (1 - 1.37e-4 * depth + 6.2e-9 * depth ** 2) * (h := 8.17 * 10 ** (8 - 1990 / (t + 273)) / (1 + .0018 * (salt - 35))) * f ** 2 / (h ** 2 + f ** 2)
    return boric + magnesium + (4.937e-4 - 2.59e-5 * t + 9.11e-7 * t ** 2 - 1.5e-8 * t ** 3) * (1 - 3.83e-5 * depth + 4.9e-10 * depth ** 2) * f ** 2


def expected(a, b, tilt):
    """dB per km between a and b km: the band from 25 to 40 kHz less the one from 10 to 16."""
    def band(lo, hi, km): f = np.linspace(lo, hi, 300); return 10 * np.log10(np.mean(10 ** (-(water(f) * km + tilt * np.log2(f / lo)) / 10)))
    y = [band(25, 40, km) - band(10, 16, km) for km in (a, b)]; return (y[1] - y[0]) / (b - a)


def slope(d, y, g):
    i, j = g.integers(len(d), size=(2, PAIRS)); k = np.abs(d[j] - d[i]) > .3; return np.median((y[j] - y[i])[k] / (d[j] - d[i])[k])


if __name__ == "__main__":
    X = judge.tones(list(csv.DictReader(judge.text(sys.argv[1]))), 4, 2); day, d, y = [x[0] for x in X], np.array([x[1] for x in X]), np.array([x[2] for x in X])
    for a, b in ((.5, 2.), (.5, 3.), (3., 14.)):
        k = np.flatnonzero((d >= a) & (d <= b)); at = {}; [at.setdefault(day[i], []).append(i) for i in k]; L = [np.array(v) for _, v in sorted(at.items())]; g = np.random.default_rng(0); m = np.median([slope(d[k], y[k], g) for _ in range(50)])
        B = [(lambda i: slope(d[i], y[i], g))(np.concatenate([L[q] for q in g.integers(len(L), size=len(L))])) for _ in range(DRAWS)]; e = [expected(a, min(b, 6.), t) for t in (0, 12)]
        print(f"{a:g} to {b:g} km: {len(k)} whales, {len(L)} days, {m:+.1f} dB per km ({np.quantile(B, .025):+.1f} to {np.quantile(B, .975):+.1f}); sea water {max(e):+.1f} to {min(e):+.1f}")
