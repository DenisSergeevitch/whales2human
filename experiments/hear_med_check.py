"""Separately written recount for experiments/hear-med (pandas/numpy, no code shared with hear_med.py).

Recomputes exclusions, accuracy of the full / rhythm / count rules, P1-P4 and the verdict
for the primary time split and both area splits, from the plan text. The tempo-only rule is
recounted in hear_med_rules_check.py.
Usage: python3 -I experiments/hear_med_check.py PATH/mediterranean_codas.csv
"""
import sys

import numpy as np
import pandas as pd

df = pd.read_csv(sys.argv[1], dtype={"codatype": str})
df["row"] = np.arange(2, len(df) + 2)
ici_cols = ["ICI%d" % k for k in range(1, 10)]


def valid(r):
    n = int(r["nclicks"])
    v = r[ici_cols[: n - 1]].astype(float).values
    return bool(np.all(np.isfinite(v)) and np.all(v > 0))


ok = df.apply(valid, axis=1)
print("invalid rows:", df.loc[~ok, "row"].tolist())
df = df[ok].copy()


def dkey(r):
    n = int(r["nclicks"])
    return "|".join([r["loc"], r["date"], str(r["file"]), str(n)] + ["%r" % float(x) for x in r[ici_cols[: n - 1]]])


df["k"] = df.apply(dkey, axis=1)
before = len(df)
df = df.drop_duplicates("k", keep="first")
print("duplicates dropped:", before - len(df), "kept:", len(df))
df["n"] = df["nclicks"].astype(int)
df["D"] = df.apply(lambda r: float(np.sum(r[ici_cols[: r["n"] - 1]].astype(float))), axis=1)
df["cl"] = df["loc"] + " " + df["date"]


def X(sub, n, what):
    a = sub[ici_cols[: n - 1]].astype(float).values
    d = sub["D"].values[:, None]
    if what == "rhythm":
        return a / d
    if what == "tempo":
        return np.log(d)
    return np.hstack([a / d, np.log(d)])


def predict(tr, te, what):
    vc = tr["codatype"].value_counts()
    lib = vc[vc >= 20].index
    ntype = {t: tr.loc[tr.codatype == t, "n"].mode().iloc[0] for t in lib}
    out = pd.Series([None] * len(te), index=te.index, dtype=object)
    cnt = pd.Series([None] * len(te), index=te.index, dtype=object)
    for n in sorted(set(ntype.values())):
        types = [t for t in lib if ntype[t] == n]
        trn = tr[(tr.n == n) & tr.codatype.isin(types)]
        means = {t: X(trn[trn.codatype == t], n, what).mean(0) for t in types}
        resid = np.vstack([X(trn[trn.codatype == t], n, what) - means[t] for t in types])
        dof = len(trn) - len(types)
        sd = np.sqrt((resid ** 2).sum(0) / dof) if dof > 0 else np.ones(resid.shape[1])
        sd[sd == 0] = 1.0
        ten = te[te.n == n]
        if len(ten) == 0:
            continue
        x = X(ten, n, what)
        dist = np.stack([(((x - means[t]) / sd) ** 2).sum(1) for t in types], 1)
        out.loc[ten.index] = [types[i] for i in dist.argmin(1)]
        cnt.loc[ten.index] = trn.codatype.value_counts().index[0]
    return out, cnt


def cboot(te, h, B=9999, seed=1):
    g = pd.DataFrame({"cl": te["cl"].values, "h": h}).groupby("cl")["h"].agg(["sum", "count"])
    s, c = g["sum"].values, g["count"].values
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(g), size=(B, len(g)))
    est = np.sort(s[idx].sum(1) / c[idx].sum(1))
    return est[int(0.025 * B)], est[int(0.975 * B)]


def score(tr, te, name):
    full, cnt = predict(tr, te, "full")
    rh, _ = predict(tr, te, "rhythm")
    hf = (full == te.codatype).astype(float).values
    hc = (cnt == te.codatype).astype(float).values
    hr = (rh == te.codatype).astype(float).values
    acc = hf.mean()
    lo, _ = cboot(te, hf)
    l2, _ = cboot(te, hf - hc)
    l3, _ = cboot(te, hf - hr)
    g = pd.DataFrame({"cl": te["cl"].values, "h": hf}).groupby("cl")["h"].agg(["mean", "count"])
    big = g[g["count"] >= 30]
    nlow = int((big["mean"] < 0.80).sum())
    p1 = acc >= 0.90 and lo >= 0.85
    p2 = hf.mean() - hc.mean() >= 0.10 and l2 > 0
    p3 = hf.mean() - hr.mean() >= 0.02 and l3 > 0  # close pairs exist in every split run here
    p4 = nlow == 0
    verdict = "BROKEN" if (acc < 0.80 or l2 <= 0) else ("CONFIRMED" if p1 and p2 and p3 and p4 else "QUALIFIED")
    print("%s: n=%d full=%d (%.4f, lo %.4f) rhythm=%d count=%d P2lo=%.4f P3lo=%.4f P4 low %d/%d -> %s" % (
        name, len(te), hf.sum(), acc, lo, hr.sum(), hc.sum(), l2, l3, nlow, len(big), verdict))


score(df[df.year <= 2009], df[df.year >= 2013], "primary <=2009 -> >=2013")
score(df[df["loc"] == "BAL"], df[df["loc"] == "HEL"], "area BAL -> HEL")
score(df[df["loc"] == "HEL"], df[df["loc"] == "BAL"], "area HEL -> BAL")

# ---- POST HOC, added after the independent review (2026-12-25) ----
print("\nPOST HOC after review")
tr, te = df[df.year <= 2009], df[df.year >= 2013]
score(tr[tr.codacontam == "clean"], te[te.codacontam == "clean"], "S1 clean only")
score(tr, te[te.codamax >= 0.90], "S2 test codamax>=0.90")
# P3 applicability rule of the plan, recomputed: same-n library pairs whose rhythm templates
# differ by < 0.02 in every rhythm feature
vc = tr["codatype"].value_counts()
lib = list(vc[vc >= 20].index)
nt = {t: tr.loc[tr.codatype == t, "n"].mode().iloc[0] for t in lib}
mt = {t: X(tr[(tr.codatype == t) & (tr.n == nt[t])], nt[t], "rhythm").mean(0) for t in lib}
pairs = sorted((a, b) for a in lib for b in lib if a < b and nt[a] == nt[b]
               and np.all(np.abs(mt[a] - mt[b]) < 0.02))
print("P3 rhythm-close pairs:", pairs)
full, _ = predict(tr, te, "full")
inlib = te.codatype.isin(lib)
abst = full.isna()
print("test codas with label outside library: %d; abstained: %d; abstained AND outside library: %d" % (
    (~inlib).sum(), abst.sum(), (abst & ~inlib).sum()))
print("library-label codas only: %d/%d = %.4f" % (
    (full[inlib] == te.codatype[inlib]).sum(), inlib.sum(), (full[inlib] == te.codatype[inlib]).mean()))
vd = te.groupby(["loc", "grpvar"])["date"].nunique()
print("test visits spanning >1 date:", vd[vd > 1].to_dict())
dv = te.groupby(["loc", "date"])["grpvar"].nunique()
print("test dates holding >1 visit:", dv[dv > 1].to_dict())
