"""Development only: how often would six dev whales pass the planned test of next-dive buzzes? Exploratory.

python3 -I power.py PAGES Manuscript_mtab_etab.Rd 2019.Rdata"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import rest  # noqa: E402
from dev import load  # noqa: E402
from dev3 import nextdive  # noqa: E402

if __name__ == "__main__":
    tables = load(*sys.argv[1:4])
    Rj = {}
    for w, T in tables.items():
        r, _ = rest.rests(T)
        if len(r):
            y = nextdive(T, r)[:, 2]
            ok = ~np.isnan(y)
            if ok.any():
                x = r[ok].copy()
                x[:, 2] = y[ok]
                Rj[w] = x
    beta = rest.fit(Rj)
    pw = rest.per_whale(Rj, beta)
    print("dev beta", np.round(beta, 3), "whales", len(pw))
    rng = np.random.default_rng(1)
    ws = list(pw)
    res = {"roll": 0, "signs": 0, "both": 0, "roll+loo": 0}
    N = 300
    for i in range(N):
        pick = list(rng.choice(ws, 6, replace=False))
        sub = {w: Rj[w] for w in pick}
        d = [pw[w][2] for w in pick]
        pr = rest.shifted(sub, beta, 1, 500, i)
        ps = rest.signflip(d, 1)
        loo = min(np.mean(d[:k] + d[k + 1:]) for k in range(6)) > 0
        res["roll"] += pr < .05 and np.mean(d) > 0
        res["signs"] += ps < .05
        res["both"] += pr < .05 and ps < .05
        res["roll+loo"] += pr < .05 and np.mean(d) > 0 and loo
    print({k: f"{v / N:.0%}" for k, v in res.items()})
