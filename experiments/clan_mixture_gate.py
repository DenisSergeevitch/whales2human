"""Calibrate the T-203 clan-mixture gate (TV > 0.10) on held-out S02 Galapagos years.

Independent of experiments/galapagos_clan_mixture*.py: own parser, numpy EM,
scipy linear program. Exploratory sensitivity analysis; see
experiments/clan-mixture-gate.md for the frozen plan.
"""
import argparse
import hashlib
import sys

import numpy as np
import pandas as pd
from scipy.optimize import linprog

SHA_S02 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
SHA_S03 = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
CLANS = ["REG", "PO", "PALI", "SH", "SI", "FP", "RI"]
K = 30
N_S03 = 687
GATE = 0.10
MIN_CLAN = 30


def check(path, sha):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h != sha:
        sys.exit(f"checksum mismatch for input: {h}")


def lengths(df):
    ici = df[[c for c in df.columns if c.startswith("ICI")]].apply(
        pd.to_numeric, errors="coerce").fillna(0.0).to_numpy()
    out = np.empty(len(ici), dtype=int)
    for i, row in enumerate(ici):
        nz = np.nonzero(row)[0]
        out[i] = (nz[-1] + 1 if len(nz) else 0) + 1  # gaps up to last nonzero, +1
    return np.minimum(out, K)


def hist(lens):
    return np.bincount(lens, minlength=K + 1)[1:K + 1].astype(float)


def em(P, n, iters=20000, tol=1e-12):
    w = np.full(P.shape[0], 1.0 / P.shape[0])
    N = n.sum()
    for _ in range(iters):
        mix = w @ P
        r = (w[:, None] * P) / np.where(mix > 0, mix, 1.0)[None, :]
        w_new = (r * n[None, :]).sum(1) / N
        if np.abs(w_new - w).max() < tol:
            w = w_new
            break
        w = w_new
    return w


def tv(p, q):
    return 0.5 * np.abs(p - q).sum()


def tv_min(P, q):
    C, Kb = P.shape
    # variables: w (C), ep (Kb), em (Kb)
    c = np.concatenate([np.zeros(C), 0.5 * np.ones(2 * Kb)])
    A_eq = np.zeros((Kb + 1, C + 2 * Kb))
    A_eq[:Kb, :C] = P.T
    A_eq[:Kb, C:C + Kb] = -np.eye(Kb)
    A_eq[:Kb, C + Kb:] = np.eye(Kb)
    A_eq[Kb, :C] = 1.0
    b_eq = np.concatenate([q, [1.0]])
    res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
    return res.fun


def score(ref, sample_lens):
    """ref: dict clan -> length array. Returns (TV at EM fit, TV minimum, weights)."""
    names = [c for c in CLANS if c in ref]
    P = np.array([hist(ref[c]) / len(ref[c]) for c in names])
    n = hist(sample_lens)
    q = n / n.sum()
    w = em(P, n)
    return tv(w @ P, q), tv_min(P, q), dict(zip(names, w))


