"""Off Virginia to Florida: seas in which every whale is ours. Whales of one hour click alike, but no pace knows of company. Does the count make a slope? Part 2 of plan.md.

    python3 seas.py WORK OUT.csv [--rounds 6]       WORK as for coast.py
    python3 seas.py score OUT.csv"""
import csv
import gzip
import pickle
import sys
import warnings
from collections import defaultdict
from itertools import product
from math import erf, sqrt
from multiprocessing import get_context
from pathlib import Path

import numpy as np

import score as S

sys.modules.pop("pace")                                       # there is a pace.py for each sea, coast.py needs its own
import coast as C  # noqa: E402

Pool = get_context("fork").Pool                            # the recordings are passed on by memory

MOST, CLEAN, FADE = 16, 12, (6, 72, 400)                     # most whales in a recording; hours over which the common part fades
ANGLES = {"anywhere": (0, 0), "half near": (0.5, 30), "most close": (0.9, 10)}       # share of the unheard whales near a heard one, degrees (sd)
SHARED = {"as heard": (0.27, 0.15, 0.05), "more": (0.50, 0.20, 0.05)}                # common part of the pace, for each fade
MISSED = (0.0, 0.15)                                           # clicks left out, besides those that the lone whales had lost already
SEAS = list(product(ANGLES, SHARED, MISSED))
LOW = 1 / np.arange(1, MOST + 1)


def empty(a):
    """one recording without its whales, and whatever else in it counts as one"""
    path, cal, whales = a
    t, az, s, seconds = C.read(path, cal)
    got = C.accept(t, az, whales)
    free = np.ones(len(t), bool)
    for w in whales:
        free &= ~C.beam(t, az, w, C.HALF + 1)
    for _ in range(CLEAN):
        more = C.find(t[free], az[free], seconds)
        hit = C.accept(t[free], az[free], more)
        if not hit:
            break
        for n, _, _ in hit:
            free &= ~C.beam(t, az, more[n], C.HALF + 1)
    return t[free], az[free], s[free], seconds, [(whales[n][0, 0], whales[n][-1, 0], whales[n][:, 1].mean(), p, u) for n, p, u in got]


def clicks(a):
    """the clicks of one recording of a made-up sea"""
    k, seed, logs, spots, missed = a
    rng = np.random.default_rng(seed)
    t, az, s, seconds, _ = SEA[k]
    X = [np.c_[t, az, s]]
    for log, (a, b, at) in zip(logs, spots):
        d = DONORS[np.argsort(abs(OWN - log))[rng.integers(C.NEAREST)]]
        x = C.made(rng, d, np.exp(log), max(a - 30, 0), min(b + 30, seconds))
        x = x[rng.random(len(x)) >= missed]
        x[:, 1] = C.turn(x[:, 1] + at)
        X.append(x)
    X = np.concatenate(X)
    X = X[np.argsort(X[:, 0], kind="stable")]
    X = X[C.louder(X[:, 0], X[:, 2])]
    return X[:, 0], X[:, 1], seconds


def heard(t, az, seconds):
    return [(p, u) for _, p, u in C.accept(t, az, C.find(t, az, seconds))]


def one(a):
    return heard(*clicks(a))


def sea(pool, seed, N, angle, shared, missed, what=one):
    rng = np.random.default_rng(seed)
    near, wide = ANGLES[angle]
    normal = np.empty(len(KEYS))
    for u in sorted(PACES):
        k = np.flatnonzero(UNIT == u)
        D = abs(HOUR[k][:, None] - HOUR[k])
        normal[k] = np.linalg.cholesky(sum(v * np.exp(-D / f) for v, f in zip(SHARED[shared], FADE)) + 1e-6 * np.eye(len(k))) @ rng.normal(size=len(k))
    todo = []
    for k, (key, n) in enumerate(zip(KEYS, N)):
        real, seconds = SEA[k][4], SEA[k][3]
        spots = [real[i][:3] for i in rng.permutation(len(real))[:n]]
        while len(spots) < n:
            a, b = SPANS[key[0]][rng.integers(len(SPANS[key[0]]))]
            if b > seconds:
                a, b = C.WINDOW / 2, seconds - C.WINDOW / 2
            spots.append((a, b, real[rng.integers(len(real))][2] + rng.normal(0, wide) if rng.random() < near else rng.uniform(-180, 180)))
        z = normal[k] + np.sqrt(1 - sum(SHARED[shared])) * rng.normal(size=n)
        q = [0.5 * (1 + erf(v / sqrt(2))) for v in z]
        todo.append((k, int(rng.integers(2 ** 31)), np.quantile(PACES[key[0]], q) if n else [], spots, missed))
    return pool.map(what, todo, chunksize=16)


