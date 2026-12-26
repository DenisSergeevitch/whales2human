"""A whale of known pace in the place of each published whale off Virginia to Florida: is it heard, and with which pace? See plan.md.

    python3 coast.py WORK OUT.csv.gz [--rounds 2] [--link -0.026]     link: change of the planted interval for each doubling of company

WORK: folder with one folder for each recorder (names below), each with clicks/ and far.pkl of ../../adeon/scan.py and far.py. Not published, about 2 GB.
The planted whales come from whales that were alone in their recording, stretched by a few percent to a pace that is drawn without regard to company."""
import argparse
import csv
import gzip
import pickle
import sys
import warnings
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "adeon"), str(HERE.parent)]
import lander  # noqa: E402
from far import CLICKS, HALF, KHZ, LENGTH, LINK, STEADY, STEP, WINDOW, steady, turn  # noqa: E402
from neighbours import copy_share  # noqa: E402
from pace import LEAST, pace  # noqa: E402

REGION, EVEN, NEAREST, MASK = "Off Virginia to Florida", 0.10, 15, 0.010
PLACES = ("anywhere", "beside", "on top")                   # in its place in time, and in angle: at random, 10 degrees (sd) from another whale of the recording, 2 degrees


def find(t, az, seconds):
    """far.tracks for clicks whose direction is known"""
    if len(t) < 40:
        return []
    grid, seen = np.arange(-180, 180, 1.0), []
    for a in np.arange(0, seconds - WINDOW + 1, STEP):
        m = (t >= a) & (t < a + WINDOW)
        if m.sum() < CLICKS:
            continue
        x, tt = az[m], t[m]
        count = (abs(turn(x[:, None] - grid)) < HALF).sum(0)
        while count.max() >= CLICKS:
            g = grid[count.argmax()]
            k = abs(turn(x - g)) < HALF
            if steady(tt[k]) >= STEADY:
                seen.append((a + WINDOW / 2, g + np.median(turn(x[k] - g))))
            count[abs(turn(grid - g)) < 2 * HALF] = 0
    out = []
    for s, b in seen:
        for w in out:
            if 0 < s - w[-1][0] <= 2 * STEP and abs(turn(b - w[-1][1])) < LINK:
                w.append((s, w[-1][1] + float(turn(b - w[-1][1]))))
                break
        else:
            out.append([(s, b)])
    return [np.array(w) for w in out if len(w) >= LENGTH]


def beam(t, az, w, half=HALF):
    k = (t >= w[0, 0] - 30) & (t <= w[-1, 0] + 30)
    k[k] = abs(turn(az[k] - np.interp(t[k], w[:, 0], w[:, 1]))) < half
    return k


def uneven(x, m):
    """how much one interval differs from the next (median), as in ../atlantic-even.csv.gz"""
    i = np.diff(x)
    ok = (i > 0.7 * m) & (i < 1.3 * m)
    j = ok[1:] & ok[:-1]
    return float(np.median(abs(np.diff(i))[j]) / m) if j.sum() >= 10 else np.nan


def accept(t, az, whales):
    """the rule of pace.one: number, middle interval and unevenness of the tracks that count as whales"""
    kept, out, trains = [], [], []
    for n, w in enumerate(whales):
        x = np.sort(t[beam(t, az, w)])
        trains.append((x[np.r_[True, np.diff(x) > 0.12]] if len(x) else x, n))
    for x, n in sorted(trains, key=lambda v: -len(v[0])):
        i = pace(x)[0] if len(x) > 3 else []
        if len(i) < LEAST or any(max(copy_share(x, y), copy_share(y, x)) >= 0.25 for y in kept if y[0] < x[-1] and x[0] < y[-1]):
            continue
        kept.append(x)
        out.append((n, float(np.median(i)), uneven(x, float(np.median(i)))))
    return out


def read(path, cal):
    with np.load(path) as z:
        d, seconds = z["d"], max(len(z["noise"]), 300)
    d, u = lander.directions(d, cal, 11.8)
    m = d[:, 8] < KHZ
    d, u = d[m], u[m]
    o = np.argsort(d[:, 0], kind="stable")
    return d[o, 0].astype(float), lander.azel(u, cal["up"])[0][o], d[o, 1].astype(float), seconds


def first(a):
    """the published whales of one recording, and its clicks as a donor if there is only one, with even clicks"""
    path, cal, whales = a
    t, az, s, seconds = read(path, cal)
    got = accept(t, az, whales)
    donor = None
    if len(got) == 1 and got[0][2] < EVEN:
        w = whales[got[0][0]]
        k = beam(t, az, w)
        if np.ptp(t[k]) > 120:
            donor = t[k], turn(az[k] - w[:, 1].mean()), s[k], got[0][1]
    return got, donor


def made(rng, donor, interval, a, b):
    """clicks of a lone whale from a to b seconds, stretched to an interval, from a random moment on, repeated if it is too short"""
    t, off, s, own = donor
    x = (t - t[0]) * interval / own
    length = x[-1] + interval
    start, out = rng.uniform(0, length), []
    for k in range(int((b - a) / length) + 2):
        y = a + x + k * length - start
        m = (y >= a) & (y < b)
        out.append(np.c_[y[m], off[m], s[m]])
    return np.concatenate(out)


