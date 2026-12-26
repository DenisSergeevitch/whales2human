"""Post hoc checks after the blind review of the Hear . transferred re-check.

Not in the plan. Reuses only the separately written recount code
(hear_transfer_recount.py), not the main scorer or the first post hoc script.
    python3 -I experiments/hear_transfer_review.py PATH/pacific_coda_data.csv
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

import hear_transfer_recount as rc  # noqa: E402


def knn(train, test, k=5, lib_only=False):
    counts = Counter(r["lab"] for r in train)
    if lib_only:
        train = [r for r in train if counts[r["lab"]] >= 20]
    by_n = {}
    for r in train:
        by_n.setdefault(r["n"], []).append(r)
    out = []
    trees = {n: (cKDTree(np.array([x["ici"] for x in rs])),
                 [x["lab"] for x in rs]) for n, rs in by_n.items()}
    for r in test:
        if r["n"] not in trees:
            out.append("<abstain>")
            continue
        tree, labs = trees[r["n"]]
        kk = min(k, len(labs))
        _, ii = tree.query(np.array(r["ici"]), k=kk)
        ii = np.atleast_1d(ii)
        c = Counter(labs[i] for i in ii)
        top = max(c.values())
        out.append(min(t for t, v in c.items() if v == top))
    return out


def cv(rows, key, fn):
    hit = np.zeros(len(rows))
    for f in sorted({r[key] for r in rows}):
        tr = [r for r in rows if r[key] != f]
        idx = [i for i, r in enumerate(rows) if r[key] == f]
        pr = fn(tr, [rows[i] for i in idx])
        for j, i in enumerate(idx):
            hit[i] = pr[j] == rows[i]["lab"]
    return hit


def cluster_boot(groups, hit, seed, nboot=9999):
    ug = sorted(set(groups))
    gi = {g: i for i, g in enumerate(ug)}
    k = np.array([gi[g] for g in groups])
    S = np.bincount(k, hit, len(ug))
    N = np.bincount(k, minlength=len(ug)).astype(float)
    rng = np.random.default_rng(seed)
    res = np.empty(nboot)
    for b in range(nboot):
        w = np.bincount(rng.integers(0, len(ug), len(ug)), minlength=len(ug))
        res[b] = S @ w / (N @ w)
    return np.percentile(res, [2.5, 97.5])


def main(path):
    rows = rc.read(path)
    rc.make_folds(rows)
    y = [r["lab"] for r in rows]
    print("Post hoc after the blind review. Not in the plan.")
    # R1 in-sample ceiling of the planned rule
    a = rc.classify(rows, rows)
    print(f"R1 planned rule in-sample: {np.mean([p[0] == t for p, t in zip(a, y)]):.4f}")
    # primary hits again (recount code) for the cluster bootstraps
    prim = cv(rows, "fold", lambda tr, te: [p[0] for p in rc.classify(tr, te)])
    # library-label mask per fold
    inlib = np.zeros(len(rows), bool)
    for f in range(5):
        cnt = Counter(r["lab"] for r in rows if r["fold"] != f)
        for i, r in enumerate(rows):
            if r["fold"] == f:
                inlib[i] = cnt[r["lab"]] >= 20
    # R2 5-NN, all training labels (recount of posthoc (c))
    k_all = cv(rows, "fold", lambda tr, te: knn(tr, te))
    # R3 5-NN restricted to library types (like-for-like with the planned rule)
    k_lib = cv(rows, "fold", lambda tr, te: knn(tr, te, lib_only=True))
    loc = [r["loc"] for r in rows]
    blk = [str(r["blk"]) for r in rows]
    for name, h in [("planned rule", prim), ("5-NN all labels", k_all),
                    ("5-NN library types only", k_lib)]:
        bl = cluster_boot(blk, h, 11)
        ar = cluster_boot(loc, h, 12)
        print(f"R2/R3 {name:24s} all codas {h.mean():.4f} | library labels "
              f"{h[inlib].mean():.4f} on {inlib.sum()} | block CI "
              f"{bl[0]:.4f}-{bl[1]:.4f} | area CI {ar[0]:.4f}-{ar[1]:.4f}")
    # R4 per clan without the no-clan group
    clans = sorted({r["clan"] for r in rows} - {"none"})
    for name, h in [("planned rule", prim), ("5-NN library types", k_lib)]:
        s = ", ".join(f"{c} {h[[r['clan'] == c for r in rows]].mean():.3f}"
                      for c in clans)
        n80 = sum(h[[r["clan"] == c for r in rows]].mean() >= 0.80 for c in clans)
        print(f"R4 {name}: {n80}/{len(clans)} named clans >= 0.80 ({s})")
    # R5 recount of S1 (leave-one-area-out) and S2 (year split)
    s1 = cv(rows, "loc", lambda tr, te: [p[0] for p in rc.classify(tr, te)])
    print(f"R5 S1 leave-one-area-out (recount): {s1.mean():.4f}")
    tr = [r for r in rows if int(r["d"][:4]) <= 1999]
    te = [r for r in rows if int(r["d"][:4]) >= 2000]
    cnt = Counter(r["lab"] for r in tr)
    pr = [p[0] for p in rc.classify(tr, te)]
    m = [cnt[r["lab"]] >= 20 for r in te]
    hit = np.array([p == r["lab"] for p, r in zip(pr, te)])
    print(f"R5 S2 year split (recount): library labels {hit[m].mean():.4f} on "
          f"{sum(m)}, all {hit.mean():.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