def numbers(rng, N, heard):
    """how many whales there have to be so that as many are heard as in the real recordings, by recorder, from seas with a known number in each"""
    M = np.zeros((MOST + 1, 40))
    for a, b in zip(N, heard):
        M[a, b] += 1
    M += 1e-3
    M[0] = 0
    M[0, 0] = 1
    M /= M.sum(1, keepdims=True)
    real = np.array([len(s[4]) for s in SEA])
    group = np.array([u if (UNIT == u).sum() >= 150 else "" for u in UNIT])
    out = np.zeros(len(KEYS), int)
    for g in sorted(set(group)):
        h, q = np.bincount(real[group == g], minlength=40).astype(float), np.r_[0, np.ones(MOST) / MOST]
        for _ in range(60):
            L = M[:, 1:] * q[:, None]
            L /= L.sum(0, keepdims=True) + 1e-12
            q = (L * h[1:]).sum(1) + q * M[:, 0] / (1 - q @ M[:, 0]) * h[1:].sum()
            q /= q.sum()
        L = M * q[:, None]
        for i in np.flatnonzero(group == g):
            out[i] = rng.choice(MOST + 1, p=L[:, real[i]] / L[:, real[i]].sum())
    return out


def rows(found):
    """interval, others, recorder, day of the whales with even clicks"""
    o = []
    for k, r in enumerate(found):
        e = [p for p, u in r if u < C.EVEN]
        o += [(np.log(p), len(e) - 1, UNIT[k], DAY[k]) for p in e]
    y, n, u, d = zip(*o)
    return np.array(y), np.array(n, float), np.array(u), np.array(d)


def alike(y, unit, rec):
    """likeness of two whales of one recording: mean product over mean square, less the mean of the recorder"""
    u = np.unique(unit, return_inverse=True)[1]
    z = y - (np.bincount(u, y) / np.bincount(u))[u]
    r = np.unique(rec, return_inverse=True)[1]
    c, a, b = np.bincount(r), np.bincount(r, z), np.bincount(r, z * z)
    return float((a * a - b).sum() / ((c - 1) * b).sum())


def prepare(work):
    """the real recordings, with and without their whales, and the lone whales"""
    global KEYS, SEA, DONORS, OWN, PACES, SPANS, UNIT, HOUR, DAY
    want = {(r["recorder"], r["recording"]): r["recorder"] + r["day"] for r in csv.DictReader(gzip.open(C.HERE.parent / "atlantic.csv.gz", "rt")) if r["region"] == C.REGION}
    where = {}
    for q in sorted(Path(work).glob("*/far.pkl")):
        f = pickle.load(open(q, "rb"))
        for (name, day), w in f["found"][0].items():
            if (day[:3] + name.split(".")[0], name) in want:
                where[day[:3] + name.split(".")[0], name] = q.parent / "clicks" / f"{name}.npz", f["cal"], w
    KEYS = sorted(want)
    UNIT, DAY = np.array([k[0] for k in KEYS]), np.array([want[k] for k in KEYS])
    s = [k[1].split(".")[1] for k in KEYS]
    HOUR = np.array([(np.datetime64(f"{x[:4]}-{x[4:6]}-{x[6:8]}T{x[9:11]}:{x[11:13]}") - np.datetime64("2017-01-01")) / np.timedelta64(1, "h") for x in s])
    with Pool(4) as pool:
        SEA = pool.map(empty, [where[k] for k in KEYS], chunksize=8)
        DONORS = [d for _, d in pool.map(C.first, [where[k] for k in KEYS], chunksize=8) if d]
    OWN = np.log([d[3] for d in DONORS])
    SPANS = {u: [w[:2] for k, v in zip(KEYS, SEA) if k[0] == u for w in v[4]] for u in set(UNIT)}
    logs = {u: np.log([w[3] for k, v in zip(KEYS, SEA) if k[0] == u for w in v[4] if w[4] < C.EVEN]) for u in set(UNIT)}
    spread = np.concatenate([logs[u] - logs[u].mean() for u in sorted(logs) if len(logs[u]) >= 100])
    PACES = {u: v if len(v) >= 100 else v.mean() + spread for u, v in logs.items()}
    return where


