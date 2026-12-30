"""Independent recount for plan.md, written apart from score.py.

Different loader (csv module for the CSVs, pandas only for the xlsx sheet),
vectorised feature construction per click position, and SciPy L-BFGS fitting.
Recomputes the primary losses, gains, bootstrap intervals and the verdict.

Usage: python3 -I experiments/slowdown-heldout/check.py DATA_DIR
"""
import csv
import hashlib
import math
import os
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize

DIGESTS = {
    "pacific_coda_data.csv": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S28V/rsos211737_si_002.xlsx": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
    "S782M/mediterranean_codas.csv": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
}


def digest(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def codas_from_records(records, nkey, keep=lambda r: True, group=None):
    """List of (gaps tuple, group) for codas of 3..10 clicks with positive gaps."""
    out = []
    for r in records:
        if not keep(r):
            continue
        try:
            n = int(float(r[nkey]))
        except (TypeError, ValueError):
            continue
        if n < 3 or n > 10:
            continue
        try:
            g = [float(r["ICI%d" % j]) for j in range(1, n)]
        except (TypeError, ValueError, KeyError):
            continue
        if any((not math.isfinite(x)) or x <= 0 for x in g):
            continue
        out.append((g, group(r) if group else None))
    return out


def features(codas):
    """One row per (coda, click k). Columns: 6 bins, log g1, log Ebefore,
    log Ethrough, log prev, log recent; plus slowdown flag, outcome, coda id."""
    F, flag, y, cid = [], [], [], []
    for ci, (g, _) in enumerate(codas):
        n = len(g) + 1
        cum = np.cumsum(g)
        for k in range(3, min(n, 9) + 1):
            cur = g[k - 2]
            before = g[: k - 2]
            onehot = [0.0] * 6
            if k >= 4:
                onehot[k - 4] = 1.0
            lo = max(0, k - 5)
            F.append(onehot + [math.log(g[0]), math.log(cum[k - 3]), math.log(cum[k - 2]),
                               math.log(g[k - 3]), math.log(sum(g[lo: k - 2]) / (k - 2 - lo))])
            srt = sorted(before)
            m = len(srt)
            med = srt[m // 2] if m % 2 else 0.5 * (srt[m // 2 - 1] + srt[m // 2])
            flag.append(1.0 if cur >= 2.0 * med else 0.0)
            y.append(1.0 if k == n else 0.0)
            cid.append(ci)
    return np.array(F), np.array(flag), np.array(y), np.array(cid)


def train(X, y, lam=1.0):
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd[sd == 0] = 1
    Z = (X - mu) / sd

    def obj(w):
        z = w[0] + Z @ w[1:]
        ll = np.sum(np.logaddexp(0, z) - y * z)
        q = 1 / (1 + np.exp(-z))
        g0 = np.sum(q - y)
        g = Z.T @ (q - y) + lam * w[1:]
        return ll + 0.5 * lam * np.sum(w[1:] ** 2), np.concatenate([[g0], g])

    r = minimize(obj, np.zeros(X.shape[1] + 1), jac=True, method="L-BFGS-B",
                 options={"maxiter": 5000, "gtol": 1e-10, "ftol": 1e-15})
    return mu, sd, r.x


def logloss_bits(model, X, y):
    mu, sd, w = model
    z = w[0] + ((X - mu) / sd) @ w[1:]
    # -log2 p(y) computed stably
    return (np.logaddexp(0, z) - y * z) / math.log(2)


def main():
    d = sys.argv[1]
    for rel, h in DIGESTS.items():
        assert digest(os.path.join(d, rel)) == h, rel
    with open(os.path.join(d, "pacific_coda_data.csv"), newline="") as f:
        dev = codas_from_records(csv.DictReader(f), "nclicks")
    sheet = pd.read_excel(os.path.join(d, "S28V/rsos211737_si_002.xlsx"), sheet_name="FULL")
    recs = sheet.to_dict("records")
    car = codas_from_records(recs, "NumClicks", keep=lambda r: r["Year"] in (2019, 2020),
                             group=lambda r: str(r["FVgrp"]))
    with open(os.path.join(d, "S782M/mediterranean_codas.csv"), newline="") as f:
        med = codas_from_records(csv.DictReader(f), "nclicks",
                                 keep=lambda r: r["codacontam"] == "clean",
                                 group=lambda r: r["grpvar"])
    print(f"codas: S02 {len(dev)}, S28V 2019-20 {len(car)}, S782M {len(med)}")
    Fd, sd_, yd, _ = features(dev)
    rival = train(Fd, yd)
    slow = train(np.column_stack([Fd, sd_]), yd)
    verdict_pass, verdict_rival = [], []
    for name, codas in (("S28V 2019-20", car), ("S782M", med)):
        F, s, y, cid = features(codas)
        lr = np.bincount(cid, weights=logloss_bits(rival, F, y), minlength=len(codas))
        lw = np.bincount(cid, weights=logloss_bits(slow, np.column_stack([F, s]), y),
                         minlength=len(codas))
        groups = {}
        for i, (_, gname) in enumerate(codas):
            groups.setdefault(gname, []).append(i)
        keys = sorted(groups)
        gr = np.array([lr[groups[k]].mean() for k in keys])
        gw = np.array([lw[groups[k]].mean() for k in keys])
        diff = gr - gw
        rng = np.random.default_rng(20261225)
        boots = [diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(9999)]
        lo, hi = np.percentile(boots, [2.5, 97.5])
        gain = diff.mean()
        print(f"{name}: codas {len(codas)}, opportunities {len(y)}, groups {len(keys)}, "
              f"R2 {gr.mean():.5f}, W {gw.mean():.5f}, gain {gain:+.5f} "
              f"({100 * gain / gr.mean():+.2f}%), 95% CI {lo:+.5f} to {hi:+.5f}")
        verdict_pass.append(gain > 0 and gain >= 0.01 * gr.mean() and lo > 0)
        verdict_rival.append(gain <= 0 or hi < 0.01 * gr.mean())
    if all(verdict_pass):
        v = "PASS"
    elif all(verdict_rival):
        v = "RIVAL EXPLAINS"
    else:
        v = "INCONCLUSIVE"
    print("recount verdict:", v)


if __name__ == "__main__":
    main()
