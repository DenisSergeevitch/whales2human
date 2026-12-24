"""Independent T-1241 joins, labels and fits. Same inputs as buzz_pulse.py."""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy.optimize import minimize
from scipy.special import expit

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == (
    "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
obj = rdata.read_rda(path)
m = obj["mtab"].copy()
m["ok"] = obj["fitBool_baseline"]
rows, h, c = [], [], []


def windows(name):
    g = m[m.ind == "sw19_"+name].sort_values("datetime")
    print(name, len(g), pd.to_datetime(g.datetime.iloc[[0, -1]], unit="s", utc=True).tolist())
    data = g[["datetime", "fluken", "depth_first", "BUZZ_pres", "ok"]].to_numpy(
        dtype=float, na_value=np.nan)
    for k in range(5, len(g)):
        t, s, z, b, valid = data[k-5:k+1].T
        if (np.all(np.diff(t) == 60) and np.all(valid[:-1] == 1)
                and np.isfinite(z).all() and np.isfinite(s[:-1]).all()
                and np.isin(b[:-1], [0, 1]).all()):
            yield (t[-1], k, g.index, data, [*s[:-1], z[-1], *np.diff(z), *b[:-1]])


for left, right in [("241a","241b"), ("244a","245a"), ("255b","255c"), ("259a","259b")]:
    views = {tag: list(windows(tag)) for tag in [left, right]}
    for a, b in [(left, right), (right, left)]:
        for u, i, ai, _, x in views[a]:
            if x[-1] + x[-2] != 1:
                continue
            for t, j, bi, data, y in views[b]:
                if not u+30 <= t < u+90 or y[5] < 20:
                    continue
                s, valid = data[:, 1], data[:, 4]
                if (j+1 >= len(s) or not np.all(valid[j:j+2] == 1)
                        or not np.isfinite(s[j:j+2]).all()):
                    continue

                def peak(k):
                    return int(s[k]-s[k-1] >= 2 and s[k]-s[k+1] >= 2)

                early = peak(j-5) if j >= 6 and valid[j-6] == 1 and np.isfinite(s[j-6]) else None
                rows.append((int(ai[i-1]), int(bi[j]), left, x[-1], peak(j), peak(j-4), early))
                h.append(y)
                c.append([*x[:-2], *y, t-u, abs(x[5]-y[5])])

d = pd.DataFrame(rows, columns="endRowA startRowB pair recent hit pre early".split())
print(d.groupby("recent").early.agg(["sum", "count"]))
for p in d.pair.unique():
    fit = (d.pair != p).to_numpy()
    for model, matrix, target in [("H", h, "hit"), ("C", c, "hit"), ("q", c, "recent")]:
        X = np.array(matrix)
        X = (X-X[fit].mean(0))/X[fit].std(0)
        X = np.column_stack([X, np.ones(len(d))])
        Y = d[target].to_numpy()[fit]

        def objective(w):
            z = X[fit] @ w
            penalty = np.r_[w[:-1], 0.]
            return (np.logaddexp(0, z).sum()-Y@z + 5*penalty@penalty,
                    X[fit].T@(expit(z)-Y) + 10*penalty)

        res = minimize(objective, np.zeros(X.shape[1]), jac=True, method="BFGS")
        assert np.max(abs(res.jac)) < 2e-5
        d.loc[~fit, model] = expit(X[~fit]@res.x)
odds = d.C/(1-d.C)*1.5**(d.recent-d.q)
d["F"] = odds/(1+odds)
keys = ["endRowA","startRowB"]
saved = pd.read_csv(sys.argv[2]).set_index(keys).sort_index()
test = d.set_index(keys).sort_index()
assert test.index.is_unique and saved.index.equals(test.index)
for col in ["pair", "hit", "pre", "recent"]:
    assert (saved[col] == test[col]).all()
for col in ["H", "C", "q", "F"]:
    np.testing.assert_allclose(saved[col], test[col], atol=1e-6, rtol=0)
print(len(d), d.hit.sum(), d[["H","C","F"]].sub(d.hit, axis=0).pow(2).groupby(d.pair).mean().mean())
