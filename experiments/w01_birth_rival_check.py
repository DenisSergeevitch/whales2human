"""Separately written recount of w01_birth_rival.py (does not import closing.py or
w01_count_hazard.py). Reads the three CSVs itself, rebuilds the W01 selection,
features and opportunities, fits with SciPy L-BFGS, and recomputes the primary
gain, bootstrap, omit-one, sensitivities and verdict.

python3 -I experiments/w01_birth_rival_check.py --dominica S01.csv --pacific S02.csv --birth S05.csv
"""
import argparse
import csv
import hashlib
from decimal import Decimal
from pathlib import Path
from statistics import median

import numpy as np
from scipy.optimize import minimize

HASH = {"dominica": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        "pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
        "birth": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"}
DEV = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
       "sw114b": "2014-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29",
       "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
       "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
       "sw090b": "2015-03-31"}
DROP = {1243, 2005, 2006, 2111, 4792, 4793}


def check(path, key):
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    if h != HASH[key]:
        raise SystemExit(f"{path} hash {h} differs")


def pace_of(g):
    q = g[:8]
    if len(q) < 8 or min(q) < 0.015 - 1e-8 or max(q[0], q[1]) > 0.23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    p = median(q[k + 1:k + 7]) if q[k] >= 0.1 - 1e-10 else median(q[:6])
    return p if 0.030 <= p <= 0.060 else None


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        yield from enumerate(csv.DictReader(fh), 2)


def dominica(path):
    check(path, "dominica")
    out, kept = [], {}
    for _, r in rows(path):
        tag = r["REC"][:6]
        n = int(r["nClicks"])
        if tag not in DEV or n < 9:
            continue
        ici = [float(r[f"ICI{i}"]) for i in range(1, n)]
        t = [float(r["TsTo"])]
        for x in ici:
            t.append(t[-1] + x)
        g = [t[i + 1] - t[i] for i in range(len(ici))]
        day = DEV[tag]
        lst = kept.setdefault((day, len(g)), [])
        dup = any(o != tag and max(abs(a - b) for a, b in zip(g, og)) < 0.002 for o, og in lst)
        if dup:
            continue
        lst.append((tag, g))
        if pace_of(g) is None:
            continue
        g = [round(x, 7) for x in g]
        p = pace_of(g)
        if p is not None:
            out.append((day, g, p))
    return out


def pacific(path):
    check(path, "pacific")
    out = []
    for _, r in rows(path):
        g = [float(v or 0) for k, v in r.items() if k.startswith("ICI")]
        while g and g[-1] == 0:
            g.pop()
        if len(g) < 8:
            continue
        p = pace_of(g)
        if p is not None:
            out.append((r["date"], g, p))
    return out


def birth(path):
    check(path, "birth")
    out, elig, bad = [], 0, 0
    for line, r in rows(path):
        g = [round(Decimal(r[f"ICI{i}"]) * 10**9) / 10**9 for i in range(1, 40)]
        while g and g[-1] == 0:
            g.pop()
        if len(g) < 8 or pace_of(g) is None:
            continue
        g = [round(x, 7) for x in g]
        p = pace_of(g)
        if p is None:
            continue
        elig += 1
        if line in DROP:
            continue
        if min(g) <= 0:
            bad += 1
            continue
        out.append((r["Recording"], g, p))
    return out, elig, bad


def opps(g, p, model, form):
    """Rows for clicks 9..first gap>=0.1 s (inclusive) or the last click."""
    n = len(g) + 1
    X, Y = [], []
    for j in range(9, n + 1):
        cur = g[j - 2]
        eb = sum(g[:j - 2])
        en = eb + cur
        bins = [int(j == 10), int(j == 11), int(j == 12), int(13 <= j <= 15), int(j >= 16)]
        row = bins + [np.log(p), np.log(eb), np.log(g[j - 3]), np.log(np.mean(g[j - 5:j - 2]))]
        if model != "R1":
            row.append(np.log(en) if form == "frozen" else np.log(en / eb))
        if model == "W":
            row.append(float(cur >= 0.1))
        X.append(row)
        Y.append(1.0 if n - j <= 2 else 0.0)
        if cur >= 0.1:
            break
    return X, Y


