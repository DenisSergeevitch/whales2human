"""POST HOC, AFTER INDEPENDENT REVIEW. Follow-up checks for clan_mixture_gate.py.

Nothing here was in the frozen plan (experiments/clan-mixture-gate.md). Every check
was added after an independent pre-publication review of the branch. The frozen
scorer is imported unchanged, so the held-out draws below are the same draws it
scores (seed 203), and its parser, EM, TV and date-spread sampler are reused.

A. The same primary draws, repeated as a self-check of the frozen medians.
B. T-203's second arm (parametric-bootstrap chi-square p < 0.01) on those draws.
C. Reference-size control: the thin clan reference is built from the held-out
   year itself, so there is no between-year change at all.
D. S03 scored against each held-out year's reduced reference.
E. The frozen rule's thresholds re-read without 1999, on extra seeds, and on the
   post hoc half-year split already printed by clan_mixture_gate.py --posthoc.

Usage:
    python3 -I experiments/clan_mixture_gate_posthoc.py --pacific "$D/S02/pacific_coda_data.csv" \
        --galapagos "$D/S03/codasp.galapagos.20260423.csv"
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clan_mixture_gate as G  # noqa: E402  frozen scorer, unchanged

B_PBOOT = 300  # T-203's published run used 300 parametric draws (p floor 1/301)
P_GATE = 0.01


def rule(s03v, meds):
    """The frozen verdict rule, applied to any list of held-out medians."""
    meds = np.asarray(meds)
    over = int((meds > G.GATE).sum())
    if s03v > meds.max() and over <= 1:
        v = "gate supported"
    elif over >= 3 or s03v <= meds.max():
        v = "gate uncalibrated (T-203 qualified)"
    else:
        v = "partly calibrated"
    return f"{over}/{len(meds)} medians > 0.10; max {meds.max():.5f}; S03 {s03v:.5f} -> {v}"


def tv_em(ref, lens):
    names = [c for c in G.CLANS if c in ref]
    P = np.array([G.hist(ref[c]) / len(ref[c]) for c in names])
    n = G.hist(lens)
    w = G.em(P, n)
    return G.tv(w @ P, n / n.sum())


def pmfs(ref):
    names = [c for c in G.CLANS if c in ref]
    return np.array([G.hist(ref[c]) / len(ref[c]) for c in names])


def em_t203(P, counts, tol=1e-7, iters=1000):
    """EM with T-203's own settings (start 1/C, stop at a step < 1e-7 or 1,000
    iterations), for a batch of count vectors (rows of `counts`)."""
    counts = np.atleast_2d(counts).astype(float)
    W = np.full((counts.shape[0], P.shape[0]), 1.0 / P.shape[0])
    tot = counts.sum(1, keepdims=True)
    active = np.ones(counts.shape[0], bool)
    for _ in range(iters):
        mix = W @ P
        ratio = np.divide(counts, mix, out=np.zeros_like(counts), where=mix > 0)
        Wn = W * (ratio @ P.T) / tot
        step = np.abs(Wn - W).max(1)
        W = np.where(active[:, None], Wn, W)
        active &= step >= tol
        if not active.any():
            break
    return W


def chi_square(pmf, counts):
    """T-203's Pearson chi-square: bins with expected >= 1 one by one, the rest pooled."""
    pmf, counts = np.atleast_2d(pmf), np.atleast_2d(counts).astype(float)
    exp = counts.sum(1, keepdims=True) * pmf
    big = exp >= 1
    safe = np.where(big, exp, 1.0)
    chi = np.where(big, (counts - exp) ** 2 / safe, 0.0).sum(1)
    po = np.where(big, 0.0, counts).sum(1)
    pe = np.where(big, 0.0, exp).sum(1)
    chi += np.where(pe > 0, (po - pe) ** 2 / np.where(pe > 0, pe, 1.0), 0.0)
    return chi


