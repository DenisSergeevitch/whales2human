"""POST HOC, after an independent review (26 December 2026). Nothing here was
planned and nothing here changes the frozen verdict.

Where does the frozen difference between R2 and W* sit, and what do three
corrupt rows and a few loose ends do to it? Built on check.py's loader,
features and fit; the frozen score.py is not touched.

 1. How often the slowdown flag S is on, and whether it marks ends.
 2. The frozen gain split into clicks with S = 1 and clicks with S = 0.
 3. The frozen W* scored again with S set to 0 at every test click. R2 and
    this version see the same inputs and differ only in their coefficients.
 4. The coefficients of both models, and the raw gain by click number.
 5. Areas under the curve with ties averaged (corrects "S alone" in diag.py,
    which broke ties by click number).
 6. Within-ocean fits: how much of the rival's loss sits at S = 1 clicks.
 7. Kept codas with a gap under 1 ms: what they do to each number.
 8. The penalty read literally from the plan, and S02 without repeated rows.
 9. Within-ocean fits over 30 other fold draws.

Usage: python3 -I experiments/slowdown-heldout/posthoc_split.py DATA_DIR
"""
import csv
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check as C  # noqa: E402

SEED, NBOOT, SHORT = 20261225, 9999, 0.001


def load(d):
    for rel, h in C.DIGESTS.items():
        assert C.digest(os.path.join(d, rel)) == h, rel
    print("checksums verified")
    with open(os.path.join(d, "pacific_coda_data.csv"), newline="", encoding="utf-8-sig") as f:
        pac = list(csv.DictReader(f))
    dev = C.codas_from_records(pac, "nclicks")
    seen, once = set(), []
    for r in pac:
        key = (r["date"], r["grpvar"], r["nclicks"]) + tuple(r["ICI%d" % j] for j in range(1, 31))
        if key not in seen:
            seen.add(key)
            once.append(r)
    dev_once = C.codas_from_records(once, "nclicks")
    print(f"S02 rows {len(pac)}, repeats of an earlier row (same date, group and gaps) {len(pac) - len(once)}")

    def unit28(r):
        u = str(r["FVUnit"])
        return "UNK-" + str(r["FVgrp"]) if u == "UNK" else u

    sheet = pd.read_excel(os.path.join(d, "S28V/rsos211737_si_002.xlsx"), sheet_name="FULL")
    recs = [r for r in sheet.to_dict("records") if r["Year"] in (2019, 2020)]
    car = C.codas_from_records(recs, "NumClicks",
                               group=lambda r: (str(r["FVgrp"]), unit28(r), str(r["LocName"]), int(r["Year"])))
    with open(os.path.join(d, "S782M/mediterranean_codas.csv"), newline="", encoding="utf-8-sig") as f:
        mrec = [r for r in csv.DictReader(f) if r["codacontam"] == "clean"]

    def unit78(r):
        s = r["socunit"]
        return "U-" + s if s not in ("", "NA", "nan") else "G-" + r["grpvar"]

    med = C.codas_from_records(mrec, "nclicks",
                               group=lambda r: (r["grpvar"], unit78(r), r["loc"], int(r["year"])))
    return dev, dev_once, {"S28V 2019-20": car, "S782M": med}


def click_numbers(F):
    return np.where(F[:, :6].any(1), F[:, :6].argmax(1) + 4, 3)


def by_group(v, codas):
    """Group means of a per-coda vector, groups in sorted order."""
    pos = {}
    for i, (_, g) in enumerate(codas):
        pos.setdefault(g[0], []).append(i)
    return np.array([v[pos[k]].mean() for k in sorted(pos)])


def interval(d):
    rng = np.random.default_rng(SEED)
    b = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(NBOOT)]
    return np.percentile(b, [2.5, 97.5])


def rule(d, base):
    lo, hi = interval(d)
    g = d.mean()
    if g > 0 and g >= 0.01 * base and lo > 0:
        return "meets the pass conditions"
    if g <= 0 or hi < 0.01 * base:
        return "meets the rival conditions"
    return "meets neither"


def line(d, base=None):
    lo, hi = interval(d)
    s = f"{d.mean():+.5f} (95% {lo:+.5f} to {hi:+.5f})"
    if base is not None:
        s += (f" = {100 * d.mean() / base:+.2f}% of {base:.5f}"
              f" ({100 * lo / base:+.2f}% to {100 * hi / base:+.2f}%), {rule(d, base)}")
    return s


def auc(x, y):
    """Chance that an ending click ranks above a non-ending one, ties one half."""
    v, inv = np.unique(x, return_inverse=True)
    e = np.bincount(inv, weights=y, minlength=len(v))
    n = np.bincount(inv, weights=1 - y, minlength=len(v))
    below = np.concatenate([[0], np.cumsum(n)[:-1]])
    return float((e * (below + 0.5 * n)).sum() / (e.sum() * n.sum()))


