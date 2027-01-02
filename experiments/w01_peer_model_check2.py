"""Second recount (post hoc): the splits w01_peer_model_check.py left out.

Builds on w01_peer_model_check.py only (own CSV reading, selection, peers,
features and SciPy fit). Imports nothing from closing.py, w01_count_hazard.py,
w01_peer_model.py or the post hoc scripts. Adds its own reader for S01 and
covers splits A, D and D', the fits on other Dominica dates, the log-ratio form
and the ridge range of split B. Intervals: every multiset of groups with its
multinomial weight, no random draws.

python3 -I experiments/w01_peer_model_check2.py --dominica S01.csv --pacific S02.csv --out FILE
"""
import argparse
import csv
import hashlib
from collections import Counter
from itertools import combinations_with_replacement
from math import factorial
from pathlib import Path
from runpy import run_path

import numpy as np
from scipy.optimize import minimize

C1 = run_path(str(Path(__file__).resolve().with_name("w01_peer_model_check.py")))
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
# Tag prefixes and dates of the seven development dates (experiments/README.md).
DAY = {"2014-04-16": ("sw106a", "sw106b"), "2014-04-24": ("sw114a", "sw114b"),
       "2014-04-29": ("sw119a", "sw119b"), "2015-03-02": ("sw061b",),
       "2015-03-19": ("sw078a", "sw078b", "sw078c"), "2015-03-26": ("sw085a",),
       "2015-03-31": ("sw090a", "sw090b")}
TAG = {t: d for d, tags in DAY.items() for t in tags}


def dominica(path):
    """W01 steps 1-3 and the 2 ms rule for second views, from discoveries/closing.md."""
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    kept, out = [], []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for line, r in enumerate(csv.DictReader(fh), 2):
            tag, n = r["REC"][:6], int(r["nClicks"])
            if tag not in TAG or n < 9:
                continue
            g = np.array([float(r[f"ICI{i}"]) for i in range(1, n)])
            if any(d == TAG[tag] and t != tag and len(h) == len(g) and np.abs(h - g).max() < .002
                   for d, t, h in kept):
                continue
            kept.append((TAG[tag], tag, g))
            q = g[:8]
            if q.min() < .015 - 1e-8 or q[:2].max() > .23 + 1e-7:
                continue
            k = int(q[1] > q[0])
            pace = float(np.median(q[k + 1:k + 7] if q[k] >= .1 - 1e-10 else q[:6]))
            if .030 <= pace <= .060:
                out.append(dict(g=[float(x) for x in g], pace=pace, day=TAG[tag],
                                year=TAG[tag][:4], loc="", line=line))
    return out


def features(c, j, model):
    if model != "ratio":
        return C1["feats"](c, j, model)
    before = sum(c["g"][:j - 2])
    return C1["feats"](c, j, "R1") + [np.log(1 + c["g"][j - 2] / before)]


def fit(codas, model, ridge):
    X, y = [], []
    for c in codas:
        n = len(c["g"]) + 1
        for j in range(9, n + 1):
            X.append(features(c, j, model))
            y.append(float(n - j <= 2))
            if c["g"][j - 2] >= .1:
                break
    X, y = np.array(X), np.array(y)
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]

    def loss(w):
        s = Z @ w
        g = Z.T @ (1 / (1 + np.exp(-s)) - y)
        g[1:] += ridge * w[1:]
        return np.sum(np.logaddexp(0, s) - y * s) + ridge * np.sum(w[1:] ** 2) / 2, g
    w = minimize(loss, np.zeros(Z.shape[1]), jac=True, method="L-BFGS-B",
                 options=dict(maxiter=20000, maxfun=40000, gtol=1e-10, ftol=1e-15)).x
    return lambda codas, j: 1 / (1 + np.exp(-(np.c_[np.ones(len(codas)), (np.array(
        [features(c, j, model) for c in codas]) - mu) / sd] @ w)))


def interval(by_group):
    n = len(by_group)
    rows = []
    for pick in combinations_with_replacement(range(n), n):
        ways = factorial(n)
        for m in Counter(pick).values():
            ways //= factorial(m)
        rows.append((sum(by_group[i] for i in pick), ways))
    rows.sort()
    total, seen, ends = n ** n, 0, []
    for value, ways in rows:
        seen += ways
        while len(ends) < 2 and seen >= (.025, .975)[len(ends)] * total:
            ends.append(value)
    return ends


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    dom, pac = dominica(a.dominica), C1["read"](a.pacific)
    lines = []

    def log(s):
        print(s)
        lines.append(s)

    hit = lambda c, j: float(len(c["g"]) + 1 - j <= 2)

    def score(label, pool, group, train_for, models=("R1", "R2", "W"), ridge=1.0):
        cs = C1["cases"](pool)
        o = np.array([hit(c, j) - np.mean([hit(h, j) for h in P]) for c, j, P in cs])
        log(f"{label}: {len(cs)} matched, O {o.sum():+.2f}")
        for model in models:
            fits, e = {}, []
            for c, j, P in cs:
                g = c[group]
                if g not in fits:
                    fits[g] = fit(train_for(g), model, ridge)
                p = fits[g]([c] + P, j)
                e.append(p[0] - p[1:].mean())
            e = np.array(e)
            names = sorted({c[group] for c, _, _ in cs})
            lo, hi = interval([sum(x for x, (c, _, _) in zip(o - e, cs) if c[group] == n) for n in names])
            log(f"  {model:<5} expects {e.sum():+.2f}, share {e.sum() / o.sum():.3f}, O - E {lo:+.2f} to {hi:+.2f}")

    log(f"eligible: Dominica {len(dom)}, Pacific {len(pac)}")
    other_days = lambda d: [c for c in dom if c["day"] != d]
    other_years = lambda y: [c for c in pac if c["year"] != y]
    score("A, fit on Dominica, score the Pacific", pac, "year", lambda y: dom)
    score("D, fit on the Pacific, score Dominica", dom, "day", lambda d: pac, ("R1", "R2", "W", "ratio"))
    less = [c for c in dom if c["line"] not in (2494, 2496)]
    assert len(less) == len(dom) - 2
    score("D', as D without rows 2494 and 2496", less, "day", lambda d: pac)
    score("Dominica, fit on the other Dominica dates", dom, "day", other_days, ("R1", "R2", "W", "ratio"))
    score("Dominica, fit on the Pacific and the other Dominica dates", dom, "day", lambda d: pac + other_days(d))
    for r in (.1, 10.0):
        score(f"Dominica, other Dominica dates, ridge {r:g}", dom, "day", other_days, ("R2",), r)
    for r in (.1, 1.0, 3.0, 10.0, 100.0):
        score(f"B, other Pacific years, ridge {r:g}", pac, "year", other_years, ("R2",), r)
    score("B, other Pacific years, log ratio", pac, "year", other_years, ("ratio",))
    a.out.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
