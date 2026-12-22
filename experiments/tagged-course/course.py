"""Do two tagged whales that hunt at the same time swim the same way?

    python3 course.py clocks DATA    difference of the clocks of two tags from calls that both recorded
    python3 course.py blind DATA     only whales of different dates: chance level and what the test can find
    python3 course.py score DATA     the planned score

DATA holds the 27 prh files of S06 (Jacobs et al., Mendeley Data msvscjgtfp, version 2) and the S19A table as s19a.csv."""
import csv
import datetime as dt
import sys
from itertools import combinations, permutations
from pathlib import Path

import numpy as np
import scipy.io

HERE = Path(__file__).parent
STEP, DEEP, NEED = 60, 100, 30
TAGS = {"sw14_106a": "FRUIT", "sw14_106b": "SOURSOP", "sw14_114a": "SOPH", "sw14_114b": "JOCASTA", "sw14_119a": "SALLY", "sw14_119b": "TBB",
        "sw15_078a": "FORK", "sw15_078b": "NALGENE", "sw15_078c": "TWEAK", "sw15_090a": "PINCHY", "sw15_090b": "FORK",
        "sw15_091a": "TBB", "sw15_091b": "SAM", "sw15_100a": "LAIUS", "sw15_100b": "SOPH"}


def table(folder):
    """tag -> (time the tag went on, its calls as (seconds, click count, intervals))"""
    on, calls = {}, {}
    for r in csv.DictReader(open(Path(folder) / "s19a.csv", encoding="utf-8")):
        tag = {x[:2] + x[5:]: x for x in TAGS}.get(r["Tag"])
        if tag:
            on[tag] = (dt.datetime.strptime(r["TagOnTime"], "%H:%M:%S") - dt.datetime(1900, 1, 1)).total_seconds()
            n = int(float(r["nClicks"]))
            calls.setdefault(tag, []).append((float(r["TsTo"]), n, [float(r[f"ICI{k}"]) for k in range(1, n)] if n <= 41 else []))
    return on, calls


# Seconds from the start of the first tag of a date, from calls that both tags recorded (`clocks`). sw15_078b goes through 078c.
CLOCK = {"sw14_119a": 0, "sw14_119b": 1870.2, "sw15_078a": 0, "sw15_078b": 2466.9 - 1242.6, "sw15_078c": 2466.9,
         "sw15_090a": 0, "sw15_090b": 1449.8, "sw15_091a": 0, "sw15_091b": 2000.2}


def pairs(known=True):
    """Pairs of one date whose clocks are tied by shared calls, or the others"""
    return [(a, b) for a, b in combinations(TAGS, 2) if a[:8] == b[:8] and (a in CLOCK) == known]


def clocks(folder):
    on, calls = table(folder)
    for a, b in pairs() + pairs(False):
        nominal = on[b] - on[a]
        d = []
        for s, n, x in calls[a]:
            for t, m, y in calls[b]:
                if n == m and n >= 4 and max(abs(np.subtract(x, y))) < 0.002:
                    d.append(s - t)
        d = np.array(d)
        near = d[abs(d - nominal) < 4000]
        best = max(((abs(near - v) < 1).sum(), v) for v in near) if len(near) else (0, np.nan)
        print(f"{a} {b}  attachment times {nominal:8.0f} s   shared calls {best[1]:9.1f} s, {best[0]} of {len(d)} matches agree")


def motion(folder):
    """tag -> name, date, start (s of day), and per second: depth, x, y of cos(pitch) (cos heading, sin heading)"""
    on, _ = table(folder)
    out = {}
    for tag, name in TAGS.items():
        d = scipy.io.loadmat(Path(folder) / f"{tag}prh10.mat", variable_names=["p", "fs", "head", "pitch"])
        assert d["fs"].item() == 10
        n = len(d["p"]) // 10 * 10
        p, h, q = (d[k].ravel()[:n].reshape(-1, 10) for k in ("p", "head", "pitch"))
        out[tag] = dict(name=name, date=tag[:8], start=CLOCK.get(tag, on[tag]), depth=p.mean(1), v=np.c_[(np.cos(q) * np.cos(h)).mean(1), (np.cos(q) * np.sin(h)).mean(1)])
    return {k: w for k, w in out.items() if w["depth"].max() >= 300}


def windows(w, offset=0.0):
    """Means over 60 s from `offset` seconds after the tag went on: vector (n, 2), nan where the whale is above 100 m at any second"""
    k = int(round(offset))
    n = (len(w["depth"]) - k) // STEP
    d = w["depth"][k:k + n * STEP].reshape(n, STEP)
    v = w["v"][k:k + n * STEP].reshape(n, STEP, 2).mean(1)
    v[(d.min(1) <= DEEP) | ~np.isfinite(v).all(1)] = np.nan
    return v


def aligned(a, b, shift=None):
    """Windows of both whales on one clock. shift in minutes replaces the true difference of the clocks."""
    late = b["start"] - a["start"] if shift is None else shift * STEP
    x, y = (windows(a, max(late, 0)), windows(b, max(-late, 0)))
    n = min(len(x), len(y))
    return x[:n], y[:n]


