"""Second round of post hoc checks for the Hear . transferred re-check.

Not in the plan. Written after an independent review of the branch, once the
planned verdict and the first two post hoc rounds were known. It asks:

  A. how high the planned rule can score on S02's own labels (its ceiling);
  B. every post hoc rule variant tried so far, on the same block folds, with
     one bootstrap method, side by side;
  C. how many Galapagos codas carry a type that the other areas lack;
  D. how unevenly the clans fall into the five folds, and whether the planned
     accuracy depends on the block rule or the deal;
  E. the count-only baseline under the other tie rule, and the primary
     interval with another bootstrap seed.

The frozen scorer (hear_transfer.py) is used only to read the CSV and, as a
check, to compare its blocks and planned-rule hits with the code below.
    python3 -I experiments/hear_transfer_review2.py PATH/pacific_coda_data.csv
Saved output: experiments/hear-transfer/review2.txt
"""
import os
import sys
from collections import Counter
from datetime import date as Date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

import hear_transfer as ht  # noqa: E402

MIN_TRAIN = 20
NBOOT = 9999
SEED = 5
CLANS = ["FP", "PALI", "PO", "REG", "RI", "SH", "SI"]


# ---------------------------------------------------------------- blocks
def build_blocks(p, gap=3, use_grp=True):
    """Encounter blocks as in plan steps 1-4, with the day gap as a parameter.

    Returns (block index per row, in date order; number of blocks)."""
    nodes = sorted(set(zip(p["loc"], p["date"])))
    idx = {v: i for i, v in enumerate(nodes)}
    parent = list(range(len(nodes)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def join(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    full = {}
    for loc, d in nodes:
        if len(d) == 10:
            full.setdefault(loc, []).append(d)
    for loc, ds in full.items():
        ds.sort()
        for a, b in zip(ds, ds[1:]):
            if (Date.fromisoformat(b) - Date.fromisoformat(a)).days <= gap:
                join(idx[(loc, a)], idx[(loc, b)])
    row_node = np.array([idx[v] for v in zip(p["loc"], p["date"])])
    if use_grp:
        for _, rows in p.groupby("grpvar").indices.items():
            ns = np.unique(row_node[rows])
            for j in ns[1:]:
                join(ns[0], j)
    start = {}
    for (loc, d), i in idx.items():
        t = Date.fromisoformat(d) if len(d) == 10 else Date(int(d[:4]), 1, 1)
        r = find(i)
        start[r] = min(start.get(r, (t, loc)), (t, loc))
    order = sorted(start, key=lambda r: start[r])
    rank = {r: k for k, r in enumerate(order)}
    return np.array([rank[find(i)] for i in row_node]), len(order)


# ---------------------------------------------------------------- rules
def rhythm_tempo(df, n):
    ici = df[[f"ICI{i}" for i in range(1, n)]].to_numpy(float)
    dur = df.duration.to_numpy(float)
    return np.hstack([ici / dur[:, None], np.log(dur)[:, None]])


def abs_gaps(df, n):
    return df[[f"ICI{i}" for i in range(1, n)]].to_numpy(float)


def modal_n(sub):
    c = Counter(sub.n)
    top = max(c.values())
    return min(n for n, v in c.items() if v == top)


def templates_cv(p, fold, featfn=rhythm_tempo, insample=False):
    """Planned template rule (nearest per-type mean, pooled within-type SD per
    click count). Returns hits, in-library mask, count-only hits under both
    tie rules, and the number of (fold, click count) cells with a tie."""
    y = p.label.to_numpy(object)
    hit = np.zeros(len(p), bool)
    inlib = np.zeros(len(p), bool)
    base_hi = np.zeros(len(p), bool)
    base_lo = np.zeros(len(p), bool)
    ties = 0
    for f in np.unique(fold):
        trm = np.ones(len(p), bool) if insample else fold != f
        tem = np.ones(len(p), bool) if insample else fold == f
        tr = p[trm]
        cnt = tr.label.value_counts()
        lib = sorted(t for t, c in cnt.items() if c >= MIN_TRAIN)
        groups = {}
        for t, sub in tr[tr.label.isin(lib)].groupby("label"):
            n = modal_n(sub)
            groups.setdefault(n, []).append((t, featfn(sub[sub.n == n], n)))
        model = {}
        for n, items in groups.items():
            names = [t for t, _ in items]
            mu = np.array([x.mean(0) for _, x in items])
            ss = sum(((x - m) ** 2).sum(0) for (_, x), m in zip(items, mu))
            N = sum(len(x) for _, x in items)
            sd = np.maximum(np.sqrt(ss / max(N - len(names), 1)), 1e-9)
            top = max(cnt[t] for t in names)
            tied = sorted(t for t in names if cnt[t] == top)
            ties += len(tied) > 1
            model[n] = (names, mu, sd, tied[-1], tied[0])
        te_idx = np.where(tem)[0]
        te = p.iloc[te_idx]
        inlib[te_idx] = te.label.isin(lib).to_numpy()
        for n, ii in te.groupby("n").indices.items():
            if n not in model:
                continue  # abstention, scored wrong
            names, mu, sd, hi, lo = model[n]
            x = featfn(te.iloc[ii], n)
            d = (((x[:, None, :] - mu[None]) / sd) ** 2).sum(2)
            rows = te_idx[ii]
            hit[rows] = np.array(names, dtype=object)[d.argmin(1)] == y[rows]
            base_hi[rows] = y[rows] == hi
            base_lo[rows] = y[rows] == lo
    return hit, inlib, base_hi, base_lo, ties


def knn_cv(p, fold, featfn, lib_only, k=5):
    """k nearest training codas with the same click count, majority label,
    vote ties to the smallest label string. lib_only keeps training codas of
    types with >= 20 training codas (any click count)."""
    y = p.label.to_numpy(object)
    hit = np.zeros(len(p), bool)
    for f in np.unique(fold):
        tr = p[fold != f]
        if lib_only:
            cnt = tr.label.value_counts()
            tr = tr[(tr.label.map(cnt) >= MIN_TRAIN).to_numpy()]
        te_idx = np.where(fold == f)[0]
        te = p.iloc[te_idx]
        for n, ii in te.groupby("n").indices.items():
            trn = tr[tr.n == n]
            if len(trn) == 0:
                continue
            labs = trn.label.to_numpy(object)
            kk = min(k, len(trn))
            _, nb = cKDTree(featfn(trn, n)).query(featfn(te.iloc[ii], n), k=kk)
            nb = np.asarray(nb).reshape(len(ii), kk)
            for j, row in enumerate(nb):
                c = Counter(labs[row])
                top = max(c.values())
                pred = min(t for t, v in c.items() if v == top)
                hit[te_idx[ii[j]]] = pred == y[te_idx[ii[j]]]
    return hit


def boot(blk, vals, seed=SEED, nboot=NBOOT):
    """Block bootstrap of pooled means; vals is (k, N). Returns (2, k)."""
    ub, inv = np.unique(blk, return_inverse=True)
    vals = np.atleast_2d(np.asarray(vals, float))
    S = np.array([np.bincount(inv, v, len(ub)) for v in vals])
    N = np.bincount(inv, minlength=len(ub)).astype(float)
    rng = np.random.default_rng(seed)
    out = np.empty((nboot, len(vals)))
    for b in range(nboot):
        w = np.bincount(rng.integers(0, len(ub), len(ub)), minlength=len(ub))
        out[b] = S @ w / (N @ w)
    return np.percentile(out, [2.5, 97.5], 0), out


def clan_line(p, h):
    acc = {c: h[(p.clan == c).to_numpy()].mean() for c in CLANS}
    n80 = sum(a >= 0.80 for a in acc.values())
    s = ", ".join(f"{c} {acc[c]:.3f}" for c in CLANS)
    none = h[(p.clan == "none").to_numpy()].mean()
    return f"{n80}/7 named clans >= 0.80 ({s}; no clan {none:.3f})"


# ---------------------------------------------------------------- main
def main(path):
    p = ht.load(path)
    y = p.label.to_numpy(object)
    blk, nb = build_blocks(p)
    fold = blk % 5
    q = ht.blocks(p.copy())
    same = (q.fold.to_numpy() == fold).all() and q.block.nunique() == nb
    print("Post hoc, second round after an independent review. Not in the plan.")
    print(f"labelled codas {len(p)}, blocks {nb}; blocks and folds match the "
          f"frozen scorer: {bool(same)}")
    hit, inlib, b_hi, b_lo, ties = templates_cv(p, fold)
    print(f"planned rule recomputed here: {hit.mean():.4f} (frozen scorer "
          f"0.7515), library labels {hit[inlib].mean():.4f} on {inlib.sum()}")

    print("\nA. Ceiling of the planned rule on S02's own labels")
    ins = templates_cv(p, np.zeros(len(p), int), insample=True)[0]
    ci, res = boot(blk, ins)
    print(f"  in-sample (fit and score on all codas): {ins.mean():.4f}; block "
          f"bootstrap of the in-sample hits {ci[0, 0]:.4f}-{ci[1, 0]:.4f}; "
          f"resamples >= 0.80: {(res[:, 0] >= 0.80).mean():.3f}")
    tra = []
    for f in range(5):
        sub = p[fold != f].reset_index(drop=True)
        tra.append(templates_cv(sub, np.zeros(len(sub), int), insample=True)[0]
                   .mean())
    print("  each fold's training set scored on itself: "
          + ", ".join(f"{a:.4f}" for a in tra))
    rnd = []
    for s in range(1, 6):
        rf = np.random.default_rng(s).integers(0, 5, len(p))
        rnd.append(templates_cv(p, rf)[0].mean())
    print("  random coda folds (encounters split), seeds 1-5: "
          + ", ".join(f"{a:.4f}" for a in rnd)
          + f"; held-out blocks cost {np.mean(rnd) - hit.mean():.4f} against "
          f"their mean")

    print("\nB. Post hoc rule variants, same 5 block folds, block bootstrap "
          f"{NBOOT} (seed {SEED})")
    variants = [
        ("(b) template rule on absolute gaps (library types)",
         templates_cv(p, fold, featfn=abs_gaps)[0]),
        ("(c) 5-NN absolute gaps, all labels", knn_cv(p, fold, abs_gaps, False)),
        ("(c') 5-NN absolute gaps, library types only",
         knn_cv(p, fold, abs_gaps, True)),
        ("(d) 5-NN rhythm + log duration, all labels",
         knn_cv(p, fold, rhythm_tempo, False)),
        ("(d') 5-NN rhythm + log duration, library types only",
         knn_cv(p, fold, rhythm_tempo, True)),
    ]
    for name, h in [("planned rule (frozen)", hit)] + variants:
        ci, _ = boot(blk, np.vstack([h, h.astype(float) - b_hi]))
        print(f"  {name}: {h.mean():.4f} ({ci[0, 0]:.4f}-{ci[1, 0]:.4f}); "
              f"library labels {h[inlib].mean():.4f}; gain over count only "
              f"{(h.astype(float) - b_hi).mean():+.4f} (lower {ci[0, 1]:+.4f})")
        print(f"      {clan_line(p, h)}")
    rf = np.random.default_rng(2).integers(0, 5, len(p))
    e = knn_cv(p, rf, abs_gaps, False)
    print(f"  (e) 5-NN absolute gaps, all labels, random coda folds (seed 2, "
          f"encounters split): {e.mean():.4f}")

    print("\nC. Galapagos (S1 leave-one-area-out)")
    gal = (p["loc"] == "GAL").to_numpy()
    other = p[~gal].label.value_counts()
    elsewhere = p[gal].label.map(other).fillna(0).to_numpy()
    print(f"  GAL codas {gal.sum()}: type absent from every other area "
          f"{int((elsewhere == 0).sum())}; type with fewer than 20 codas in "
          f"the other areas {int((elsewhere < 20).sum())}")

    print("\nD. Fold composition and sensitivity of the planned rule")
    for f in range(5):
        te = (fold == f)
        s = ", ".join(f"{c} {int((te & (p.clan == c).to_numpy()).sum())}/"
                      f"{int((~te & (p.clan == c).to_numpy()).sum())}"
                      for c in CLANS + ["none"])
        print(f"  fold {f} held out/training: {s}")
    for c in ["PALI", "SI"]:
        m = (p.clan == c).to_numpy()
        print(f"  {c}: held-out accuracy by fold "
              + ", ".join(f"{f}: {hit[m & (fold == f)].mean():.4f} on "
                          f"{int((m & (fold == f)).sum())}"
                          if (m & (fold == f)).any() else f"{f}: none"
                          for f in range(5)))
    for gap in (0, 1, 3, 7, 14, 30, 365):
        b2, n2 = build_blocks(p, gap=gap)
        print(f"  block gap {gap:>3} days: {n2} blocks, planned rule "
              f"{templates_cv(p, b2 % 5)[0].mean():.4f}")
    deal = []
    for s in range(1, 11):
        perm = np.random.default_rng(100 + s).permutation(nb)
        deal.append(templates_cv(p, perm[blk] % 5)[0].mean())
    print(f"  random deal of the {nb} blocks, seeds 101-110: "
          f"{min(deal):.4f}-{max(deal):.4f} (mean {np.mean(deal):.4f})")
    g = p.grpvar.astype(str).to_numpy()
    ug, gi = np.unique(g, return_inverse=True)
    gf = np.random.default_rng(9).permutation(len(ug))[gi] % 5
    print(f"  folds by grpvar alone ({len(ug)} groups, random deal, seed 9): "
          f"{templates_cv(p, gf)[0].mean():.4f}")

    print("\nE. Count-only tie rule and bootstrap seed")
    ci, _ = boot(blk, np.vstack([hit.astype(float) - b_hi,
                                 hit.astype(float) - b_lo]))
    print(f"  (fold, click count) cells with a tie for the most training "
          f"codas: {ties}")
    print(f"  ties to the largest label (frozen scorer): count only "
          f"{b_hi.mean():.4f}, gain {(hit.astype(float) - b_hi).mean():+.4f} "
          f"(lower {ci[0, 0]:+.4f})")
    print(f"  ties to the smallest label: count only {b_lo.mean():.4f}, gain "
          f"{(hit.astype(float) - b_lo).mean():+.4f} (lower {ci[0, 1]:+.4f})")
    for s in (1, 2026, 77):
        ci, _ = boot(blk, hit, seed=s)
        print(f"  primary block interval, this script's bootstrap, seed {s}: "
              f"{ci[0, 0]:.4f}-{ci[1, 0]:.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
