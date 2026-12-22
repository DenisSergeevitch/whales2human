"""Independent recount for experiments/w01_count_hazard.py.

Reads the three CSVs directly (no closing.py), rebuilds the W01 selection,
the risk-set opportunities and all four models, fits them with SciPy
L-BFGS instead of Newton steps, and recomputes splits A, B, C and the
verdict. Requires numpy and scipy.

python3 -I experiments/w01_count_hazard_check.py S01.csv S02.csv S03.csv
"""
import csv
import hashlib
import sys
from collections import defaultdict
from statistics import median

import numpy as np
from scipy.optimize import minimize

SHA = {"S01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"}
TAGDAY = {"sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29",
          "sw061b": "2015-03-02", "sw078": "2015-03-19", "sw085a": "2015-03-26",
          "sw090": "2015-03-31"}
OK_TAGS = {"sw106a", "sw106b", "sw114a", "sw114b", "sw119a", "sw119b", "sw061b",
           "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b"}


def sha(path, key):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h != SHA[key]:
        sys.exit(f"{key} checksum mismatch {h}")


def pace_of(g):
    if len(g) < 8 or min(g[:8]) < 0.015 - 1e-8 or max(g[:2]) > 0.23 + 1e-7:
        return None
    first_long = 1 if g[1] > g[0] else 0
    if g[first_long] >= 0.1 - 1e-10:
        p = median(g[first_long + 1:first_long + 7])
    else:
        p = median(g[:6])
    return p if 0.030 <= p <= 0.060 else None


def read_dominica(path):
    sha(path, "S01")
    kept, seen = [], defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        tag = r["REC"][:6]
        n = int(r["nClicks"])
        if tag not in OK_TAGS or n < 9:
            continue
        day = TAGDAY.get(tag) or TAGDAY[tag[:5]]
        g = [float(r[f"ICI{i}"]) for i in range(1, n)]
        prior = seen[(day, len(g))]
        dup = any(t != tag and max(abs(x - y) for x, y in zip(g, h)) < 0.002 for t, h in prior)
        if dup:
            continue
        prior.append((tag, g))
        g = [round(x, 7) for x in g]
        p = pace_of(g)
        if p is not None:
            kept.append((day, "", g, p))
    return kept


def read_other(path, key):
    sha(path, key)
    kept = []
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        cols = sorted((int(k[3:]), v) for k, v in r.items() if k and k.startswith("ICI"))
        g = [float(v) if v not in ("", None) else 0.0 for _, v in cols]
        while g and g[-1] == 0:
            g.pop()
        p = pace_of(g)
        if p is not None:
            kept.append((r["date"], r.get("loc", ""), g, p))
    return kept


def rows(codas, model):
    X, y, who = [], [], []
    for ci, (_, _, g, p) in enumerate(codas):
        n = len(g) + 1
        for j in range(9, n + 1):
            c = g[j - 2]
            bins = [j == 10, j == 11, j == 12, 13 <= j <= 15, j >= 16]
            e0 = np.log(np.sum(g[:j - 2]))
            x = [float(b) for b in bins] + [np.log(p), e0, np.log(g[j - 3]),
                                            np.log(np.mean(g[j - 5:j - 2]))]
            if model not in ("R1", "R1T"):
                x.append(np.log(np.sum(g[:j - 1])))
            if model in ("W", "R1T"):  # R1T: post hoc after review
                x.append(float(c >= 0.1))
            if model == "C":
                x.append(np.log(c))
            X.append(x); y.append(float(n - j <= 2)); who.append(ci)
            if c >= 0.1:
                break
    return np.array(X), np.array(y), np.array(who)


def train(X, y, lam=1.0):
    m, s = X.mean(0), X.std(0)
    s[s == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - m) / s])

    def obj(w):
        z = Z @ w
        nll = np.sum(np.logaddexp(0, z) - y * z) + 0.5 * lam * np.sum(w[1:] ** 2)
        gr = Z.T @ (1 / (1 + np.exp(-z)) - y)
        gr[1:] += lam * w[1:]
        return nll, gr

    w = minimize(obj, np.zeros(Z.shape[1]), jac=True, method="L-BFGS-B",
                 options=dict(maxiter=5000, gtol=1e-10, ftol=1e-15)).x
    return lambda Xt: 1 / (1 + np.exp(-(np.column_stack([np.ones(len(Xt)), (Xt - m) / s]) @ w)))


def per_coda(tr, te, model, lam=1.0):
    f = train(*rows(tr, model)[:2], lam)
    X, y, who = rows(te, model)
    q = np.clip(f(X), 1e-12, 1 - 1e-12)
    loss = -(y * np.log2(q) + (1 - y) * np.log2(1 - q))
    return np.bincount(who, loss, minlength=len(te))


def date_means(te, v):
    d = defaultdict(list)
    for c, x in zip(te, v):
        d[c[0]].append(x)
    return {k: np.mean(d[k]) for k in sorted(d)}


def summarise(name, te, L):
    dm = {m: date_means(te, L[m]) for m in L}
    days = list(dm["R2"])
    diff = np.array([dm["R2"][d] - dm["W"][d] for d in days])
    r = np.random.default_rng(20261222)
    b = [diff[r.integers(0, len(diff), len(diff))].mean() for _ in range(9999)]
    print(f"{name}: codas {len(te)} dates {len(days)} | " +
          " ".join(f"{m} {np.mean(list(dm[m].values())):.5f}" for m in ("R1", "R2", "W", "C")) +
          f" | gain {diff.mean():+.5f} CI {np.percentile(b, 2.5):+.5f} {np.percentile(b, 97.5):+.5f}")
    return diff.mean()


def main():
    d = read_dominica(sys.argv[1])
    p = read_other(sys.argv[2], "S02")
    print(f"eligible Dominica {len(d)}, Pacific {len(p)}")
    models = ("R1", "R2", "W", "C")
    ga = summarise("A", p, {m: per_coda(d, p, m) for m in models})
    L = {m: np.zeros(len(p)) for m in models}
    for yr in sorted({c[0][:4] for c in p}):
        idx = [i for i, c in enumerate(p) if c[0][:4] == yr]
        tr = [c for c in p if c[0][:4] != yr]
        for m in models:
            L[m][idx] = per_coda(tr, [p[i] for i in idx], m)
    gb = summarise("B", p, L)
    if len(sys.argv) > 3:
        g = read_other(sys.argv[3], "S03")
        summarise("C", g, {m: per_coda(d + p, g, m) for m in models})
    print("recount verdict:", "FAIL" if ga <= 0 or gb <= 0 else "not FAIL (see safeguards)")


if __name__ == "__main__":
    main()