def louder(t, s):
    """of two clicks within 10 ms the louder one is heard. t in order"""
    keep = np.ones(len(t), bool)
    for i in np.flatnonzero(np.diff(t) < MASK):
        if keep[i] and keep[i + 1]:
            keep[i if s[i] < s[i + 1] else i + 1] = False
    return keep


def plant(a):
    path, cal, whales, got, jobs = a
    t, az, s, seconds = read(path, cal)
    out = []
    for me, place, seed, log, donor in jobs:
        rng, w = np.random.default_rng(seed), whales[got[me][0]]
        others = [whales[n] for k, (n, _, _) in enumerate(got) if k != me]
        free = ~beam(t, az, w, HALF + 1)                                       # the published whale is taken out
        at = rng.uniform(-180, 180)
        if others and place != "anywhere":
            at = others[rng.integers(len(others))][:, 1].mean() + rng.normal(0, 10 if place == "beside" else 2)
        x = made(rng, donor, np.exp(log), max(w[0, 0] - 30, 0), min(w[-1, 0] + 30, seconds))
        T, A, L = np.r_[t[free], x[:, 0]], np.r_[az[free], turn(x[:, 1] + at)], np.r_[s[free], x[:, 2]]
        mine = np.arange(len(T)) >= free.sum()
        o = np.argsort(T, kind="stable")
        T, A, L, mine = T[o], A[o], L[o], mine[o]
        k = louder(T, L)
        T, A, mine = T[k], A[k], mine[k]
        W = find(T, A, seconds)
        best = (0.5, np.nan, np.nan)                                            # it is heard if at least half of the clicks of a whale are its own
        for n, interval, u in accept(T, A, W):
            share = mine[beam(T, A, W[n])].mean()
            if share >= best[0]:
                best = share, interval, u
        out.append((me, place, log, best[1], best[2]))
    return path.stem, out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("work", type=Path), p.add_argument("out"), p.add_argument("--rounds", type=int, default=2), p.add_argument("--jobs", type=int, default=4), p.add_argument("--few", type=int), p.add_argument("--link", type=float, default=0.0)
    a = p.parse_args()
    rows, even = defaultdict(list), {}
    for r, e in zip(csv.DictReader(gzip.open(HERE.parent / "atlantic.csv.gz", "rt")), csv.DictReader(gzip.open(HERE.parent / "atlantic-even.csv.gz", "rt"))):
        if r["region"] == REGION:
            rows[r["recorder"], r["recording"]].append(r["interval"])
            even[r["recorder"], r["recording"], r["interval"]] = float(e["unevenness"] or "nan")
    where = {}
    for q in sorted(a.work.glob("*/far.pkl")):
        f = pickle.load(open(q, "rb"))
        for (name, day), w in f["found"][0].items():
            u = day[:3] + name.split(".")[0]
            if (u, name) in rows:
                where[u, name] = q.parent / "clicks" / f"{name}.npz", f["cal"], w
    keys = sorted(rows)
    assert set(keys) == set(where), "click tables are missing"
    rng = np.random.default_rng(0)
    with Pool(a.jobs) as pool:
        heard = dict(zip(keys, pool.map(first, [where[k] for k in keys], chunksize=8)))
        for k in keys:
            assert sorted(f"{x[1]:.4f}" for x in heard[k][0]) == sorted(f"{float(v):.4f}" for v in rows[k]), k
        donors = [d for _, d in heard.values() if d]
        own = np.log([d[3] for d in donors])
        logs = {u: np.log([x[1] for k in keys if k[0] == u for x in heard[k][0] if x[2] < EVEN]) for u in {k[0] for k in keys}}
        spread = np.concatenate([v - v.mean() for v in logs.values() if len(v) >= 100])
        paces = {u: v if len(v) >= 100 else v.mean() + spread for u, v in logs.items()}
        print(f"{len(keys)} recordings, {sum(map(len, rows.values()))} whales as published, {len(donors)} lone whales to plant", flush=True)
        todo = []
        for k in keys[:: len(keys) // a.few if a.few else 1]:
            J = []
            for _ in range(a.rounds):
                for me in range(len(heard[k][0])):
                    log = float(rng.choice(paces[k[0]]))                        # one pace and one donor for the three places
                    log += a.link * np.log2(1 + sum(x[2] < EVEN for j, x in enumerate(heard[k][0]) if j != me))
                    donor = donors[np.argsort(abs(own - log))[rng.integers(NEAREST)]]
                    J += [(me, place, int(rng.integers(2 ** 31)), log, donor) for place in PLACES]
            todo.append((*where[k], heard[k][0], J))
        with gzip.GzipFile(a.out, "wb", mtime=0) as z:
            z.write(b"recorder,recording,others,others_even,even,place,planted,heard,unevenness\n")
            for (u, name), (stem, out) in zip([k for k in keys[:: len(keys) // a.few if a.few else 1]], pool.imap(plant, todo, chunksize=2)):
                assert name == stem
                got = heard[u, name][0]
                for me, place, log, interval, un in out:
                    c = sum(x[2] < EVEN for j, x in enumerate(got) if j != me)
                    z.write(f"{u},{name},{len(got) - 1},{c},{int(got[me][2] < EVEN)},{place},{np.exp(log):.4f},{'' if np.isnan(interval) else f'{interval:.4f}'},{'' if np.isnan(un) else f'{un:.4f}'}\n".encode())


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    main()