def build(codas, model, form):
    X, Y, O = [], [], []
    for i, (_, g, p) in enumerate(codas):
        x, y = opps(g, p, model, form)
        X += x; Y += y; O += [i] * len(y)
    return np.array(X), np.array(Y), np.array(O)


def train_predict(tr, te, model, ridge=1.0, form="frozen"):
    X, Y, _ = build(tr, model, form)
    m, s = X.mean(0), X.std(0)
    s[s == 0] = 1
    Z = np.c_[np.ones(len(X)), (X - m) / s]

    def obj(w):
        z = Z @ w
        nll = np.sum(np.logaddexp(0, z) - Y * z) + 0.5 * ridge * np.sum(w[1:] ** 2)
        grad = Z.T @ (1 / (1 + np.exp(-z)) - Y)
        grad[1:] += ridge * w[1:]
        return nll, grad
    w = minimize(obj, np.zeros(Z.shape[1]), jac=True, method="L-BFGS-B",
                 options=dict(maxiter=10000, gtol=1e-10, ftol=1e-15)).x
    Xt, Yt, Ot = build(te, model, form)
    pr = 1 / (1 + np.exp(-(np.c_[np.ones(len(Xt)), (Xt - m) / s] @ w)))
    pr = np.clip(pr, 1e-12, 1 - 1e-12)
    bits = -(Yt * np.log2(pr) + (1 - Yt) * np.log2(1 - pr))
    per = np.bincount(Ot, bits, minlength=len(te))
    return per


def grouped(te, v):
    keys = sorted({c[0] for c in te})
    return keys, np.array([np.mean([x for c, x in zip(te, v) if c[0] == k]) for k in keys])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--birth", type=Path, required=True)
    a = ap.parse_args()
    tr = dominica(a.dominica) + pacific(a.pacific)
    te, elig, bad = birth(a.birth)
    print(f"train codas {len(tr)}; S05 eligible {elig}, scored {len(te)}, nonpositive excluded {bad}, "
          f"recordings {len({c[0] for c in te})}")
    res = {}
    for label, kw in (("primary", {}), ("ridge 0.1", dict(ridge=0.1)), ("ridge 10", dict(ridge=10.0)),
                      ("log-ratio", dict(form="ratio"))):
        r = train_predict(tr, te, "R2", **kw)
        w = train_predict(tr, te, "W", **kw)
        k, gr = grouped(te, r)
        _, gw = grouped(te, w)
        res[label] = (gr, gw, r, w)
        print(f"{label}: R2 {gr.mean():.5f} W {gw.mean():.5f} gain {(gr-gw).mean():+.5f}")
    gr, gw, r, w = res["primary"]
    d = gr - gw
    rng = np.random.default_rng(20261223)
    b = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(9999)])
    lo, hi = np.percentile(b, [2.5, 97.5])
    om = [np.delete(d, i).mean() for i in range(len(d))]
    print(f"bootstrap {lo:+.5f} to {hi:+.5f}; omit one {min(om):+.5f} to {max(om):+.5f}; "
          f"coda-weighted {(r-w).mean():+.5f}")
    ok = (d.mean() > 0 and lo > 0 and d.mean() >= 0.01 * gr.mean() and min(om) > 0
          and all((res[x][0] - res[x][1]).mean() > 0 for x in ("ridge 0.1", "ridge 10", "log-ratio"))
          and (r - w).mean() > 0)
    print("VERDICT:", "PASS" if ok else ("FAIL" if d.mean() <= 0 else "INCONCLUSIVE"))


if __name__ == "__main__":
    main()