def logit(model, X):
    mu, sd, w = model
    return w[0] + ((X - mu) / sd) @ w[1:]


def per_coda(v, cid, n):
    return np.bincount(cid, weights=v, minlength=n)


def folds_for(labels, seed):
    u = sorted(set(labels))
    perm = np.random.default_rng(seed).permutation(np.array(u, dtype=object))
    return {lab: i % 5 for i, lab in enumerate(perm)}


def local(codas, F, S, y, cid, which, seed=SEED):
    """Per-click losses (R2, W) of 5-fold fits inside one collection."""
    lab = [c[1][which] for c in codas]
    fmap = folds_for(lab, seed)
    fold = np.array([fmap[lab[c]] for c in cid])
    FW = np.column_stack([F, S])
    lr, lw = np.zeros(len(y)), np.zeros(len(y))
    for k in range(5):
        tr, te = fold != k, fold == k
        lr[te] = C.logloss_bits(C.train(F[tr], y[tr]), F[te], y[te])
        lw[te] = C.logloss_bits(C.train(FW[tr], y[tr]), FW[te], y[te])
    return lr, lw


def frozen_gain(rival, slow, codas):
    F, S, y, cid = C.features(codas)
    a = by_group(per_coda(C.logloss_bits(rival, F, y), cid, len(codas)), codas)
    b = by_group(per_coda(C.logloss_bits(slow, np.column_stack([F, S]), y), cid, len(codas)), codas)
    return a - b, a.mean()