def date_spread_sample(dates, n_target, rng):
    idx_by_date = {d: np.flatnonzero(dates == d) for d in np.unique(dates)}
    sizes = np.array([len(v) for v in idx_by_date.values()])
    if sizes.sum() <= n_target:
        return np.concatenate(list(idx_by_date.values()))
    cap = 0
    while np.minimum(sizes, cap + 1).sum() <= n_target:
        cap += 1
    chosen, left = [], []
    for v in idx_by_date.values():
        perm = rng.permutation(v)
        chosen.append(perm[:cap])
        left.append(perm[cap:])
    chosen = np.concatenate(chosen)
    left = np.concatenate(left)
    extra = rng.choice(left, n_target - len(chosen), replace=False)
    return np.concatenate([chosen, extra])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pacific", required=True)
    ap.add_argument("--galapagos", required=True)
    ap.add_argument("--draws", type=int, default=200)
    ap.add_argument("--seed", type=int, default=203)
    ap.add_argument("--posthoc", action="store_true",
                    help="also run the post hoc within-year date split")
    a = ap.parse_args()
    check(a.pacific, SHA_S02)
    check(a.galapagos, SHA_S03)

    s02 = pd.read_csv(a.pacific, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    gal = s02[s02["loc"] == "GAL"].reset_index(drop=True)
    gal_len = lengths(gal)
    gal_year = gal["year"].astype(int).to_numpy()
    gal_date = gal["date"].to_numpy()
    gal_clan = gal["clan_name"].to_numpy()
    s03 = pd.read_csv(a.galapagos, dtype=str, keep_default_na=False)
    s03_len = lengths(s03)
    print(f"S02 GAL rows {len(gal)}; labelled in seven clans {np.isin(gal_clan, CLANS).sum()}; S03 rows {len(s03)}")

    print("\nClan rows by year (S02 GAL):")
    tab = pd.crosstab(gal_year, gal_clan)
    print(tab.to_string())

    # S03 against all years (reproduction of T-203)
    ref_all = {c: gal_len[gal_clan == c] for c in CLANS}
    t_em, t_min, w = score(ref_all, s03_len)
    print(f"\nS03 vs all S02 GAL clans: TV at EM fit {t_em:.5f}; direct TV minimum {t_min:.5f}")
    print("  weights " + " ".join(f"{k}={v:.3f}" for k, v in w.items()))

    rng = np.random.default_rng(a.seed)
    years = [y for y in sorted(set(gal_year)) if (gal_year == y).sum() >= N_S03]
    rows = []
    for sens in ("primary", "shared-clans"):
        print(f"\nHeld-out years ({sens}):")
        print("year  n_rows dates dropped_clans        median_TV_em  frac>0.10  median_TVmin  frac>0.10")
        for y in years:
            hold = gal_year == y
            ref = {}
            dropped = []
            for c in CLANS:
                r = gal_len[(~hold) & (gal_clan == c)]
                ok = len(r) >= MIN_CLAN
                if sens == "shared-clans":
                    ok = ok and ((hold) & (gal_clan == c)).sum() >= MIN_CLAN
                if ok:
                    ref[c] = r
                else:
                    dropped.append(c)
            pool = np.flatnonzero(hold)
            if sens == "shared-clans":
                pool = pool[np.isin(gal_clan[pool], list(ref))]
            tems, tmins = [], []
            for _ in range(a.draws):
                pick = pool[date_spread_sample(gal_date[pool], N_S03, rng)]
                e, m, _w = score(ref, gal_len[pick])
                tems.append(e)
                tmins.append(m)
            tems, tmins = np.array(tems), np.array(tmins)
            rows.append((sens, y, np.median(tems), np.median(tmins)))
            print(f"{y}  {len(pool):6d} {len(set(gal_date[pool])):5d} {','.join(dropped) or '-':20s} "
                  f"{np.median(tems):12.5f} {np.mean(tems > GATE):9.3f} {np.median(tmins):13.5f} {np.mean(tmins > GATE):9.3f}")

    print("\nVerdicts (frozen rule):")
    for sens in ("primary", "shared-clans"):
        for label, col, s03v in (("TV at EM fit", 2, t_em), ("direct TV minimum", 3, t_min)):
            meds = np.array([r[col] for r in rows if r[0] == sens])
            over = int((meds > GATE).sum())
            if s03v > meds.max() and over <= 1:
                v = "gate supported"
            elif over >= 3 or s03v <= meds.max():
                v = "gate uncalibrated (T-203 qualified)"
            else:
                v = "partly calibrated"
            rank = int((meds >= s03v).sum())
            print(f"  {sens:12s} {label:18s}: S03 {s03v:.5f}; held-out medians > 0.10 in {over}/{len(meds)}; "
                  f"max median {meds.max():.5f}; years at or above S03 {rank}/{len(meds)} -> {v}")

    if a.posthoc:
        posthoc_date_split(gal_len, gal_year, gal_date, gal_clan, s03_len,
                           s03["date"].to_numpy(), years, a.draws, np.random.default_rng(a.seed + 1))
        posthoc_s03_bootstrap(ref_all, s03_len, s03["date"].to_numpy(), rows, a.draws,
                              np.random.default_rng(a.seed + 2))


def posthoc_s03_bootstrap(ref_all, s03_len, s03_date, rows, draws, rng):
    """POST HOC AFTER REVIEW. Date bootstrap of S03 (resample its 23 dates with replacement),
    to show how far the S03 TV moves against the 0.0035 margin to held-out 1999."""
    dates = np.unique(s03_date)
    by = {d: np.flatnonzero(s03_date == d) for d in dates}
    tems, tmins = [], []
    for _ in range(draws):
        pick = np.concatenate([by[d] for d in rng.choice(dates, len(dates), replace=True)])
        e, m, _w = score(ref_all, s03_len[pick])
        tems.append(e)
        tmins.append(m)
    tems, tmins = np.array(tems), np.array(tmins)
    prim = {r[1]: (r[2], r[3]) for r in rows if r[0] == "primary"}
    print("\nPOST HOC AFTER REVIEW: S03 date bootstrap (23 dates resampled with replacement):")
    print(f"  TV at EM fit median {np.median(tems):.5f}, 95% {np.percentile(tems, 2.5):.5f}-{np.percentile(tems, 97.5):.5f}; "
          f"share of draws below held-out 1999 median {np.mean(tems < prim[1999][0]):.3f}, below 2013 median {np.mean(tems < prim[2013][0]):.3f}")
    print(f"  TV minimum   median {np.median(tmins):.5f}, 95% {np.percentile(tmins, 2.5):.5f}-{np.percentile(tmins, 97.5):.5f}; "
          f"share of draws below held-out 1999 median {np.mean(tmins < prim[1999][1]):.3f}")


def posthoc_date_split(gal_len, gal_year, gal_date, gal_clan, s03_len, s03_date, years, draws, rng):
    """POST HOC (added after the frozen verdict). Within-year date split: half the dates of a
    year are held out; the reference keeps the other half and all other years, so no clan
    loses its own year. S03 is subsampled to the same size against the full reference."""
    print("\nPOST HOC within-year date split (half of a year's dates held out):")
    print("year  n_sample  median_TV_em  frac>0.10  S03_same_n_median_TV_em  S03_frac>0.10")
    ref_all = {c: gal_len[gal_clan == c] for c in CLANS}
    for y in years:
        ys_dates = np.unique(gal_date[gal_year == y])
        tems, s03s, ns = [], [], []
        for _ in range(draws):
            held_dates = rng.choice(ys_dates, len(ys_dates) // 2, replace=False)
            hold = np.isin(gal_date, held_dates)
            ref = {c: gal_len[(~hold) & (gal_clan == c)] for c in CLANS}
            ref = {c: v for c, v in ref.items() if len(v) >= MIN_CLAN}
            pool = np.flatnonzero(hold)
            n = min(N_S03, len(pool))
            pick = pool[date_spread_sample(gal_date[pool], n, rng)]
            tems.append(score(ref, gal_len[pick])[0])
            sp = date_spread_sample(s03_date, n, rng)
            s03s.append(score(ref_all, s03_len[sp])[0])
            ns.append(n)
        tems, s03s = np.array(tems), np.array(s03s)
        print(f"{y}  {int(np.median(ns)):8d} {np.median(tems):13.5f} {np.mean(tems > GATE):9.3f} "
              f"{np.median(s03s):24.5f} {np.mean(s03s > GATE):13.3f}")


if __name__ == "__main__":
    main()
