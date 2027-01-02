"""A whale's own earlier pace against another whale's, on the ADEON whale tables. See plan.md.

    python3 own.py count | power | score
"""
import csv
import glob
import gzip
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

W = Path(__file__).resolve().parent.parent / "whale-minutes"
SITES = re.compile(r"(BLE|CHB|HAT|JAX|SAV|VAC|WIL201[789])")
SAME, OTHER, NEAR, USUAL = 0.1, 0.3, 10.0, 180.0


def rows(path):
    return csv.DictReader(gzip.open(path, "rt") if str(path).endswith("gz") else open(path))


def load():
    """one dict of arrays per recorder: every kept whale"""
    animals = {(r["recorder"], r["day"]) for r in rows(W / "days.csv") if r["kind"] == "other"}
    out = {}
    for path in sorted(glob.glob(f"{W}/whales/*.csv.gz")):
        name = Path(path).name[:-7]
        if not SITES.match(name):
            continue
        rec = {r["recording"]: r for r in rows(W / "recordings" / f"{name}.csv.gz")}
        keep = []
        for r in rows(path):
            q = rec[r["recording"]]
            if (name, r["recording"][:8]) in animals or not q["fit"] or float(q["fit"]) < 70:
                continue
            if not r["uneven"] or not 0.5 <= float(r["uneven"]) < 10 or not r["steady"] or float(r["steady"]) < 60 or not r["interval"]:
                continue
            t = (datetime.strptime(r["recording"], "%Y%m%dT%H%M%SZ") - datetime(2017, 1, 1)).total_seconds() / 3600
            keep.append((t, np.log(float(r["interval"])), float(r["pulses"] or "nan"), float(r["bearing"]),
                         float(r["loud"] or "nan"), float(q["noise"] or "nan")))
        if not keep:
            continue
        d = dict(zip(("t", "y", "p", "b", "loud", "noise"), np.array(keep).T))
        d["near"] = abs(d["t"][:, None] - d["t"]) < USUAL
        d["week"] = (d["t"] // 168).astype(int)
        out[name] = d
    return out


def usual(d, y):
    return y - d["near"] @ y / d["near"].sum(1)


def links(d, lo=12, hi=90, same=SAME, own_near=NEAR, away=0.0):
    """for every whale with a spacing: the earlier whales that are own, other, or a neighbour in direction"""
    has = np.isfinite(d["p"])
    out = []
    for i in np.flatnonzero(has):
        dt = (d["t"][i] - d["t"]) * 60
        early = has & (dt > lo + 1e-6) & (dt < hi - 1e-6)
        if not early.any():
            continue
        # corrected after the score: rounded, so that a difference of exactly 0.1 or 0.3 ms is read as the plan says
        gap = np.round(abs(np.where(early, d["p"], np.nan) - d["p"][i]), 6)
        turn = abs((d["b"] - d["b"][i] + 180) % 360 - 180)
        own = np.flatnonzero((gap < same) & (turn <= own_near))
        other = np.flatnonzero((gap > OTHER) & (turn >= away))
        nb = np.flatnonzero((gap > OTHER) & (turn <= NEAR))
        if len(own) or len(other) or len(nb):
            out.append((i, own, other, nb))
    return out


def table(D, L, Z):
    """one row per target: week, outcome, own, other, neighbour (nan where there is none), day"""
    weeks, days, out = {}, {}, []
    for name, d in D.items():
        z = Z[name]
        for i, *sets in L[name]:
            w = weeks.setdefault((name, d["week"][i]), len(weeks))
            k = days.setdefault((name, int(d["t"][i] // 24)), len(days))
            out.append((w, z[i], *(z[s].mean() if len(s) else np.nan for s in sets), k))
    return np.array(out, float).reshape(-1, 6)


def fit(T, cols, reps=4000, seed=0, weight=None, y=None):
    """least squares without a constant of the outcome on the columns, whole recorder-weeks drawn"""
    m = np.isfinite(T[:, cols]).all(1)
    X, y = T[m][:, cols], (T[:, 1] if y is None else y)[m]
    w = np.ones(m.sum()) if weight is None else weight(T[m])
    g = np.unique(T[m, 0], return_inverse=True)[1]
    k = g.max() + 1
    A, B = np.zeros((k, len(cols), len(cols))), np.zeros((k, len(cols)))
    np.add.at(A, g, w[:, None, None] * X[:, :, None] * X[:, None])
    np.add.at(B, g, (w * y)[:, None] * X)
    r = np.random.default_rng(seed).integers(k, size=(reps, k))
    n = np.array([np.bincount(x, minlength=k) for x in r], float)
    a, b = (n @ A.reshape(k, -1)).reshape(reps, len(cols), len(cols)), n @ B
    boot = np.linalg.solve(a, b[..., None])[..., 0]
    return np.linalg.solve(A.sum(0), B.sum(0)), boot, int(m.sum()), int(k)


def show(label, est, boot, n, k):
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    print(f"  {label:44s} {est:+.2f} ({lo:+.2f} to {hi:+.2f}), {n} targets, {k} recorder-weeks")
    return est, lo, hi


def rules(T, reps=4000, quiet=False, seed=0, y=None, weight=None):
    """the four rules. Returns the verdicts"""
    say = (lambda *a: (a[1], *np.percentile(a[2], [2.5, 97.5]))) if quiet else show
    enough = lambda n, k: n >= 80 and k >= 10
    v = {}
    e, b, n, k = fit(T, [3], reps, seed, weight, y)
    r = say("1. another whale alone", e[0], b[:, 0], n, k)
    v[1] = "no verdict" if not enough(n, k) else "held" if r[1] > 0 else "not held"
    e, b, n, k = fit(T, [2, 3], reps, seed, weight, y)
    say("   own, with both", e[0], b[:, 0], n, k)
    r2 = say("2. own less other", e[0] - e[1], b[:, 0] - b[:, 1], n, k)
    r3 = say("3. what another whale adds", e[1], b[:, 1], n, k)
    v[2] = "no verdict" if not enough(n, k) else "held" if r2[1] > 0 else "not held"
    v[3] = "no verdict" if v[2] != "held" else "adds" if r3[1] > 0 else "little or nothing" if r3[2] < 0.2 else "open"
    e, b, n, k = fit(T, [2, 4], reps, seed, weight, y)
    say("   neighbour in direction, with own", e[1], b[:, 1], n, k)
    r = say("4. own less neighbour in direction", e[0] - e[1], b[:, 0] - b[:, 1], n, k)
    v[4] = "no verdict" if not enough(n, k) else "held" if r[1] > 0 else "not held"
    return v


def count():
    D = load()
    L = {n: links(d) for n, d in D.items()}
    T = table(D, L, {n: usual(d, d["y"]) * 0 for n, d in D.items()})
    print(sum(len(d["t"]) for d in D.values()), "kept whales,", int(sum(np.isfinite(d["p"]).sum() for d in D.values())), "with a spacing,", len(D), "recorders")
    for label, cols in (("with an own", [2]), ("with an other", [3]), ("own and other", [2, 3]), ("own and neighbour in direction", [2, 4])):
        m = np.isfinite(T[:, cols]).all(1)
        print(f"targets {label}: {m.sum()} in {len(np.unique(T[m, 0]))} recorder-weeks")


def power(worlds=500):
    D = load()
    L = {n: links(d) for n, d in D.items()}
    rng = np.random.default_rng(1)
    for a, c in ((0, 0), (0, .25), (.5, 0), (.5, .1), (.5, .25)):
        got = {1: {}, 2: {}, 3: {}, 4: {}}
        for _ in range(worlds):
            Z = {}
            for n, d in D.items():
                y = d["y"].copy()
                for w in np.unique(d["week"]):
                    k = np.flatnonzero(d["week"] == w)
                    y[k] = y[rng.permutation(k)]
                Z[n] = usual(d, y)
            T = table(D, L, Z)
            made = T[:, 1] + a * np.nan_to_num(T[:, 2]) + c * np.nan_to_num(T[:, 3])
            for r, v in rules(T, reps=1000, quiet=True, y=made).items():
                got[r][v] = got[r].get(v, 0) + 1
        print(f"own {a}, other {c}: " + "; ".join(f"rule {r}: " + ", ".join(f"{v} {n / worlds:.0%}" for v, n in sorted(g.items())) for r, g in got.items()), flush=True)


def score():
    D = load()
    Z = {n: usual(d, d["y"]) for n, d in D.items()}
    T = table(D, {n: links(d) for n, d in D.items()}, Z)
    v = rules(T)
    print("VERDICTS:", "; ".join(f"rule {k}: {x}" for k, x in v.items()))
    print("Without a vote")
    variants = {"lags 12 to 30 minutes": dict(hi=30), "lags 30 to 90 minutes": dict(lo=30), "own without the bearing": dict(own_near=181),
                "own within 0.05 ms": dict(same=0.05), "other from 25 degrees or more": dict(away=25)}
    for label, kw in variants.items():
        print(label)
        rules(table(D, {n: links(d, **kw) for n, d in D.items()}, Z))
    base = {n: links(d) for n, d in D.items()}
    print("without the Blake recorders")
    rest = {n: d for n, d in D.items() if not n.startswith("BLE")}
    rules(table(rest, base, Z))
    print("every recorder-day alike")
    rules(T, weight=lambda t: 1 / np.bincount(t[:, 5].astype(int))[t[:, 5].astype(int)])
    print("loudness and noise taken out")
    A = {}
    for n, d in D.items():
        X = np.column_stack([np.ones(len(d["t"]))] + [np.where(np.isfinite(d[c]), d[c], np.nanmean(d[c])) for c in ("loud", "noise")])
        A[n] = usual(d, d["y"] - X[:, 1:] @ np.linalg.lstsq(X, d["y"], rcond=None)[0][1:])
    rules(table(D, base, A))
    print("mean of the recorder-week taken out")
    M = {n: d["y"] - (np.bincount(np.unique(d["week"], return_inverse=True)[1], d["y"]) / np.bincount(np.unique(d["week"], return_inverse=True)[1]))[np.unique(d["week"], return_inverse=True)[1]] for n, d in D.items()}
    rules(table(D, base, M))
    print("clock hour of the day taken out")
    H = {}
    for n, d in D.items():
        h = (d["t"] % 24).astype(int)
        z = Z[n]
        H[n] = z - (np.bincount(h, z, 24) / np.maximum(np.bincount(h, minlength=24), 1))[h]
    rules(table(D, base, H))


if __name__ == "__main__":
    {"count": count, "power": power, "score": score}[sys.argv[1]]()
