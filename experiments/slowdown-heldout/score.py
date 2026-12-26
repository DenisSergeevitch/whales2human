"""Slowdown vs counting rival, fitted on S02, scored on S28V 2019-20 and S782M.

Usage: python3 -I experiments/slowdown-heldout/score.py DATA_DIR
DATA_DIR holds pacific_coda_data.csv, S28V/rsos211737_si_002.xlsx and
S782M/mediterranean_codas.csv. See plan.md in this folder.
"""
import hashlib
import os
import sys

import numpy as np
import pandas as pd

SHA = {
    "pacific_coda_data.csv": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S28V/rsos211737_si_002.xlsx": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
    "S782M/mediterranean_codas.csv": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
}
NMIN, NMAX, KMAX = 3, 10, 9
SEED, NBOOT = 20261225, 9999


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def gaps_table(df, ncol, prefix="ICI"):
    cols = [c for c in df.columns if c.startswith(prefix) and c[len(prefix):].isdigit()]
    cols.sort(key=lambda c: int(c[len(prefix):]))
    G = df[cols].apply(pd.to_numeric, errors="coerce").to_numpy(float)
    n = pd.to_numeric(df[ncol], errors="coerce").to_numpy()
    return G, n


def qualify(G, n, name):
    keep = np.zeros(len(n), bool)
    reasons = {"clicks outside 3-10": 0, "missing or non-positive gap": 0}
    for i in range(len(n)):
        if not np.isfinite(n[i]) or n[i] < NMIN or n[i] > NMAX:
            reasons["clicks outside 3-10"] += 1
            continue
        g = G[i, : int(n[i]) - 1]
        if len(g) < int(n[i]) - 1 or not np.all(np.isfinite(g)) or np.any(g <= 0):
            reasons["missing or non-positive gap"] += 1
            continue
        keep[i] = True
    print(f"{name}: rows {len(n)}, kept {keep.sum()}, excluded {reasons}")
    return keep


def opportunities(G, n, ratio=2.0, target="end"):
    """Return feature rows X (R2), S, logc, y, coda index."""
    rows, S, LC, Y, idx, K = [], [], [], [], [], []
    for i in range(len(n)):
        ni = int(n[i])
        g = G[i, : ni - 1]
        kmax = min(ni, KMAX) if target == "end" else min(ni, 7)
        for k in range(3, kmax + 1):
            c = g[k - 2]
            earlier = g[: k - 2]
            e_before = earlier.sum()
            e_through = e_before + c
            prev = g[k - 3]
            recent = g[max(0, k - 5): k - 2].mean()
            bins = [1.0 if k == b else 0.0 for b in range(4, 10)]
            rows.append(bins + [np.log(g[0]), np.log(e_before), np.log(e_through),
                                np.log(prev), np.log(recent)])
            S.append(1.0 if c >= ratio * np.median(earlier) else 0.0)
            LC.append(np.log(c))
            if target == "end":
                Y.append(1.0 if k == ni else 0.0)
            else:
                Y.append(1.0 if ni - k <= 2 else 0.0)
            idx.append(i)
            K.append(k)
    return (np.array(rows), np.array(S), np.array(LC), np.array(Y),
            np.array(idx), np.array(K))


def fit(X, y, lam):
    """Ridge logistic, intercept unpenalised, Newton steps. X already standardised."""
    A = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(A.shape[1])
    P = lam * np.eye(A.shape[1])
    P[0, 0] = 0.0
    for _ in range(100):
        p = 1 / (1 + np.exp(-(A @ w)))
        grad = A.T @ (p - y) + P @ w
        H = (A * (p * (1 - p))[:, None]).T @ A + P
        step = np.linalg.solve(H, grad)
        w -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return w


def predict(w, X):
    A = np.column_stack([np.ones(len(X)), X])
    return np.clip(1 / (1 + np.exp(-(A @ w))), 1e-12, 1 - 1e-12)


def bits(p, y):
    return -(y * np.log2(p) + (1 - y) * np.log2(1 - p))


def design(D, which):
    X, S, LC = D["X"], D["S"], D["LC"]
    if which == "R2":
        return X
    if which == "W":
        return np.column_stack([X, S])
    if which == "C":
        return np.column_stack([X, LC])
    raise ValueError(which)


def build(G, n, ratio, target):
    X, S, LC, Y, idx, K = opportunities(G, n, ratio, target)
    return {"X": X, "S": S, "LC": LC, "Y": Y, "idx": idx, "K": K}


def coda_losses(p, y, idx, ncoda):
    return np.bincount(idx, weights=bits(p, y), minlength=ncoda)


