#!/usr/bin/env python3
"""Do hunting whales share a depth mainly from September to December? Plan: plan.md. Needs numpy.
depth.py is the program of #2713, unchanged. Here only the days are sorted.

python3 -I month.py --check   days in each group, made-up seasons. No score by month
python3 -I month.py --score"""
import csv, hashlib, importlib.util, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("depth", HERE / "depth.py")
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
OLD, NEW = ("2017-2018", "2018-2019"), "2019-2020"
FILES = {"season-forecasts.csv": "b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa", "later-forecasts.csv": "700c6ac4baef58defaa12a061b100b844adc01145963050d56fa465a6cac9b4b"}
late = lambda day: day[7:9] in ("09", "10", "11", "12")


def groups(parts):
    """Likeness of each day beyond strangers: older seasons late, older seasons early, 2019-2020 early"""
    v = lambda names, l: np.array([p[2] - p[3] for n in names for p in parts[n] if late(p[0]) == l])
    return v(OLD, True), v(OLD, False), v((NEW,), False)


def means(v, draws=10_000, seed=0):
    return v[np.random.default_rng(seed).integers(len(v), size=(draws, len(v)))].mean(1)


def interval(d):
    return np.percentile(d, [2.5, 97.5])


def verdict(parts, draws=10_000):
    a, b, c = groups(parts)
    da, db, dc = (means(x, draws, s) for s, x in enumerate((a, b, c)))
    first, second = (a.mean() - b.mean(), *interval(da - db)), (b.mean() - c.mean(), *interval(db - dc))
    return first, second


def worlds(job):
    share, seed, runs = job                            # common share late, early, and early in 2019-2020
    rng, seasons = np.random.default_rng(seed), {n: D.Season(n) for n in D.SEASONS}
    hit = np.zeros(3, int)
    for _ in range(runs):
        parts = {}
        for n, s in seasons.items():
            l, e = s.score(s.world(rng, share[0])), s.score(s.world(rng, share[1] if n in OLD else share[2]))
            parts[n] = [x if late(x[0]) else y for x, y in zip(l, e)]
        first, second = verdict(parts, 1000)
        hit += [first[1] > 0, first[2] < 0, second[1] > 0]
    return hit


def slope(day, rows, keep):
    """The neighbours' slope of #2714 beside own movement, every day with 5 forecasts or more alike"""
    names = sorted({d for d in day if keep(d)})
    top = np.array([rows[0][day == d].mean() for d in names if (day == d).sum() >= 5])
    low = np.array([rows[1][day == d].mean() for d in names if (day == d).sum() >= 5])
    k = np.random.default_rng(0).integers(len(top), size=(10_000, len(top)))
    return len(top), top.sum() / low.sum(), top[k].sum(1) / low[k].sum(1)


def forecasts():
    rows = []
    for name, sha in FILES.items():
        data = (D.ADEON / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != sha:
            raise SystemExit(name + ": input digest differs")
        rows += csv.DictReader(data.decode().splitlines())
    c = lambda k: np.array([float(r[k]) for r in rows])
    clip = lambda v: np.clip(v, -2.5, 2.5)
    x, near = clip(np.c_[c("own_last"), c("own_mean")]), clip(c("neighbours_x") * c("axis_x") + c("neighbours_y") * c("axis_y"))
    left = lambda v: v - x @ np.linalg.lstsq(x, v, rcond=None)[0]
    a, b = left(clip(c("next"))), left(near)
    return np.array([r["station_day"] for r in rows]), (a * b, b * b)


def main():
    seasons = {n: D.Season(n) for n in D.SEASONS}
    if "--score" in sys.argv:
        parts = {n: s.score(s.z) for n, s in seasons.items()}
        f = lambda v: f"{v[0]:+.3f} ({v[1]:+.3f} to {v[2]:+.3f})"
        for label, x in zip(("older seasons, September to December", "older seasons, January to August", "2019-2020, January to August"), groups(parts)):
            print(f"  {label:42s}{len(x):3d} days  {f((x.mean(), *interval(means(x))))}, {(x > 0).sum()} above 0")
        first, second = verdict(parts)
        print("1. OLDER SEASONS, LATE LESS EARLY MONTHS     ", f(first))
        print("2. EARLY MONTHS, OLDER SEASONS LESS 2019-2020", f(second))
        print("   for comparison, all months                ", f((lambda o, n: (o.mean() - n.mean(), *interval(means(o, seed=3) - means(n, seed=4))))(
            np.array([p[2] - p[3] for q in OLD for p in parts[q]]), np.array([p[2] - p[3] for p in parts[NEW]]))))
        for n in OLD:
            a, b = (np.array([p[2] - p[3] for p in parts[n] if late(p[0]) == l]) for l in (True, False))
            print(f"   {n} alone, late less early, {len(a)} and {len(b)} days", f((a.mean() - b.mean(), *interval(means(a, seed=5) - means(b, seed=6)))))
        day, rows = forecasts()
        new = lambda d: "20191101" <= d[3:]
        (na, a, da), (nb, b, db) = slope(day, rows, lambda d: late(d) and not new(d)), slope(day, rows, lambda d: not late(d) and not new(d))
        print(f"Beside it, the neighbours' slope in the forecast, older seasons: late {a:+.3f} ({na} days), early {b:+.3f} ({nb} days), difference {f((a - b, *interval(da - db)))}")
        return
    parts = {n: s.score(s.world(np.random.default_rng(0), 0)) for n, s in seasons.items()}
    for n, p in parts.items():
        print(f"{n}: {sum(late(x[0]) for x in p)} station-days in September to December, {sum(not late(x[0]) for x in p)} in January to August")
    print("Made-up seasons, 200 each. Common share late, early, early in 2019-2020: 1. above 0, 1. below 0, 2. above 0")
    shares = ((0, 0, 0), (.3, .3, .3), (.45, .45, 0), (.45, 0, 0), (.45, .2, .2), (.6, 0, 0), (.6, .2, .2))
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(worlds, [(s, 100 * i + j, 25) for i, s in enumerate(shares) for j in range(8)]))
    for i, s in enumerate(shares):
        print("  ", *(f"{x:.2f}" for x in s), "  ", "  ".join(f"{h:4d}" for h in sum(res[8 * i:8 * i + 8])))


if __name__ == "__main__":
    main()
