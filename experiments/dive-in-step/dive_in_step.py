"""Are whales tagged on the same day deep at the same time, read from pressure and not from clicks?

dive_in_step.py S06 --plan    records and power on wrong clocks; the true alignment is never scored
dive_in_step.py S06           the score

S06 is the folder with the prh .mat files. Rules: plan.md. Needs numpy and scipy.
"""
import sys
import warnings
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

warnings.filterwarnings("ignore", "Mean of empty slice")   # a turned record can be constant over a short overlap
DEEP, SHORTEST, DRAWS, SEED = 200.0, 90, 4999, 20261222
# Seconds to add to each tag's own time. OLD: from sounds both tags heard (#429, #1229). NEW: from the tag-on log in S19A.
OLD = {"2014-04-29": {"sw14_119a": 0, "sw14_119b": 1870.17},
       "2015-03-02": {"sw15_061b": 0, "sw15_061c": 3833.84},
       "2015-03-19": {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84},
       "2015-03-31": {"sw15_090a": 0, "sw15_090b": 1449.80},
       "2015-04-01": {"sw15_091a": 0, "sw15_091b": 2011.47}}
NEW = {"2014-04-16": {"sw14_106a": 0, "sw14_106b": 12898.0},
       "2014-04-24": {"sw14_114a": 0, "sw14_114b": 4286.0},
       "2015-04-10": {"sw15_100a": 0, "sw15_100b": 2751.0}}