def score(x, y):
    m = np.isfinite(x[:, 0]) & np.isfinite(y[:, 0])
    if m.sum() < NEED:
        return np.nan, m.sum()
    x, y = x[m], y[m]
    return (x * y).sum() / (np.hypot(*x.T) * np.hypot(*y.T)).sum(), m.sum()


def strangers(whales):
    """Pairs of different whales of different dates"""
    return [(a, b) for a, b in combinations(whales, 2) if whales[a]["date"] != whales[b]["date"] and whales[a]["name"] != whales[b]["name"]]


def shifts(a, b):
    """Every whole-minute shift that leaves at least NEED minutes of overlap"""
    n, m = len(a["depth"]) // STEP, len(b["depth"]) // STEP
    return range(-(m - NEED), n - NEED + 1)


def chance(whales, make=score):
    """For every pair of strangers the values of `make` at all shifts"""
    out = []
    for a, b in strangers(whales):
        r = [make(*aligned(whales[a], whales[b], s))[0] for s in shifts(whales[a], whales[b])]
        r = np.array(r)[np.isfinite(r)]
        if len(r):
            out.append(r)
    return out


def draws(pool, groups, rng, n=10000):
    """Average over dates of random strangers, with as many pairs on each date as in the real data"""
    one = lambda: (lambda r: r[rng.integers(len(r))])(pool[rng.integers(len(pool))])
    return np.array([np.mean([np.mean([one() for _ in range(k)]) for k in groups]) for _ in range(n)])


# ------------------------------------------------------------------ next two minutes
def cases(x, y, both=True):
    """y two minutes ahead: own last window, own four before, companion's last four, next two. One case every two minutes."""
    out = []
    for p, q in ((x, y), (y, x)) if both else ((x, y),):
        for t in range(5, len(q) - 1, 2):
            own, near, new = q[t - 5:t], p[t - 4:t], q[t:t + 2]
            if np.isfinite(own).all() and np.isfinite(near).all() and np.isfinite(new).all():
                out.append(np.r_[own[-1], own[:4].mean(0), near.mean(0), new.mean(0)])
    return np.array(out).reshape(-1, 8)


def partial(c, extra=None):
    """Partial correlation of the companion with the next two minutes, both axes together"""
    f = lambda k: c[:, k:k + 2].ravel()
    x = np.c_[f(0), f(2)] if extra is None else np.c_[f(0), f(2), extra.ravel()]
    rest = lambda y: y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
    a, b = rest(f(4)), rest(f(6))
    return (a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())


# ------------------------------------------------------------------ what the test can find
def slow(v, half=10):
    """Direction (radians) of the running mean over 21 minutes"""
    z = np.where(np.isfinite(v[:, 0]), v[:, 0] + 1j * v[:, 1], 0)
    return np.angle(np.convolve(z, np.ones(2 * half + 1), "same"))


