"""POST HOC diagnostics, written after the frozen score (see outputs.md).

1. Discrimination: area under the ROC curve of R2 and W on each test set
   (insensitive to calibration).
2. Local fit: 5-fold cross-validation inside each test collection, folds by
   cluster (S28V FVgrp, S782M grpvar), same features, ridge 1. Asks whether the
   slowdown adds beyond R2 when the model is fitted on the same ocean.
3. Intercept-only recalibration: the frozen S02 coefficients, with only the
   intercept refitted on the other folds of the test collection.
4. End rate by slowdown flag and click number in S782M by place.
None of these changes the frozen verdict.

Correction, 26 December 2026: the value printed as "S alone" breaks ties by
click number, so it is not S alone. With ties averaged S alone gives 0.502
(S28V) and 0.668 (S782M); see posthoc_split.py. The code and its output are
left as they were run.

Usage: python3 -I experiments/slowdown-heldout/diag.py DATA_DIR
"""
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import score as S  # noqa: E402


def auc(p, y):
    order = np.argsort(p)
    r = np.empty(len(p))
    r[order] = np.arange(1, len(p) + 1)
    # average ranks for ties
    _, inv, cnt = np.unique(p, return_inverse=True, return_counts=True)
    sums = np.bincount(inv, weights=r)
    r = (sums / cnt)[inv]
    n1 = y.sum()
    n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def fitm(D, m, rows, lam=1.0):
    X = S.design(D, m)[rows]
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    return mu, sd, S.fit((X - mu) / sd, D["Y"][rows], lam)


def pred(model, D, m, rows):
    mu, sd, w = model
    return S.predict(w, (S.design(D, m)[rows] - mu) / sd)


def refit_intercept(model, D, m, rows):
    mu, sd, w = model
    A = (S.design(D, m)[rows] - mu) / sd
    off = A @ w[1:]
    y = D["Y"][rows]
    b = w[0]
    for _ in range(100):
        p = 1 / (1 + np.exp(-(b + off)))
        step = (p - y).sum() / max((p * (1 - p)).sum(), 1e-12)
        b -= step
        if abs(step) < 1e-12:
            break
    return mu, sd, np.concatenate([[b], w[1:]])


def cluster_gain(lr, lw, cl):
    a, _ = S.cluster_mean(lr, cl)
    b, _ = S.cluster_mean(lw, cl)
    g = a - b
    rng = np.random.default_rng(S.SEED)
    bs = [g[rng.integers(0, len(g), len(g))].mean() for _ in range(S.NBOOT)]
    return g.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5), a.mean()


def main():
    dev, tests = S.load(sys.argv[1])
    Dd = S.build(*dev, 2.0, "end")
    alld = np.arange(len(Dd["Y"]))
    frozen = {m: fitm(Dd, m, alld) for m in ("R2", "W")}
    for name, (G, n, cl, _, place) in tests.items():
        T = S.build(G, n, 2.0, "end")
        allt = np.arange(len(T["Y"]))
        pr, pw = pred(frozen["R2"], T, "R2", allt), pred(frozen["W"], T, "W", allt)
        print(f"\n== {name}")
        print(f"AUC frozen: R2 {auc(pr, T['Y']):.4f}, W {auc(pw, T['Y']):.4f}; "
              f"S alone {auc(T['S'] + 1e-9 * T['K'], T['Y']):.4f}")
        # folds by cluster
        ucl = np.unique(cl)
        rng = np.random.default_rng(S.SEED)
        fold_of = dict(zip(rng.permutation(ucl), np.arange(len(ucl)) % 5))
        fold = np.array([fold_of[c] for c in cl[T["idx"]]])
        lossL = {m: np.zeros(len(n)) for m in ("R2", "W")}
        lossC = {m: np.zeros(len(n)) for m in ("R2", "W")}
        for f in range(5):
            tr, te = allt[fold != f], allt[fold == f]
            for m in ("R2", "W"):
                loc = fitm(T, m, tr)
                p = pred(loc, T, m, te)
                lossL[m] += np.bincount(T["idx"][te], weights=S.bits(p, T["Y"][te]), minlength=len(n))
                rec = refit_intercept(frozen[m], T, m, tr)
                p = pred(rec, T, m, te)
                lossC[m] += np.bincount(T["idx"][te], weights=S.bits(p, T["Y"][te]), minlength=len(n))
        used = np.unique(T["idx"])
        g = cluster_gain(lossL["R2"][used], lossL["W"][used], cl[used])
        print(f"local 5-fold fit: R2 {g[3]:.5f}, gain {g[0]:+.5f} ({100 * g[0] / g[3]:+.2f}%), "
              f"CI {g[1]:+.5f} to {g[2]:+.5f}")
        g = cluster_gain(lossC["R2"][used], lossC["W"][used], cl[used])
        print(f"frozen slopes, intercept refitted on other folds: R2 {g[3]:.5f}, gain {g[0]:+.5f} "
              f"({100 * g[0] / g[3]:+.2f}%), CI {g[1]:+.5f} to {g[2]:+.5f}")
        mu, sd, w = frozen["W"]
        print(f"frozen W coefficient on S (standardised): {w[-1]:+.4f}")
        if name == "S782M":
            pl = place[T["idx"]]
            for lab in np.unique(pl):
                for s in (0, 1):
                    msk = (pl == lab) & (T["S"] == s)
                    print(f"  {lab} S={s}: opportunities {msk.sum()}, end rate {T['Y'][msk].mean():.3f}")
    Sd = Dd["S"] == 1
    print(f"\nS02 dev: end rate S=1 {Dd['Y'][Sd].mean():.3f} (n {Sd.sum()}), S=0 {Dd['Y'][~Sd].mean():.3f}")


if __name__ == "__main__":
    main()
