"""POST HOC diagnostics for experiments/w01_count_hazard.py (never rescue criteria).

Written after the frozen FAIL. Reports:
 1. W01 trigger added to R1 (counting and tempo without the current total);
 2. at W01 trigger clicks, the observed hit rate vs the mean R2 probability;
 3. ridge 0.1 and 10 instead of 1.

python3 -I experiments/w01_count_hazard_diag.py S01.csv S02.csv
"""
import sys
from pathlib import Path
from runpy import run_path

import numpy as np

M = run_path(str(Path(__file__).resolve().with_name("w01_count_hazard.py")))
G = M["fit"].__globals__


def mats(codas, model):
    X, y, own, trig = [], [], [], []
    for ci, c in enumerate(codas):
        for _, f, yy in M["opportunities"](c):
            base = "R1" if model == "R1T" else model
            x = M["design"](f, base)
            if model == "R1T":
                x.append(f["trig"])
            X.append(x); y.append(yy); own.append(ci); trig.append(f["trig"])
    return np.array(X), np.array(y), np.array(own), np.array(trig)


def losses(tr, te, model):
    X, y, _, _ = mats(tr, model)
    par = M["fit"](X, y)
    Xt, yt, own, trig = mats(te, model)
    p = np.clip(M["predict"](par, Xt), 1e-12, 1 - 1e-12)
    ll = -(yt * np.log2(p) + (1 - yt) * np.log2(1 - p))
    out = np.zeros(len(te)); np.add.at(out, own, ll)
    return out, p, yt, trig, own


def date_gain(te, a, b):
    da, db = M["by_date"](te, a), M["by_date"](te, b)
    return float(np.mean([da[d] - db[d] for d in da]))


def splits(dom, pac):
    yield "A", [(dom, pac, list(range(len(pac))))]
    parts = []
    for yr in sorted({c["year"] for c in pac}):
        idx = [i for i, c in enumerate(pac) if c["year"] == yr]
        parts.append(([c for c in pac if c["year"] != yr], [pac[i] for i in idx], idx))
    yield "B", parts


def run(dom, pac, models):
    res = {}
    for name, parts in splits(dom, pac):
        out = {m: np.zeros(len(pac)) for m in models}
        trigp = {m: [] for m in models}
        for tr, te, idx in parts:
            for m in models:
                l, p, y, t, own = losses(tr, te, m)
                out[m][idx] = l
                trigp[m] += list(zip(p[t == 1], y[t == 1], [te[o]["day"] for o in own[t == 1]]))
        res[name] = (out, trigp)
    return res


def main():
    dom = M["load"]("dominica", Path(sys.argv[1]))
    pac = M["load"]("pacific", Path(sys.argv[2]))
    res = run(dom, pac, ("R1", "R1T", "R2", "W"))
    for name, (out, trigp) in res.items():
        print(f"\nSplit {name}")
        print(f"  1. gain R1 - (R1 + trigger): {date_gain(pac, out['R1'], out['R1T']):+.5f} bits per coda (dates equal)")
        print(f"     gain R2 - W (frozen):      {date_gain(pac, out['R2'], out['W']):+.5f}")
        for m in ("R1", "R2", "W"):
            arr = np.array([(p, y) for p, y, _ in trigp[m]])
            print(f"  2. at {len(arr)} trigger clicks: hit rate {arr[:,1].mean():.4f}, mean {m} probability {arr[:,0].mean():.4f}")
    for lam in (0.1, 10.0):
        G["RIDGE"] = lam
        r = run(dom, pac, ("R2", "W"))
        print(f"\n3. ridge {lam}: gain R2-W A {date_gain(pac, r['A'][0]['R2'], r['A'][0]['W']):+.5f}, "
              f"B {date_gain(pac, r['B'][0]['R2'], r['B'][0]['W']):+.5f}")
    G["RIDGE"] = 1.0


if __name__ == "__main__":
    main()