def cluster_mean(v, cl):
    u, inv = np.unique(cl, return_inverse=True)
    s = np.bincount(inv, weights=v)
    c = np.bincount(inv)
    return s / c, u


def evaluate(dev, tests, lam=1.0, ratio=2.0, target="end", models=("R2", "W", "C"),
             boot=True, verbose=True):
    Gd, nd = dev
    D = build(Gd, nd, ratio, target)
    out = {}
    fits = {}
    for m in models:
        Xd = design(D, m)
        mu, sd = Xd.mean(0), Xd.std(0)
        sd[sd == 0] = 1.0
        w = fit((Xd - mu) / sd, D["Y"], lam)
        fits[m] = (mu, sd, w)
        pd_ = predict(w, (Xd - mu) / sd)
        out[("dev", m)] = bits(pd_, D["Y"]).sum() / len(np.unique(D["idx"]))
    if verbose:
        print(f"  dev S02: opportunities {len(D['Y'])}, codas {len(np.unique(D['idx']))}, "
              f"ends {int(D['Y'].sum())}, S=1 {int(D['S'].sum())}; in-sample bits/coda "
              + ", ".join(f"{m} {out[('dev', m)]:.5f}" for m in models))
    res = {}
    for name, (G, n, cl, cl2, extra) in tests.items():
        T = build(G, n, ratio, target)
        ncoda = len(n)
        L = {}
        for m in models:
            mu, sd, w = fits[m]
            p = predict(w, (design(T, m) - mu) / sd)
            L[m] = coda_losses(p, T["Y"], T["idx"], ncoda)
        used = np.unique(T["idx"])
        cl_u = cl[used]
        per = {m: cluster_mean(L[m][used], cl_u)[0] for m in models}
        R2l = per["R2"].mean()
        gain_cl = per["R2"] - per["W"]
        gain = gain_cl.mean()
        r = {"codas": len(used), "opps": len(T["Y"]), "ends": int(T["Y"].sum()),
             "S1": int(T["S"].sum()), "S1_end": int((T["S"] * T["Y"]).sum()),
             "clusters": len(gain_cl), "R2": R2l, "W": per["W"].mean(),
             "gain": gain, "rel": gain / R2l,
             "coda_gain": (L["R2"][used] - L["W"][used]).mean(),
             "won": int((gain_cl > 1e-12).sum()), "lost": int((gain_cl < -1e-12).sum())}
        if "C" in models:
            r["C"] = per["C"].mean()
        if boot:
            rng = np.random.default_rng(SEED)
            k = len(gain_cl)
            bs = np.array([gain_cl[rng.integers(0, k, k)].mean() for _ in range(NBOOT)])
            r["ci"] = (np.percentile(bs, 2.5), np.percentile(bs, 97.5))
            loo = [(gain_cl.sum() - g) / (k - 1) for g in gain_cl]
            r["loo"] = (min(loo), max(loo))
            # alternative clusters
            per2 = {m: cluster_mean(L[m][used], cl2[used])[0] for m in ("R2", "W")}
            g2 = per2["R2"] - per2["W"]
            rng = np.random.default_rng(SEED)
            k2 = len(g2)
            bs2 = np.array([g2[rng.integers(0, k2, k2)].mean() for _ in range(NBOOT)])
            r["alt"] = (g2.mean(), np.percentile(bs2, 2.5), np.percentile(bs2, 97.5), k2)
            # trigger-click calibration
            mu, sd, w = fits["R2"]
            pR = predict(w, (design(T, "R2") - mu) / sd)
            mu, sd, w = fits["W"]
            pW = predict(w, (design(T, "W") - mu) / sd)
            s1 = T["S"] == 1
            r["calib"] = (T["Y"][s1].mean(), pR[s1].mean(), pW[s1].mean(),
                          T["Y"][~s1].mean(), pR[~s1].mean(), pW[~s1].mean())
            if extra is not None:
                sub = {}
                for lab in np.unique(extra[used]):
                    msk = extra[used] == lab
                    sub[lab] = (int(msk.sum()), (L["R2"][used][msk] - L["W"][used][msk]).mean())
                r["by"] = sub
        res[name] = r
    return res


def verdict(res):
    passes = [r["gain"] > 0 and r["rel"] >= 0.01 and r["ci"][0] > 0 for r in res.values()]
    rival = [(r["gain"] <= 0) or (r["ci"][1] < 0.01 * r["R2"]) for r in res.values()]
    if all(passes):
        return "PASS: slowdown adds beyond the counting rival in both held-out collections"
    if all(rival):
        return "RIVAL EXPLAINS: no held-out gain beyond counting + elapsed + tempo in either collection"
    return "INCONCLUSIVE"


