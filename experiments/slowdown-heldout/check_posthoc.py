"""POST HOC AFTER REVIEW (25 December 2026). Separate recount of diag.py's
within-ocean fits, built on check.py's loader and features (not on score.py),
plus the fix the review asked for: folds by social unit instead of by group,
so one unit's repertoire cannot sit in both training and test folds.

Prints, per test collection:
  - local 5-fold fit, folds by group (recount of diag.py) and by social unit;
  - frozen S02 slopes with only the intercept refitted on the other folds,
    for both fold schemes;
  - the plan's rules (pass / rival explains) applied to each local fit.
Also prints exclusion counts split by reason (review point 7).

Usage: python3 -I experiments/slowdown-heldout/check_posthoc.py DATA_DIR
"""
import csv
import math
import os
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check as C  # noqa: E402


def fit_intercept_only(model, X, y):
    mu, sd, w = model
    off = ((X - mu) / sd) @ w[1:]

    def f(b):
        z = b[0] + off
        return np.sum(np.logaddexp(0, z) - y * z), np.array([np.sum(1 / (1 + np.exp(-z)) - y)])

    r = minimize(f, np.array([w[0]]), jac=True, method="L-BFGS-B",
                 options={"gtol": 1e-12, "ftol": 1e-15})
    return mu, sd, np.concatenate([r.x, w[1:]])


def folds_for(labels):
    u = sorted(set(labels))
    rng = np.random.default_rng(20261225)
    perm = rng.permutation(np.array(u, dtype=object))
    return {lab: i % 5 for i, lab in enumerate(perm)}


def summarise(lr, lw, groups):
    keys = sorted(set(groups))
    pos = {k: [] for k in keys}
    for i, g in enumerate(groups):
        pos[g].append(i)
    a = np.array([lr[pos[k]].mean() for k in keys])
    b = np.array([lw[pos[k]].mean() for k in keys])
    d = a - b
    rng = np.random.default_rng(20261225)
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(9999)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    base = a.mean()
    g = d.mean()
    rule = ("PASS" if (g > 0 and g >= 0.01 * base and lo > 0) else
            "RIVAL EXPLAINS" if (g <= 0 or hi < 0.01 * base) else "INCONCLUSIVE")
    return f"R2 {base:.5f}, gain {g:+.5f} ({100 * g / base:+.2f}%), CI {lo:+.5f} to {hi:+.5f} [{100 * lo / base:+.2f}% to {100 * hi / base:+.2f}%] -> plan rule: {rule}"


def main():
    d = sys.argv[1]
    for rel, h in C.DIGESTS.items():  # added 26 December 2026, output unchanged
        assert C.digest(os.path.join(d, rel)) == h, rel
    with open(os.path.join(d, "pacific_coda_data.csv"), newline="") as f:
        dev = C.codas_from_records(csv.DictReader(f), "nclicks")
    sheet = pd.read_excel(os.path.join(d, "S28V/rsos211737_si_002.xlsx"), sheet_name="FULL")
    recs = [r for r in sheet.to_dict("records") if r["Year"] in (2019, 2020)]
    nc = pd.Series([r["NumClicks"] for r in recs])
    print(f"S28V 2019-20 rows {len(recs)}: 1-2 clicks {(nc < 3).sum()}, 11-12 clicks {(nc > 10).sum()}, "
          f"10 clicks (ending never scored) {(nc == 10).sum()}")

    def unit28(r):
        u = str(r["FVUnit"])
        return "UNK-" + str(r["FVgrp"]) if u == "UNK" else u

    car = C.codas_from_records(recs, "NumClicks", group=lambda r: (str(r["FVgrp"]), unit28(r)))
    with open(os.path.join(d, "S782M/mediterranean_codas.csv"), newline="") as f:
        mrec = [r for r in csv.DictReader(f) if r["codacontam"] == "clean"]
    nm = pd.Series([int(float(r["nclicks"])) for r in mrec])
    print(f"S782M clean rows {len(mrec)}: 10 clicks (ending never scored) {(nm == 10).sum()}")

    def unit78(r):
        s = r["socunit"]
        return "U-" + s if s not in ("", "NA", "nan") else "G-" + r["grpvar"]

    med = C.codas_from_records(mrec, "nclicks", group=lambda r: (r["grpvar"], unit78(r)))
    Fd, Sd, yd, _ = C.features(dev)
    frozen_r = C.train(Fd, yd)
    frozen_w = C.train(np.column_stack([Fd, Sd]), yd)
    for name, codas in (("S28V 2019-20", car), ("S782M", med)):
        F, S, y, cid = C.features(codas)
        FW = np.column_stack([F, S])
        grp = [codas[i][1][0] for i in range(len(codas))]
        unit = [codas[i][1][1] for i in range(len(codas))]
        print(f"\n== {name}: codas {len(codas)}, groups {len(set(grp))}, units {len(set(unit))}")
        for label, labs in (("folds by group", grp), ("folds by social unit", unit)):
            fmap = folds_for(labs)
            fold = np.array([fmap[labs[c]] for c in cid])
            loc = {"r": np.zeros(len(codas)), "w": np.zeros(len(codas))}
            rec = {"r": np.zeros(len(codas)), "w": np.zeros(len(codas))}
            for k in range(5):
                tr, te = fold != k, fold == k
                mr = C.train(F[tr], y[tr])
                mw = C.train(FW[tr], y[tr])
                loc["r"] += np.bincount(cid[te], C.logloss_bits(mr, F[te], y[te]), len(codas))
                loc["w"] += np.bincount(cid[te], C.logloss_bits(mw, FW[te], y[te]), len(codas))
                cr = fit_intercept_only(frozen_r, F[tr], y[tr])
                cw = fit_intercept_only(frozen_w, FW[tr], y[tr])
                rec["r"] += np.bincount(cid[te], C.logloss_bits(cr, F[te], y[te]), len(codas))
                rec["w"] += np.bincount(cid[te], C.logloss_bits(cw, FW[te], y[te]), len(codas))
            print(f"  local fit, {label}: " + summarise(loc["r"], loc["w"], grp))
            print(f"  frozen slopes + local intercept, {label}: " + summarise(rec["r"], rec["w"], grp))


if __name__ == "__main__":
    main()
