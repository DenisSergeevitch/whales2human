"""Post hoc diagnostics for the Hear . transferred re-check (not in the plan).

Written after the primary verdict was printed. Asks whether the miss comes from
unseen encounters or from the rule not matching how S02 labels were made.
    python3 -I experiments/hear_transfer_posthoc.py PATH/pacific_coda_data.csv
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import hear_transfer as ht  # noqa: E402


def abs_feats(df, n):
    return df[[f"ICI{i}" for i in range(1, n)]].to_numpy(float)


def knn_cv(p, foldcol, k=5, featfn=abs_feats):
    pred = np.empty(len(p), dtype=object)
    for f in sorted(p[foldcol].unique()):
        tr = p[p[foldcol] != f]
        te_idx = np.where(p[foldcol] == f)[0]
        te = p.iloc[te_idx]
        for n, idx in te.groupby("n").indices.items():
            trn = tr[tr.n == n]
            if len(trn) == 0:
                pred[te_idx[idx]] = "<abstain>"
                continue
            xt = featfn(trn, n)
            yt = trn.label.to_numpy(object)
            xq = featfn(te.iloc[idx], n)
            out = []
            for s in range(0, len(xq), 2000):
                d = ((xq[s:s + 2000, None, :] - xt[None]) ** 2).sum(2)
                kk = min(k, len(xt))
                nb = np.argpartition(d, kk - 1, 1)[:, :kk]
                for row in nb:
                    v, c = np.unique(yt[row], return_counts=True)
                    out.append(v[np.argmax(c)])
            pred[te_idx[idx]] = out
    return pred


def template_abs_cv(p, foldcol):
    """Same nearest-template rule but on absolute ICIs (seconds)."""
    pred = np.empty(len(p), dtype=object)
    for f in sorted(p[foldcol].unique()):
        tr = p[p[foldcol] != f]
        te_idx = np.where(p[foldcol] == f)[0]
        te = p.iloc[te_idx]
        cnt = tr.label.value_counts()
        lib = [t for t, c in cnt.items() if c >= ht.MIN_TRAIN]
        bynt = {}
        for t in lib:
            s = tr[tr.label == t]
            n = int(s.n.mode().sort_values().iloc[0])
            bynt.setdefault(n, {})[t] = abs_feats(s[s.n == n], n)
        for n, idx in te.groupby("n").indices.items():
            if n not in bynt:
                pred[te_idx[idx]] = "<abstain>"
                continue
            names = list(bynt[n])
            means = np.array([bynt[n][t].mean(0) for t in names])
            ss = sum(((bynt[n][t] - m) ** 2).sum(0) for t, m in zip(names, means))
            N = sum(len(bynt[n][t]) for t in names)
            sd = np.maximum(np.sqrt(ss / max(N - len(names), 1)), 1e-9)
            x = abs_feats(te.iloc[idx], n)
            d = (((x[:, None] - means[None]) / sd) ** 2).sum(2)
            pred[te_idx[idx]] = np.array(names, dtype=object)[d.argmin(1)]
    return pred


def main(path):
    p = ht.blocks(ht.load(path))
    y = p.label.to_numpy(object)
    p["all"] = 0
    print("Post hoc, after the primary verdict. Not in the plan.")
    # (a) in-sample ceiling of the planned rule: train and test on all codas
    m, lib = ht.fit(p)
    pr, _, _ = ht.predict(m, p)
    print(f"(a) planned rule, in-sample (no split): {np.mean(pr == y):.4f}")
    rng = np.random.default_rng(1)
    for name, pred in [
        ("(b) template on absolute ICIs, block folds", template_abs_cv(p, "fold")),
        ("(c) 5-NN on absolute ICIs, block folds", knn_cv(p, "fold")),
        ("(d) 5-NN on rhythm+log duration, block folds",
         knn_cv(p, "fold", featfn=lambda d, n: ht.feats(d, n))),
    ]:
        c = (pred == y).astype(float)
        B = ht.boot(p.block.to_numpy(), c, np.ones(len(p)), rng, 1999)
        lo, hi = np.percentile(B[:, 0], [2.5, 97.5])
        print(f"{name}: {c.mean():.4f} ({lo:.4f}-{hi:.4f})")
        byc = {k: round(float(c[p.clan.eq(k).to_numpy()].mean()), 3)
               for k in sorted(p.clan.unique())}
        print("    by clan", byc)
    # (e) 5-NN in-sample leave-one-out-free ceiling on absolute ICIs: random
    # coda-level folds (ignores encounters) to see the encounter penalty
    p["rnd"] = np.random.default_rng(2).integers(0, 5, len(p))
    c = (knn_cv(p, "rnd") == y).astype(float)
    print(f"(e) 5-NN on absolute ICIs, random coda folds (encounters split): "
          f"{c.mean():.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
