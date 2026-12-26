#!/usr/bin/env python3
"""How long is the tail of the surface echo? From sound alone, for every minute of every echo line around the encounters of the Gulf test.

    KEEP=levels python3 smear.py pieces.pkl            every minute of every line; levels as kept by ../gulf-fast-start/leaving.py around
    python3 smear.py table pieces.pkl waves.csv        one row for each encounter; pieces.csv beside it holds the pieces that count

A piece is one minute of one line (../gulf-fast-start/after.py). Around the expected place of the echo we take the energy after every click of 22 dB or more,
divide it by the energy of the click, cap it at .3 and take the mean over the clicks. To this we fit an exponential tail of length T.
"""
import csv
import datetime as dt
import json
import os
import pathlib
import pickle
import sys
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "gulf-fast-start"))
import after as af
import leaving as l
from score import DEPTH, key, load

FB = l.FB                                       # steps of the levels in a second
X = np.arange(-58, 132)                         # steps around the echo, -14 to +32 ms
TAILS, SHIFTS, WIDE = np.geomspace(.25, 32, 64), np.arange(-8., 3.01, .25), .35        # ms
LOUD, CAP, FEW = 22, .3, 12                     # dB of a click over the noise; most a value may count; least clicks in a piece
EARLY, FIT, SHORT, LONG, PIECES = 80., 8., .35, 25., 8       # ms; how well the fit stands out; ms; ms; least pieces in an encounter


def templates():
    """A click .35 ms wide, smeared by exponential tails."""
    x, K, P = X / FB * 1e3, [], []
    u = np.arange(-60, 400) * .05
    for t in TAILS:
        tail = np.where(u >= 0, np.exp(-u / t) / t, 0.) * .05
        for o in SHIFTS:
            K.append(np.exp(-.5 * ((x[:, None] - o - u[None]) / WIDE) ** 2) / WIDE / np.sqrt(2 * np.pi) @ tail)
            P.append((t, o))
    return np.array(K), np.array(P)


K, PAIRS = templates()
GROUND = np.linalg.qr(np.stack([np.ones(len(X)), X - X.mean()], 1))[0]


def flat(m): return m - (m @ GROUND) @ GROUND.T


K0 = flat(K)
SIZE = np.sqrt((K0 ** 2).sum(1))


def fit(p):
    """The best tail for one mean course: length and shift in ms, height, and how far the fit stands out."""
    y = flat(p[None])[0]
    c = K0 @ y / SIZE
    j = int(np.argmax(c))
    a = c[j] / SIZE[j]
    return dict(T=PAIRS[j][0], shift=PAIRS[j][1], amp=float(a), out=float(c[j] / np.sqrt(((y - a * K0[j]) ** 2).mean())))


def pieces(A, N):
    """Minutes of echo lines: middle in s, delay in ms, way in ms/s, score. The best first, nothing twice."""
    B, W = af.best(A, N, af.WAYS)
    k, d = np.nonzero(B >= af.LEAST)
    used, out = np.zeros(B.shape, bool), []
    for i in np.argsort(-B[k, d], kind="stable"):
        a, b = k[i], d[i]
        if not used[a, b]:
            out.append((a * l.COLUMN + 30., b * l.BIN, float(W[a, b]), float(B[a, b])))
            used[max(0, a - 5):a + 6, max(0, b - af.NEXT):b + af.NEXT + 1] = True
    return out


def course(z, E, mid, ms, way):
    """Mean energy around the echo and around the click itself, both over the energy of the click."""
    t = z["t"][(z["t"] >= mid - 30) & (z["t"] < mid + 30) & (z["s"] >= LOUD)]
    a = np.rint(t * FB).astype(int)
    b = np.rint((t + (ms + way * (t - mid)) / 1e3) * FB).astype(int)
    n = len(E)
    ok = (a + X[0] >= 2) & (a + X[-1] < n - 2) & (b + X[0] >= 0) & (b + X[-1] < n)
    a, b = a[ok], b[ok]
    if len(a) < FEW:
        return None
    a = a - 2 + np.argmax(E[a[:, None] + np.arange(-2, 3)], 1)
    top = E[a]
    return [np.minimum(E[q[:, None] + X] / top[:, None], CAP).mean(0) for q in (b, a)] + [len(a), float(np.median(top))]