def pboot_p(P, counts, rng, B=B_PBOOT):
    """T-203's goodness-of-fit p: simulate from the fitted mixture, refit, compare chi-square."""
    w = em_t203(P, counts)[0]
    pmf = w @ P
    chi = chi_square(pmf, counts)[0]
    sims = rng.multinomial(int(counts.sum()), pmf / pmf.sum(), size=B)
    ws = em_t203(P, sims)
    chis = chi_square(ws @ P, sims)
    return chi, (1 + int((chis >= chi - 1e-9).sum())) / (B + 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pacific", required=True)
    ap.add_argument("--galapagos", required=True)
    ap.add_argument("--draws", type=int, default=200)
    a = ap.parse_args()
    G.check(a.pacific, G.SHA_S02)
    G.check(a.galapagos, G.SHA_S03)

    s02 = pd.read_csv(a.pacific, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    gal = s02[s02["loc"] == "GAL"].reset_index(drop=True)
    L = G.lengths(gal)
    Y = gal["year"].astype(int).to_numpy()
    D = gal["date"].to_numpy()
    C = gal["clan_name"].to_numpy()
    s03 = pd.read_csv(a.galapagos, dtype=str, keep_default_na=False)
    L3 = G.lengths(s03)
    D3 = s03["date"].to_numpy()
    years = [y for y in sorted(set(Y)) if (Y == y).sum() >= G.N_S03]
    ref_all = {c: L[C == c] for c in G.CLANS}
    s03_em, s03_min, _w = G.score(ref_all, L3)

    def ref_without(y):
        r = {c: L[(Y != y) & (C == c)] for c in G.CLANS}
        return {c: v for c, v in r.items() if len(v) >= G.MIN_CLAN}

    print("POST HOC, AFTER INDEPENDENT REVIEW. None of these checks is in the frozen plan.")
    print(f"S03 against all S02 GAL clans: TV at EM fit {s03_em:.5f}; TV minimum {s03_min:.5f}; "
          f"{len(np.unique(D3))} dates")

    print("\nHeld-out year coverage: dates, rows, SI and PALI rows in the year and left in the reference")
    for y in years:
        r = ref_without(y)
        print(f"  {y}: {len(np.unique(D[Y == y])):2d} dates, {(Y == y).sum():5d} rows; "
              f"SI {((Y == y) & (C == 'SI')).sum():4d} held, {len(r.get('SI', [])):4d} left; "
              f"PALI {((Y == y) & (C == 'PALI')).sum():5d} held, {len(r.get('PALI', [])):5d} left")
    print(f"  S03 is fit against SI {len(ref_all['SI'])} and PALI {len(ref_all['PALI'])} rows")

    # A + B. The frozen scorer's primary draws (same rng sequence, seed 203) and T-203's p arm.
    rng = np.random.default_rng(203)
    rng_p = np.random.default_rng(2031)
    P3 = pmfs(ref_all)
    chi3, p3 = pboot_p(P3, G.hist(L3), rng_p)
    print(f"\nB. T-203's p arm (parametric bootstrap, {B_PBOOT} draws, T-203's EM settings; "
          f"p floor {1 / (B_PBOOT + 1):.4f})")
    print(f"  S03 against all S02 GAL clans: chi-square {chi3:.2f}, p {p3:.4f}")
    print("  year  median_TV_em  median_p  p<0.01  p_at_floor  TV>0.10_or_p<0.01")
    tv_meds, min_meds, p_meds, either = {}, {}, {}, {}
    for y in years:
        ref = ref_without(y)
        P = pmfs(ref)
        pool = np.flatnonzero(Y == y)
        tvs, mins, ps = [], [], []
        for _ in range(a.draws):
            pick = pool[G.date_spread_sample(D[pool], G.N_S03, rng)]
            e, m, _w = G.score(ref, L[pick])
            tvs.append(e)
            mins.append(m)
            ps.append(pboot_p(P, G.hist(L[pick]), rng_p)[1])
        tvs, ps = np.array(tvs), np.array(ps)
        tv_meds[y], min_meds[y], p_meds[y] = np.median(tvs), np.median(mins), np.median(ps)
        either[y] = np.mean((tvs > G.GATE) | (ps < P_GATE))
        print(f"  {y}  {tv_meds[y]:12.5f}  {p_meds[y]:8.4f}  {np.mean(ps < P_GATE):6.3f}  "
              f"{np.mean(ps <= 1 / (B_PBOOT + 1) + 1e-12):10.3f}  {either[y]:17.3f}")
    print("  (A: the median TV column repeats the frozen primary medians; same draws)")
    print("  A. median TV minimum, same draws: " + " ".join(f"{y} {min_meds[y]:.5f}" for y in years))
    n_p = sum(p_meds[y] < P_GATE for y in years)
    n_either = sum(either[y] > 0.5 for y in years)
    print(f"  p arm: median p < 0.01 in {n_p}/{len(years)} held-out years "
          f"({sum(p_meds[y] < P_GATE for y in years if y != 1999)}/{len(years) - 1} without 1999); "
          f"S03 p {p3:.4f} is no lower than {sum(p_meds[y] <= p3 + 1e-12 for y in years)} of the medians")
    print(f"  T-203's whole gate (TV > 0.10 or p < 0.01) fires in most draws of {n_either}/{len(years)} years")

    # C. Reference-size control.
    print("\nC. Reference-size control (TV at EM fit; the thin clan reference is drawn from the "
          "held-out year itself; test = date-spread draw from the rest of that year)")
    rng_c = np.random.default_rng(2032)
    for y, clan in ((1999, "SI"), (2013, "PALI")):
        base = ref_without(y)
        yr = np.flatnonzero(Y == y)
        own = yr[C[yr] == clan]
        for nref in (len(base[clan]), len(own) // 2):
            tvs, ns = [], []
            for _ in range(a.draws):
                r_idx = rng_c.choice(own, nref, replace=False)
                ref = dict(base)
                ref[clan] = L[r_idx]
                pool = np.setdiff1d(yr, r_idx)
                n = min(G.N_S03, len(pool))
                tvs.append(tv_em(ref, L[pool[G.date_spread_sample(D[pool], n, rng_c)]]))
                ns.append(n)
            tvs = np.array(tvs)
            print(f"  {y}: {clan} reference = {nref} random rows of {y} (primary uses {len(base[clan])} "
                  f"from other years); sample {ns[0]}; median {np.median(tvs):.5f}; "
                  f"5-95% {np.percentile(tvs, 5):.5f}-{np.percentile(tvs, 95):.5f}; > 0.10 {np.mean(tvs > G.GATE):.3f}")
    s03_red = {y: G.score(ref_without(y), L3) for y in years}
    for clan, y in (("SI", 1999), ("PALI", 2013)):
        nref = len(ref_without(y)[clan])
        tvs = []
        for _ in range(a.draws):
            ref = dict(ref_all)
            ref[clan] = rng_c.choice(ref_all[clan], nref, replace=False)
            tvs.append(tv_em(ref, L3))
        tvs = np.array(tvs)
        print(f"  S03 with its {clan} reference thinned to {nref} random rows (all years): median "
              f"{np.median(tvs):.5f}; 5-95% {np.percentile(tvs, 5):.5f}-{np.percentile(tvs, 95):.5f}; "
              f"share at or below S03's TV without {y} ({s03_red[y][0]:.5f}) {np.mean(tvs <= s03_red[y][0]):.3f}")

    # D. S03 against each held-out year's reduced reference.
    print("\nD. S03 scored against each held-out year's reduced reference")
    for y in years:
        e, m, w = s03_red[y]
        chi, p = pboot_p(pmfs(ref_without(y)), G.hist(L3), rng_p)
        print(f"  without {y}: TV at EM fit {e:.5f}; TV minimum {m:.5f}; p {p:.4f}; weights "
              + " ".join(f"{k}={v:.2f}" for k, v in w.items()))
    vals = [s03_red[y][0] for y in years]
    print(f"  range {min(vals):.5f}-{max(vals):.5f}; below 0.10 in {sum(v <= G.GATE for v in vals)}/{len(vals)}")

    # E. The frozen rule's thresholds re-read.
    print("\nE. Frozen rule thresholds re-read (post hoc)")
    print("  primary, all 7 years, TV at EM fit: " + rule(s03_em, [tv_meds[y] for y in years]))
    print("  primary without 1999, TV at EM fit: " + rule(s03_em, [tv_meds[y] for y in years if y != 1999]))
    print("  primary without 1999, TV minimum:   " + rule(s03_min, [min_meds[y] for y in years if y != 1999]))
    print("  extra seeds (median TV at EM fit over the same number of draws):")
    for y in (1989, 1999, 2013):
        ref = ref_without(y)
        pool = np.flatnonzero(Y == y)
        meds = []
        for seed in (1, 2, 3, 4):
            r = np.random.default_rng(seed)
            meds.append(np.median([tv_em(ref, L[pool[G.date_spread_sample(D[pool], G.N_S03, r)]])
                                   for _ in range(a.draws)]))
        print(f"    {y}: seeds 1-4 " + " ".join(f"{v:.5f}" for v in meds) + f"; seed 203 {tv_meds[y]:.5f}")
    # half-year split: same rng sequence as posthoc_date_split in the frozen scorer (seed 204)
    rng = np.random.default_rng(204)
    half = {}
    for y in years:
        ys_dates = np.unique(D[Y == y])
        tvs = []
        for _ in range(a.draws):
            held = rng.choice(ys_dates, len(ys_dates) // 2, replace=False)
            hold = np.isin(D, held)
            ref = {c: L[(~hold) & (C == c)] for c in G.CLANS}
            ref = {c: v for c, v in ref.items() if len(v) >= G.MIN_CLAN}
            pool = np.flatnonzero(hold)
            n = min(G.N_S03, len(pool))
            tvs.append(tv_em(ref, L[pool[G.date_spread_sample(D[pool], n, rng)]]))
            G.date_spread_sample(D3, n, rng)  # keeps the rng in step with the frozen scorer
        half[y] = np.median(tvs)
    print("  half-year split medians " + " ".join(f"{y} {half[y]:.5f}" for y in years))
    print("  half-year split, TV at EM fit:      " + rule(s03_em, [half[y] for y in years]))


if __name__ == "__main__":
    main()
