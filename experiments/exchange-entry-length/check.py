"""Independent recount of the primary result (pandas + scipy, written separately from score.py).

Rebuilds exchanges, K, censoring, features and both penalized logistic fits from the CSV,
then recomputes the held-out gain, date bootstrap, within-date shuffle tail and verdict.
Usage: python3 -I check.py PATH/sperm-whale-dialogues.csv
"""
import hashlib
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize

path = sys.argv[1]
assert hashlib.sha256(open(path, "rb").read()).hexdigest() == \
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
df = pd.read_csv(path, usecols=["REC", "Duration", "Whale", "TsTo"])
df["line"] = df.index + 2
dates = {"sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29", "sw061": "2015-03-02",
         "sw078": "2015-03-19", "sw085": "2015-03-26", "sw090": "2015-03-31",
         "sw091": "2015-04-01", "sw097": "2015-04-07", "sw100": "2015-04-10", "sw115": "2016-04-24",
         "sw133": "2016-05-12", "sw134": "2016-05-13"}
test_dates = {"2015-04-01", "2015-04-07", "2015-04-10", "2016-04-24", "2016-05-12", "2016-05-13"}
df["date"] = df.REC.str[:5].map(dates)
df = df.dropna(subset=["date"]).sort_values(["REC", "TsTo"], kind="stable")
G = 10.0
recs = []
for rec, g in df.groupby("REC", sort=False):
    g = g.reset_index(drop=True)
    g["xid"] = (g.TsTo.diff() > G).cumsum()
    last_x = g.xid.iloc[-1]
    for xid, x in g.groupby("xid"):
        opener = x.Whale.iloc[0]
        other = np.flatnonzero(x.Whale.values != opener)
        if len(other) == 0:
            continue
        k = other[0]
        pre = x.iloc[:k]
        ent = x.iloc[k]
        t0 = x.TsTo.iloc[0]
        prior = ((g.TsTo >= t0 - 120) & (g.TsTo < t0)).sum()
        recs.append(dict(date=g.date.iloc[0], rec=rec, nA=k,
                         pace=(pre.TsTo.iloc[-1] - pre.TsTo.iloc[0]) / (k - 1) if k > 1 else np.nan,
                         durA=pre.Duration.iloc[-1], T=ent.TsTo - t0,
                         gap=ent.TsTo - (pre.TsTo.iloc[-1] + pre.Duration.iloc[-1]),
                         Aw=int(opener == 1), Bw=int(ent.Whale == 1), prior=prior,
                         first=int(x.index[0] == 0), further=len(x) - k - 1, atend=int(xid == last_x)))
X = pd.DataFrame(recs)
X["test"] = X.date.isin(test_dates)
K = max(2, int(np.ceil(X.loc[~X.test, "further"].median())))
X["Y"] = (X.further >= K).astype(int)
X = X[~((X.atend == 1) & (X.further < K))].copy()
pm = np.log(X.loc[~X.test, "pace"]).mean()
X["lp"] = np.log(X.pace).fillna(pm)
X["single"] = X.pace.isna().astype(int)
X["E"] = X.gap.clip(-2, 10)
cols = ["lnA", "lp", "single", "ldur", "lT", "Aw", "Bw", "lprior", "first", "E"]
X["lnA"], X["ldur"], X["lT"], X["lprior"] = np.log(X.nA), np.log(X.durA), np.log1p(X["T"]), np.log1p(X.prior)
dev, te = X[~X.test], X[X.test]
mu, sd = dev[cols].mean(), dev[cols].std(ddof=0).replace(0, 1)
Zd, Zt = ((dev[cols] - mu) / sd).values, ((te[cols] - mu) / sd).values


def fitpen(Z, y):
    A = np.column_stack([np.ones(len(Z)), Z])

    def f(b):
        eta = A @ b
        return np.sum(np.logaddexp(0, eta) - y * eta) + 0.5 * np.sum(b[1:] ** 2)
    return minimize(f, np.zeros(A.shape[1]), method="BFGS", options={"gtol": 1e-9}).x


def nll(b, Z, y):
    eta = np.column_stack([np.ones(len(Z)), Z]) @ b
    return np.logaddexp(0, eta) - y * eta


yd, yt = dev.Y.values, te.Y.values
bR, bF = fitpen(Zd[:, :-1], yd), fitpen(Zd, yd)
lR = nll(bR, Zt[:, :-1], yt)
gain = lR - nll(bF, Zt, yt)
print(f"K={K} dev used {len(dev)} test scored {len(te)} dates {te.date.nunique()}")
print(f"mean gain {gain.mean():+.5f}  cue coef {bF[-1]:+.4f}")
dd = te.date.values
ud = sorted(set(dd))
S = np.array([gain[dd == d].sum() for d in ud])
N = np.array([(dd == d).sum() for d in ud])
rng = np.random.default_rng(1)
draws = rng.integers(0, len(ud), (10000, len(ud)))
bs = S[draws].sum(1) / N[draws].sum(1)
lo, hi = np.percentile(bs, [2.5, 97.5])
rng2 = np.random.default_rng(2)
hits = 0
for _ in range(10000):
    Zs = Zt.copy()
    for d in ud:
        ix = np.flatnonzero(dd == d)
        Zs[ix, -1] = Zt[rng2.permutation(ix), -1]
    hits += (lR - nll(bF, Zs, yt)).mean() >= gain.mean()
print(f"date bootstrap 95% {lo:+.5f} .. {hi:+.5f}; shuffle tail {hits / 10000:.4f}")
if gain.mean() <= 0 or bF[-1] > 0:
    v = "FAIL"
elif len(te) >= 30 and te.date.nunique() >= 4 and lo > 0 and hits / 10000 < 0.05:
    v = "HELD"
else:
    v = "INCONCLUSIVE"
print("VERDICT", v, "| underpowered (<30 scored)" if len(te) < 30 else "")