def encounter(job):
    r, clock = job
    f = pathlib.Path(os.environ["KEEP"]) / f"{r['deployment']}_{clock:.3f}_4080.npz"
    if not f.exists():
        return []
    z = {k: np.load(f)[k] for k in ("L", "t", "s")}
    A, N = l.table(z, 8400.)
    E, out = 10 ** (z["L"].astype("f8") / 40), []
    for mid, ms, way, score in pieces(A, N):
        q = course(z, E, mid, ms, way) if ms >= 45 else None
        if q is None:
            continue
        out.append(dict(call=r["call"], dep=r["deployment"], clock=clock, mid=mid, ms=ms, way=way, score=score, n=q[2], top=q[3], echo=q[0].astype("f4"), click=q[1].astype("f4"), **fit(q[0])))
    return out


def middle(a):
    """Mean of the middle three fifths."""
    a = np.sort(a)
    return float(np.mean(a[len(a) // 5:len(a) - len(a) // 5]))


def counts(z):
    return z["out"] >= FIT and SHORT < z["T"] < LONG and z["ms"] >= EARLY


def table(Z):
    """One value for each encounter: how long the tail is for an echo 200 ms after its click."""
    good = [z for z in Z if counts(z)]
    call = np.array([z["call"] for z in good])
    t, d = np.log([z["T"] for z in good]), np.log([z["ms"] / 200 for z in good])
    names, at = np.unique(call, return_inverse=True)
    less = lambda x: x - (np.bincount(at, x) / np.bincount(at))[at]
    power = float((less(t) * less(d)).sum() / (less(d) ** 2).sum())
    print(f"{len(good)} of {len(Z)} pieces in {len(names)} encounters. Within an encounter the tail grows with the delay to the power {power:.2f}")
    where = {r["deployment"]: r["place"] for r in csv.DictReader(open(HERE.parent / "gulf-fast-start" / "deployments.csv"))}
    at_sea = json.load(open(HERE / "places.json"))
    rows, halves = [], []
    for i, c in enumerate(names):
        g = [z for z, q in zip(good, at) if q == i]
        y = t[at == i] - power * d[at == i]
        if len(g) < PIECES:
            continue
        late = np.array([z["mid"] > 4200 for z in g])
        lat, lon = at_sea[g[0]["dep"]]
        rows.append(dict(call=c, deployment=g[0]["dep"], place=where[g[0]["dep"]], time=dt.datetime.fromtimestamp(g[0]["clock"], dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"), lat=lat, lon=lon,
                         pieces=len(g), delay=round(float(np.median([z["ms"] for z in g])), 1), tail=round(float(np.median([z["T"] for z in g])), 2), value=round(middle(y), 4),
                         click=round(middle(np.log([fit(z["click"])["T"] for z in g])), 4), loud=round(10 * float(np.median(np.log10([z["top"] for z in g]))), 2)))
        if min(late.sum(), (~late).sum()) >= PIECES:
            halves.append((g[0]["dep"], middle(y[~late]), middle(y[late])))
    a = np.array([h[1:] for h in halves])
    dep = np.array([h[0] for h in halves])
    for q in set(dep):
        a[dep == q] -= a[dep == q].mean(0)
    several = np.array([np.sum(dep == q) > 1 for q in dep])
    print(f"First and second half of an encounter, 70 minutes each, less the mean of the recorder: r = {np.corrcoef(a[several].T)[0, 1]:.2f} in {several.sum()} encounters")
    return sorted(rows, key=lambda r: r["time"])


if __name__ == "__main__":
    if sys.argv[1] == "table":
        Z = pickle.load(open(sys.argv[2], "rb"))
        rows = table(Z)
        with open(sys.argv[3], "w", newline="") as f:
            w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        number = {r["call"]: i for i, r in enumerate(rows)}
        with open(pathlib.Path(sys.argv[3]).with_name("pieces.csv"), "w") as f:
            f.write("encounter,middle,delay,way,clicks,tail,begin,out\n")
            for z in sorted(filter(counts, Z), key=lambda z: (number.get(z["call"], -1), z["mid"], z["ms"])):
                if z["call"] in number:
                    f.write(f"{number[z['call']]},{z['mid']:.0f},{z['ms']:.2f},{z['way']:.1f},{z['n']},{z['T']:.2f},{z['shift']:.2f},{z['out']:.0f}\n")
    else:
        gulf = HERE.parent / "gulf-fast-start"
        at = {key(r): l.middle(r) for r in load(gulf / "calls.csv")}
        jobs = [(r, at[r["call"]]) for r in csv.DictReader(open(gulf / "around.csv"))]
        few = int(sys.argv[2]) if sys.argv[2:] else len(jobs)
        with Pool(os.cpu_count()) as pool:
            Z = [z for one in pool.imap(encounter, jobs[::max(1, len(jobs) // few)][:few]) for z in one]
        pickle.dump(Z, open(sys.argv[1], "wb"))
        print(len(Z), "pieces")
