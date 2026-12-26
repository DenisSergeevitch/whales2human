"""Two numbers of the page that had no program here, asked for in the review of #2903. Both off Virginia to Florida, made after the scores.

    python3 asked.py table WORK     from the clicks (WORK as for coast.py), writes joined.csv.gz and bearings.csv.gz
    python3 asked.py show           both numbers from these tables

joined: recordings in which one whale was heard, two to eight or more of one recorder added together in the numbers in which whales are really heard.
Every such company is false, so a slope here would come from our counting. Four draws: two random ones, each with the clicks as heard and with
every recording turned to a random direction.
bearings: the middle direction of each published whale. How far away in angle is the nearest other whale of the same recording?"""
import csv
import gzip
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import seas as Q

C, HERE = Q.C, Path(__file__).resolve().parent
DRAWS = [(seed, turned) for seed in (1, 2) for turned in (0, 1)]


def places(work):
    """recording: click table, calibration and published whales, and the number of whales in it"""
    import pickle
    n = defaultdict(int)
    for r in csv.DictReader(gzip.open(HERE.parent / "atlantic.csv.gz", "rt")):
        if r["region"] == C.REGION:
            n[r["recorder"], r["recording"]] += 1
    where = {}
    for q in sorted(Path(work).glob("*/far.pkl")):
        f = pickle.load(open(q, "rb"))
        for (name, day), w in f["found"][0].items():
            k = day[:3] + name.split(".")[0], name
            if k in n:
                where[k] = q.parent / "clicks" / f"{name}.npz", f["cal"], w
    return n, where


def join(a):
    parts, turns = a
    P = [C.read(*p[:2]) for p in parts]
    seconds = min(p[3] for p in P)
    X = np.concatenate([np.c_[p[0], C.turn(p[1] + b), p[2]] for p, b in zip(P, turns)])
    X = X[X[:, 0] < seconds]
    X = X[np.argsort(X[:, 0], kind="stable")]
    X = X[C.louder(X[:, 0], X[:, 2])]
    return Q.heard(X[:, 0], X[:, 1], seconds)


def bearings(p):
    t, az, _, seconds = C.read(*p[:2])
    middle = lambda w: float(C.turn(np.degrees(np.angle(np.exp(1j * np.radians(w[:, 1])).mean()))))
    return [middle(p[2][k]) for k in sorted(q[0] for q in C.accept(t, az, p[2]))]                # all tracks together: a second track of the same clicks is no whale


def table(work):
    n, where = places(work)
    lone, all_ = defaultdict(list), defaultdict(list)
    for k, v in n.items():
        all_[k[0]].append(v)
        if v == 1:
            lone[k[0]].append(k)
    with Pool(2) as pool:
        with gzip.GzipFile(HERE / "joined.csv.gz", "wb", mtime=0) as f:
            f.write(b"seed,turned,recorder,joined,heard,heard_even,interval,unevenness\n")
            for seed, turned in DRAWS:
                rng, jobs = np.random.default_rng(seed), []
                for u in sorted(lone):
                    if len(lone[u]) >= 30:
                        for v in all_[u]:
                            v = min(v, len(lone[u]))
                            k = [where[lone[u][i]] for i in rng.choice(len(lone[u]), v, replace=False)]
                            jobs.append((u, v, (k, [rng.uniform(-180, 180) if turned else 0 for _ in k])))
                for (u, v, _), got in zip(jobs, pool.map(join, [j[2] for j in jobs], chunksize=8)):
                    for p, x in got:
                        f.write(f"{seed},{turned},{u},{v},{len(got)},{sum(y < C.EVEN for _, y in got)},{p:.4f},{x:.4f}\n".encode())
        keys = sorted(where)
        with gzip.GzipFile(HERE / "bearings.csv.gz", "wb", mtime=0) as f:
            f.write(b"recorder,recording,bearing\n")
            for k, b in zip(keys, pool.map(bearings, [where[k] for k in keys], chunksize=8)):
                if len(b) != n[k]:
                    print(k, "has", len(b), "whales here and", n[k], "in atlantic.csv.gz")
                f.writelines(f"{k[0]},{k[1]},{x:.1f}\n".encode() for x in b)


def slope(y, others, unit):
    """Change of the interval in % for each doubling of company, inside a recorder, as in score.py"""
    x, u = np.log2(1 + others), np.unique(unit, return_inverse=True)[1]
    n = np.bincount(u)
    x, y = x - (np.bincount(u, x) / n)[u], y - (np.bincount(u, y) / n)[u]
    return 100 * np.expm1((x @ y) / (x @ x))


def show():
    R = list(csv.DictReader(gzip.open(HERE / "joined.csv.gz", "rt")))
    print("Recordings with one whale each, added together. Change of the interval for each doubling of the whales heard:")
    for seed, turned in DRAWS:
        q = [r for r in R if (int(r["seed"]), int(r["turned"])) == (seed, turned)]
        y, u = np.log([float(r["interval"]) for r in q]), np.array([r["recorder"] for r in q])
        n, m, e = (np.array([float(r[k]) for r in q]) for k in ("heard", "heard_even", "unevenness"))
        ok = e < C.EVEN
        print(f"   draw {seed}, {'turned at random' if turned else 'directions as heard'}: {slope(y[ok], m[ok] - 1, u[ok]):+.2f}% for {ok.sum()} even tracks, {slope(y, n - 1, u):+.2f}% for all {len(y)}")
    A = defaultdict(list)
    for r in csv.DictReader(gzip.open(HERE / "bearings.csv.gz", "rt")):
        A[r["recorder"], r["recording"]].append(float(r["bearing"]))
    near, size = [], []
    for b in A.values():
        d = abs(C.turn(np.subtract.outer(b, b))) + 999 * np.eye(len(b))
        if len(b) > 1:
            near += list(d.min(1))
            size += [len(b)] * len(b)
    near, size = np.array(near), np.array(size)
    print(f"{sum(map(len, A.values()))} published whales, {len(near)} of them heard with others. Nearest other whale of the recording, by middle direction:")
    for name, g in [("all", size > 1)] + [(f"{k}{' or more' if k == 6 else ''} whales heard", (size == k) | ((k == 6) & (size > 6))) for k in range(2, 7)]:
        print(f"   {name}: {g.sum()}, within 3 degrees {np.mean(near[g] <= 3):.0%}, within 6 degrees {np.mean(near[g] <= 6):.0%}, half within {np.median(near[g]):.0f} degrees")


if __name__ == "__main__":
    {"table": table, "show": show}[sys.argv[1]](*sys.argv[2:])