def main():
    dev, dev_once, tests = load(sys.argv[1])
    Fd, Sd, yd, _ = C.features(dev)
    rival, slow = C.train(Fd, yd), C.train(np.column_stack([Fd, Sd]), yd)
    names = [f"click {k}" for k in range(4, 10)] + ["log g1", "log elapsed before", "log elapsed through",
                                                   "log previous gap", "log recent mean", "S"]
    print("\n== Coefficients fitted on S02 (standardised features)")
    for i, nm in enumerate(names):
        r = f"{rival[2][i + 1]:+.3f}" if i < 11 else "     -"
        print(f"  {nm:20s} R2 {r}   W* {slow[2][i + 1]:+.3f}")
    print(f"  {'intercept':20s} R2 {rival[2][0]:+.3f}   W* {slow[2][0]:+.3f}")

    for name, codas in tests.items():
        n = len(codas)
        F, S, y, cid = C.features(codas)
        K = click_numbers(F)
        on = S == 1
        FW, F0 = np.column_stack([F, S]), np.column_stack([F, np.zeros(len(S))])
        lr, lw, l0 = C.logloss_bits(rival, F, y), C.logloss_bits(slow, FW, y), C.logloss_bits(slow, F0, y)
        base = by_group(per_coda(lr, cid, n), codas).mean()
        g = lr - lw
        full = by_group(per_coda(g, cid, n), codas)
        print(f"\n== {name}: {n} codas, {len(y)} clicks, {len(full)} groups")
        print(f"slowdown clicks (S = 1): {int(on.sum())} of {len(y)} ({100 * on.mean():.1f}%), "
              f"in {len(set(cid[on]))} codas; share of clicks with S = 1: "
              f"{100 * S[y == 1].mean():.1f}% of ending clicks, {100 * S[y == 0].mean():.1f}% of others; "
              f"end rate {y[on].mean():.3f} with S = 1, {y[~on].mean():.3f} with S = 0")
        yr = np.array([c[1][3] for c in codas])[cid]
        if name.startswith("S28V"):
            print("  by year: " + ", ".join(f"{t}: {int(on[yr == t].sum())} of {int((yr == t).sum())}"
                                            for t in sorted(set(yr))))
        print("frozen gain R2 - W*: " + line(full, base))
        print("  part at clicks with S = 1: " + line(by_group(per_coda(g * on, cid, n), codas)))
        rest = by_group(per_coda(g * ~on, cid, n), codas)
        print("  part at clicks with S = 0: " + line(rest) + f", {100 * rest.mean() / full.mean():.0f}% of the total")
        off = by_group(per_coda(lr - l0, cid, n), codas)
        print("gain of the same W* with S set to 0 at every test click: " + line(off, base))
        print("flag as observed against flag set to 0, inside W*: "
              + line(by_group(per_coda(l0 - lw, cid, n), codas)))
        hits = by_group(per_coda(on.astype(float), cid, n), codas) > 0
        for lab, m in (("without", ~hits), ("with", hits)):
            print(f"  groups {lab} a slowdown click: {int(m.sum())}"
                  + (f", mean gain {full[m].mean():+.3f}" if m.any() else ""))
        print("raw bits gained by click number: "
              + ", ".join(f"{k}: {g[K == k].sum():+.0f}" for k in range(3, 10)))
        place = np.array([c[1][2] for c in codas])[cid]
        print("raw bits gained by place (S = 1 clicks; bits there; bits at S = 0; groups): "
              + "; ".join(f"{p} ({int(on[place == p].sum())}; {g[(place == p) & on].sum():+.0f}; "
                          f"{g[(place == p) & ~on].sum():+.0f}; "
                          f"{len(set(c[1][0] for c in codas if c[1][2] == p))})" for p in sorted(set(place))))
        print(f"area under the curve, ties averaged: S alone {auc(S, y):.3f}, click number alone {auc(K, y):.3f}, "
              f"S then click number (diag.py's 'S alone') {auc(S + 1e-9 * K, y):.3f}, "
              f"R2 {auc(logit(rival, F), y):.3f}, W* {auc(logit(slow, FW), y):.3f}")

        for which, lab in ((0, "group"), (1, "social unit")):
            a, b = local(codas, F, S, y, cid, which)
            A = by_group(per_coda(a, cid, n), codas)
            d = A - by_group(per_coda(b, cid, n), codas)
            atS = by_group(per_coda(a * on, cid, n), codas).mean()
            print(f"within-ocean fit, folds by {lab}: gain " + line(d, A.mean()))
            print(f"  R2's loss at S = 1 clicks: {atS:.5f} bits per coda, {100 * atS / A.mean():.2f}% of its loss "
                  "(the most a perfect forecast at those clicks could save)")
            big = np.where(np.maximum(a, b) > -math.log2(1e-12))[0]
            print(f"  forecasts costing more than score.py's 39.9-bit cap: {len(big)}"
                  + (", in codas with shortest gap (s) "
                     + ", ".join(f"{m:.1e}" for m in sorted({min(codas[cid[i]][0]) for i in big})) if len(big) else ""))

        short = [i for i, c in enumerate(codas) if min(c[0]) < SHORT]
        print(f"kept codas with a gap under 1 ms: {len(short)}")
        if short:
            for i in short:
                gg = codas[i][0]
                j = int(np.argmin(gg))
                print(f"  group {codas[i][1][0]}, {codas[i][1][3]}, {len(gg) + 1} clicks: "
                      f"gap {j + 1} = {gg[j]:.1e} s, slowdown clicks {int(on[cid == i].sum())}")
            left = min(min(c[0]) for i, c in enumerate(codas) if i not in short)
            print(f"  shortest gap in the other codas: {1000 * left:.1f} ms")
            rest_c = [c for i, c in enumerate(codas) if i not in short]
            d, b0 = frozen_gain(rival, slow, rest_c)
            print("  without them, frozen gain " + line(d, b0))
            F2, S2, y2, cid2 = C.features(rest_c)
            for which, lab in ((0, "group"), (1, "social unit")):
                a, b = local(rest_c, F2, S2, y2, cid2, which)
                A = by_group(per_coda(a, cid2, len(rest_c)), rest_c)
                d = A - by_group(per_coda(b, cid2, len(rest_c)), rest_c)
                print(f"  without them, within-ocean fit, folds by {lab}: gain " + line(d, A.mean()))
                atS = by_group(per_coda(a * (S2 == 1), cid2, len(rest_c)), rest_c).mean()
                print(f"    R2's loss at S = 1 clicks: {atS:.5f} bits per coda, {100 * atS / A.mean():.2f}% of its loss")

    print("\n== Other readings of the frozen fit")
    lit = (C.train(Fd, yd, 2.0), C.train(np.column_stack([Fd, Sd]), yd, 2.0))
    Fo, So, yo, _ = C.features(dev_once)
    one = (C.train(Fo, yo), C.train(np.column_stack([Fo, So]), yo))
    print(f"S02 codas used: {len(dev)}, without repeated rows {len(dev_once)}")
    for lab, m in (("penalty as the plan words it (sum of squares, not half of it)", lit),
                   ("S02 without repeated rows", one)):
        for name, codas in tests.items():
            d, b0 = frozen_gain(m[0], m[1], codas)
            print(f"{lab}, {name}: gain " + line(d, b0))

    print("\n== Within-ocean fits over 30 other fold draws (seeds 1 to 30), gain in % of R2's loss")
    for name, codas in tests.items():
        F, S, y, cid = C.features(codas)
        for which, lab in ((0, "group"), (1, "social unit")):
            v, says = [], []
            for seed in range(1, 31):
                a, b = local(codas, F, S, y, cid, which, seed)
                A = by_group(per_coda(a, cid, len(codas)), codas)
                d = A - by_group(per_coda(b, cid, len(codas)), codas)
                v.append(100 * d.mean() / A.mean())
                says.append(rule(d, A.mean()))
            print(f"{name}, folds by {lab}: median {np.median(v):+.2f}, range {min(v):+.2f} to {max(v):+.2f}; "
                  + ", ".join(f"{says.count(s)} of 30 {s}" for s in sorted(set(says))))


if __name__ == "__main__":
    main()
