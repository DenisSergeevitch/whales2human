"""Independent primary-score check by joining shifted tables and fitting BFGS."""

from pathlib import Path
import hashlib

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit

BASE = Path(__file__).resolve().parents[2]


def table(season, skip):
    d = pd.read_csv(BASE / f"experiments/forecast/{season}.csv.gz")
    d["day"] = d.recording.str[8:16].astype(int)
    d["id"] = d.site.str.upper() + "-" + d.recording.str[4:7]
    d = d[d.depth.notna() & d.minute.between(0, 29)]
    d = d[~d.set_index(["id", "day"]).index.isin(skip)].copy()
    means = d.groupby(["id", "recording", "whale"]).depth.mean().reset_index()
    means["start"] = pd.to_datetime(means.recording.str[8:], format="%Y%m%dT%H%M%SZ")
    usual = {}
    for file, group in means.groupby("recording"):
        last = group.iloc[0]
        earlier = means[(means.id == last.id) & (means.start < last.start) &
                        (means.start >= last.start - pd.Timedelta(days=30))]
        if len(earlier) >= 5:
            usual[file] = earlier.depth.mean()
    d["u"] = d.recording.map(usual)
    d["depth"] = (d.depth * 10).round().astype(int)
    k = ["recording", "whale", "minute"]
    history = d[d.range <= 3500][k + ["depth", "bearing", "range", "rate", "u"]].dropna()
    both = history.copy()
    for j in (1, 2):
        older = history[k + ["depth", "bearing", "rate"]].copy()
        older["minute"] += j
        both = both.merge(older, on=k, suffixes=("", str(j)))
    b = both.copy()
    for j in (2, 3):
        next_depth = d[k + ["depth"]].copy()
        next_depth["minute"] -= j
        b = b.merge(next_depth, on=k, suffixes=("", "y" + str(j)))
    z = b.merge(both, on=["recording", "minute"], suffixes=("", "_a"))
    for col in ("bearing", "bearing1", "bearing2"):
        z = z[abs((z[col] - z[col + "_a"] + 180) % 360 - 180) >= 15]
    pos = (z.depth > z.depth1) & (z.depth1 > z.depth2) & (z.depth_a < z.depth1_a)
    neg = (z.depth < z.depth1) & (z.depth1 < z.depth2) & (z.depth_a > z.depth1_a)
    z = z[(pos | neg) & (z.depth1_a != z.depth2_a)].copy()
    s = np.sign(z.depth - z.depth1)
    z["turn"] = (s * (z.depth1_a - z.depth2_a) > 0).astype(int)
    z["y"] = (s * (z.depthy2 + z.depthy3 - 2*z.depth) < 0).astype(int)
    z["weight"] = 1 / z.groupby(k).whale.transform("size")
    z["weight"] /= z.groupby("recording").weight.transform("sum") * z.recording.nunique()
    cols = [s, z.depth / 10, s*(z.depth/10-z.u), abs(z.depth1-z.depth2)/10,
            abs(z.depth-z.depth1)/10, s*z.rate, s*z.rate1, s*(z.depth_a-z.depth)/10,
            abs(z.depth_a-z.depth1_a)/10, s*z.rate_a, z.range_a, z.range]
    return np.asarray(cols).T, z.weight.to_numpy(), z.y.to_numpy(), z.turn.to_numpy()


def main():
    for line in (BASE / "experiments/depth-order/inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((BASE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    flags = pd.read_csv(BASE / "experiments/which-animal/kinds.csv")
    skip = {(r.recorder[:3] + r.recorder[-4:], r.day) for r in flags.itertuples() if r.kind == "other"}
    train, wt, y, cue = table("2018-2019", skip)
    center = np.average(train, axis=0, weights=wt)
    scale = np.average((train-center)**2, axis=0, weights=wt)**.5
    x = (train-center)/scale

    def objective(beta):
        z = x @ beta[:-1] + beta[-1]
        err = (expit(z)-y)*wt
        return (np.sum(wt*(np.logaddexp(0, z)-y*z)) + .01*sum(beta[:-1]**2),
                np.r_[x.T @ err + .02*beta[:-1], err.sum()])

    optimum = minimize(objective, np.zeros(13), method="BFGS", jac=True, options={"gtol": 1e-11})
    if max(abs(optimum.jac)) > 1e-8:
        raise RuntimeError("fit did not converge")
    f = wt @ cue
    print("Training pairs", len(train))
    for season in ("2017-2018", "2019-2020"):
        test, w, obs, turn = table(season, skip)
        p = expit((test-center)/scale @ optimum.x[:-1] + optimum.x[-1])
        scores = [sum(w*(obs-p-d*.1*(1-p))**2) for d in (0, turn, f)]
        print(season, len(test), *[f"{v:.8f}" for v in scores])


if __name__ == "__main__":
    main()
