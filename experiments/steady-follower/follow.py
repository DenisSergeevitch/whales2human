"""Would T-2331 have seen a whale that follows its companion all the time? See plan.md.

    python3 follow.py check     own loader and fit against the published numbers. Nothing new is scored
    python3 follow.py score     the planned score, once: straight lines
    python3 follow.py more      the checks without a vote that the plan names

Written from the text of ../forecast/plan.md and the tables. It does not import forecast.py. In T-2331 a planted whale gets its reaction
in the forecast minutes only, and its own past stays as recorded. Here the whale follows from the first minute that both are heard, so its
own past holds the following too."""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MINUTES, APART, SEASON, FEW, CUT, REPS = 30, 15.0, 720.0, 5, 0.7, 4000
KINDS = ("side", "depth", "rate", "pace")
DEV = {"pace": ("adeon-2018-2020", "northeast-2022")}
TEST = {"pace": ("escarpment-2017", "adeon-other", "northeast-2023", "northeast-2024", "gulf")}
SPAN = 3.0                                                     # minutes from the middle of m-2, m-1 to the middle of m+1, m+2
FOUND = {"side": 3.9, "depth": 2.4, "rate": 0.1, "pace": 0.7}  # upper ends of what the companion added in the test seasons, as published


def wrap(x):
    return (np.asarray(x) + 180.0) % 360.0 - 180.0


def hours(recording):
    d = recording.split(".")[1]
    return float((np.datetime64(f"{d[:4]}-{d[4:6]}-{d[6:8]}T{d[9:11]}:{d[11:13]}:{d[13:15]}") - np.datetime64("2017-01-01")) / np.timedelta64(1, "s")) / 3600


def mean(x, axis=0):
    n = np.isfinite(x).sum(axis)
    return np.where(n > 0, np.nansum(x, axis) / np.maximum(n, 1), np.nan)


def cut_open(b):
    """bearings of one track on a line: cut the circle at the widest gap if the plain spread is over 180 degrees"""
    k = np.isfinite(b)
    if k.sum() > 1 and np.ptp(b[k]) > 180:
        s = np.sort(b[k])
        gap = np.diff(np.append(s, s[0] + 360))
        n = gap.argmax()
        if n < len(s) - 1:
            b = np.where(k & (b <= s[n]), b + 360, b)
    return b


class Track:
    """one whale: values by minute, bearings by minute, where and when"""