def load(d):
    for rel, h in SHA.items():
        got = sha(os.path.join(d, rel))
        if got != h:
            sys.exit(f"checksum mismatch for {rel}: {got}")
    print("checksums verified")
    p = pd.read_csv(os.path.join(d, "pacific_coda_data.csv"), low_memory=False)
    Gp, np_ = gaps_table(p, "nclicks")
    kp = qualify(Gp, np_, "S02 dev")
    dev = (Gp[kp], np_[kp])

    v = pd.read_excel(os.path.join(d, "S28V/rsos211737_si_002.xlsx"), sheet_name="FULL")
    v = v[v["Year"].isin([2019, 2020])].reset_index(drop=True)
    Gv, nv = gaps_table(v, "NumClicks")
    kv = qualify(Gv, nv, "S28V 2019-20")
    v = v[kv].reset_index(drop=True)
    clv = v["FVgrp"].astype(str).to_numpy()
    unit = np.where(v["FVUnit"].astype(str) == "UNK", "UNK-" + v["FVgrp"].astype(str),
                    v["FVUnit"].astype(str))
    s28 = (Gv[kv], nv[kv], clv, unit, v["LocName"].astype(str).to_numpy())

    m = pd.read_csv(os.path.join(d, "S782M/mediterranean_codas.csv"))
    nc = (m["codacontam"] != "clean").sum()
    m = m[m["codacontam"] == "clean"].reset_index(drop=True)
    print(f"S782M: {nc} contaminated rows dropped")
    Gm, nm = gaps_table(m, "nclicks")
    km = qualify(Gm, nm, "S782M clean")
    m = m[km].reset_index(drop=True)
    clm = m["grpvar"].astype(str).to_numpy()
    soc = np.where(m["socunit"].notna(), "U-" + m["socunit"].astype(str),
                   "G-" + m["grpvar"].astype(str))
    s782 = (Gm[km], nm[km], clm, soc, m["loc"].astype(str).to_numpy())
    return dev, {"S28V 2019-20": s28, "S782M": s782}


def show(res, title):
    print(f"\n== {title}")
    for name, r in res.items():
        line = (f"{name}: codas {r['codas']}, opps {r['opps']}, ends {r['ends']}, S=1 {r['S1']} "
                f"(ending {r['S1_end']}), clusters {r['clusters']} | R2 {r['R2']:.5f} W {r['W']:.5f}")
        if "C" in r:
            line += f" C {r['C']:.5f}"
        line += f" | gain {r['gain']:+.5f} ({100 * r['rel']:+.2f}%)"
        if "ci" in r:
            line += (f" CI {r['ci'][0]:+.5f} to {r['ci'][1]:+.5f} | coda-weighted {r['coda_gain']:+.5f}"
                     f" | omit-one {r['loo'][0]:+.5f} to {r['loo'][1]:+.5f} | won/lost {r['won']}/{r['lost']}")
        print(line)
        if "alt" in r:
            a = r["alt"]
            print(f"   alt clusters ({a[3]}): gain {a[0]:+.5f} CI {a[1]:+.5f} to {a[2]:+.5f}")
            c = r["calib"]
            print(f"   S=1 clicks: observed end {c[0]:.3f}, R2 mean p {c[1]:.3f}, W mean p {c[2]:.3f};"
                  f" S=0: observed {c[3]:.3f}, R2 {c[4]:.3f}, W {c[5]:.3f}")
            print("   coda-weighted gain by place: " + ", ".join(
                f"{k} n={v[0]} {v[1]:+.4f}" for k, v in sorted(r["by"].items())))


def main():
    d = sys.argv[1]
    dev, tests = load(d)
    res = evaluate(dev, tests)
    show(res, "PRIMARY (ratio 2, ridge 1, outcome: ends at this click, k=3..9)")
    print("\nVERDICT (frozen rule):", verdict(res))
    print("\n-- sensitivities (do not decide the verdict)")
    for lam in (0.1, 10.0):
        r = evaluate(dev, tests, lam=lam, boot=False, verbose=False, models=("R2", "W"))
        print(f"ridge {lam}: " + "; ".join(f"{k} gain {v['gain']:+.5f}" for k, v in r.items()))
    for ratio in (1.5, 3.0):
        r = evaluate(dev, tests, ratio=ratio, boot=False, verbose=False, models=("R2", "W"))
        print(f"ratio {ratio}: " + "; ".join(f"{k} gain {v['gain']:+.5f}" for k, v in r.items()))
    r = evaluate(dev, tests, target="w2", models=("R2", "W"))
    show(r, "SECONDARY outcome: at most two more clicks, k=3..7")


if __name__ == "__main__":
    main()
