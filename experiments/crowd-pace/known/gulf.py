"""A whale of known pace in the place of each published whale of the Gulf of Mexico: is it heard, and with which pace? See plan.md.

    python3 gulf.py CLICKS OUT.csv.gz [--rounds 8] [--link -0.023]     link: change of the planted interval for each doubling of company

CLICKS: folder with rest2018, canyon2019 and slope2019, the click tables of ../../gulf-pace/scan.py. Not published, about 1 GB."""
import argparse
import csv
import gzip
import sys
import warnings
from collections import defaultdict
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GULF = HERE.parents[1] / "gulf-pace"
sys.path[:0] = [str(HERE.parent), str(GULF)]
import dolphins  # noqa: E402
import tracks  # noqa: E402
from crowd import GULF as DATA, NEAR, NEW  # noqa: E402
from pace import Gulf  # noqa: E402
from tracks import HALF  # noqa: E402

EVEN, NEAREST, MASK, ROOM = 0.10, 15, 0.010, 900.0          # ROOM: s of the recording before and after the whale that the program sees
PLACES = {"anywhere": 0.0, "beside": 0.04, "on top": 0.008}     # sine, sd of the distance to another whale heard at the same time


def begin(name):
    return datetime.strptime(name, "%Y_%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp()


def read(path):
    z = np.load(path)
    d, t = z["d"], z["t"]
    m = d[:, 11] > d[:, 13]
    return t[m], tracks.sine(d[m]), d[m, 7].astype(float), int(z["seconds"])


def beam(t, s, w, half=HALF, more=30):
    return (abs(s - np.interp(t, w[:, 0], w[:, 1])) < half) & (t >= w[0, 0] - more) & (t <= w[-1, 0] + more)


def uneven(t, s, w):
    """as in dolphins.steps"""
    m = np.median(w[:, 3])
    i = np.diff(t[(t >= w[0, 0]) & (t <= w[-1, 0]) & (abs(s - np.median(w[:, 1])) < HALF)])
    ok = (i > 0.7 * m) & (i < 1.3 * m)
    j = ok[1:] & ok[:-1]
    return float(np.median(abs(np.diff(i))[j]) / m) if j.sum() >= 10 else np.nan


def follow(path):
    t, s, level, seconds = read(path)
    return tracks.link(tracks.beams(t, s, seconds))


def donor(a):
    path, w = a
    t, s, level, _ = read(path)
    k = beam(t, s, w)
    return t[k], s[k] - np.interp(t[k], w[:, 0], w[:, 1]), level[k], float(np.median(w[:, 3]))


def made(rng, d, interval, a, b):
    """clicks of a lone whale from a to b seconds, stretched to an interval, from a random moment on, repeated if it is too short"""
    t, off, level, own = d
    x = (t - t[0]) * interval / own
    length = x[-1] + interval
    start, out = rng.uniform(0, length), []
    for k in range(int((b - a) / length) + 2):
        y = a + x + k * length - start
        m = (y >= a) & (y < b)
        out.append(np.c_[y[m], off[m], level[m]])
    return np.concatenate(out)


def louder(t, level):
    keep = np.ones(len(t), bool)
    for i in np.flatnonzero(np.diff(t) < MASK):
        if keep[i] and keep[i + 1]:
            keep[i if level[i] < level[i + 1] else i + 1] = False
    return keep


def plant(a):
    path, W, jobs = a
    t, s, level, seconds = read(path)
    out = []
    for me, row, place, seed, log, d in jobs:
        rng, w = np.random.default_rng(seed), W[me]
        lo, hi = max(w[0, 0] - ROOM, 0), min(w[-1, 0] + ROOM, seconds)
        near = (t >= lo) & (t < hi) & ~beam(t, s, w, 1.5 * HALF)                # the published whale is taken out
        others = [v for k, v in enumerate(W) if k != me and v[0, 0] < w[-1, 0] and v[-1, 0] > w[0, 0]]
        at = rng.uniform(-0.65, 0.65)
        if others and PLACES[place]:
            v = others[rng.integers(len(others))]
            at = np.clip(np.interp(np.clip(w[:, 0].mean(), v[0, 0], v[-1, 0]), v[:, 0], v[:, 1]) + rng.normal(0, PLACES[place]), -0.68, 0.68)
        x = made(rng, d, np.exp(log), max(w[0, 0] - 30, 0), min(w[-1, 0] + 30, seconds))
        T, A, L = np.r_[t[near], x[:, 0]], np.r_[s[near], x[:, 1] + at], np.r_[level[near], x[:, 2]]
        mine = np.arange(len(T)) >= near.sum()
        o = np.argsort(T, kind="stable")
        T, A, L, mine = T[o], A[o], L[o], mine[o]
        k = louder(T, L)
        T, A, mine = T[k] - lo, A[k], mine[k]
        best = (0.5, np.nan, np.nan)                                             # it is heard if at least half of the clicks of a whale are its own
        for v in tracks.link(tracks.beams(T, A, int(hi - lo))):
            p = v[v[:, 3] > 0.2, 3]
            k = beam(T, A, v)
            if len(p) >= 8 and k.any() and mine[k].mean() >= best[0]:
                best = mine[k].mean(), float(np.median(p)), uneven(T, A, v)
        out.append((row, place, log, best[1], best[2]))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("clicks", type=Path), p.add_argument("out"), p.add_argument("--rounds", type=int, default=8), p.add_argument("--jobs", type=int, default=4), p.add_argument("--few", type=int), p.add_argument("--link", type=float, default=0.0)
    a = p.parse_args()
    G, E = Gulf(DATA, NEW), dolphins.Even(DATA, NEW)
    rows = [(s, r) for s in NEW for r in csv.DictReader(open(f"{DATA}/whales-{s}.csv"))]
    assert len(rows) == len(G.good)
    company = lambda good, i: int((good & (G.site == G.site[i]) & (G.first < G.last[i] + NEAR) & (G.last > G.first[i] - NEAR)).sum() - good[i])
    once = lambda i: int((G.good & (G.site == G.site[i]) & (G.first < G.last[i]) & (G.last > G.first[i])).sum() - 1)
    files = defaultdict(list)
    for i, (s, r) in enumerate(rows):
        files[s, r["file"]].append(i)
    keys = sorted(files)
    path = lambda k: a.clicks / k[0] / f"SHRU_{k[1]}.npz"
    rng = np.random.default_rng(0)
    with Pool(a.jobs) as pool:
        found = dict(zip(keys, pool.map(follow, [path(k) for k in keys], chunksize=1)))
        place = {}
        for k in keys:
            assert [f"{np.median(w[:, 3]):.4f}" for w in found[k]] == [rows[i][1]["interval"] for i in files[k]], k
            place.update({i: (k, n) for n, i in enumerate(files[k])})
        good = np.flatnonzero(G.good)
        lone = [i for i in np.flatnonzero(E.good) if once(i) == 0]
        donors = pool.map(donor, [(path(place[i][0]), found[place[i][0]][place[i][1]]) for i in lone], chunksize=2)
        own = np.log([d[3] for d in donors])
        paces = {c: np.array([np.median(G.p[i]) for i in np.flatnonzero(E.good & (G.site == c))]) for c in range(len(NEW))}
        print(f"{len(keys)} files, {len(good)} whales as published, {len(donors)} lone whales to plant", flush=True)
        todo = []
        for k in keys[:: len(keys) // a.few if a.few else 1]:
            J = []
            for _ in range(a.rounds):
                for i in files[k]:
                    if G.good[i]:
                        log = float(rng.choice(paces[G.site[i]])) + a.link * np.log2(1 + company(E.good, i))
                        d = donors[np.argsort(abs(own - log))[rng.integers(NEAREST)]]
                        J += [(place[i][1], i, q, int(rng.integers(2 ** 31)), log, d) for q in PLACES]
            for c in range(0, len(J), 24):
                todo.append((path(k), found[k], J[c:c + 24]))
        with gzip.GzipFile(a.out, "wb", mtime=0) as z:
            z.write(b"site,day,whale,others,others_even,even,at_once,place,planted,heard,unevenness\n")
            for out in pool.imap(plant, todo, chunksize=1):
                for i, q, log, interval, un in out:
                    z.write(f"{rows[i][0]},{G.names[G.day[i]]},{rows[i][1]['whale']},{company(G.good, i)},{company(E.good, i)},{int(E.good[i])},{once(i)},{q},{np.exp(log):.4f},{'' if np.isnan(interval) else f'{interval:.4f}'},{'' if np.isnan(un) else f'{un:.4f}'}\n".encode())


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    main()
