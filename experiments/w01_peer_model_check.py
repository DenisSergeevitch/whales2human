"""Separately written recount of split B in w01-peer-model-plan.md.

Reads the S02 CSV itself (no closing.py, no w01_count_hazard.py), rebuilds the
W01 selection, trigger and peers from the words of discoveries/closing.md and
the R1/R2/W features from theories/failed/w01-count-clock.md, fits with SciPy
L-BFGS, and recomputes O, E, the year bootstrap and the planned verdict.

python3 -I experiments/w01_peer_model_check.py --pacific S02.csv --out FILE
"""
import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def read(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    out = []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            g = [float(v or 0) for k, v in r.items() if k.startswith("ICI")]
            while g and g[-1] == 0:
                g.pop()
            if len(g) < 8:
                continue
            q = g[:8]
            if min(q) < 0.015 - 1e-8 or max(q[:2]) > 0.23 + 1e-7:
                continue
            k = 1 if q[1] > q[0] else 0
            base = q[k + 1:k + 7] if q[k] >= 0.1 - 1e-10 else q[:6]
            pace = float(np.median(base))
            if 0.030 <= pace <= 0.060:
                out.append(dict(g=g, pace=pace, day=r["date"], year=r["date"][:4],
                                loc=r["loc"]))
    return out


def feats(c, j, model):
    g = c["g"]
    cur, prev = g[j - 2], g[j - 3]
    eb = sum(g[:j - 2])
    x = [float(lo <= j < hi) for lo, hi in ((10, 11), (11, 12), (12, 13), (13, 16), (16, 999))]
    x += [np.log(c["pace"]), np.log(eb), np.log(prev), np.log(np.mean(g[j - 5:j - 2]))]
    if model != "R1":
        x.append(np.log(eb + cur))
    if model == "W":
        x.append(float(cur >= 0.1))
    return x


def training(codas, model):
    X, y = [], []
    for c in codas:
        n = len(c["g"]) + 1
        for j in range(9, n + 1):
            X.append(feats(c, j, model))
            y.append(float(n - j <= 2))
            if c["g"][j - 2] >= 0.1:
                break
    return np.array(X), np.array(y)


def fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]

    def f(w):
        s = Z @ w
        nll = np.sum(np.logaddexp(0, s) - y * s) + 0.5 * np.sum(w[1:] ** 2)
        p = 1 / (1 + np.exp(-s))
        gr = Z.T @ (p - y)
        gr[1:] += w[1:]
        return nll, gr
    w = minimize(f, np.zeros(Z.shape[1]), jac=True, method="L-BFGS-B",
                 options=dict(maxiter=5000, gtol=1e-10)).x
    return lambda Xn: 1 / (1 + np.exp(-(np.c_[np.ones(len(Xn)), (Xn - mu) / sd] @ w)))


def cases(codas):
    res = []
    days = {}
    for c in codas:
        days.setdefault(c["day"], []).append(c)
    for day in sorted(days):
        grp = days[day]
        for c in grp:
            g = c["g"]
            trig = [i for i in range(7, len(g)) if g[i] >= 0.1]
            if not trig:
                continue
            k = trig[0] + 1
            el = sum(g[:k])
            cand = []
            for h in grp:
                if len(h["g"]) >= k and max(h["g"][7:k]) < 0.1:
                    dt, dp = abs(sum(h["g"][:k]) - el), abs(h["pace"] - c["pace"])
                    if dt <= 0.1 and dp <= 0.01:
                        cand.append((dt + 4 * dp, h))
            cand.sort(key=lambda t: t[0])
            if cand:
                res.append((c, k + 1, [h for _, h in cand[:3]]))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    pac = read(a.pacific)
    cs = cases(pac)
    hit = lambda c, j: float(len(c["g"]) + 1 - j <= 2)
    o = np.array([hit(c, j) - np.mean([hit(h, j) for h in P]) for c, j, P in cs])
    lines = [f"eligible {len(pac)}, matched {len(cs)}, within two {int(sum(hit(c, j) for c, j, _ in cs))}, "
             f"expected {sum(np.mean([hit(h, j) for h in P]) for _, j, P in cs):.2f}, O {o.sum():+.2f}"]
    e = {}
    for model in ("R1", "R2", "W"):
        ev = np.zeros(len(cs))
        for yr in sorted({c["year"] for c, _, _ in cs}):
            pred = fit(*training([c for c in pac if c["year"] != yr], model))
            for i, (c, j, P) in enumerate(cs):
                if c["year"] == yr:
                    p = pred(np.array([feats(x, j, model) for x in [c] + P]))
                    ev[i] = p[0] - p[1:].mean()
        e[model] = ev
        lines.append(f"{model}: E {ev.sum():+.2f}, share {ev.sum() / o.sum():.3f}, residual {o.sum() - ev.sum():+.2f}")
    years = sorted({c["year"] for c, _, _ in cs})
    idx = {y: [i for i, (c, _, _) in enumerate(cs) if c["year"] == y] for y in years}
    rng = np.random.default_rng(20261226)
    U = []
    for _ in range(9999):
        pick = sum((idx[years[i]] for i in rng.integers(0, len(years), len(years))), [])
        U.append(o[pick].sum() - e["R2"][pick].sum())
    lo, hi = np.percentile(U, [2.5, 97.5])
    S = e["R2"].sum() / o.sum()
    lines.append(f"R2 residual 95% by year {lo:+.2f} to {hi:+.2f}")
    if S >= 0.75 and lo <= 0 <= hi:
        v = "the continuous gap accounts for the peer advantage"
    elif lo > 0 and S <= 0.5:
        v = "the peer advantage exceeds the continuous gap"
    else:
        v = "partial, undecided"
    lines.append("VERDICT (split B): " + v)
    print("\n".join(lines))
    a.out.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
