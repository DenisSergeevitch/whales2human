"""Re-check of Hear . transferred on S02 Pacific codas.

Plan: experiments/hear-transfer/plan.md. Usage:
    python3 -I experiments/hear_transfer.py PATH/pacific_coda_data.csv
"""
import sys
from collections import Counter, defaultdict
from datetime import date as Date

import numpy as np
import pandas as pd

MIN_TRAIN = 20
GAP_DAYS = 3
NFOLD = 5
NBOOT = 9999


def load(path):
    p = pd.read_csv(path, low_memory=False)
    p = p[p.coda_type.notna()].copy()
    p["label"] = p.coda_type.astype(float).astype(int).astype(str)
    p["n"] = p.nclicks.astype(int)
    p["date"] = p.date.astype(str)
    p["clan"] = p.clan_name.fillna("none")
    return p.reset_index(drop=True)


def blocks(p):
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    key = {}
    start = {}
    for loc, g in p.groupby("loc"):
        full = sorted(d for d in g.date.unique() if len(d) == 10)
        prev, cur = None, None
        for d in full:
            dd = Date.fromisoformat(d)
            if prev is None or (dd - prev).days > GAP_DAYS:
                cur = f"{loc}:{d}"
                start[cur] = dd
            key[(loc, d)] = cur
            prev = dd
        for d in g.date.unique():
            if len(d) != 10:
                b = f"{loc}:Y{d}"
                key[(loc, d)] = b
                start[b] = Date(int(d[:4]), 1, 1)
    p["block0"] = [key[(l, d)] for l, d in zip(p["loc"], p["date"])]
    for b in p.block0.unique():
        find(b)
    for _, g in p.groupby("grpvar"):
        bs = g.block0.unique()
        for b in bs[1:]:
            union(bs[0], b)
    p["block"] = [find(b) for b in p.block0]
    first = defaultdict(lambda: Date(9999, 1, 1))
    for b0, b in zip(p.block0, p.block):
        first[b] = min(first[b], start[b0])
    locs = p.groupby("block")["loc"].first()
    order = sorted(first, key=lambda b: (first[b], locs[b]))
    fold = {b: i % NFOLD for i, b in enumerate(order)}
    p["fold"] = p.block.map(fold)
    return p


def feats(df, n, rhythm=True, tempo=True):
    ici = df[[f"ICI{i}" for i in range(1, n)]].to_numpy(float)
    dur = df.duration.to_numpy(float)
    cols = []
    if rhythm:
        cols.append(ici / dur[:, None])
    if tempo:
        cols.append(np.log(dur)[:, None])
    return np.hstack(cols)


def fit(train, rhythm=True, tempo=True):
    cnt = train.label.value_counts()
    lib = [t for t, c in cnt.items() if c >= MIN_TRAIN]
    model = {}
    for t in lib:
        sub = train[train.label == t]
        n = int(sub.n.mode().sort_values().iloc[0])
        model.setdefault(n, {})[t] = sub[sub.n == n]
    out = {}
    for n, types in model.items():
        names, means, ss, N = [], [], 0.0, 0
        for t, sub in types.items():
            x = feats(sub, n, rhythm, tempo)
            m = x.mean(0)
            names.append(t)
            means.append(m)
            ss = ss + ((x - m) ** 2).sum(0)
            N += len(x)
        K = len(names)
        sd = np.sqrt(ss / max(N - K, 1)) if N > K else np.ones_like(means[0])
        sd = np.maximum(sd, 1e-9)
        # count-only: library type with most training codas for that n
        big = max(names, key=lambda t: (cnt[t], t))
        out[n] = (names, np.array(means), sd, big)
    return out, set(lib)


