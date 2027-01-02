"""Independent recount of the primary numbers of hear_new_survey.py, written
separately from the plan text (vectorised, no shared code). Recomputes the
library, radii, coverage of the 2019-2020 S28V rows, the alpha=1 surrogate
share (own random stream, so it agrees only approximately), P1-P3 and the
verdict. Writes its own output file.
"""
import argparse
import hashlib

import numpy as np
import pandas as pd


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def rows_to_X(n, G):
    """n clicks, G gaps matrix (k x n-1) -> features rhythm + ln duration."""
    D = G.sum(axis=1, keepdims=True)
    return np.hstack([G / D, np.log(D)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", required=True)
    ap.add_argument("--s28v", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    assert sha(a.dominica).startswith("53dd44fbfb00"), "S01 checksum"
    assert sha(a.s28v).startswith("0fbb7f496d86"), "S28V checksum"

    d = pd.read_csv(a.dominica)
    yr = d.Date.str.slice(-4).astype(int)
    d = d[(yr <= 2012) & (yr >= 2005) & (~d.CodaType.str.upper().str.contains("NOISE"))]
    counts = d.CodaType.value_counts()
    lib = {}  # n -> list of (type, mean, X)
    for t in counts[counts >= 20].index:
        sub = d[d.CodaType == t]
        n = int(sub.nClicks.value_counts().idxmax())
        sub = sub[sub.nClicks == n]
        G = sub[[f"ICI{i}" for i in range(1, n)]].to_numpy(float)
        X = rows_to_X(n, G)
        lib.setdefault(n, []).append([t, X.mean(0), X])
    model = {}
    for n, items in lib.items():
        R = np.vstack([X - mu for _, mu, X in items])
        sc = np.sqrt((R ** 2).sum(0) / max(R.shape[0] - len(items), 1))
        model[n] = [(t, mu, sc, np.percentile((((X - mu) / sc) ** 2).sum(1), 95)) for t, mu, X in items]

    def covered(n, G):
        if n not in model:
            return np.zeros(len(G), bool)
        with np.errstate(all="ignore"):
            X = rows_to_X(n, G)
        ok = np.zeros(len(G), bool)
        for t, mu, sc, r2 in model[n]:
            ok |= (((X - mu) / sc) ** 2).sum(1) <= r2
        return ok & np.all(G > 0, axis=1)

    f = pd.read_excel(a.s28v, sheet_name="FULL")
    f = f[(f.Year == 2019) | (f.Year == 2020)].copy()
    f["day"] = f.Year.astype(str) + "-" + f.Month.astype(str) + "-" + f.Day.astype(str)
    f["cov"] = False
    f["sur"] = 0.0
    rng = np.random.default_rng(7)
    for n, sub in f.groupby("NumClicks"):
        G = sub[[f"ICI{i}" for i in range(1, n)]].to_numpy(float)
        f.loc[sub.index, "cov"] = covered(n, G)
        D = G.sum(1)
        s = np.zeros(len(G))
        for _ in range(20):
            W = rng.gamma(1.0, size=G.shape)
            W /= W.sum(1, keepdims=True)
            s += covered(n, W * D[:, None])
        f.loc[sub.index, "sur"] = s / 20
    out = []
    F = f["cov"].mean(); S = f.sur.mean()
    g = f.groupby("day").agg(c=("cov", "sum"), s=("sur", "sum"), k=("cov", "size"))
    b = np.random.default_rng(3).integers(0, len(g), (9999, len(g)))
    c, s, k = g.c.to_numpy(float), g.s.to_numpy(), g.k.to_numpy(float)
    lo = np.percentile(c[b].sum(1) / k[b].sum(1), 2.5)
    dlo = np.percentile((c[b].sum(1) - s[b].sum(1)) / k[b].sum(1), 2.5)
    out.append(f"types {sum(len(v) for v in model.values())}; rows {len(f)}; dates {len(g)}")
    out.append(f"coverage {F:.4f} lower {lo:.4f}; surrogate {S:.4f}; difference {F - S:.4f} lower {dlo:.4f}")
    yv = {y: f[f.Year == y]["cov"].mean() for y in (2019, 2020)}
    out.append("by year " + ", ".join(f"{y} {v:.4f}" for y, v in yv.items()))
    p1 = F >= 0.80 and lo >= 0.75
    p2 = (F - S) >= 0.30 and dlo >= 0.25
    p3 = min(yv.values()) >= 0.70
    out.append(f"P1 {p1} P2 {p2} P3 {p3} -> "
               + ("REPRODUCED" if p1 and p2 and p3 else "BROKEN" if not (p1 and p2) else "QUALIFIED"))
    u12 = f[f.FVUnit.astype(str) == "12"]["cov"].mean()
    out.append(f"unit 12 coverage {u12:.4f}")
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
