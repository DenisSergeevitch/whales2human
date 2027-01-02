"""Do hunting whales click faster by day? See plan.md.

    python3 daylight.py 2022          the year in which it was found
    python3 daylight.py test          the planned tests
    python3 daylight.py after         the readings without a vote"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
EAST = dict(ble=-78.350, wil=-76.451, sav=-77.348, chb=-78.375, jax=-80.003, hat=-75.020, vac=-74.513, aeon1=-65.988, aeon2=-66.731, aeon3=-68.143, aeon4=-67.680, aeon5=-70.064)
PACIFIC = -122.0                                        # the drifting recorders lay between about 115 and 130 W: at most half an hour off
DAY, EVENING, SEASON = (6, 15), (18, 24), 180           # mean solar hours, and hours on either side for the usual pace
ADEON = [f"adeon/pace-{k}.csv" for k in ("test-ble", "test-other", "test-third", "development", "late")]
GROUPS = {"2022": (["aeon/sides-pace.csv"], ("aeon1",)),
          "2023": (["aeon/pace.csv"], ("aeon1",)), "2024": (["aeon/last-pace.csv"], ("aeon1",)),
          "Northeast Channel 2023 to 2025": (["aeon/pace.csv", "aeon/last-pace.csv"], ("aeon1",)),
          "Inside the Gulf of Maine": (["aeon/inner-pace.csv", "aeon/course-pace.csv", "aeon/sides-pace.csv"], ("aeon2", "aeon3", "aeon4", "aeon5")),
          "Off Virginia to Florida": (ADEON, ("ble", "wil", "sav", "chb", "jax", "hat", "vac")),
          "Pacific": (["daylight/pacific.csv"], None)}


def load(name):
    """recorder, time in hours, solar hour, day, log pace, noise, loudness, recording, bearing"""
    paths, sites = GROUPS[name]
    out = []
    for path in paths:
        for r in csv.DictReader(open(HERE / path)):
            if sites is None:
                t, unit, east, rec, loud, bearing = float(r["hour"]) + float(r["start"]) / 3600, r["drift"], PACIFIC, r["file"], r["loud"], np.nan
            else:
                site = r["station_day"][:-8].split("-")[0]
                if site not in sites:
                    continue
                unit, s = r["recording"].split(".")
                t = (np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15]}") - np.datetime64("2016-01-01")) / np.timedelta64(1, "h") + float(r["start"]) / 3600
                unit, east, rec, loud, bearing = r["station_day"][:-8] + unit, EAST[site], r["recording"], r["snr"], float(r["bearing"])
            solar = t + east / 15
            out.append((unit, t, solar % 24, f"{unit} {int(solar // 24)}", np.log(float(r["pace"])), float(r["noise"]), float(loud), rec, bearing))
    return dict(zip("unit t solar day pace noise loud rec bearing".split(), (np.array(v) for v in zip(*out))))


def usual(d, y=None):
    """Less the mean of all whales of the same recorder within 7.5 days, if there are five or more."""
    y = d["pace"] if y is None else y
    out = np.full(len(y), np.nan)
    for u in np.unique(d["unit"]):
        k = np.flatnonzero(d["unit"] == u)
        near = abs(d["t"][k][:, None] - d["t"][k]) < SEASON
        n = near.sum(1)
        out[k] = np.where(n >= 5, y[k] - near @ y[k] / n, np.nan)
    return out


def contrast(d, y, keep=None, reps=4000, seed=0, level=95, once=False):
    """Mean by day less mean in the evening, whole weeks of a recorder drawn for the interval."""
    k = np.isfinite(y) if keep is None else keep & np.isfinite(y)
    a, b = (k & (d["solar"] >= lo) & (d["solar"] < hi) for lo, hi in (DAY, EVENING))
    w = np.ones(len(y))
    if once:                                                                   # every day of a recorder counts once on each side
        for m in (a, b):
            _, i, n = np.unique(d["day"][m], return_inverse=True, return_counts=True)
            w[m] = 1 / n[i]
    _, g = np.unique([f"{u} {int(t // 168)}" for u, t in zip(d["unit"], d["t"])], return_inverse=True)
    s = [np.bincount(g, w * m * np.where(k, y, 0) if v else w * m, g.max() + 1) for m in (a, b) for v in (1, 0)]
    use = (s[1] + s[3]) > 0
    s = [x[use] for x in s]
    r = np.random.default_rng(seed).integers(use.sum(), size=(reps, use.sum()))
    with np.errstate(all="ignore"):
        boot = s[0][r].sum(1) / s[1][r].sum(1) - s[2][r].sum(1) / s[3][r].sum(1)
    v = s[0].sum() / s[1].sum() - s[2].sum() / s[3].sum()
    return v, np.nanpercentile(boot, [50 - level / 2, 50 + level / 2]), int(a.sum()), int(b.sum()), int(use.sum())


def say(name, r):
    v, (lo, hi), a, b, w = r
    p = lambda x: f"{100 * (np.exp(x) - 1):+.0f}%"
    print(f"{name:46s} interval by day against evening {p(v)} ({p(lo)} to {p(hi)}), log {v:+.3f} ({lo:+.3f} to {hi:+.3f}), {a} whales by day, {b} in the evening, {w} weeks")
    return r


def two(d, y, k):
    """Likeness of the paces y of the pairs k, every whale of a recorder and day weighing alike."""
    i, j = k
    n = y[i] * y[j]
    return n.sum() / ((y[i] ** 2 + y[j] ** 2) / 2).sum()


def curve(solar, b=None, y=None):
    X = np.stack([f(2 * np.pi * k * solar / 24) for k in (1, 2) for f in (np.cos, np.sin)] + [np.ones(len(solar))], 1)
    return X @ b if b is not None else np.linalg.lstsq(X, y, rcond=None)[0]


if __name__ == "__main__":
    if sys.argv[1] == "2022":
        d = load("2022")
        say("Northeast Channel 2022", contrast(d, usual(d)))
        say("  every day once", contrast(d, usual(d), once=True))
    if sys.argv[1] == "test":
        single = [say(n, contrast(d, usual(d))) for n in ("2023", "2024") for d in (load(n),)]
        d = load("Northeast Channel 2023 to 2025")
        r = say("MAIN  Northeast Channel 2023 to 2025", contrast(d, usual(d)))
        print("  ->", "HELD" if r[1][1] < 0 and all(s[0] < 0 for s in single) else "not confirmed")
        for n in ("Inside the Gulf of Maine", "Off Virginia to Florida", "Pacific"):
            d = load(n)
            r = say(n, contrast(d, usual(d), level=98.33))
            print("  ->", "no verdict, fewer than ten weeks" if r[4] < 10 else "HELD" if r[1][1] < 0 else "THE OPPOSITE" if r[1][0] > 0 else "not confirmed")
    if sys.argv[1] == "after":
        b = curve(load("2022")["solar"], y=np.nan_to_num(usual(load("2022"))))
        for n in ("Northeast Channel 2023 to 2025", "Inside the Gulf of Maine", "Off Virginia to Florida", "Pacific"):
            d = load(n)
            y = usual(d)
            print(f"\n{n}")
            say("  every day once", contrast(d, y, once=True))
            for lab, x in (("noise", d["noise"]), ("loudness", d["loud"])):
                q = np.nanpercentile(x, [100 / 3, 200 / 3])
                for m, k in ((f"  {lab}, lowest third", x < q[0]), (f"  {lab}, middle", (x >= q[0]) & (x < q[1])), (f"  {lab}, highest third", x >= q[1])):
                    say(m, contrast(d, y, k))
            _, i, c = np.unique(d["rec"], return_inverse=True, return_counts=True)
            say("  one whale in the recording", contrast(d, y, c[i] == 1))
            say("  two or more", contrast(d, y, c[i] > 1))
            fast = d["pace"] < np.log(.8)
            say("  only intervals below 0.8 s", contrast(d, np.where(fast, y, np.nan)))
            for u in np.unique([x.split("AMAR")[0] for x in d["unit"]]) if n != "Pacific" else []:
                k = np.char.startswith(d["unit"], u + "AMAR")
                if (np.isfinite(y) & k).sum() >= 100:
                    say(f"  {u} alone", contrast(d, y, k))
            print("  mean by solar hour, log: " + " ".join(f"{h}-{h + 3}h {np.nanmean(y[(d['solar'] >= h) & (d['solar'] < h + 3)]):+.3f} ({(np.isfinite(y) & (d['solar'] >= h) & (d['solar'] < h + 3)).sum()})" for h in range(0, 24, 3)))
            ok = np.isfinite(y)
            left = y - curve(d["solar"], b)
            i, j = np.nonzero(np.tri(len(y), k=-1, dtype=bool) & (d["unit"][:, None] == d["unit"]) & ok & ok[:, None])
            apart = np.ones(len(i), bool) if n == "Pacific" else abs((d["bearing"][i] - d["bearing"][j] + 180) % 360 - 180) >= 12
            lag, clock = abs(d["t"][i] - d["t"][j]), abs((d["solar"][i] - d["solar"][j] + 12) % 24 - 12)
            for lab, k in (("one recording", (d["rec"][i] == d["rec"][j]) & apart), ("other recordings up to 1.5 hours", (d["rec"][i] != d["rec"][j]) & (lag <= 1.5) & apart),
                           ("one to seven days apart, same solar hour", (lag >= 23) & (lag < 168) & (clock < 1.5)), ("one to seven days apart, 9 to 12 hours off", (lag >= 23) & (lag < 168) & (clock > 9))):
                if k.sum() > 20:
                    print(f"  likeness, {lab}: {two(d, y, (i[k], j[k])):+.3f}, without the daily curve of 2022 {two(d, left, (i[k], j[k])):+.3f}, {k.sum()} pairs")
