#!/usr/bin/env python3
"""Does the smear of the echo follow the wind of the same hour? The test of plan.md.

    python3 compare.py waves.csv noise.csv weather.csv > compare.txt
"""
import csv
import datetime as dt
import sys

import numpy as np
from scipy.stats import rankdata

DAY, DRAWS = 24 * 3600., 100_000


def steepness(wind):
    """Mean square slope of a sea without its finest ripples (Cox and Munk 1954), wind in m/s."""
    return .008 + .00156 * wind


def wind_from(m):
    return (m - .008) / .00156


def join(rows, names):
    """Encounters of one recorder less than a day after the one before count as one: the mean of their numbers."""
    out, last = [], None
    for r in sorted(rows, key=lambda r: (r["deployment"], r["time"])):
        t = dt.datetime.fromisoformat(r["time"]).timestamp()
        if last and last[0] == r["deployment"] and t - last[1] < DAY:
            out[-1].append(r)
        else:
            out.append([r])
        last = r["deployment"], t
    return [dict(deployment=g[0]["deployment"], place=g[0]["place"], n=len(g), **{k: float(np.mean([float(r[k]) for r in g])) for k in names}) for g in out]


def centred(x, group):
    """Less the mean of the same recorder (a number for each recorder in group)."""
    return x - (np.bincount(group, x) / np.maximum(np.bincount(group), 1))[group]


def tie(x, y, group):
    """How well the ranks of x and y go together within recorders, -1 to 1."""
    a, b = centred(rankdata(x), group), centred(rankdata(y), group)
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def by_lot(x, y, group, rng):
    """The same with the weather of other days of the same recorder."""
    a, b = centred(rankdata(x), group), centred(rankdata(y), group)
    n = np.sqrt((a * a).sum() * (b * b).sum())
    where = [np.flatnonzero(group == g) for g in np.unique(group)]
    out = np.zeros(DRAWS)
    for w in where:
        out += rng.permuted(np.tile(b[w], (DRAWS, 1)), axis=1) @ a[w]
    return out / n


def limits(f, n, rng, draws=4000):
    got = [f(rng.integers(0, n, n)) for _ in range(draws)]
    return np.nanquantile(got, [.025, .975])


def main():
    noise, weather = ({r["call"]: r for r in csv.DictReader(open(f))} for f in sys.argv[2:4])
    rows = [{**r, "noise": noise[r["call"]]["noise"], **{k: weather[r["call"]][k] for k in ("wind", "height", "period")}} for r in csv.DictReader(open(sys.argv[1]))]
    names = ["value", "click", "wind", "height", "period", "noise"]
    U = join(rows, names)
    group = np.array([u["deployment"] for u in U])
    keep = np.array([np.sum(group == g) > 1 for g in group])
    U, group = [u for u, k in zip(U, keep) if k], np.unique(group[keep], return_inverse=True)[1]
    x = {k: np.array([u[k] for u in U]) for k in names}
    rng = np.random.default_rng(25)
    print(f"{len(rows)} encounters, {len(U)} days on {len(set(group))} recorders. Wind {np.min(x['wind']):.1f} to {np.max(x['wind']):.1f} m/s, middle {np.median(x['wind']):.1f}\n")

    def report(name, a, b, side=1):
        r = tie(a, b, group)
        lot = by_lot(a, b, group, rng)
        p = (1 + np.sum(lot * side >= r * side)) / (1 + DRAWS)
        lo, hi = limits(lambda i: tie(a[i], b[i], group[i]), len(a), rng)
        print(f"{name}: {r:+.2f} (95% limits {lo:+.2f} to {hi:+.2f}), p = {p:.2g}")
        return r, lo, hi, p

    print("How well they go together within a recorder (1 = the same order, 0 = nothing)")
    r, lo, hi, p = report("1. smear of the echo and wind", x["value"], x["wind"])
    print("VERDICT:", "the smear follows the wind" if p <= .01 else "no tie seen" if hi < .3 else "undecided", "\n")
    report("2. smear of the echo and height of the waves", x["value"], x["height"])
    c = report("3. control: smear of the click itself and wind", x["click"], x["wind"])
    d = limits(lambda i: tie(x["value"][i], x["wind"][i], group[i]) - tie(x["click"][i], x["wind"][i], group[i]), len(U), rng)
    print(f"   the echo less the click: {r - c[0]:+.2f} ({d[0]:+.2f} to {d[1]:+.2f})")
    report("4. check of the weather record: noise in the recording and wind", x["noise"], x["wind"])
    a, b, n = (centred(rankdata(x[k]), group) for k in ("value", "wind", "noise"))
    left = [q - n * (q * n).sum() / (n * n).sum() for q in (a, b)]
    print(f"   smear and wind on days of the same noise, without a vote: {(left[0] * left[1]).sum() / np.sqrt((left[0] ** 2).sum() * (left[1] ** 2).sum()):+.2f}")

    print("\nThe equation: smear in proportion to the steepness, m = .008 + .00156 wind")
    v, m = x["value"], np.log(steepness(x["wind"]))
    slope = lambda i: np.sum(centred(v[i], group[i]) * centred(m[i], group[i])) / np.sum(centred(m[i], group[i]) ** 2)
    a = slope(np.arange(len(U)))
    q = limits(slope, len(U), rng)
    print(f"5. when the steepness by the equation doubles, the smear grows {2 ** a:.2f} times ({2 ** q[0]:.2f} to {2 ** q[1]:.2f}); the equation says 2")

    guess, usual = np.full(len(U), np.nan), np.full(len(U), np.nan)
    for i in range(len(U)):
        other = (group == group[i]) & (np.arange(len(U)) != i)
        guess[i] = wind_from(np.exp(v[i] - np.mean(v[other] - m[other])))
        usual[i] = np.mean(x["wind"][other])
    guess = np.clip(guess, 0, 25)
    e, f = np.abs(guess - x["wind"]), np.abs(usual - x["wind"])
    print(f"6. wind read from the smear, one number for each recorder taken from its other days: off by {np.median(e):.1f} m/s in the middle. "
          f"Without the sound, the usual wind of the other days: {np.median(f):.1f}")


if __name__ == "__main__":
    main()
