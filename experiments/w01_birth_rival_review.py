"""Post hoc, after the blind review: extends the separately written recount
(w01_birth_rival_check.py, imported; not the main scorer) to the descriptive
figures, re-derives the six withheld S05 rows from click times, and adds
small-cluster checks. Does not change the frozen verdict.

python3 -I experiments/w01_birth_rival_review.py --dominica S01.csv --pacific S02.csv --birth S05.csv
"""
import argparse
import csv
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from runpy import run_path

import numpy as np

K = run_path(str(Path(__file__).resolve().with_name("w01_birth_rival_check.py")))
_build = K["build"]


def build_c(codas, model, form):
    """The checker has no C model: C = R2 columns plus log current gap."""
    if model != "C":
        return _build(codas, model, form)
    X, Y, O = _build(codas, "R2", form)
    cur = [np.log(g[j - 2]) for (_, g, _) in codas for j in range(9, len(g) + 2)
           if all(g[k - 2] < 0.1 for k in range(9, j))]
    return np.c_[X, cur], Y, O


K["build"] = build_c
K["train_predict"].__globals__["build"] = build_c


def shared_rows(path):
    """Eligible S05 rows sharing any click time (to 1 microsecond) with another row of the same recording."""
    times, elig = {}, set()
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for line, r in enumerate(csv.DictReader(fh), 2):
            g = [Decimal(r[f"ICI{i}"]) for i in range(1, 40)]
            while g and g[-1] == 0:
                g.pop()
            t = [Decimal(r["TfS"])]
            for x in g:
                t.append(t[-1] + x)
            times[line] = (r["Recording"], {round(x, 6) for x in t})
            gg = [round(x * 10**9) / 10**9 for x in g]
            if len(gg) >= 8 and K["pace_of"](gg) is not None and K["pace_of"]([round(x, 7) for x in gg]) is not None:
                elig.add(line)
    by_rec = {}
    for line, (rec, ts) in times.items():
        by_rec.setdefault(rec, []).append((line, ts))
    out = set()
    for rec, lst in by_rec.items():
        owner = {}
        for line, ts in lst:
            for x in ts:
                owner.setdefault(x, set()).add(line)
        for line, ts in lst:
            if line in elig and any(len(owner[x]) > 1 for x in ts):
                out.add(line)
    return sorted(out), len(elig)


def acc_split(tr, te, model):
    X, Y, O = K["build"](tr, model, "frozen")
    m, s = X.mean(0), X.std(0); s[s == 0] = 1
    # reuse checker fit through train_predict's internals: refit here identically
    from scipy.optimize import minimize
    Z = np.c_[np.ones(len(X)), (X - m) / s]

    def obj(w):
        z = Z @ w
        return (np.sum(np.logaddexp(0, z) - Y * z) + 0.5 * np.sum(w[1:] ** 2),
                Z.T @ (1 / (1 + np.exp(-z)) - Y) + np.r_[0, w[1:]])
    w = minimize(obj, np.zeros(Z.shape[1]), jac=True, method="L-BFGS-B",
                 options=dict(maxiter=10000, gtol=1e-10, ftol=1e-15)).x
    Xt, Yt, Ot = K["build"](te, model, "frozen")
    p = 1 / (1 + np.exp(-(np.c_[np.ones(len(Xt)), (Xt - m) / s] @ w)))
    trig = np.array([g[j - 2] >= 0.1 for (_, g, _) in te for j in range(9, len(g) + 2)
                     if all(g[k - 2] < 0.1 for k in range(9, j))])
    assert len(trig) == len(Yt)
    a = (p >= 0.5) == (Yt == 1)
    p = np.clip(p, 1e-12, 1 - 1e-12)
    bits = -(Yt * np.log2(p) + (1 - Yt) * np.log2(1 - p))
    return a.mean(), a[trig].mean(), bits[trig].sum() / len(te), bits[~trig].sum() / len(te)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--birth", type=Path, required=True)
    a = ap.parse_args()
    shared, n_elig = shared_rows(a.birth)
    print(f"S05 eligible {n_elig}; rows sharing a click time within the recording: {shared}")
    dom, pac = K["dominica"](a.dominica), K["pacific"](a.pacific)
    tr = dom + pac
    te, _, _ = K["birth"](a.birth)

    def gain(train, test, model_b="W"):
        r = K["train_predict"](train, test, "R2")
        w = K["train_predict"](train, test, model_b)
        k, gr = K["grouped"](test, r)
        _, gw = K["grouped"](test, w)
        return k, gr, gw, r, w
    for nm, t in (("S01 dev only", dom), ("S02 only", pac)):
        _, gr, gw, _, _ = gain(t, te)
        print(f"train {nm}: gain {(gr-gw).mean():+.5f}")
    K["DROP"].clear()
    full, _, _ = K["birth"](a.birth)
    _, gr, gw, r, w = gain(tr, full)
    print(f"all {len(full)} rows: gain {(gr-gw).mean():+.5f}, coda-weighted {(r-w).mean():+.5f}")
    K["DROP"].update({1243, 2005, 2006, 2111, 4792, 4793})
    _, gr, gc, _, _ = gain(tr, te, "C")
    print(f"R2 - C {(gr-gc).mean():+.5f}")
    for m in ("R2", "W", "C"):
        acc, acct, bt, bo = acc_split(tr, te, m)
        print(f"{m}: accuracy {acc:.4f}, at trigger clicks {acct:.4f}; bits per coda trigger {bt:.5f}, other {bo:.5f}")
    keys, gr, gw, r, w = gain(tr, te)
    d = gr - gw
    n = np.array([sum(1 for c in te if c[0] == k) for k in keys])
    print(f"cluster sizes {sorted(n.tolist())}")
    two = [(np.delete(d, [i, j]).mean(), keys[i], keys[j]) for i, j in combinations(range(len(d)), 2)]
    print(f"omit two recordings: {min(two)[0]:+.5f} to {max(two)[0]:+.5f}; "
          f"{sum(1 for x in two if x[0] > 0)}/{len(two)} pairs leave a positive gain; "
          f"max without {max(two)[1]} and {max(two)[2]}")
    big = n >= 4
    print(f"recordings with >=4 codas ({big.sum()}): gain {d[big].mean():+.5f}")
    rng = np.random.default_rng(7)
    b = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(9999)])
    print(f"bootstrap, other seed: {np.percentile(b, 2.5):+.5f} to {np.percentile(b, 97.5):+.5f}")
    cw = (r - w)
    owner = np.array([keys.index(c[0]) for c in te])
    bc = []
    for _ in range(9999):
        pick = rng.integers(0, len(keys), len(keys))
        idx = np.concatenate([np.where(owner == p)[0] for p in pick])
        bc.append(cw[idx].mean())
    print(f"coda-weighted gain {cw.mean():+.5f}, recording-cluster bootstrap {np.percentile(bc, 2.5):+.5f} to {np.percentile(bc, 97.5):+.5f}")


if __name__ == "__main__":
    main()
