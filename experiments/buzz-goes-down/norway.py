"""After the score: the pair that gave the lead, by our method. norway.py clall.txt Supplementary_data.Rdata

First from click times, as for the three new dates. Then from the minute table of T-1655, where a state "Surface" is given."""
import sys
import warnings
from types import SimpleNamespace

import numpy as np
import rdata

import buzz_goes_down as m

warnings.filterwarnings("ignore")
CLOCK = {"sw19_241a": 0, "sw19_241b": 4230.0}


def run(name, T, rng):
    X, y = m.own(T), np.concatenate([p["y"] for p in T])
    b, z, x = m.slope(T, X, y)
    null = np.array([m.slope(T, X, y, m.slides(T, rng))[1] for _ in range(1999)])
    lo, hi = np.exp(b + np.array([-1.645, 1.645]) * b / z)
    left = ", ".join(f"{int(y[(x >= i) & (x <= j)].sum())} of {((x >= i) & (x <= j)).sum()}" for i, j in ((0, 0), (1, 2), (3, 5)))
    print(f"  {name:30s} x{np.exp(b):.2f} (90% x{lo:.2f} to x{hi:.2f}), p {(1 + (null >= z).sum()) / 2000:.3f}, unheard x{np.exp(m.slope(T, X, y, None, True)[0]):.2f}; left after 0, 1-2, 3-5 buzz minutes: {left}")


def main():
    rng = np.random.default_rng(1)
    C = m.c.read(sys.argv[1])
    run("click times, sonar included", m.table({"sw19_241": {k: m.Tag(*C[k], o) for k, o in CLOCK.items()}}), rng)
    r = rdata.read_rda(sys.argv[2])
    t = r["mtab"].copy()
    t["base"] = r["fitBool_baseline"]
    G = {}
    for k in CLOCK:
        d = t[t["ind"].astype(str) == k].sort_values("datetime")
        G[k] = int(d["datetime"].iloc[0] // 60), d["state"].astype(str).values, d["BUZZ_pres"].values.astype(float), d["base"].values.astype(bool)
    T = []
    for a, b in (tuple(CLOCK), tuple(CLOCK)[::-1]):
        (m0, state, _, ok), (n0, other, buzz, _) = G[a], G[b]
        q = SimpleNamespace(m0=n0, buzz=np.nan_to_num(buzz), hunt=(other == "LRS").astype(float), since=np.zeros(len(other)))
        for i in range(1, len(other)):
            q.since[i] = q.since[i - 1] + 1 if q.hunt[i] and q.hunt[i - 1] else 0
        M, Y, U, up = [], [], [], 0
        for i in range(1, len(state) - 1):
            up = up + 1 if state[i] == "Surface" else 0
            if up and ok[i] and ok[i + 1] and 5 <= m0 + i + 1 - n0 < len(other) - 5:
                M.append(m0 + i + 1); Y.append(state[i + 1] != "Surface"); U.append(up)
        T.append(dict(who=a, by=b, m=np.array(M), y=np.array(Y, float), up=np.array(U, float), b=q))
    run("minute table, sonar left out", T, rng)


if __name__ == "__main__":
    main()
