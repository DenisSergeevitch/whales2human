"""Rebuild T-1265 decisions by direct UTC comparisons, then refit with BFGS."""

import hashlib
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy.optimize import minimize
from scipy.special import expit, logit

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"


def retraced(depth):
    # Half of travel in excess of net displacement is the shorter leg.
    travel = sum(abs(a - b) for a, b in itertools.pairwise(depth))
    return int(travel - abs(depth[-1] - depth[0]) >= 20)


def features(track, end, donor):
    w = track[end - 5 : end + 1]
    if len(w) != 6 or not all(row.use == 1 for row in w[:-1]):
        return None
    depth = [row.depth_first for row in w]
    flags = [row.BUZZ_pres for row in w[:-1]]
    strokes = [row.fluken for row in w[:-1]]
    if not np.isfinite(depth + strokes).all() or not set(flags) <= {0, 1}:
        return None
    return [
        *strokes,
        *np.diff(depth),
        depth[-1],
        retraced(depth[-4:]),
        *(flags[:3] if donor else flags),
    ]


def rebuild(data):
    table = data["mtab"]
    table["use"] = data["fitBool_baseline"]

    def track(key):
        series = table[table.ind == "sw19_" + key]
        cols = ["datetime", "depth_first", "fluken", "BUZZ_pres", "use"]
        return list(series[cols].astype(float).itertuples())

    rows, marks, future = [], set(), set()
    for left, right in [
        ("241a", "241b"),
        ("244a", "245a"),
        ("255b", "255c"),
        ("259a", "259b"),
    ]:
        for a, b in [(left, right), (right, left)]:
            donor, focal = track(a), track(b)
            times = np.array([r.datetime for r in donor])
            for j, r in enumerate(focal):
                lag = r.datetime - times
                valid = np.flatnonzero((lag >= 30) & (lag < 90))
                if not len(valid) or j < 5 or j + 3 >= len(focal) or r.depth_first < 20:
                    continue
                (i,) = valid
                if i < 5:
                    continue
                pos = [donor[i - 2].BUZZ_pres, donor[i - 1].BUZZ_pres]
                if pos not in ([0, 1], [1, 0]):
                    continue
                h = features(focal, j, False)
                extra = features(donor, i, True)
                if h is None or extra is None:
                    continue
                if not all(v.use == 1 for v in focal[j : j + 3]):
                    continue
                depth = [v.depth_first for v in focal[j - 3 : j + 4]]
                if not np.isfinite(depth[3:]).all():
                    continue
                pre = [v.depth_first for v in focal[j - 7 : j - 3]]
                assert (
                    j >= 7
                    and np.isfinite(pre).all()
                    and all(v.use == 1 for v in focal[j - 7 : j - 4])
                )
                mark = donor[i - 2 + int(pos[1])].Index
                marks.add(mark)
                future.update(v.Index for v in focal[j : j + 3])
                c = h + extra + [lag[i], abs(r.depth_first - donor[i].depth_first)]
                rows.append(
                    {
                        "pair": left,
                        "A": a,
                        "B": b,
                        "lastA": int(donor[i - 1].Index),
                        "startB": int(r.Index),
                        "recent": int(pos[1]),
                        "hit": retraced(depth[3:]),
                        "pre": retraced(pre),
                        "prior": retraced(depth[:4]),
                        "mark": mark,
                        "margin": min(
                            i - 5, j - 5, len(donor) - 1 - i, len(focal) - 1 - j - 3
                        ),
                        "own": h,
                        "both": c,
                    }
                )
    print("Distinct marked minutes and outcome steps", len(marks), len(future))
    return pd.DataFrame(rows).sort_values("startB").reset_index(drop=True)


def fit(x, y, test):
    train = x[~test]
    scale = train.std(0)
    scale[scale == 0] = 1
    design = np.c_[(x - train.mean(0)) / scale, np.ones(len(x))]
    X, Y = design[~test], y[~test]

    def objective(coef):
        eta = X @ coef
        penalty = np.r_[coef[:-1], 0.0]
        return (
            np.logaddexp(0, eta).sum() - Y @ eta + 5 * (penalty @ penalty),
            X.T @ (expit(eta) - Y) + 10 * penalty,
        )

    result = minimize(
        objective, np.zeros(X.shape[1]), method="BFGS", jac=True, options={"gtol": 1e-7}
    )
    assert np.abs(result.jac).max() < 1e-4
    return expit(design[test] @ result.x)


def check(source, output):
    if hashlib.sha256(source.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong S160W release")
    d = rebuild(rdata.read_rda(source))
    saved = pd.read_csv(output).sort_values("startB").reset_index(drop=True)
    for col in d.columns.drop(["own", "both", "margin", "mark"]):
        np.testing.assert_array_equal(d[col], saved[col])
    for key in d.pair.unique():
        test = d.pair.to_numpy() == key
        for model, x, y in [
            ("H", "own", "hit"),
            ("C", "both", "hit"),
            ("q", "both", "recent"),
        ]:
            d.loc[test, model] = fit(np.array(d[x].tolist()), d[y].to_numpy(), test)
    d["F"] = expit(logit(d.C) + np.log(1.5) * (d.recent - d.q))
    np.testing.assert_allclose(d[list("HCqF")], saved[list("HCqF")], atol=1e-6, rtol=0)
    np.testing.assert_array_equal((d.F >= 0.5) != d.hit, saved.miss)
    loss = -np.log(1 - d[list("HCF")].sub(d.hit, axis=0).abs())
    print(len(d), "windows", d.hit.sum(), "hits", loss.groupby(d.pair).mean().mean())
    print("Miss counts", ((d[list("HCF")] >= 0.5).ne(d.hit, axis=0)).sum())
    for name, keep in [
        ("single use", ~d.mark.duplicated(keep=False)),
        ("interior", d.margin >= 10),
    ]:
        print(name, keep.sum(), loss[keep].groupby(d.pair).mean().mean())


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
