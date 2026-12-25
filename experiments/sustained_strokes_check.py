"""Rebuild #1114 from A's minute ends, with separate joins and SciPy fits."""
import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy.optimize import minimize
from scipy.special import expit

DIGEST = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = [("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b")]


def boundaries(m, name):
    g = m[m.ind == "sw19_" + name].sort_values("datetime")
    if not g.datetime.diff().iloc[1:].eq(60).all():
        raise ValueError("Broken time grid")
    # Make shifted columns before filtering, retaining original R row IDs.
    z, s, u = g.depth_first, g.fluken, g.BUZZ_pres
    valid = g.base & np.isfinite(z)
    full = valid & np.isfinite(s) & u.isin([0, 1])
    frame = pd.DataFrame(dict(time=g.datetime, row=g.index, depth=z))
    for k in range(1, 6):
        frame[f"s{k}"] = s.shift(k)
    frame["median"] = s.shift().rolling(3).median()
    frame["d1"], frame["d2"], frame["d5"] = z.diff(), z.diff().shift(), z.diff(5)
    frame["recent"], frame["mean"] = u.shift(), u.shift().rolling(5).mean()
    frame["old1"], frame["old2"] = u.shift(5), u.shift(4)
    frame["fresh"] = u.shift(2).eq(0) & u.shift(3).eq(0)
    frame["cue_row"] = g.index.to_series().shift()
    frame["follow"] = g.base.shift(-1, fill_value=False) & np.isfinite(s) & np.isfinite(s.shift(-1))
    frame["y"] = (s > frame["median"]) & (s.shift(-1) > frame["median"])
    return frame[valid & full.shift().rolling(5).sum().eq(5)]


def rebuild(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected S160W Supplementary_data.Rdata")
    src = rdata.read_rda(path)
    m = src["mtab"].assign(base=np.asarray(src["fitBool_baseline"], dtype=bool))
    parts = []
    for left, right in PAIRS:
        for a, b in [(left, right), (right, left)]:
            sender, receiver = boundaries(m, a), boundaries(m, b)
            # First possible B boundary >= 30 s later. The half-open
            # 60 s matching interval admits at most one on this grid.
            sender = sender[sender.fresh].add_prefix("a_")
            sender["earliest"] = sender.a_time + 30
            joined = pd.merge_asof(sender, receiver, left_on="earliest",
                                   right_on="time", direction="forward")
            joined["lag"] = (joined.time - joined.a_time).round(3)
            keep = ((joined.lag < 90) & (joined.depth >= 100)
                    & (joined.s1 <= joined["median"]) & joined.follow.eq(True))
            d = joined.loc[keep].copy()
            d["pair"] = left[:3]
            d["ar"], d["br"] = d.a_cue_row.astype("int64"), d.row.astype("int64")
            d["cue"], d["y"] = d.a_recent.astype("int64"), d.y.astype("int64")
            d["gap"] = d.depth - d.a_depth
            d["distance"] = d.gap.abs()
            parts.append(d)
    return pd.concat(parts, ignore_index=True)


def fit(train, test, columns, target):
    x, new = (d[columns].to_numpy(float) for d in (train, test))
    y = train[target].to_numpy(float)
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    design = np.column_stack([np.ones(len(x)), (x - mu) / sd])

    def objective(w):
        z = design @ w
        value = np.logaddexp(0, z).sum() - y @ z + 5 * (w[1:] @ w[1:])
        gradient = design.T @ (expit(z) - y)
        gradient[1:] += 10 * w[1:]
        return value, gradient

    result = minimize(objective, np.zeros(design.shape[1]), method="BFGS",
                      jac=True, options={"gtol": 1e-8})
    if np.max(np.abs(result.jac)) > 1e-5:
        raise RuntimeError(result.message)
    return result.x[0] + ((new - mu) / sd) @ result.x[1:]


def check(d, csv):
    motion = "depth s1 s2 s3 s4 s5 median d1 d2 d5".split()
    own = motion + ["recent", "mean"]
    both = own + ["a_" + c for c in motion] + ["a_old1", "a_old2", "gap", "distance", "lag"]
    for group, test in d.groupby("pair"):
        train = d[d.pair != group]
        h = fit(train, test, own, "y")
        c = fit(train, test, both, "y")
        q = expit(fit(train, test, both, "cue"))
        f = c + np.log(1.5) * (test.cue.to_numpy() - q)
        d.loc[test.index, ["p_H", "p_C", "q", "p_F"]] = np.column_stack(
            [expit(h), expit(c), q, expit(f)])
    for model in "HCF":
        p = d["p_" + model]
        d[model] = -np.log(np.where(d.y, p, 1 - p))
    print(d.groupby(["pair", "cue"]).y.agg(["sum", "size"]))
    scores = d.groupby("pair")[list("HCF")].mean()
    print(scores.to_string(float_format="%.9f"))
    print("Equal pairs", scores.mean().round(9).to_dict())
    if csv:
        ref = pd.read_csv(csv, dtype={"pair": str})
        keys = ["pair", "ar", "br", "cue", "y"]
        cols = ["p_H", "p_C", "q", "p_F"]
        x, y = (g.set_index(keys, verify_integrity=True).sort_index()[cols] for g in (d, ref))
        pd.testing.assert_index_equal(x.index, y.index)
        np.testing.assert_allclose(x, y, atol=1e-7, rtol=0, equal_nan=False)
        print("Matched", len(x), "cases. Max absolute difference", (x - y).abs().max().max())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    check(rebuild(args.file), args.compare)
