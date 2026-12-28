"""Checks after the score, they decide nothing.   python3 after.py"""
import numpy as np

import lead as L

ALL = [n for s in L.SETS.values() for n in s]
SHORT = L.BANDS["1 to 3 min"]


def go(label, names, keep=lambda a: abs(a) > L.AHEAD, lags=SHORT, change=None, whales=None):
    R = []
    for name in names:
        d = L.load(name)
        p, ahead = L.pairs(d)
        k = keep(ahead) if whales is None else keep(ahead) & whales(d, p)
        z = d["z"] if change is None else change(d["z"])
        n, m, use = L.terms(z, p[k], np.sign(ahead[k]), lags)
        R.append((n, m, d["station_day"][p[k][:, 0]][use]))
    L.say(label, L.judge(*map(np.concatenate, zip(*R))), sum(len(r[0]) for r in R))


def with_(values, *a, **k):
    old = {x: getattr(L, x) for x in values}
    for x, v in values.items():
        setattr(L, x, v)
    go(*a, **k)
    for x, v in old.items():
        setattr(L, x, v)


test = L.SETS["test"]
print("test, 1 to 3 minutes")
go("planned", test)
for v in (0.3, 0.7, 1.0, 1.3):
    go(f"ahead by more than {v}", test, lambda a: abs(a) > v)
for v in (0.5, 1.5, 2.0):
    with_({"COURSE": v}, f"course stronger than {v}", test)
with_({"NEAR": 0.75}, "course from 45 minutes before and after", test)
with_({"APART": 30.0}, "at least 30 degrees apart", test)
with_({"LEAST": 10}, "at least 10 intervals in 30 s", test)
with_({"CUT": 5.0}, "pace not cut", test)
for g in range(1, 9):
    go(f"{g / 2:.1f} minutes apart", test, lags=[g])
go("pace less the whale's own mean", test, change=lambda z: z - np.nanmean(np.where(np.isfinite(z).any(1)[:, None], z, 0), 1, keepdims=True))
go("rank of the pace in place of the pace", test, change=lambda z: np.where(np.isfinite(z), (np.argsort(np.argsort(np.where(np.isfinite(z), z, np.inf), None)).reshape(z.shape) + .5) / np.isfinite(z).sum() - .5, np.nan))
print("development and test together, exploratory")
for b, lags in L.BANDS.items():
    go(b, ALL, lags=lags)
go("1 to 3 min, ahead by more than 1", ALL, lambda a: abs(a) > 1)
print("the shared part, for comparison: slope of one whale's pace on the other's 1 to 3 minutes earlier, and on its own")
for names, label in ((L.SETS["development"], "development"), (test, "test")):
    own = cross = square = 0
    for name in names:
        d = L.load(name)
        p, ahead = L.pairs(d)
        for i, j in p[abs(ahead) > L.AHEAD]:
            for g in SHORT:
                a0, a1, b0, b1 = d["z"][i, :-g], d["z"][i, g:], d["z"][j, :-g], d["z"][j, g:]
                ok = np.isfinite(a0 + a1 + b0 + b1)
                own, cross, square = own + (a0 * a1 + b0 * b1)[ok].sum(), cross + (a0 * b1 + b0 * a1)[ok].sum(), square + (a0 ** 2 + b0 ** 2)[ok].sum()
    print(f"  {label:14s} other {cross / square:+.2f}, own {own / square:+.2f}")