def load(kind, name):
    out = {}
    if kind == "pace":
        half = {}
        with gzip.open(HERE.parent / "leaders" / f"whales-{name}.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                t = out[r["recording"], r["whale"]] = Track()
                t.site, t.bearing = r["station_day"][:-8] + r["recording"].split(".")[0], np.full(MINUTES, float(r["bearing"]))
                half[r["recording"], r["whale"]] = np.full(2 * MINUTES, np.nan)
        with gzip.open(HERE.parent / "leaders" / f"series-{name}.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                if int(r["n"]) >= 5 and int(r["bin"]) < 2 * MINUTES:
                    half[r["recording"], r["whale"]][int(r["bin"])] = np.log(float(r["interval"]))
        for k, t in out.items():
            t.x = mean(half[k].reshape(MINUTES, 2), 1)
    else:
        with gzip.open(HERE.parent / "forecast" / f"{name}.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                k = r["recording"], r["whale"]
                if k not in out:
                    t = out[k] = Track()
                    t.site, t.bearing, t.x = r["site"] + r["recording"].split(".")[0], np.full(MINUTES, np.nan), np.full(MINUTES, np.nan)
                if int(r["minute"]) < MINUTES and r[kind]:
                    out[k].x[int(r["minute"])], out[k].bearing[int(r["minute"])] = float(r[kind]), float(r["bearing"])
        for t in out.values():
            t.bearing = cut_open(t.bearing)
    T = list(out.values())
    for (rec, whale), t in zip(out, T):
        t.key = rec, whale
        t.rec, t.name, t.hour, t.base = rec, name, hours(rec), 0.0
        t.day = t.site + rec.split(".")[1][:8]
        t.mid = np.nanmedian(t.bearing) if np.isfinite(t.bearing).any() else np.nan
    if kind in ("pace", "depth"):                              # less what whales of the 30 days before did at the place
        own = np.array([mean(t.x) for t in T])
        h, s = np.array([t.hour for t in T]), np.array([t.site for t in T])
        base = np.full(len(T), np.nan)
        for i, t in enumerate(T):
            k = (s == t.site) & (h < t.hour - 1e-6) & (h >= t.hour - SEASON) & np.isfinite(own)
            if k.sum() >= FEW:
                base[i] = own[k].mean()
        for t, b in zip(T, base):
            t.x, t.base = t.x - b, b
            if kind == "pace":
                t.x = np.clip(t.x, -CUT, CUT)
    return [t for t in T if np.isfinite(t.x).any()]


def fill(x):
    """the value between measured minutes on a straight line, nothing before the first and after the last"""
    k = np.flatnonzero(np.isfinite(x))
    m = np.arange(len(x))
    return np.where((m >= k[0]) & (m <= k[-1]), np.interp(m, k, x[k]), np.nan)


def hold(x):
    """the same, and after the last measured minute the last value"""
    k = np.flatnonzero(np.isfinite(x))
    return np.where(np.arange(len(x)) > k[-1], x[k[-1]], x) if len(k) else x


def per_minute(share, span=SPAN):
    """share of the gap closed each minute, so that a companion that stays put is approached by share within span minutes"""
    return 1 - (1 - share) ** (1 / span)


def follow(x, target, rate, head=0):
    """What following adds to the value x of each minute. Every minute the whale closes the part rate of the gap that is left to the target.
    head: minutes of following before the first shared minute, with both as they are in it"""
    u = np.zeros(len(x))
    here = np.isfinite(x) & np.isfinite(target)
    first = np.flatnonzero(here)
    now = 0.0
    if head and len(first):
        now = (1 - (1 - rate) ** head) * (target[first[0]] - x[first[0]])
        u[:first[0] + 1] = now
    for m in range(len(x)):
        u[m] = now
        if here[m]:
            now += rate * (target[m] - x[m] - now)
    return u


def both_follow(x, z, rate):
    """two whales that follow each other"""
    u, v = np.zeros(len(x)), np.zeros(len(x))
    a = b = 0.0
    for m in range(len(x)):
        u[m], v[m] = a, b
        if np.isfinite(x[m]) and np.isfinite(z[m]):
            gap = (z[m] + b) - (x[m] + a)
            a, b = a + rate * gap, b - rate * gap
    return u, v


def pairs(kind, names, share=0.0, how="steady", seed=5):
    """One row per target minute and companion: what came, the companion's two minutes, the own two minutes.
    how: recorded, published (reaction in the outcome only), steady, head (ten minutes of following before), mutual, stranger (follows a whale
    of another day, and the companion is asked).
    Added after the score, see after.py: held (the companion is followed to its last value when it falls silent), full (own past as held, and then
    the whole share of the gap that is left, as published)"""
    rows = []
    rate = per_minute(share)
    rng = np.random.default_rng(seed)
    for name in names:
        T = load(kind, name)
        speed = {t.key: t.x for t in load("rate", name)} if kind == "depth" else {}
        group = {}
        for t in T:
            group.setdefault((t.site, t.rec), []).append(t)
        for (site, _), G in group.items():
            for t in G:
                C = [c for c in G if c is not t and abs(wrap(c.mid - t.mid)) >= APART]
                if not C:
                    continue
                see, aim, mine = [], [], fill(t.x)
                bt = fill(t.bearing)
                for c in C:
                    past = np.array([mean(c.x[max(m - 2, 0):m]) if m else np.nan for m in range(MINUTES)])
                    line = fill(c.x)
                    if kind == "side":
                        bp = np.array([mean(c.bearing[max(m - 2, 0):m]) if m else np.nan for m in range(MINUTES)])
                        bn = np.array([mean(t.bearing[m + 1:m + 3]) if m + 1 < MINUTES else np.nan for m in range(MINUTES)])
                        past = past * np.cos(np.radians(bp - bn))
                        line = line * np.cos(np.radians(fill(c.bearing) - bt))
                    see.append(past), aim.append(line)
                if how == "stranger":
                    far = [c for c in T if c.site == site and abs(c.hour - t.hour) >= 72]
                    aim = [fill(far[rng.integers(len(far))].x) if far else a * np.nan for a in aim]
                worlds = []
                for s, a in zip(see, aim):
                    u = np.zeros(MINUTES)
                    if how in ("steady", "stranger"):
                        u = follow(mine, a, rate)
                    elif how in ("held", "full"):
                        u = follow(mine, hold(a), rate)
                    elif how == "head":
                        u = follow(mine, a, rate, 10)
                    elif how == "mutual":
                        u, v = both_follow(mine, a, rate)
                        s = s + np.array([mean(v[max(m - 2, 0):m]) if m else np.nan for m in range(MINUTES)])
                    worlds.append((t.x + u, s, speed.get(t.key, np.full(MINUTES, np.nan)) + np.gradient(u) / 60))
                for m in range(1, MINUTES - 1):
                    if not (np.isfinite(t.x[max(m - 2, 0):m]).any() and np.isfinite(t.x[m + 1:m + 3]).any()):
                        continue
                    J = [n for n, s in enumerate(see) if np.isfinite(s[m])]
                    for n in J:
                        x, s, v = worlds[n]
                        own, y = mean(x[max(m - 2, 0):m]), mean(x[m + 1:m + 3])
                        if how == "published":
                            y = y + share * (s[m] - own)
                        before, after = own - mean(t.x[max(m - 2, 0):m]), y - mean(t.x[m + 1:m + 3])
                        if how == "full":
                            y = mean(t.x[m + 1:m + 3]) + before + share * (s[m] - own)
                            after = before + share * (s[m] - own)
                        rows.append((t.rec, t.day, f"{name} {int(t.hour // 168)}", 1 / len(J), y, s[m], own, mean(v[max(m - 2, 0):m]), own + t.base, after - before))
    c = dict(zip(("rec", "day", "week", "share", "y", "other", "own", "speed", "deep", "closed"), map(np.array, zip(*rows))))
    k = np.isfinite(c["y"] + c["other"] + c["own"])
    return {a: v[k] for a, v in c.items()}


def weight(c, how="rec"):
    g = np.unique(c[how], return_inverse=True)[1]
    return c["share"] / np.bincount(g, c["share"])[g]


def solve(c, X, ridge=0.0):
    w = weight(c)[:, None]
    return np.linalg.solve((X * w).T @ X + ridge * np.eye(X.shape[1]), (X * w).T @ c["y"])


def forecasts(c):
    return c["own"][:, None], np.stack([c["own"], c["other"]], 1)


def weeks_out(c):
    """own, and own with the companion: each week with the strengths of all other weeks"""
    out = [np.zeros(len(c["y"])) for _ in range(2)]
    for u in np.unique(c["week"]):
        k = c["week"] == u
        rest = {a: v[~k] for a, v in c.items()}
        for o, X, R in zip(out, forecasts(c), forecasts(rest)):
            o[k] = X[k] @ solve(rest, R)
    return out


def adds(c, guess, how="rec", draws=False):
    """percent of the squared error that the companion takes away beside the own past, and 95% from whole days"""
    w, g = weight(c, how), np.unique(c["day"], return_inverse=True)[1]
    d = np.bincount(g, w * ((c["y"] - guess[0]) ** 2 - (c["y"] - guess[1]) ** 2))
    n = np.bincount(g, w * c["y"] ** 2)
    r = np.random.default_rng(0).integers(len(n), size=(REPS, len(n)))
    v = 100 * d[r].sum(1) / n[r].sum(1)
    out = 100 * d.sum() / n.sum(), *np.percentile(v, [2.5, 97.5])
    return (out, v) if draws else out


def with_speed(c):
    """the forecast of ../forecast/depth.py: own depth and speed up or down, bent, without and with the companion"""
    r, z = c["speed"], c["deep"] / 500
    X = np.stack([np.ones(len(r)), c["own"], r, z, np.minimum(z, .6), z ** 2, r * z], 1)
    return X, np.c_[X, c["other"]]


def speed_weeks_out(c):
    """as weeks_out, with the own speed. Rows without a speed are left out"""
    k = np.isfinite(c["speed"])
    c = {a: v[k] for a, v in c.items()}
    out = [np.zeros(len(c["y"])) for _ in range(2)]
    for u in np.unique(c["week"]):
        q = c["week"] == u
        rest = {a: v[~q] for a, v in c.items()}
        for o, X, R in zip(out, with_speed(c), with_speed(rest)):
            o[q] = X[q] @ solve(rest, R, 1e-9)
    return c, out


def from_dev(kind, share, how):
    """strengths from the development seasons, error in the test seasons, both with the same kind of whale"""
    a, b = pairs(kind, DEV.get(kind, ("2018-2019",)), share, how), pairs(kind, TEST.get(kind, ("2017-2018", "2019-2020")), share, how)
    return b, [X @ solve(a, R) for X, R in zip(forecasts(b), forecasts(a))]


def say(label, v, rows, digits=1):
    print(f"  {label:52s} {v[0]:+5.{digits}f}% ({v[1]:+.{digits}f} to {v[2]:+.{digits}f})  {rows}", flush=True)


def grade(v, limit):
    return "LOST" if v[0] <= limit else "HELD BY THE LETTER" if v[1] <= limit else "HELD FIRMLY"


if __name__ == "__main__":
    what = sys.argv[1]
    for kind in KINDS:
        dev = DEV.get(kind, ("2018-2019",))
        print(f"{kind.upper()}: in the test seasons the companion added at most {FOUND[kind]}%")
        if what == "check":
            for share in (0, .1, .2):
                c = pairs(kind, dev, share, "published")
                say(f"published way, {share:.0%}", adds(c, weeks_out(c)), len(c["y"]))
            c = pairs(kind, dev, 0, "steady")
            say("steady, 0%", adds(c, weeks_out(c)), len(c["y"]))
            c, g = from_dev(kind, 0, "recorded")
            say("test seasons, as recorded", adds(c, g), len(c["y"]))
            if kind == "depth":
                a = pairs(kind, ("2018-2019",))
                q = np.isfinite(a["speed"])
                a = {n: v[q] for n, v in a.items()}
                say("test seasons, beside the own speed", adds(c, [X @ solve(a, R, 1e-9) for X, R in zip(with_speed(c), with_speed(a))]), len(c["y"]), 3)
        elif what == "score":
            for share in (.1, .2):
                for how in ("published", "steady"):
                    c = pairs(kind, dev, share, how)
                    v = adds(c, weeks_out(c))
                    say(f"{how}, {share:.0%}: {grade(v, FOUND[kind])}", v, len(c["y"]))
                    if kind == "depth":
                        c, g = speed_weeks_out(c)
                        v = adds(c, g)
                        say(f"{how}, {share:.0%}, beside the own speed: {'below' if v[0] <= 5 else 'above'} a twentieth", v, len(c["y"]), 3)
        else:
            real = from_dev(kind, 0, "recorded")
            _, drawn = adds(*real, draws=True)
            for share in (.05, .1, .2, .3, .4, .5, .6, .8):
                c = pairs(kind, dev, share, "steady")
                v = adds(c, weeks_out(c))
                say(f"steady, {share:.0%}: {grade(v, FOUND[kind])}", v, len(c["y"]))
            for how in ("head", "mutual", "stranger"):
                c = pairs(kind, dev, .2, how)
                v = adds(c, weeks_out(c))
                say(f"{how}, 20%: {grade(v, FOUND[kind])}", v, len(c["y"]))
            c = pairs(kind, dev, .2, "steady")
            say("steady, 20%, every day alike", adds(c, weeks_out(c), "day"), len(c["y"]))
            for share in (.1, .2):
                c, g = from_dev(kind, share, "steady")
                v, d = adds(c, g, draws=True)
                say(f"had the test whales followed, {share:.0%}", v, len(c["y"]))
                q = np.percentile(d - drawn, [2.5, 97.5])
                print(f"    less what was found, same days drawn: {v[0] - adds(*real)[0]:+.1f} ({q[0]:+.1f} to {q[1]:+.1f})")
