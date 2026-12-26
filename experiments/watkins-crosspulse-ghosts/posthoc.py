"""Post-hoc sensitivity, density-control, and counterfactual checks for T-2952 (PR #2952).

Added after scoring and cross-model review; does NOT modify frozen plan.md, audit.py, or result.txt.
Pure Python 3.10+ standard library only. Deterministic (fixed RNG seed 2952 for permutation draws).

Usage:
  python3 -I experiments/watkins-crosspulse-ghosts/posthoc.py <WATKINS_MASTERS_DIR> \
      --verify-hashes experiments/watkins-crosspulse-ghosts/inputs.sha256
"""
from __future__ import annotations

import argparse
import bisect
import csv
import math
import random
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit as A  # reuse frozen loaders/constants without modifying audit.py

SEED = 2952
N_PERM = 2000

# Tapes that passed #2762's shifted-channel gate (count.txt)
COUNTED_SCORING_OK_TAPES = {
    "81019", "83022", "83031", "84015", "84017",
    "87018", "87019", "90012", "90026", "94002",
}


def verify_all_36(base_dir: Path, hash_file: Path) -> None:
    """Strict complete-manifest SHA-256 verification (fails if ANY of the 36 pinned files is missing)."""
    checked = 0
    with open(hash_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            expected_sha, rel_path = parts[0], parts[-1]
            prefix = "experiments/watkins-masters/"
            sub_rel = rel_path[len(prefix):] if rel_path.startswith(prefix) else rel_path
            fpath = base_dir / sub_rel
            if not fpath.exists():
                raise FileNotFoundError(f"Missing pinned file: {sub_rel}")
            got = A.sha256_file(fpath)
            if got != expected_sha:
                raise ValueError(f"SHA-256 mismatch for {sub_rel}: expected {expected_sha}, got {got}")
            checked += 1
    if checked != 36:
        raise ValueError(f"Expected 36 pinned files, verified {checked}")
    print(f"Strict manifest check: PASS ({checked}/36 pinned files verified, none missing).")


def extract_bursts(t: list[float], d: list[float], s: list[int]):
    """Return list of bursts (t0, t1, source_id, med_d_ms, click_indices) using frozen audit.py rules."""
    by_s: dict[int, list[int]] = defaultdict(list)
    for i, si in enumerate(s):
        by_s[si].append(i)
    bursts = []
    for si, idxs in by_s.items():
        run_start = 0
        for k in range(1, len(idxs) + 1):
            if k == len(idxs) or (t[idxs[k]] - t[idxs[k - 1]] >= A.BURST_SIL_S):
                run = idxs[run_start:k]
                run_start = k
                if A.BURST_MIN_CLICKS <= len(run) <= A.BURST_MAX_CLICKS:
                    t0, t1 = t[run[0]], t[run[-1]]
                    if t1 - t0 <= A.BURST_MAX_DUR_S:
                        dts = [t[run[m + 1]] - t[run[m]] for m in range(len(run) - 1)]
                        if (min(dts) >= A.BURST_MIN_ICI_S and max(dts) <= A.BURST_MAX_ICI_S
                                and median(dts) <= A.BURST_MAX_MED_ICI_S):
                            med_d_ms = median(d[i] * 1000.0 for i in run)
                            bursts.append((t0, t1, si, med_d_ms, run))
    bursts.sort(key=lambda x: x[0])
    return bursts


def overlap_pairs(bursts):
    pairs = []
    for i in range(len(bursts)):
        t0a, t1a, sa, da, runa = bursts[i]
        for j in range(i + 1, len(bursts)):
            t0b, t1b, sb, db, runb = bursts[j]
            if t0b > t1a:
                break
            if sa != sb and abs(da - db) >= A.OVERLAP_MIN_DD_MS:
                pairs.append((i, j))
    return pairs


def length_bin(n_clicks: int) -> int:
    # 4-7, 8-15, 16-31, 32-63, ...
    b = 0
    cap = 7
    while n_clicks > cap:
        cap = cap * 2 + 1
        b += 1
    return b


def drop_echoes_timing_check(t_leader: list[float], t_trailer: list[float]) -> tuple[bool, bool]:
    """Approximate #2762 separate.py drop_echoes timing test (lag in [0.001, 0.060], rounded to 0.1 ms, tol 0.6 ms, >=60%).
    Returns (passes_60pct_any_preceding, passes_60pct_constant_lag)."""
    n_tr = len(t_trailer)
    if n_tr < 3 or not t_leader:
        return False, False
    matched_idx = []
    lags = []
    for idx, tq in enumerate(t_trailer):
        lo = bisect.bisect_left(t_leader, tq - A.LAG_MAX_S)
        hi = bisect.bisect_right(t_leader, tq - 0.001)
        if hi > lo:
            for p in range(lo, hi):
                matched_idx.append(idx)
                lags.append(tq - t_leader[p])
    uniq_me = len(set(matched_idx))
    if uniq_me < 0.6 * n_tr:
        return False, False
    centers = sorted({round(x, 4) for x in lags})
    for c in centers:
        hits = {matched_idx[k] for k, lag in enumerate(lags) if abs(lag - c) <= 0.0006}
        if len(hits) >= 0.6 * n_tr:
            return True, True
    return True, False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir", type=Path)
    ap.add_argument("--verify-hashes", type=Path, required=True)
    args = ap.parse_args()

    verify_all_36(args.data_dir, args.verify_hashes)

    tapes_meta = {r["tape"]: r for r in csv.DictReader(open(args.data_dir / "tapes.csv", encoding="utf-8"))}
    clicks_meta = list(csv.DictReader(open(args.data_dir / "clicks.csv", encoding="utf-8")))

    scoring_trusted = [
        r for r in clicks_meta
        if tapes_meta[r["table"].split("_")[0]]["role"] == "scoring" and r["trusted"] == "yes"
    ]
    assert len(scoring_trusted) == 12

    # Load all 12 trusted scoring tables once
    loaded = []
    for r in scoring_trusted:
        tname = r["table"]
        t, d, s, lvl = A.load_table(args.data_dir / "clicks" / f"{tname}.csv.gz")
        n_plus = A.count_u_collisions(t, d, s, +1, A.U_TOL_COLL_S)
        n_minus = A.count_u_collisions(t, d, s, -1, A.U_TOL_COLL_S)
        dom_sign = +1 if n_plus >= n_minus else -1
        g_dom = A.analyze_ghosts(t, d, s, lvl, dom_sign)
        g_opp = A.analyze_ghosts(t, d, s, lvl, -dom_sign)
        # True time reversal (t -> max(t) - t) keeping dom_sign unchanged:
        tmax = max(t)
        t_rev = [tmax - x for x in t]
        # sort reversed table cleanly
        ord_rev = sorted(range(len(t_rev)), key=lambda i: (t_rev[i], s[i], d[i]))
        g_trev = A.analyze_ghosts(
            [t_rev[i] for i in ord_rev],
            [d[i] for i in ord_rev],
            [s[i] for i in ord_rev],
            [lvl[i] for i in ord_rev],
            dom_sign,
        )
        loaded.append((r, t, d, s, lvl, dom_sign, n_plus, n_minus, g_dom, g_opp, g_trev))

    # 1. Exact pooled click share + leave-one-date-out stability
    tot_clk = sum(len(x[1]) for x in loaded)
    tot_gclk = sum(x[8]["ghost_clicks_50"] for x in loaded)
    tot_src = sum(x[8]["n_sources"] for x in loaded)
    tot_g50 = sum(len(x[8]["ghost_sets"][0.50]) for x in loaded)
    tot_opp = sum(len(x[9]["ghost_sets"][0.50]) for x in loaded)
    tot_trev = sum(len(x[10]["ghost_sets"][0.50]) for x in loaded)
    tot_loud = sum(x[8]["louder_50"] for x in loaded)

    print("\n=== 1. EXACT POOLED TOTALS & TRUE TIME-REVERSAL PLACEBO (12 SCORING TRUSTED TABLES) ===")
    print(f"  Pooled clicks in ghost_50: {tot_gclk} / {tot_clk} ({100.0 * tot_gclk / tot_clk:.2f}%)")
    print(f"  Pooled ghost_50 sources:   {tot_g50} / {tot_src} ({100.0 * tot_g50 / tot_src:.2f}%)")
    print(f"  Opposite-sign ghost_50:    {tot_opp} / {tot_src} ({100.0 * tot_opp / tot_src:.2f}%)")
    print(f"  True time-rev ghost_50:    {tot_trev} / {tot_src} ({100.0 * tot_trev / tot_src:.2f}%)")
    print(f"  Table g50 range:           {min(100.0*len(x[8]['ghost_sets'][0.50])/x[8]['n_sources'] for x in loaded):.1f}% to "
          f"{max(100.0*len(x[8]['ghost_sets'][0.50])/x[8]['n_sources'] for x in loaded):.1f}%")
    print(f"  Table g35 range:           {min(100.0*len(x[8]['ghost_sets'][0.35])/x[8]['n_sources'] for x in loaded):.1f}% to "
          f"{max(100.0*len(x[8]['ghost_sets'][0.35])/x[8]['n_sources'] for x in loaded):.1f}%")

    # Leave-one-date-out
    dates = sorted({x[0]["date"] for x in loaded})
    print("\n=== 2. LEAVE-ONE-DATE-OUT STABILITY (5 TRUSTED SCORING DATES) ===")
    lodo_pooled, lodo_med, lodo_loud = [], [], []
    for drop_d in dates:
        sub = [x for x in loaded if x[0]["date"] != drop_d]
        by_d = defaultdict(list)
        for x in sub:
            by_d[x[0]["date"]].append(x)
        d_shares = [
            sum(len(y[8]["ghost_sets"][0.50]) for y in ys) / sum(y[8]["n_sources"] for y in ys)
            for ys in by_d.values()
        ]
        pg = sum(len(y[8]["ghost_sets"][0.50]) for y in sub) / sum(y[8]["n_sources"] for y in sub)
        pl = sum(y[8]["louder_50"] for y in sub) / sum(len(y[8]["ghost_sets"][0.50]) for y in sub)
        mg = median(d_shares)
        lodo_pooled.append(pg); lodo_med.append(mg); lodo_loud.append(pl)
        print(f"  drop {drop_d}: pooled_g50={pg*100:5.1f}%, med_date_g50={mg*100:5.1f}%, louder={pl*100:5.1f}%")
    print(f"  LODO ranges: pooled_g50={min(lodo_pooled)*100:.1f}%–{max(lodo_pooled)*100:.1f}%, "
          f"med_date_g50={min(lodo_med)*100:.1f}%–{max(lodo_med)*100:.1f}%, "
          f"louder={min(lodo_loud)*100:.1f}%–{max(lodo_loud)*100:.1f}%")

    # 3. Half-tape, 0.1 ms tolerance, and interior stable-click collision checks
    print("\n=== 3. COLLISION STABILITY (HALF-TAPE, 0.1 ms TOLERANCE, STABLE INTERIOR CLICKS) ===")
    h1_dom = h1_opp = h2_dom = h2_opp = 0
    tol01_dom = tol01_opp = 0
    stab_dom = stab_opp = 0
    same_sign_halves = 0
    for r, t, d, s, lvl, dom_sign, *_ in loaded:
        mid = len(t) // 2
        d1 = A.count_u_collisions(t[:mid], d[:mid], s[:mid], dom_sign, A.U_TOL_COLL_S)
        o1 = A.count_u_collisions(t[:mid], d[:mid], s[:mid], -dom_sign, A.U_TOL_COLL_S)
        d2 = A.count_u_collisions(t[mid:], d[mid:], s[mid:], dom_sign, A.U_TOL_COLL_S)
        o2 = A.count_u_collisions(t[mid:], d[mid:], s[mid:], -dom_sign, A.U_TOL_COLL_S)
        h1_dom += d1; h1_opp += o1; h2_dom += d2; h2_opp += o2
        if d1 > o1 and d2 > o2:
            same_sign_halves += 1
        tol01_dom += A.count_u_collisions(t, d, s, dom_sign, 0.0001)
        tol01_opp += A.count_u_collisions(t, d, s, -dom_sign, 0.0001)
        # Interior clicks: neighbor clicks in same source on BOTH sides within 1.0 s and |dd| <= 0.2 ms
        by_s = defaultdict(list)
        for i, si in enumerate(s):
            by_s[si].append(i)
        keep_idx = []
        for idxs in by_s.values():
            for k in range(1, len(idxs) - 1):
                ia, ib, ic = idxs[k - 1], idxs[k], idxs[k + 1]
                if (t[ib] - t[ia] <= 1.0 and t[ic] - t[ib] <= 1.0
                        and abs(d[ib] - d[ia]) <= 0.0002 and abs(d[ic] - d[ib]) <= 0.0002):
                    keep_idx.append(ib)
        keep_idx.sort()
        ts = [t[i] for i in keep_idx]; ds = [d[i] for i in keep_idx]; ss = [s[i] for i in keep_idx]
        stab_dom += A.count_u_collisions(ts, ds, ss, dom_sign, A.U_TOL_COLL_S)
        stab_opp += A.count_u_collisions(ts, ds, ss, -dom_sign, A.U_TOL_COLL_S)
    print(f"  First half of each table:  dom={h1_dom:5d}, opp={h1_opp:4d} ({h1_dom/max(1,h1_opp):.1f}x); sign preserved in both halves: {same_sign_halves}/12")
    print(f"  Second half of each table: dom={h2_dom:5d}, opp={h2_opp:4d} ({h2_dom/max(1,h2_opp):.1f}x)")
    print(f"  Tight tolerance (0.1 ms):  dom={tol01_dom:5d}, opp={tol01_opp:4d} ({tol01_dom/max(1,tol01_opp):.1f}x)")
    print(f"  Stable interior clicks:    dom={stab_dom:5d}, opp={stab_opp:4d} ({stab_dom/max(1,stab_opp):.1f}x)")

    # 4. Burst-overlap density control (analytic equal-count random removal + 2000-draw stratified permutation)
    print("\n=== 4. BURST-OVERLAP DENSITY CONTROL (12 TRUSTED SCORING TABLES) ===")
    tot_ov_raw = 0
    tot_ov_cln = 0
    exp_rand_all = 0.0
    exp_rand_no81019 = 0.0
    raw_no81019 = 0
    cln_no81019 = 0
    direct_u_removed = 0
    leader_pair_removed = 0
    total_removed = 0

    # Prepare per-table data for stratified permutation (matched by burst count per track + length bin)
    perm_tables = []
    for r, t, d, s, lvl, dom_sign, _, _, g_dom, _, _ in loaded:
        tname = r["table"]
        g50 = g_dom["ghost_sets"][0.50]
        u_dom = g_dom["u"]
        bursts = extract_bursts(t, d, s)
        pairs = overlap_pairs(bursts)
        n_src = g_dom["n_sources"]
        n_g = len(g50)
        ov_raw = len(pairs)
        rem_pairs = [(i, j) for i, j in pairs if bursts[i][2] in g50 or bursts[j][2] in g50]
        ov_cln = ov_raw - len(rem_pairs)
        tot_ov_raw += ov_raw
        tot_ov_cln += ov_cln
        total_removed += len(rem_pairs)

        # Analytic expectation under uniform random removal of n_g out of n_src tracks without replacement:
        # P(both distinct tracks survive) = ((n_src - n_g) / n_src) * ((n_src - n_g - 1) / (n_src - 1))
        p_surv = ((n_src - n_g) / n_src) * ((n_src - n_g - 1) / max(1, n_src - 1)) if n_src > 1 else 1.0
        exp_rem = ov_raw * p_surv
        exp_rand_all += exp_rem
        if not tname.startswith("81019"):
            raw_no81019 += ov_raw
            cln_no81019 += ov_cln
            exp_rand_no81019 += exp_rem

        # Count how many removed pairs have direct click-level u_dom collision (<=0.8 ms, lag 2-60 ms)
        # or connect ghost to its assigned primary leader
        leaders = g_dom["src_primary_leader"]
        for i, j in rem_pairs:
            sa, runa = bursts[i][2], bursts[i][4]
            sb, runb = bursts[j][2], bursts[j][4]
            if (sa in g50 and leaders[sa] == sb) or (sb in g50 and leaders[sb] == sa):
                leader_pair_removed += 1
            hit_direct = False
            for ia in runa:
                ua, ta = u_dom[ia], t[ia]
                for ib in runb:
                    if abs(u_dom[ib] - ua) <= A.U_TOL_GHOST_S and A.LAG_MIN_S <= abs(t[ib] - ta) <= A.LAG_MAX_S:
                        hit_direct = True
                        break
                if hit_direct:
                    break
            if hit_direct:
                direct_u_removed += 1

        # Build strata (n_bursts_on_source, length_bin(n_clicks)) for stratified permutation
        b_cnt = defaultdict(int)
        for b in bursts:
            b_cnt[b[2]] += 1
        strata = defaultdict(list)
        strata_k = defaultdict(int)
        for si, idxs in g_dom["src_clicks"].items():
            key = (b_cnt[si], length_bin(len(idxs)))
            strata[key].append(si)
            if si in g50:
                strata_k[key] += 1
        pair_sids = [(bursts[i][2], bursts[j][2]) for i, j in pairs]
        perm_tables.append((strata, strata_k, pair_sids))

    rng = random.Random(SEED)
    perm_cln = []
    for _ in range(N_PERM):
        rem_surv = 0
        for strata, strata_k, pair_sids in perm_tables:
            dropped = set()
            for key, members in strata.items():
                k = strata_k[key]
                if k:
                    dropped.update(rng.sample(members, k))
            for sa, sb in pair_sids:
                if sa not in dropped and sb not in dropped:
                    rem_surv += 1
        perm_cln.append(rem_surv)
    perm_cln.sort()
    p_mean = sum(perm_cln) / len(perm_cln)
    p_lo = perm_cln[int(0.025 * N_PERM)]
    p_hi = perm_cln[int(0.975 * N_PERM)]
    p_le = sum(1 for x in perm_cln if x <= tot_ov_cln)

    print(f"  Observed ghost_50 removal:                {tot_ov_raw} -> {tot_ov_cln} ({100*(tot_ov_raw-tot_ov_cln)/tot_ov_raw:.1f}% reduction)")
    print(f"  Analytic table-matched random removal:    {tot_ov_raw} -> {exp_rand_all:.1f} ({100*(tot_ov_raw-exp_rand_all)/tot_ov_raw:.1f}% reduction)")
    print(f"  Stratified perm (burst-count + len bin, {N_PERM} draws): mean={p_mean:.1f} ({100*(tot_ov_raw-p_mean)/tot_ov_raw:.1f}% red.), "
          f"95% range=[{p_lo}, {p_hi}], draws <= {tot_ov_cln}: {p_le}/{N_PERM}")
    print(f"  Excluding 81019 (10 tables):              {raw_no81019} -> {cln_no81019} ({100*(raw_no81019-cln_no81019)/raw_no81019:.1f}%) "
          f"vs random {exp_rand_no81019:.1f} ({100*(raw_no81019-exp_rand_no81019)/raw_no81019:.1f}%)")
    print(f"  81019 share of all removed overlaps:      {total_removed - (raw_no81019 - cln_no81019)} / {total_removed} "
          f"({100*(total_removed - (raw_no81019 - cln_no81019))/total_removed:.1f}%)")
    print(f"  Removed pairs w/ direct click u-collision:{direct_u_removed} / {total_removed} (none: {total_removed - direct_u_removed}); "
          f"ghost-primary-leader pairs: {leader_pair_removed} / {total_removed}")

    # 5. Approximate drop_echoes counterfactual + 0.1 dB rounding margin
    print("\n=== 5. APPROXIMATE drop_echoes COUNTERFACTUAL & 0.1 dB ROUNDING CHECK (1,018 ghost_50) ===")
    counts = defaultdict(int)
    any_leader_pass_loud = 0
    any_leader_pass_quiet = 0
    lin_louder = 0
    margin_01db_louder = 0
    exact_ties = 0
    for r, t, d, s, lvl, dom_sign, _, _, g_dom, _, _ in loaded:
        g50 = g_dom["ghost_sets"][0.50]
        src_clicks = g_dom["src_clicks"]
        src_t = {si: [t[i] for i in idxs] for si, idxs in src_clicks.items()}
        src_med_db = {si: median(lvl[i] for i in idxs) for si, idxs in src_clicks.items()}
        src_med_lin = {si: median(10.0 ** (lvl[i] / 20.0) for i in idxs) for si, idxs in src_clicks.items()}
        for si in g50:
            p = g_dom["src_primary_leader"][si]
            is_loud = src_med_db[si] > src_med_db[p]
            if src_med_db[si] == src_med_db[p]:
                exact_ties += 1
            if src_med_lin[si] > src_med_lin[p]:
                lin_louder += 1
            # Worst-case 0.1 dB rounding error: ghost rounded up by +0.05 dB, leader down by -0.05 dB => >0.10 dB gap
            if src_med_db[si] - src_med_db[p] > 0.100001:
                margin_01db_louder += 1
            p60, pconst = drop_echoes_timing_check(src_t[p], src_t[si])
            grp = "louder" if is_loud else "quieter_or_eq"
            if not p60:
                counts[(grp, "lt60")] += 1
            elif not pconst:
                counts[(grp, "ge60_no_const_lag")] += 1
            else:
                counts[(grp, "pass_both_timing")] += 1
            # Check against ANY published source in the table
            pass_any = pconst
            if not pass_any:
                t0, t1 = src_t[si][0], src_t[si][-1]
                for other_s, ot in src_t.items():
                    if other_s == si or other_s == p:
                        continue
                    if ot[0] > t1 or ot[-1] < t0 - A.LAG_MAX_S:
                        continue
                    _, pc2 = drop_echoes_timing_check(ot, src_t[si])
                    if pc2:
                        pass_any = True
                        break
            if pass_any:
                if is_loud:
                    any_leader_pass_loud += 1
                else:
                    any_leader_pass_quiet += 1

    print(f"  Louder vs primary leader (n={tot_loud}): lt60={counts[('louder','lt60')]}, "
          f"ge60_no_const_lag={counts[('louder','ge60_no_const_lag')]}, pass_both_timing={counts[('louder','pass_both_timing')]} "
          f"(against ANY published source: {any_leader_pass_loud})")
    print(f"  Quieter/equal vs primary (n={tot_g50 - tot_loud}): lt60={counts[('quieter_or_eq','lt60')]}, "
          f"ge60_no_const_lag={counts[('quieter_or_eq','ge60_no_const_lag')]}, pass_both_timing={counts[('quieter_or_eq','pass_both_timing')]} "
          f"(against ANY published source: {any_leader_pass_quiet})")
    print(f"  Rounding check: dB_louder={tot_loud} ({100*tot_loud/tot_g50:.1f}%), linear_amp_louder={lin_louder} ({100*lin_louder/tot_g50:.1f}%), "
          f"exceeding >0.1 dB rounding bound={margin_01db_louder} ({100*margin_01db_louder/tot_g50:.1f}%), exact dB ties={exact_ties}")

    # 6. Causal-prefix W01 sensitivity (scoring tapes passing #2762's shift gate)
    print("\n=== 6. CAUSAL-PREFIX W01 SENSITIVITY (GHOST LABELS RESTRICTED TO <= CLICK 9 + 5 ms) ===")
    counted_scoring_ok = [
        r for r in clicks_meta
        if r["counted"] == "yes" and tapes_meta[r["table"].split("_")[0]]["role"] == "scoring"
        and r["table"].split("_")[0] in COUNTED_SCORING_OK_TAPES
    ]
    tot_open = tot_orig_clean = tot_retro_clean = tot_causal_clean = 0
    changed_clean = 0
    for r in counted_scoring_ok:
        tname = r["table"]
        t, d, s, lvl = A.load_table(args.data_dir / "clicks" / f"{tname}.csv.gz")
        n_plus = A.count_u_collisions(t, d, s, +1, A.U_TOL_COLL_S)
        n_minus = A.count_u_collisions(t, d, s, -1, A.U_TOL_COLL_S)
        dom_sign = +1 if n_plus >= n_minus else -1
        g_retro = A.analyze_ghosts(t, d, s, lvl, dom_sign)["ghost_sets"][0.50]

        by_s = defaultdict(list)
        for i, si in enumerate(s):
            by_s[si].append(i)
        n = len(t)
        t_ord = sorted(range(n), key=t.__getitem__)
        t_sorted = [t[i] for i in t_ord]

        o_cnt = c_orig = c_retro = c_causal = chg = 0
        for si, idxs in by_s.items():
            run_start = 0
            for k in range(1, len(idxs) + 1):
                if k == len(idxs) or (t[idxs[k]] - t[idxs[k - 1]] >= A.W01_SIL_S):
                    run = idxs[run_start:k]
                    run_start = k
                    if len(run) < 9:
                        continue
                    first9 = run[:9]
                    gaps8 = [t[first9[m + 1]] - t[first9[m]] for m in range(8)]
                    if not A.w01_opening_rule(gaps8):
                        continue
                    o_cnt += 1
                    t0, t8 = t[first9[0]], t[first9[8]]
                    lo = bisect.bisect_left(t_sorted, t0 - A.W01_CLEAN_PAD_S)
                    hi = bisect.bisect_right(t_sorted, t8 + A.W01_CLEAN_PAD_S)
                    spoilers = [t_ord[pos] for pos in range(lo, hi) if s[t_ord[pos]] != si]
                    is_clean_orig = (len(spoilers) == 0)
                    is_clean_retro = (si not in g_retro) and (is_clean_orig or all(s[sp] in g_retro for sp in spoilers))

                    # Causal prefix: truncate table strictly at t8 + 5 ms before computing ghost_50
                    cut = bisect.bisect_right(t_sorted, t8 + A.W01_CLEAN_PAD_S)
                    g_causal = A.analyze_ghosts(t[:cut], d[:cut], s[:cut], lvl[:cut], dom_sign)["ghost_sets"][0.50]
                    is_clean_causal = (si not in g_causal) and (is_clean_orig or all(s[sp] in g_causal for sp in spoilers))

                    c_orig += int(is_clean_orig)
                    c_retro += int(is_clean_retro)
                    c_causal += int(is_clean_causal)
                    if is_clean_causal != is_clean_retro:
                        chg += 1
        tot_open += o_cnt; tot_orig_clean += c_orig; tot_retro_clean += c_retro; tot_causal_clean += c_causal; changed_clean += chg
        if o_cnt:
            print(f"  {tname:10s}: openings={o_cnt:2d}, orig_clean={c_orig:2d}, retro_clean={c_retro:2d}, causal_clean={c_causal:2d}, diff_openings={chg}")
    print(f"  POOLED (10 shift-passing scoring tapes): openings={tot_open}, orig_clean={tot_orig_clean}, "
          f"retro_clean={tot_retro_clean}, causal_clean={tot_causal_clean}, openings changing cleanliness={changed_clean}")


if __name__ == "__main__":
    main()