def main(work, out, rounds):
    prepare(work)
    real = np.bincount(np.minimum([len(v[4]) for v in SEA], 9), minlength=10)
    with Pool(4) as pool, open(out, "w") as f:
        f.write("angle,shared,missed,round,whales_put_in,recordings_by_whales_heard,not_even_by_whales_heard,alike,slope,slope_on_true_number\n")
        for i, (angle, shared, missed) in enumerate(SEAS):
            rng = np.random.default_rng(i)
            N, first = np.zeros(0, int), np.zeros(0, int)                       # what is heard of a known number of whales, with more tries for small numbers
            for q in range(3):
                n = rng.choice(np.arange(1, MOST + 1), size=len(KEYS), p=LOW / LOW.sum())
                N, first = np.r_[N, n], np.r_[first, [len(r) for r in sea(pool, 1000 + 10 * i + q, n, angle, shared, missed)]]
            for q in range(rounds):
                n = numbers(rng, N, first)
                r = sea(pool, 100 * i + q, n, angle, shared, missed)
                y, others, unit, day = rows(r)
                names = np.unique(day)
                rec = np.repeat(np.arange(len(KEYS)), [sum(u < C.EVEN for _, u in x) for x in r])
                bad = [(min(len(x), 6), not u < C.EVEN) for x in r for _, u in x]
                uneven = [f"{100 * np.mean([b for m, b in bad if m == v]):.0f}" for v in range(1, 7)]
                f.write(f"{angle},{shared},{missed},{q},{n.sum()},{' '.join(map(str, np.bincount(np.minimum([len(x) for x in r], 9), minlength=10)))},{' '.join(uneven)},{alike(y, unit, rec):.3f},"
                        f"{S.fit(S.sums(y, others, unit, day, names).sum(1)):.3f},{S.fit(S.sums(y, n[rec] - 1.0, unit, day, names).sum(1)):.3f}\n")
                f.flush()
    print("real recordings by whales heard", *real)


def score(path):
    R = defaultdict(list)
    for r in csv.DictReader(open(path)):
        R[r["angle"], r["shared"], r["missed"]].append(r)
    y, n, unit, day, bad, _ = S.even.atlantic()[C.REGION]
    names = np.unique(day)
    rng = np.random.default_rng(0)
    D = np.array([np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names)) for _ in range(S.REPS)], float)
    A = S.sums(y, n, unit, day, names)
    a, ab = S.fit(A.sum(1)), S.fit(A @ D.T)
    print(f"published, only even tracks {S.text(a, ab)}. Not even with 1 to 6 whales heard: {' '.join(f'{100 * b:.0f}' for b in bad)}")
    print("unheard whales, common pace, clicks missed: slope without a link; left; alike in one recording; not even with 1 to 6 heard; put in")
    ok = []
    for k, v in R.items():
        b = np.array([float(r["slope"]) for r in v])
        se = b.std(ddof=1) / np.sqrt(len(b))
        left = ab - b.mean() + rng.normal(0, se, len(ab))
        ok.append(np.percentile(left, 97.5) < 0)
        print(f"   {k[0]:10s} {k[1]:8s} {float(k[2]):4.0%}: {b.mean():+.2f}% (se {se:.2f}); {S.text(a - b.mean(), left)}; {np.mean([float(r['alike']) for r in v]):+.2f}; {v[0]['not_even_by_whales_heard']}; {v[0]['whales_put_in']}")
    print("->", "STANDS in all" if all(ok) else f"range below 0 in {sum(ok)} of {len(ok)} seas")


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    if sys.argv[1] == "score":
        score(sys.argv[2])
    else:
        main(sys.argv[1], sys.argv[2], int(sys.argv[4]) if len(sys.argv) > 4 else 6)