def predict(model, test, rhythm=True, tempo=True):
    pred = np.array(["<abstain>"] * len(test), dtype=object)
    base = pred.copy()
    ratio = np.full(len(test), np.nan)
    for n, idx in test.groupby("n").indices.items():
        if n not in model:
            continue
        names, means, sd, big = model[n]
        x = feats(test.iloc[idx], n, rhythm, tempo)
        d = (((x[:, None, :] - means[None]) / sd) ** 2).sum(2)
        o = np.argsort(d, 1)
        pred[idx] = np.array(names, dtype=object)[o[:, 0]]
        base[idx] = big
        if len(names) > 1:
            r = np.take_along_axis(d, o[:, :2], 1)
            ratio[idx] = np.sqrt(r[:, 0] / np.maximum(r[:, 1], 1e-300))
    return pred, base, ratio


def boot(blk, num, den, rng, nboot=NBOOT):
    """Block bootstrap of pooled ratio sum(num)/sum(den); num may be 2D (k, N)."""
    ub, inv = np.unique(blk, return_inverse=True)
    num = np.atleast_2d(num)
    S = np.zeros((num.shape[0], len(ub)))
    for k in range(num.shape[0]):
        S[k] = np.bincount(inv, num[k], len(ub))
    D = np.bincount(inv, den, len(ub))
    out = np.empty((nboot, num.shape[0]))
    for b in range(nboot):
        w = np.bincount(rng.integers(0, len(ub), len(ub)), minlength=len(ub))
        out[b] = (S @ w) / (D @ w)
    return out


def cv(p, foldcol):
    res = {}
    for name, kw in [("full", {}), ("rhythm", {"tempo": False}),
                     ("tempo", {"rhythm": False})]:
        pred = np.empty(len(p), dtype=object)
        base = np.empty(len(p), dtype=object)
        ratio = np.full(len(p), np.nan)
        inlib = np.zeros(len(p), bool)
        for f in sorted(p[foldcol].unique()):
            tr = p[p[foldcol] != f]
            te_idx = np.where(p[foldcol] == f)[0]
            m, lib = fit(tr, **kw)
            pr, ba, ra = predict(m, p.iloc[te_idx], **kw)
            pred[te_idx], base[te_idx], ratio[te_idx] = pr, ba, ra
            inlib[te_idx] = p.label.iloc[te_idx].isin(lib).to_numpy()
        res[name] = pred
        if name == "full":
            res["base"], res["ratio"], res["inlib"] = base, ratio, inlib
    return res