def share(x, y, kappa, rng, block=50):
    """Give y the slow course of x plus an offset that is new every 50 minutes"""
    off = np.repeat(rng.vonmises(0, kappa, len(x) // block + 1), block)[:len(x)]
    turn = slow(x) + off - slow(y)
    c, s = np.cos(turn), np.sin(turn)
    return x, np.c_[c * y[:, 0] - s * y[:, 1], s * y[:, 0] + c * y[:, 1]]


def blind(folder):
    whales, rng = motion(folder), np.random.default_rng(1)
    for k, w in whales.items():
        v = windows(w)
        print(f"  {k} {w['name']:8s} {np.isfinite(v[:, 0]).sum():4d} minutes below 100 m, mean length {np.nanmean(np.hypot(*v.T)):.2f}")
    groups = [sum(a[:8] == d for a, b in pairs()) for d in sorted({a[:8] for a, _ in pairs()})]
    pool = chance(whales)
    null = draws(pool, groups, rng)
    limit = max(np.quantile(null, 0.95), null.mean() + 0.15)
    every = np.concatenate(pool)
    print(f"{len(pool)} pairs of strangers, {len(every)} pair-shifts: score {every.mean():+.3f}, sd {every.std():.3f}")
    print(f"average of {len(groups)} dates by chance {null.mean():+.3f}, 95% below {np.quantile(null, 0.95):+.3f}. Needed to hold: {limit:+.3f}")
    ps = strangers(whales)
    for kappa in (0.3, 0.6, 0.9, 1.2, 1.6, 2.2, 3.5):
        got = []
        for _ in range(400):
            day = []
            for k in groups:
                r = []
                while len(r) < k:
                    a, b = ps[rng.integers(len(ps))]
                    s = shifts(whales[a], whales[b])
                    v = score(*share(*aligned(whales[a], whales[b], s[rng.integers(len(s))]), kappa, rng))[0]
                    if np.isfinite(v):
                        r.append(v)
                day.append(np.mean(r))
            got.append(np.mean(day))
        got = np.array(got)
        print(f"  planted common course: score {got.mean():+.2f} on average, held in {np.mean(got > limit):.0%} of 400 runs")


# ------------------------------------------------------------------ the score
def older(q, x):
    """Own mean course from 4 to 90 minutes before each case of `cases(..., both=False)`; zero if the whale was not below 100 m then"""
    out = []
    for t in range(5, len(q) - 1, 2):
        if np.isfinite(q[t - 5:t + 2]).all() and np.isfinite(x[t - 4:t]).all():
            past = q[max(0, t - 90):t - 4]
            past = past[np.isfinite(past[:, 0])]
            out.append(past.mean(0) if len(past) else np.zeros(2))
    return np.array(out).reshape(-1, 2)


def centred(v):
    """Leave only the changes of course within a dive (a run of minutes below 100 m)"""
    v = v.copy()
    good = np.isfinite(v[:, 0])
    run = np.cumsum(np.r_[True, good[1:] != good[:-1]])
    for r in np.unique(run[good]):
        v[(run == r) & good] -= v[(run == r) & good].mean(0)
    return v


def both_ways(sets):
    """Cases and older own course over a list of (x, y)"""
    c = [np.r_[cases(x, y, False), cases(y, x, False)] for x, y in sets]
    o = [np.r_[older(y, x), older(x, y)] for x, y in sets]
    return np.concatenate(c), np.concatenate(o)


def final(folder, n=10000):
    whales, rng = motion(folder), np.random.default_rng(1)
    dates = sorted({a[:8] for a, _ in pairs()})
    groups = [sum(a[:8] == d for a, _ in pairs()) for d in dates]
    print("1. shared course")
    real = {}
    with open(HERE / "pairs.csv", "w") as f:
        f.write("tag_a,tag_b,clock,seconds_between_starts,minutes,score,score_within_dives\n")
        for known in (True, False):
            for a, b in pairs(known):
                x, y = aligned(whales[a], whales[b])
                (c, m), (t, _) = score(x, y), score(centred(x), centred(y))
                late = whales[b]["start"] - whales[a]["start"]
                f.write(f"{a},{b},{'shared calls' if known else 'attachment time only'},{late:.1f},{m},{c:.4f},{t:.4f}\n")
                extra = "" if known else "  an hour off: " + " ".join(f"{score(*aligned(whales[a], whales[b], (late + h) / STEP))[0]:+.2f}" for h in (-3600, 3600))
                print(f"  {a} {b} {whales[a]['name']:8s}{whales[b]['name']:8s} {m:4d} minutes  score {c:+.3f}   within dives {t:+.3f}{extra}")
                if known:
                    real.setdefault(a[:8], []).append((c, t))
    day = np.array([np.nanmean(real[d], 0) for d in dates])
    pool = chance(whales)
    null = draws(pool, groups, rng, n)
    limit = max(np.quantile(null, 0.95), null.mean() + 0.15)
    boot = day[rng.integers(len(day), size=(n, len(day))), 0].mean(1)
    print(f"  average of {len(dates)} dates {day[:, 0].mean():+.3f} (dates resampled {np.quantile(boot, .025):+.3f} to {np.quantile(boot, .975):+.3f}). "
          f"Strangers {null.mean():+.3f}, 95% below {np.quantile(null, .95):+.3f}, p {np.mean(null >= day[:, 0].mean()):.4f}. Needed {limit:+.3f}")
    turn = draws(chance(whales, lambda x, y: score(centred(x), centred(y))), groups, rng, n)
    same = [score(*aligned(whales[a], whales[b], 0))[0] for a, b in strangers(whales)]
    print(f"  strangers at the same time after tagging {np.nanmean(same):+.3f}, {np.isfinite(same).sum()} pairs")
    print(f"3. course changes within dives {day[:, 1].mean():+.3f}. Strangers {turn.mean():+.3f}, 95% below {np.quantile(turn, .95):+.3f}, p {np.mean(turn >= day[:, 1].mean()):.4f}")

    print("2. next two minutes, partial correlation")
    c, o = both_ways([aligned(whales[a], whales[b]) for a, b in pairs()])
    r, r_old = partial(c), partial(c, o)
    ps, fake, fake_old = strangers(whales), [], []
    for _ in range(1000):
        sets = []
        while len(sets) < len(pairs()):
            a, b = ps[rng.integers(len(ps))]
            s = shifts(whales[a], whales[b])
            xy = aligned(whales[a], whales[b], s[rng.integers(len(s))])
            if np.isfinite(score(*xy)[0]):
                sets.append(xy)
        cc, oo = both_ways(sets)
        fake.append(partial(cc))
        fake_old.append(partial(cc, oo))
    for label, v, z in (("given own last five minutes", r, fake), ("given also own older course", r_old, fake_old)):
        print(f"  {label}: {v:+.3f} on {len(c)} forecasts. Strangers {np.mean(z):+.3f}, 95% below {np.quantile(z, .95):+.3f}, p {np.mean(np.array(z) >= v):.3f}")


def main():
    {"clocks": clocks, "blind": blind, "score": final}[sys.argv[1]](sys.argv[2])


if __name__ == "__main__":
    main()
