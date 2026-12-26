"""POST HOC (added 2026-12-25 after the blind review): separate recount of the three scored
sensitivities in score.py (G = 6 s, G = 15 s, one tag per date). Same pandas/scipy approach as
check.py, wrapped in a function; check.py and its saved output are unchanged.
Usage: python3 -I check_sens.py PATH/sperm-whale-dialogues.csv
"""
import hashlib
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize

path = sys.argv[1]
assert hashlib.sha256(open(path, "rb").read()).hexdigest() == \
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
RAW = pd.read_csv(path, usecols=["REC", "Duration", "Whale", "TsTo"])
DATES = {"sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29", "sw061": "2015-03-02",
         "sw078": "2015-03-19", "sw085": "2015-03-26", "sw090": "2015-03-31",
         "sw091": "2015-04-01", "sw097": "2015-04-07", "sw100": "2015-04-10", "sw115": "2016-04-24",
         "sw133": "2016-05-12", "sw134": "2016-05-13"}
TEST = {"2015-04-01", "2015-04-07", "2015-04-10", "2016-04-24", "2016-05-12", "2016-05-13"}
ONE = {"sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a",
       "sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"}


def recount(G, one_tag=False):
    df = RAW.copy()
    df["date"] = df.REC.str[:5].map(DATES)
    df = df.dropna(subset=["date"]).sort_values(["REC", "TsTo"], kind="stable")
    out = []
    for rec, g in df.groupby("REC", sort=False):
        g = g.reset_index(drop=True)
        g["xid"] = (g.TsTo.diff() > G).cumsum()
        last_x = g.xid.iloc[-1]
        for xid, x in g.groupby("xid"):
            w = x.Whale.values
            other = np.flatnonzero(w != w[0])
            if not len(other):
                continue
            k = other[0]
            pre, ent, t0 = x.iloc[:k], x.iloc[k], x.TsTo.iloc[0]
            out.append(dict(date=g.date.iloc[0], dep=rec[:6], nA=k,
                            pace=(pre.TsTo.iloc[-1] - pre.TsTo.iloc[0]) / (k - 1) if k > 1 else np.nan,
                            durA=pre.Duration.iloc[-1], T=ent.TsTo - t0,
                            gap=ent.TsTo - pre.TsTo.iloc[-1] - pre.Duration.iloc[-1],
                            Aw=int(w[0] == 1), Bw=int(ent.Whale == 1),
                            prior=int(((g.TsTo >= t0 - 120) & (g.TsTo < t0)).sum()),
                            first=int(x.index[0] == 0), further=len(x) - k - 1, atend=int(xid == last_x)))
    X = pd.DataFrame(out)
    X["test"] = X.date.isin(TEST)
    K = max(2, int(np.ceil(X.loc[~X.test, "further"].median())))
    X["Y"] = (X.further >= K).astype(int)
    X = X[~((X.atend == 1) & (X.further < K))]
    if one_tag:
        X = X[X.dep.isin(ONE)]
    X = X.copy()
    X["lp"] = np.log(X.pace).fillna(np.log(X.loc[~X.test, "pace"]).mean())
    X["single"] = X.pace.isna().astype(int)
    X["E"] = X.gap.clip(-2, 10)
    X["lnA"], X["ldur"], X["lT"], X["lprior"] = np.log(X.nA), np.log(X.durA), np.log1p(X["T"]), np.log1p(X.prior)
    cols = ["lnA", "lp", "single", "ldur", "lT", "Aw", "Bw", "lprior", "first", "E"]
    dev, te = X[~X.test], X[X.test]
    mu, sd = dev[cols].mean(), dev[cols].std(ddof=0).replace(0, 1)
    Zd, Zt = ((dev[cols] - mu) / sd).values, ((te[cols] - mu) / sd).values

    def fit(Z, y):
        A = np.column_stack([np.ones(len(Z)), Z])
        f = lambda b: np.sum(np.logaddexp(0, A @ b) - y * (A @ b)) + 0.5 * np.sum(b[1:] ** 2)
        return minimize(f, np.zeros(A.shape[1]), method="BFGS", options={"gtol": 1e-9}).x

    def nll(b, Z, y):
        eta = np.column_stack([np.ones(len(Z)), Z]) @ b
        return np.logaddexp(0, eta) - y * eta
    yd, yt = dev.Y.values, te.Y.values
    bF = fit(Zd, yd)
    gain = nll(fit(Zd[:, :-1], yd), Zt[:, :-1], yt) - nll(bF, Zt, yt)
    dd = te.date.values
    ud = sorted(set(dd))
    S = np.array([gain[dd == d].sum() for d in ud])
    N = np.array([(dd == d).sum() for d in ud])
    dr = np.random.default_rng(1).integers(0, len(ud), (10000, len(ud)))
    lo, hi = np.percentile(S[dr].sum(1) / N[dr].sum(1), [2.5, 97.5])
    v = "FAIL" if gain.mean() <= 0 or bF[-1] > 0 else "not FAIL"
    print(f"G={G} one_tag={one_tag}: K={K} dev {len(dev)} test {len(te)} gain {gain.mean():+.5f} "
          f"cue {bF[-1]:+.4f} boot {lo:+.5f}..{hi:+.5f} -> {v}")


recount(6.0)
recount(15.0)
recount(10.0, one_tag=True)