def main(path):
    p = blocks(load(path))
    y = p.label.to_numpy(object)
    print(f"labelled codas {len(p)}, dates {p.date.nunique()}, grpvar "
          f"{p.grpvar.nunique()}, blocks {p.block.nunique()}, areas "
          f"{p['loc'].nunique()}")
    for f in range(NFOLD):
        g = p[p.fold == f]
        print(f"  fold {f}: codas {len(g)}, blocks {g.block.nunique()}, "
              f"dates {g.date.nunique()}, years {g.year.min()}-{g.year.max()}")
    r = cv(p, "fold")
    full = (r["full"] == y).astype(float)
    base = (r["base"] == y).astype(float)
    rhy = (r["rhythm"] == y).astype(float)
    tem = (r["tempo"] == y).astype(float)
    one = np.ones(len(p))
    rng = np.random.default_rng(1)
    B = boot(p.block.to_numpy(), np.vstack([full, full - base, full - rhy]),
             one, rng)
    lo = np.percentile(B, 2.5, 0)
    hi = np.percentile(B, 97.5, 0)
    acc, gain, tg = full.mean(), (full - base).mean(), (full - rhy).mean()
    print("\nPRIMARY (5 interleaved block folds, all labelled codas)")
    print(f"  full rule        {acc:.4f} ({lo[0]:.4f}-{hi[0]:.4f})")
    print(f"  count only       {base.mean():.4f}  gain {gain:+.4f} "
          f"({lo[1]:+.4f} to {hi[1]:+.4f})")
    print(f"  rhythm only      {rhy.mean():.4f}  full-rhythm {tg:+.4f} "
          f"({lo[2]:+.4f} to {hi[2]:+.4f})")
    print(f"  tempo only       {tem.mean():.4f}")
    il = r["inlib"]
    ab = (r["full"] == "<abstain>")
    print(f"  library labels   {full[il].mean():.4f} on {il.sum()} codas; "
          f"out-of-library {int((~il).sum())}; abstained {int(ab.sum())}")
    for f in range(NFOLD):
        m = (p.fold == f).to_numpy()
        print(f"  fold {f}: acc {full[m].mean():.4f} on {m.sum()}, out-of-lib "
              f"{int((~il[m]).sum())}, abstain {int(ab[m].sum())}")
    print("  by clan:")
    p4 = True
    for c, g in p.groupby("clan"):
        m = p.clan.eq(c).to_numpy()
        a = full[m].mean()
        flag = ""
        if m.sum() >= 500:
            flag = " (P4 group)"
            p4 &= a >= 0.80
        print(f"    {c:5s} {a:.4f} on {m.sum()}{flag}")
    bs = p.block.value_counts()
    big = bs.index[0]
    m = (p.block != big).to_numpy()
    print(f"  largest block {big} ({bs.iloc[0]} codas); without it "
          f"{full[m].mean():.4f}")
    da = pd.Series(full).groupby(p.date).mean()
    print(f"  dates: {len(da)}; median date acc {da.median():.4f}; "
          f"dates < 0.5: {(da < 0.5).sum()}")
    rat = r["ratio"]
    ok = ~np.isnan(rat)
    print(f"  margin share (ratio > 0.8): {(rat[ok] > 0.8).mean():.4f} of "
          f"{ok.sum()} codas with >= 2 candidates")
    conf = Counter((a, b) for a, b in zip(y, r["full"]) if a != b)
    print("  largest confusions (label -> assigned):",
          ", ".join(f"{a}->{b} {c}" for (a, b), c in conf.most_common(10)))
    P1 = acc >= 0.90 and lo[0] >= 0.85
    P2 = gain >= 0.10 and lo[1] > 0
    P3 = tg >= 0.02 and lo[2] > 0
    print(f"  P1 {P1}  P2 {P2}  P3 {P3}  P4 {p4}")
    if P1 and P2 and P3 and p4:
        v = "CONFIRMED"
    elif acc < 0.80 or lo[1] <= 0:
        v = "BROKEN"
    else:
        v = "QUALIFIED"
    print(f"VERDICT (Hear . transferred re-check): {v}")

    print("\nS1 leave-one-area-out (secondary)")
    r1 = cv(p, "loc")
    f1 = (r1["full"] == y).astype(float)
    b1 = (r1["base"] == y).astype(float)
    print(f"  pooled {f1.mean():.4f}, count only {b1.mean():.4f}, library "
          f"labels {f1[r1['inlib']].mean():.4f} on {r1['inlib'].sum()}")
    for loc, g in p.groupby("loc"):
        m = p["loc"].eq(loc).to_numpy()
        print(f"    {loc:7s} {f1[m].mean():.4f} on {m.sum()} "
              f"(out-of-lib {int((~r1['inlib'][m]).sum())})")

    print("\nS2 year split <=1999 -> >=2000 (reproduction)")
    p["ysplit"] = np.where(p.year <= 1999, 0, 1)
    tr = p[p.ysplit == 0]
    te = p[p.ysplit == 1]
    mdl, lib = fit(tr)
    pr, ba, _ = predict(mdl, te)
    yt = te.label.to_numpy(object)
    il2 = te.label.isin(lib).to_numpy()
    print(f"  train {len(tr)} codas, {len(lib)} library types; test {len(te)}")
    print(f"  library labels {np.mean(pr[il2] == yt[il2]):.4f} on {il2.sum()}; "
          f"all codas {np.mean(pr == yt):.4f}; count only (all) "
          f"{np.mean(ba == yt):.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