def record(folder, tag, offset):
    """(first minute, 1 where the median depth of that minute is DEEP or more), from first to last time below 50 m."""
    m = loadmat(next(folder.glob(tag + "prh*.mat")), variable_names=["p", "fs"])
    p, fs = m["p"].ravel().astype(float), float(m["fs"].ravel()[0])
    minute = ((np.arange(len(p)) / fs + offset) // 60).astype(int)
    first = minute[0]
    cut = np.flatnonzero(np.diff(minute)) + 1
    depth = np.array([np.nanmedian(x) if np.isfinite(x).any() else 0 for x in np.split(p, cut)])
    down = np.flatnonzero(depth > 50)
    return first + down[0], (depth[down[0]:down[-1] + 1] >= DEEP).astype(float), depth[down[0]:down[-1] + 1]


def pairs(folder, dates):
    out = {}
    for day, clock in dates.items():
        rec = {t: record(folder, t, o) for t, o in clock.items()}
        for a, b in combinations(clock, 2):
            s = max(rec[a][0], rec[b][0])
            e = min(rec[t][0] + len(rec[t][1]) for t in (a, b))
            if e - s >= SHORTEST:
                out.setdefault(day, []).append((a, b, rec[a], rec[b], s, e))
    return out


def phi(p, i=0, j=0):
    """Correlation of the two records over their common minutes, each first turned round by i and j minutes."""
    _, _, (oa, x, _), (ob, y, _), s, e = p
    x, y = np.roll(x, i)[s - oa:e - oa], np.roll(y, j)[s - ob:e - ob]
    return np.corrcoef(x, y)[0, 1] if x.std() and y.std() else np.nan


def mean(dates, shift):
    return np.nanmean([np.nanmean([phi(p, *shift(p)) for p in v]) for v in dates.values()])


def anywhere(rng):
    return lambda p: (rng.integers(len(p[2][1])), rng.integers(len(p[3][1])))


def nearby(rng):
    return lambda p: (0, int(rng.integers(15, 91) * rng.choice([-1, 1])))


def null(dates, move, n=DRAWS):
    shift = move(np.random.default_rng(SEED))
    return np.array([mean(dates, shift) for _ in range(n)])


def bouts(x):
    edge = np.flatnonzero(np.diff(np.r_[0, x, 0]))
    return list(zip(edge[::2], edge[1::2]))


def planted(p, rng, share, spread):
    """The second record turned round, then a share of the first whale's dives joined by the second, give or take some minutes."""
    a, b, (oa, x, dx), (ob, y, dy), s, e = p
    y = np.roll(y, rng.integers(len(y)))
    new = y.copy()
    for i, j in bouts(x):
        if rng.random() < share:
            k = int(round(rng.normal(0, spread))) + oa - ob
            new[max(i + k - 10, 0):max(j + k + 10, 0)] = 0
            new[max(i + k, 0):max(j + k, 0)] = 1
    return a, b, (oa, x, dx), (ob, new, dy), s, e


def plan(sets):
    for name, dates in sets.items():
        print(name)
        for day, v in dates.items():
            for a, b, x, y, s, e in v:
                gap = np.median(np.abs(x[2][s - x[0]:e - x[0]] - y[2][s - y[0]:e - y[0]]))
                print(f"  {day} {a[-4:]}/{b[-1]}: {(e - s) / 60:.1f} h in common, dives {len(bouts(x[1]))} and {len(bouts(y[1]))}, "
                      f"deep {x[1].mean():.0%} and {y[1].mean():.0%} of the time, one whale with two tags: {'YES' if gap < 5 else 'no'}")
        limit = [np.quantile(null(dates, m, 999), .95) for m in (anywhere, nearby)]
        rng = np.random.default_rng(1)
        for share, spread in ((0, 1), (.3, 5), (.5, 5), (.5, 10), (.7, 5), (.7, 10), (1, 5)):
            hit = np.zeros(2)
            for _ in range(400):
                got = mean({d: [planted(p, rng, share, spread) for p in v] for d, v in dates.items()}, lambda p: (0, 0))
                hit += got > np.array(limit)
            print(f"  joins {share:.0%} of dives, give or take {spread} min: passes {hit[0] / 400:.0%} (turned round), {hit[1] / 400:.0%} (moved 15 to 90 min)")


def main():
    folder = Path(sys.argv[1])
    sets = {"five known dates": pairs(folder, OLD), "three unused dates": pairs(folder, NEW)}
    if "--plan" in sys.argv:
        return plan(sets)
    for name, dates in sets.items():
        got = mean(dates, lambda p: (0, 0))
        print(f"{name}: correlation {got:+.3f}")
        for label, move in (("turned round", anywhere), ("moved 15 to 90 min", nearby)):
            z = null(dates, move)
            print(f"  against records {label}: chance {z.mean():+.3f}, p {(1 + (z >= got - 1e-12).sum()) / (1 + len(z)):.4f}")
        for day, v in dates.items():
            print(f"    {day}: " + ", ".join(f"{p[0][-4:]}/{p[1][-1]} {phi(p):+.2f}" for p in v))
    print("\nno vote: the log may be an hour off. Best of -1, 0 and +1 h on each unused date, chance given the same choice")
    new = sets["three unused dates"]

    def best(v, i, j):
        return np.nanmax([phi(v[0], i, j + h) for h in (-60, 0, 60)])
    got = np.mean([best(v, 0, 0) for v in new.values()])
    turn = anywhere(np.random.default_rng(SEED))
    z = np.array([np.mean([best(v, *turn(v[0])) for v in new.values()]) for _ in range(DRAWS)])
    print(f"  {got:+.3f}, chance {z.mean():+.3f}, p {(1 + (z >= got).sum()) / (1 + len(z)):.4f}")
    print("\nno vote: other depth limits")
    for limit in (50, 100, 400):
        for name, dates in sets.items():
            other = {d: [(a, b, (x[0], (x[2] >= limit) * 1.0, x[2]), (y[0], (y[2] >= limit) * 1.0, y[2]), s, e) for a, b, x, y, s, e in v]
                     for d, v in dates.items()}
            got, z = mean(other, lambda p: (0, 0)), null(other, anywhere, 999)
            print(f"  {limit} m, {name}: {got:+.3f}, chance {z.mean():+.3f}, p {(1 + (z >= got).sum()) / 1000:.3f}")


if __name__ == "__main__":
    main()
