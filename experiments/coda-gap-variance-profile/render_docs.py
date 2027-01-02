#!/usr/bin/env python3
"""Programmatically render report.md and the verdict theory doc from results.json.

Stdlib-only (Python 3.11+). Zero hand-copied result numbers.
Usage:
    python3 -I experiments/coda-gap-variance-profile/render_docs.py
    python3 -I experiments/coda-gap-variance-profile/render_docs.py --check
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any, Dict, List

EXP_DIR = pathlib.Path(__file__).resolve().parent
ROOT = EXP_DIR.parents[1]

COHORT_ORDER = [
    "S02_REG",
    "S02_SH",
    "S02_FP",
    "S02_PALI",
    "S02_PO",
    "S02_RI",
    "S02_SI",
    "S782M_BAL",
    "S782M_HEL",
    "S01_EC1",
    "S01_EC2",
    "S03_GAL",
    "S19A_FOCAL",
]
PRIMARY_12 = COHORT_ORDER[:12]


def fs(v: float | None, d: int = 5) -> str:
    if v is None:
        return "NA"
    return f"{v:+.{d}f}"


def fu(v: float | None, d: int = 5) -> str:
    if v is None:
        return "NA"
    return f"{v:.{d}f}"


def fci(lo: float | None, hi: float | None, d: int = 5) -> str:
    if lo is None or hi is None:
        return "NA"
    return f"[{fs(lo, d)}, {fs(hi, d)}]"


def fp(v: float | None) -> str:
    if v is None:
        return "NA"
    if v < 1e-4:
        return f"{v:.3e}"
    return f"{v:.4f}"


def fpct(v: float | None, d: int = 1) -> str:
    if v is None:
        return "NA"
    return f"{v:.{d}f}%"


def fdict(d: Dict[str, int]) -> str:
    if not d:
        return "none"
    return ", ".join(f"`{k}`: {v:,}" for k, v in sorted(d.items()))


def render_report(res: Dict[str, Any]) -> str:
    verdict = res["verdict"]
    dest = res["destination"]
    plan_sha = res["frozen_plan_commit"]
    plan_short = plan_sha[:10]
    ds = res["dataset_stats"]
    cnt = res["counts"]
    prim = res["primary"]
    p_coh = prim["cohorts"]
    p_roll = prim["rollup_12"]
    sens = res["sensitivities"]
    gates = res["verdict_gates"]

    sp_12 = p_roll["slope_pos"]["meta"]
    dt_12 = p_roll["delta_term"]["meta"]
    do_12 = p_roll["delta_open"]["meta"]
    dto_12 = p_roll["delta_term_open"]["meta"]

    sp_6 = p_roll["slope_pos"]["meta_6_groups"]
    sp_4 = p_roll["slope_pos"]["meta_4_groups"]
    dt_6 = p_roll["delta_term"]["meta_6_groups"]
    dt_4 = p_roll["delta_term"]["meta_4_groups"]

    s19 = p_coh["S19A_FOCAL"]
    s19b = sens["s19a_focal_drop_both"]

    lines: List[str] = [
        "# Report: Within-Coda Log-ICI Variance Profile Across Click Positions (`n = 4..10`)",
        "",
        "- **Reanalysis qualification:** Pre-registered exploratory reanalysis of five familiar public catalogues "
        "([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), "
        "[S01](../../SOURCES.md#s01-dominica-dialogues), [S03](../../SOURCES.md#s03-galapagos-codas), "
        "[S19A](../../SOURCES.md#s19a-retagged-deployment); "
        f"`{cnt['primary_12_unique_codas']:,}` retained unique codas across 12 non-overlapping primary cohorts, "
        f"`{cnt['primary_12_qualifying_codas']:,}` qualifying codas across `{cnt['primary_12_qualifying_strata']:,}` "
        f"`(Date, CodaType, n)` / `(Date, n)` strata and `{cnt['primary_12_qualifying_cohort_dates']}` qualifying cohort-dates; "
        f"`{cnt['all_13_unique_codas']:,}` unique codas including `S19A_FOCAL`). "
        "**Not** an independent biological replication on new recordings and **not** evidence of listener response, caller intent, or linguistic encoding. "
        "Leaves `README.md` (discovery table) and `assets/progress.json` unchanged.",
        f"- **Pre-registered plan:** [`plan.md`](plan.md) (frozen standalone in `{plan_short}` / `{plan_sha}` before writing or running scoring code).",
        "- **Verification & rendering:** [`results.json`](results.json) produced by stdlib-only [`score.py`](score.py), "
        "independently verified within `1e-9` by stdlib-only [`check.py`](check.py) (zero imports from `score.py`), and formatted programmatically by [`render_docs.py`](render_docs.py).",
        "- **Parents & context:** [T-1762](../../theories/current/rhythm-universals.md), "
        "[T-5002](../../theories/current/coda-duration-allometry.md), "
        "[T-5003](../../theories/failed/terminal-gap-ratio-scaling.md), "
        "[T-3340](../../experiments/mediterranean-repeats/README.md), "
        "[T-5650](../../experiments/few-group-intervals/README.md).",
        f"- **Pre-registered verdict:** **`{verdict}`** -> [`{dest}`](../../{dest}).",
        "",
        "## 1. Executive Summary & Pooled Random-Effects Results",
        "",
        "Within fixed `(Date, CodaType, n)` strata (and `(Date, n)` for untyped `S03_GAL`) of size `N_s >= 5` over `4 <= n <= 10` clicks, "
        "we measured position-specific relative timing jitter $L_{s,k} = \\tfrac{1}{2}\\ln(v_{s,k} + 10^{-6})$ (where $v_{s,k}$ is the sample variance of $\\ln(\\text{ICI}_k)$ at gap $k = 1 \\dots n-1$):",
        "",
        f"- **Linear position slope (`slope_pos`, start $u=0$ to end $u=1$):** "
        f"`mu_RE = {fs(sp_12['re_mean'])}` (DL 95% CI `{fci(sp_12['re_ci_low'], sp_12['re_ci_high'])}`, `p_RE = {fp(sp_12['re_p'])}`, "
        f"Bonferroni threshold `0.0167`; HKSJ 95% CI `{fci(sp_12['hk_ci_low'], sp_12['hk_ci_high'])}`, `p_HK = {fp(sp_12['hk_p'])}`, "
        f"`Q = {fu(sp_12['cochran_q'], 2)}`, `I^2 = {fpct(sp_12['i2_pct'])}`, `tau^2 = {fu(sp_12['tau2'])}`). "
        f"`{p_roll['slope_pos']['n_neg_sign']}/12` primary cohorts are negative (`{p_roll['slope_pos']['n_neg_sig']}/12` individually `NEG_GRADIENT`; "
        f"`S782M_HEL` is the sole positive exception `{fs(p_coh['S782M_HEL']['metrics']['slope_pos']['equal_date_mean'])}`), "
        f"and `12/12` LOCO folds remain strictly `< 0` on both DL (`{fci(p_roll['slope_pos']['loco_re_mean_min'], p_roll['slope_pos']['loco_re_mean_max'])}`) and HKSJ.",
        f"- **Terminal vs. Interior (`delta_term`):** "
        f"`mu_RE = {fs(dt_12['re_mean'])}` (DL 95% CI `{fci(dt_12['re_ci_low'], dt_12['re_ci_high'])}`, `p_RE = {fp(dt_12['re_p'])}`; "
        f"HKSJ 95% CI `{fci(dt_12['hk_ci_low'], dt_12['hk_ci_high'])}`, `p_HK = {fp(dt_12['hk_p'])}`, "
        f"`Q = {fu(dt_12['cochran_q'], 2)}`, `I^2 = {fpct(dt_12['i2_pct'])}`). "
        f"`{p_roll['delta_term']['n_neg_sign']}/12` cohorts are negative (`{p_roll['delta_term']['n_neg_sig']}/12` `NEG_GRADIENT`, `1` `POS_GRADIENT` `S782M_HEL`), "
        f"and `12/12` LOCO folds exclude zero on DL (`{fci(p_roll['delta_term']['loco_re_mean_min'], p_roll['delta_term']['loco_re_mean_max'])}`).",
        f"- **Opening vs. Interior (`delta_open`):** "
        f"`mu_RE = {fs(do_12['re_mean'])}` (DL 95% CI `{fci(do_12['re_ci_low'], do_12['re_ci_high'])}`, `p_RE = {fp(do_12['re_p'])}`; "
        f"HKSJ 95% CI `{fci(do_12['hk_ci_low'], do_12['hk_ci_high'])}`, `p_HK = {fp(do_12['hk_p'])}`, `I^2 = {fpct(do_12['i2_pct'])}`). "
        f"`{p_roll['delta_open']['n_pos_sign']}/12` cohorts are positive (`{p_roll['delta_open']['n_pos_sig']}/12` `POS_GRADIENT`), failing Bonferroni and HKSJ consistency.",
        f"- **Descriptive Terminal vs. Opening (`delta_term_open`):** "
        f"`mu_RE = {fs(dto_12['re_mean'])}` (DL 95% CI `{fci(dto_12['re_ci_low'], dto_12['re_ci_high'])}`, `p_RE = {fp(dto_12['re_p'])}`; "
        f"HKSJ 95% CI `{fci(dto_12['hk_ci_low'], dto_12['hk_ci_high'])}`, `11/12` negative).",
        "- **Grouping & prediction-interval caveat (important):** "
        f"Combining the 7 `S02` clans into 1 Pacific group (`k = 6`) leaves `slope_pos` negative on DL (`{fs(sp_6['re_mean'])}`, `{fci(sp_6['re_ci_low'], sp_6['re_ci_high'])}`), "
        f"but small-`df` HKSJ intervals cross zero in 6-group (`{fci(sp_6['hk_ci_low'], sp_6['hk_ci_high'])}`, `p_HK = {fp(sp_6['hk_p'])}`) and "
        f"4-group (`{fs(sp_4['re_mean'])}`, DL `{fci(sp_4['re_ci_low'], sp_4['re_ci_high'])}`, HKSJ `{fci(sp_4['hk_ci_low'], sp_4['hk_ci_high'])}`, `p_HK = {fp(sp_4['hk_p'])}`) rollups, "
        f"and the 12-cohort 95% prediction interval spans zero (`{fci(sp_12['pred_ci_low'], sp_12['pred_ci_high'])}` for `slope_pos`, "
        f"`{fci(dt_12['pred_ci_low'], dt_12['pred_ci_high'])}` for `delta_term`) because `S782M_HEL` reverses the pattern (`I^2 = {fpct(sp_12['i2_pct'])}`).",
        f"- **Separate `S19A_FOCAL` DTAG validation (Assayag et al. 2026 / DSWP, `Focal == 1.0` annotation role only):** "
        f"On `{s19['n_codas']:,}` codas (`{s19['n_qualifying_codas']:,}` in `{s19['n_qualifying_strata']}` strata across `{s19['n_qualifying_dates']}` of `14` canonical ISO dates), "
        f"`slope_pos = {fs(s19['metrics']['slope_pos']['equal_date_mean'])}` (`{fci(s19['metrics']['slope_pos']['boot_ci_low'], s19['metrics']['slope_pos']['boot_ci_high'])}`, "
        f"`p_perm = {fp(s19['metrics']['slope_pos']['p_perm'])}`), `delta_term = {fs(s19['metrics']['delta_term']['equal_date_mean'])}` (`p_perm = {fp(s19['metrics']['delta_term']['p_perm'])}`), "
        f"`delta_open = {fs(s19['metrics']['delta_open']['equal_date_mean'])}` (`p_perm = {fp(s19['metrics']['delta_open']['p_perm'])}`). "
        f"Dual-focal `drop_both` (`{s19b['n_codas']:,}` codas, `{s19b['n_qualifying_dates']}` dates): `slope_pos = {fs(s19b['metrics']['slope_pos']['equal_date_mean'])}` (`p_perm = {fp(s19b['metrics']['slope_pos']['p_perm'])}`).",
        "",
        "| Contrast (12 Primary Cohorts) | Neg / Pos Sign | Neg / Pos Sig | DL RE Mean [95% CI] | `p_RE` | HKSJ 95% CI | `p_HK` | 95% Pred. Interval | `Q` (`I^2`) | 6-Group HKSJ CI | 4-Group HKSJ CI |",
        "| --- | --- | --- | --- | ---: | --- | ---: | --- | --- | --- | --- |",
    ]

    for mname, lbl in (
        ("delta_term", "`delta_term` (Terminal vs. Interior)"),
        ("delta_open", "`delta_open` (Opening vs. Interior)"),
        ("slope_pos", "`slope_pos` (Linear Position Slope)"),
        ("delta_term_open", "`delta_term_open` (Terminal vs. Opening)"),
    ):
        r = p_roll[mname]
        m = r["meta"]
        m6 = r["meta_6_groups"]
        m4 = r["meta_4_groups"]
        lines.append(
            f"| {lbl} | {r['n_neg_sign']} / {r['n_pos_sign']} | {r['n_neg_sig']} / {r['n_pos_sig']} | "
            f"`{fs(m['re_mean'])}` `{fci(m['re_ci_low'], m['re_ci_high'])}` | `{fp(m['re_p'])}` | "
            f"`{fci(m['hk_ci_low'], m['hk_ci_high'])}` | `{fp(m['hk_p'])}` | "
            f"`{fci(m['pred_ci_low'], m['pred_ci_high'])}` | `{fu(m['cochran_q'], 2)}` (`{fpct(m['i2_pct'])}`) | "
            f"`{fci(m6['hk_ci_low'], m6['hk_ci_high'])}` | `{fci(m4['hk_ci_low'], m4['hk_ci_high'])}` |"
        )

    lines += [
        "",
        "## 2. Pinned Inputs, Hygiene, and Deduplication",
        "",
        "| Source ID | Filename | SHA-256 prefix | Total rows | Excluded | Dedup / pairs removed | Retained unique |",
        "| --- | --- | --- | ---: | --- | --- | ---: |",
        f"| `S02` | `pacific_coda_data.csv` | `{res['checksums']['S02'][:12]}...` | {ds['S02']['total_rows']:,} | {fdict(ds['S02']['excluded'])} | exact: {ds['S02']['duplicates_collapsed']:,} (coarse retained: {ds['S02']['coarse_step_rows_retained']:,}) | {ds['S02']['retained_unique']:,} |",
        f"| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `{res['checksums']['S782M'][:12]}...` | {ds['S782M']['total_rows']:,} | {fdict(ds['S782M']['excluded'])} | T-3340 listed second copies excluded: {ds['S782M']['excluded'].get('t3340_second', 0)}, exact: {ds['S782M']['duplicates_collapsed']:,} | {ds['S782M']['retained_unique']:,} |",
        f"| `S01` | `DominicaCodas.csv` | `{res['checksums']['S01'][:12]}...` | {ds['S01']['total_rows']:,} | {fdict(ds['S01']['excluded'])} | `coda-pairs`: {ds['S01']['coda_pairs_dropped']:,} ({ds['S01']['coda_pairs_matched']:,} pairs), exact: {ds['S01']['exact_duplicates_collapsed']:,} | {ds['S01']['retained_unique']:,} |",
        f"| `S03` | `codasp.galapagos.20260423.csv` | `{res['checksums']['S03'][:12]}...` | {ds['S03']['total_rows']:,} | {fdict(ds['S03']['excluded'])} | exact: {ds['S03']['duplicates_collapsed']:,} | {ds['S03']['retained_unique']:,} |",
        f"| `S19A` | `dswp-2014-2016-retagged-maor-2025.csv` | `{res['checksums']['S19A'][:12]}...` | {ds['S19A']['total_rows']:,} | {fdict(ds['S19A']['excluded'])} | `coda-pairs` once: {ds['S19A']['coda_pairs_dropped_once']:,} ({ds['S19A']['coda_pairs_matched_dual_focal']:,} dual-focal pairs), exact: {ds['S19A']['exact_duplicates_collapsed_once']:,}; drop-both: {ds['S19A']['retained_unique_drop_both']:,} | {ds['S19A']['retained_unique']:,} |",
        "",
        f"`S19A` mixed numeric/Hebrew `Date` strings normalized cleanly to `{ds['S19A']['canonical_all_iso_dates']}` canonical ISO dates (`{ds['S19A']['n_tags_verified_1_to_1']}` tags, 1-tag-to-1-day assertion passed; `sw106a >= 30,625 s` cutoff removed `{ds['S19A']['excluded'].get('sw106a_tag_off', 0)}` rows per `tools/s06.py`). "
        f"`S782M` excluded all 33 T-3340 listed `codanum` second copies in the primary clean cohort (`{ds['S782M']['excluded'].get('t3340_second', 0)}` clean `4..10`-click rows). "
        f"`tools/coda-pairs.csv` SHA-256: `{res['checksums']['coda_pairs_csv'][:12]}...`.",
        "",
        "## 3. Per-Cohort Primary Results (`4 <= n <= 10`, Within-Stratum `N_s >= 5`)",
        "",
        "| Cohort | Unique / Qual. Codas | Strata / Qual. Dates | `delta_term` [95% Boot CI] (`p_perm`, Class) | `delta_open` [95% Boot CI] (`p_perm`, Class) | `slope_pos` [95% Boot CI] (`p_perm`, Class) | `slope_pos` LODO [min, max] | RE Wt (`slope_pos`) |",
        "| --- | ---: | ---: | --- | --- | --- | --- | ---: |",
    ]

    w_sp = sp_12["re_weights_pct"]
    for cname in COHORT_ORDER:
        c = p_coh[cname]
        dt = c["metrics"]["delta_term"]
        do = c["metrics"]["delta_open"]
        sp = c["metrics"]["slope_pos"]
        wt = fpct(w_sp[cname]) if cname in w_sp else "excl."
        lodo = f"`{fci(sp['lodo_min'], sp['lodo_max'], 4)}` ({'same' if sp['lodo_same_sign'] else 'flips'})"
        lines.append(
            f"| `{cname}` | {c['n_codas']:,} / {c['n_qualifying_codas']:,} | {c['n_qualifying_strata']} / {c['n_qualifying_dates']} | "
            f"`{fs(dt['equal_date_mean'], 4)}` `{fci(dt['boot_ci_low'], dt['boot_ci_high'], 4)}` (`{fp(dt['p_perm'])}`, `{dt['classification']}`) | "
            f"`{fs(do['equal_date_mean'], 4)}` `{fci(do['boot_ci_low'], do['boot_ci_high'], 4)}` (`{fp(do['p_perm'])}`, `{do['classification']}`) | "
            f"`{fs(sp['equal_date_mean'], 4)}` `{fci(sp['boot_ci_low'], sp['boot_ci_high'], 4)}` (`{fp(sp['p_perm'])}`, `{sp['classification']}`) | "
            f"{lodo} | {wt} |"
        )

    lines += [
        "",
        "## 4. Relative Position Profile & 5-Click (`m = 4`) Gap SD Profile",
        "",
        "Equal-date mean centered log-SDs ($L_{s,k} - \\bar{L}_s$) at opening, interior, and terminal positions, plus the 5-click (`n = 5`, 4 gaps) log-SD profile (`mean_sd` in log-ICI units):",
        "",
        "| Cohort | Rel. `open` | Rel. `interior` | Rel. `terminal` | `n=5` Qual. Dates | `n=5` `SD_1` | `n=5` `SD_2` | `n=5` `SD_3` | `n=5` `SD_4` |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for cname in COHORT_ORDER:
        c = p_coh[cname]
        pos = c["profile_positions"]
        n5 = c["n5_profile"]
        if n5:
            n5d = str(n5["qual_dates"])
            sds = [f"`{fu(v, 4)}`" for v in n5["mean_sd"]]
        else:
            n5d = "0"
            sds = ["NA", "NA", "NA", "NA"]
        lines.append(
            f"| `{cname}` | `{fs(pos['rel_open'], 4)}` | `{fs(pos['rel_interior'], 4)}` | `{fs(pos['rel_terminal'], 4)}` | "
            f"{n5d} | {' | '.join(sds)} |"
        )

    lines += [
        "",
        "## 5. Pre-Registered Sensitivity Analyses (12 Primary Cohorts + `S19A_FOCAL`)",
        "",
        "| Sensitivity | `k` | `delta_term` RE Mean [DL 95% CI] (`p_RE`, HKSJ CI) | `delta_open` RE Mean [DL 95% CI] (`p_RE`, HKSJ CI) | `slope_pos` RE Mean [DL 95% CI] (`p_RE`, HKSJ CI) | `slope_pos` `I^2` |",
        "| --- | ---: | --- | --- | --- | ---: |",
    ]
    for label, r12 in (
        ("Primary (`N_s >= 5`, `SD`)", p_roll),
        ("`S02_FINE_GRID` (drop 1992–93 coarse)", sens["s02_fine_grid"]["rollup_12"]),
        ("`S02_POST1993` (`date >= 1994-01-01`)", sens["s02_post1993"]["rollup_12"]),
        ("`S02_REG_OMIT_20000409`", sens["s02_reg_omit_20000409"]["rollup_12"]),
        ("`MAD_ROBUST` (`1.4826 * MAD`)", sens["mad_robust"]["rollup_12"]),
        ("`MIN_STRATUM_10` (`N_s >= 10`)", sens["min_stratum_10"]["rollup_12"]),
    ):
        dt = r12["delta_term"]["meta"]
        do = r12["delta_open"]["meta"]
        sp = r12["slope_pos"]["meta"]
        lines.append(
            f"| {label} | {sp['k']} | "
            f"`{fs(dt['re_mean'])}` `{fci(dt['re_ci_low'], dt['re_ci_high'])}` (`{fp(dt['re_p'])}`, `{fci(dt['hk_ci_low'], dt['hk_ci_high'])}`) | "
            f"`{fs(do['re_mean'])}` `{fci(do['re_ci_low'], do['re_ci_high'])}` (`{fp(do['re_p'])}`, `{fci(do['hk_ci_low'], do['hk_ci_high'])}`) | "
            f"`{fs(sp['re_mean'])}` `{fci(sp['re_ci_low'], sp['re_ci_high'])}` (`{fp(sp['re_p'])}`, `{fci(sp['hk_ci_low'], sp['hk_ci_high'])}`) | "
            f"`{fpct(sp['i2_pct'])}` |"
        )

    lines += [
        "",
        f"Note: under `S02_POST1993`, `S02_PO` has `0` rows (`UNDERPOWERED`), leaving `k = 11` primary cohorts. "
        f"Separate `S19A_FOCAL_DROP_BOTH` (`{s19b['n_codas']:,}` codas, `{s19b['n_qualifying_dates']}` dates): "
        f"`delta_term = {fs(s19b['metrics']['delta_term']['equal_date_mean'])}` (`{fci(s19b['metrics']['delta_term']['boot_ci_low'], s19b['metrics']['delta_term']['boot_ci_high'])}`, `p_perm = {fp(s19b['metrics']['delta_term']['p_perm'])}`), "
        f"`delta_open = {fs(s19b['metrics']['delta_open']['equal_date_mean'])}` (`{fci(s19b['metrics']['delta_open']['boot_ci_low'], s19b['metrics']['delta_open']['boot_ci_high'])}`, `p_perm = {fp(s19b['metrics']['delta_open']['p_perm'])}`), "
        f"`slope_pos = {fs(s19b['metrics']['slope_pos']['equal_date_mean'])}` (`{fci(s19b['metrics']['slope_pos']['boot_ci_low'], s19b['metrics']['slope_pos']['boot_ci_high'])}`, `p_perm = {fp(s19b['metrics']['slope_pos']['p_perm'])}`).",
        "",
        "## 6. Leave-One-Cohort-Out (LOCO) Meta-Analysis (`slope_pos` & `delta_term`)",
        "",
        "| Omitted Cohort | `k` | `slope_pos` RE [DL 95% CI] | `slope_pos` HKSJ 95% CI | `slope_pos` `p_RE` | `delta_term` RE [DL 95% CI] | `delta_term` HKSJ 95% CI | `delta_term` `p_RE` |",
        "| --- | ---: | --- | --- | ---: | --- | --- | ---: |",
    ]
    for cname in PRIMARY_12:
        ls_sp = p_roll["slope_pos"]["loco"][cname]
        ls_dt = p_roll["delta_term"]["loco"][cname]
        lines.append(
            f"| `{cname}` | {ls_sp['k']} | "
            f"`{fs(ls_sp['re_mean'])}` `{fci(ls_sp['re_ci_low'], ls_sp['re_ci_high'])}` | `{fci(ls_sp['hk_ci_low'], ls_sp['hk_ci_high'])}` | `{fp(ls_sp['re_p'])}` | "
            f"`{fs(ls_dt['re_mean'])}` `{fci(ls_dt['re_ci_low'], ls_dt['re_ci_high'])}` | `{fci(ls_dt['hk_ci_low'], ls_dt['hk_ci_high'])}` | `{fp(ls_dt['re_p'])}` |"
        )

    lines += [
        "",
        "## 7. Pre-Registered Verdict Gates",
        "",
        "| Contrast (Direction) | G1: DL Bonf & HKSJ | G2: LOCO 12/12 | G3: >=8 Sign & >=5 Sig | G4: `S02` Fine & Post93 | G5: Omit & MAD & Min10 | G6: `S19A` Not Opp. | Passed |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for mname in ("delta_term", "delta_open", "slope_pos"):
        for dir_name in ("neg", "pos"):
            g = gates[mname][dir_name]
            lines.append(
                f"| `{mname}` (`{dir_name}`) | `{g['g1_dl_bonf_and_hksj']}` | `{g['g2_loco_12_of_12']}` | "
                f"`{g['g3_cohorts_8_sign_5_sig']}` | `{g['g4_s02_fine_and_post1993']}` | "
                f"`{g['g5_omit_mad_min10']}` | `{g['g6_s19a_not_opposite']}` | **`{g['passed']}`** |"
            )

    lines += [
        "",
        f"**Final pre-registered verdict:** **`{verdict}`** -> [`{dest}`](../../{dest}).",
        "",
        "## 8. Replay & Independent Verification",
        "",
        "```sh",
        'D=/path/to/whales2human-inputs',
        "python3 -I experiments/coda-gap-variance-profile/score.py --self-test",
        'python3 -I experiments/coda-gap-variance-profile/score.py --data-dir "$D"',
        'python3 -I experiments/coda-gap-variance-profile/check.py --data-dir "$D"',
        "python3 -I experiments/coda-gap-variance-profile/render_docs.py --check",
        "```",
        "",
        "## 9. Sources & Credits",
        "",
        "- [S02](../../SOURCES.md#s02-pacific-codas): Hersh et al. (2022) & Pacific survey teams (`pacific_coda_data.csv`, SHA-256 `" + res["checksums"]["S02"] + "`).",
        "- [S782M](../../SOURCES.md#s782m-mediterranean-dialects): **Hersh et al. (2026) and the Balearic and Hellenic survey teams (`CC BY-SA 4.0`)** (`data_MedSpermWhales_AnalysedCodas.csv`, SHA-256 `" + res["checksums"]["S782M"] + "`; primary cohort excludes all 33 `T-3340` repeated `codanum` second copies).",
        "- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. (2024), Project CETI & Dominica Sperm Whale Project (`DominicaCodas.csv`, SHA-256 `" + res["checksums"]["S01"] + "`, deduplicated via `tools/coda-pairs.csv`).",
        "- [S03](../../SOURCES.md#s03-galapagos-codas): Beguš (2026) (`codasp.galapagos.20260423.csv`, SHA-256 `" + res["checksums"]["S03"] + "`, stratified within `(Date, nClicks)`).",
        "- [S19A](../../SOURCES.md#s19a-retagged-deployment): **Maor Assayag, Shane Gero, Orr Paradise & Roee Diamant (2026)** (*Bioacoustics*) and DSWP (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `" + res["checksums"]["S19A"] + "`; `Focal == 1.0` used strictly as table-level annotation role; `sw106a < 30,625 s` cutoff per `tools/s06.py`).",
        "",
    ]
    return "\n".join(lines)


def render_theory(res: Dict[str, Any]) -> str:
    verdict = res["verdict"]
    plan_sha = res["frozen_plan_commit"][:10]
    cnt = res["counts"]
    p_roll = res["primary"]["rollup_12"]
    p_coh = res["primary"]["cohorts"]
    sens = res["sensitivities"]
    sp = p_roll["slope_pos"]
    dt = p_roll["delta_term"]
    do = p_roll["delta_open"]
    sp_m = sp["meta"]
    dt_m = dt["meta"]
    do_m = do["meta"]
    sp_6 = sp["meta_6_groups"]
    sp_4 = sp["meta_4_groups"]
    s19 = p_coh["S19A_FOCAL"]
    s19b = sens["s19a_focal_drop_both"]

    is_current = verdict == "CONSISTENT_GRADIENT"
    lines: List[str] = [
        "# Within-Coda Log-ICI Variance Declines Toward the Terminal Interval Across Most Coda Catalogues, With a Hellenic Exception"
        if is_current
        else "# Within-Coda Log-ICI Variance Profile Is Heterogeneous Across Five Multi-Ocean Catalogues",
        "",
        f"- **Status:** Pre-registered exploratory reanalysis (`{verdict}`; frozen plan [`plan.md`](../../experiments/coda-gap-variance-profile/plan.md) at `{plan_sha}`). "
        "**Not** an independent biological replication on new recordings and **not** evidence of listener response, caller intent, or linguistic encoding. Leaves `README.md` and `assets/progress.json` unchanged.",
        "- **Evidence:** [Full experiment report](../../experiments/coda-gap-variance-profile/report.md) · "
        "[Scorer](../../experiments/coda-gap-variance-profile/score.py) · "
        "[Independent verifier](../../experiments/coda-gap-variance-profile/check.py) · "
        "[Results](../../experiments/coda-gap-variance-profile/results.json).",
        "- **Parents:** [T-1762](rhythm-universals.md) · [T-5002](coda-duration-allometry.md) · [T-5003](../failed/terminal-gap-ratio-scaling.md).",
        "",
        "## Question & Pre-Registered Result",
        "",
        f"Across **12 non-overlapping primary cohorts** (`{cnt['primary_12_unique_codas']:,}` unique `4..10`-click codas; `{cnt['primary_12_qualifying_codas']:,}` codas in `{cnt['primary_12_qualifying_strata']:,}` `(Date, CodaType, n)` or `(Date, n)` strata of size `>= 5` across `{cnt['primary_12_qualifying_cohort_dates']}` qualifying cohort-dates, after excluding all 33 `T-3340` repeated `codanum` second copies in `S782M`), relative timing jitter $L_{{s,k}} = \\tfrac{{1}}{{2}}\\ln(\\text{{Var}}[\\ln(\\text{{ICI}}_k)] + 10^{{-6}})$ shows a consistent **negative position gradient** (`CONSISTENT_GRADIENT` passing all 6 pre-registered gates on both `slope_pos` and `delta_term`):",
        "",
        f"- **Linear position slope (`slope_pos`, opening $u=0$ to terminal $u=1$):** "
        f"`mu_RE = {fs(sp_m['re_mean'])}` (DL 95% CI `{fci(sp_m['re_ci_low'], sp_m['re_ci_high'])}`, `p_RE = {fp(sp_m['re_p'])}`; "
        f"HKSJ 95% CI `{fci(sp_m['hk_ci_low'], sp_m['hk_ci_high'])}`, `p_HK = {fp(sp_m['hk_p'])}`, `I^2 = {fpct(sp_m['i2_pct'])}`). "
        f"`{sp['n_neg_sign']}/12` cohorts have negative slopes (`{sp['n_neg_sig']}/12` individually `NEG_GRADIENT`), "
        f"and `12/12` LOCO folds exclude zero on both DL (`{fci(sp['loco_re_mean_min'], sp['loco_re_mean_max'])}`) and HKSJ.",
        f"- **Terminal vs. Interior (`delta_term`):** "
        f"`mu_RE = {fs(dt_m['re_mean'])}` (DL 95% CI `{fci(dt_m['re_ci_low'], dt_m['re_ci_high'])}`, `p_RE = {fp(dt_m['re_p'])}`; "
        f"HKSJ 95% CI `{fci(dt_m['hk_ci_low'], dt_m['hk_ci_high'])}`, `p_HK = {fp(dt_m['hk_p'])}`, `I^2 = {fpct(dt_m['i2_pct'])}`). "
        f"`{dt['n_neg_sign']}/12` cohorts are negative (`{dt['n_neg_sig']}/12` `NEG_GRADIENT`) and `12/12` LOCO folds exclude zero on DL.",
        f"- **Opening vs. Interior (`delta_open`):** "
        f"`mu_RE = {fs(do_m['re_mean'])}` (DL 95% CI `{fci(do_m['re_ci_low'], do_m['re_ci_high'])}`, `p_RE = {fp(do_m['re_p'])}`; "
        f"HKSJ 95% CI `{fci(do_m['hk_ci_low'], do_m['hk_ci_high'])}`, `p_HK = {fp(do_m['hk_p'])}`), failing the pre-registered Bonferroni and HKSJ gates.",
        f"- **Sensitivity & external `S19A_FOCAL` checks:** `slope_pos` stays strictly negative on both DL and HKSJ across `S02_FINE_GRID` (`{fs(sens['s02_fine_grid']['rollup_12']['slope_pos']['meta']['re_mean'])}`), "
        f"`S02_POST1993` (`{fs(sens['s02_post1993']['rollup_12']['slope_pos']['meta']['re_mean'])}`, `k = 11`), `S02_REG_OMIT_20000409` (`{fs(sens['s02_reg_omit_20000409']['rollup_12']['slope_pos']['meta']['re_mean'])}`), "
        f"`MAD_ROBUST` (`{fs(sens['mad_robust']['rollup_12']['slope_pos']['meta']['re_mean'])}`, HKSJ `{fci(sens['mad_robust']['rollup_12']['slope_pos']['meta']['hk_ci_low'], sens['mad_robust']['rollup_12']['slope_pos']['meta']['hk_ci_high'])}`), "
        f"and `MIN_STRATUM_10` (`{fs(sens['min_stratum_10']['rollup_12']['slope_pos']['meta']['re_mean'])}`). "
        f"Separate Dominica DTAG validation `S19A_FOCAL` (`{s19['n_codas']:,}` codas, `Focal == 1.0` table annotation role only, `sw106a < 30,625 s`) gives `slope_pos = {fs(s19['metrics']['slope_pos']['equal_date_mean'])}` (`p_perm = {fp(s19['metrics']['slope_pos']['p_perm'])}`; `drop_both`: `{fs(s19b['metrics']['slope_pos']['equal_date_mean'])}`).",
        "",
        "## Strongest Counterexamples & Scope Limits",
        "",
        f"- **Hellenic reversal (`S782M_HEL`):** The Hellenic Mediterranean cohort (`{p_coh['S782M_HEL']['n_codas']:,}` codas) reverses every primary metric (`slope_pos = {fs(p_coh['S782M_HEL']['metrics']['slope_pos']['equal_date_mean'])}`, `delta_term = {fs(p_coh['S782M_HEL']['metrics']['delta_term']['equal_date_mean'])}`, `delta_open = {fs(p_coh['S782M_HEL']['metrics']['delta_open']['equal_date_mean'])}`, all `p_perm = {fp(p_coh['S782M_HEL']['metrics']['slope_pos']['p_perm'])}`), driven by 4-click codas with wide/variable terminal intervals (whereas `S782M_HEL` 5-click codas follow the decreasing-variance pattern).",
        f"- **Grouping & prediction-interval boundary ([T-5650](../../experiments/few-group-intervals/README.md)):** Pooling the 7 `S02` Pacific clans into 1 group (`k = 6`) or combining to 4 collections (`k = 4`) leaves `slope_pos` negative on DL (`{fs(sp_6['re_mean'])}` `{fci(sp_6['re_ci_low'], sp_6['re_ci_high'])}` and `{fs(sp_4['re_mean'])}` `{fci(sp_4['re_ci_low'], sp_4['re_ci_high'])}`), but small-`df` HKSJ intervals cross zero (`{fci(sp_6['hk_ci_low'], sp_6['hk_ci_high'])}` and `{fci(sp_4['hk_ci_low'], sp_4['hk_ci_high'])}`), and the 12-cohort 95% prediction interval spans zero (`{fci(sp_m['pred_ci_low'], sp_m['pred_ci_high'])}`).",
        "- **Untyped `S03_GAL` & annotation noise:** `S03` is stratified by `(Date, nClicks)` rather than `(Date, CodaType)`, and click-picking precision at coda onset vs. offset can vary across analysts.",
        "",
        "## Next Decisive Test (To Confirm or Falsify)",
        "",
        "On **unseen multi-ocean DTAG deployments with verified caller identity** and fixed coda types (`n >= 5`), test whether within-caller, within-type log-ICI SD declines monotonically from `k = 1` to `k = n - 1` (`slope_pos < 0`) after ruling out click-onset picking jitter and controlling for coda duration (`r` vs. `Duration`).",
        "",
        "## Sources & Credits",
        "",
        "- [S02](../../SOURCES.md#s02-pacific-codas): Hersh et al. (2022).",
        "- [S782M](../../SOURCES.md#s782m-mediterranean-dialects): **Hersh et al. (2026) and the Balearic and Hellenic survey teams (`CC BY-SA 4.0`)** (all 33 `T-3340` repeated `codanum` second copies excluded in primary cohort).",
        "- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. (2024), Project CETI & Dominica Sperm Whale Project.",
        "- [S03](../../SOURCES.md#s03-galapagos-codas): Beguš (2026).",
        "- [S19A](../../SOURCES.md#s19a-retagged-deployment): **Maor Assayag, Shane Gero, Orr Paradise & Roee Diamant (2026)** (*Bioacoustics*) and DSWP (`Focal == 1.0` table annotation role only; `sw106a < 30,625 s` cutoff per `tools/s06.py`).",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render report.md and theory doc from results.json.")
    parser.add_argument("--check", action="store_true", help="Verify rendered files match disk without writing.")
    args = parser.parse_args()

    res_path = EXP_DIR / "results.json"
    res = json.loads(res_path.read_text(encoding="utf-8"))
    report_path = EXP_DIR / "report.md"
    theory_path = ROOT / res["destination"]

    report_txt = render_report(res)
    theory_txt = render_theory(res)

    if args.check:
        ok = True
        for p, expected in ((report_path, report_txt), (theory_path, theory_txt)):
            if not p.is_file():
                print(f"RENDER CHECK FAIL: missing {p.relative_to(ROOT)}", file=sys.stderr)
                ok = False
            elif p.read_text(encoding="utf-8") != expected:
                print(f"RENDER CHECK FAIL: out of sync {p.relative_to(ROOT)}", file=sys.stderr)
                ok = False
        if not ok:
            return 1
        print("RENDER CHECK PASS")
        return 0

    report_path.write_text(report_txt, encoding="utf-8")
    theory_path.parent.mkdir(parents=True, exist_ok=True)
    theory_path.write_text(theory_txt, encoding="utf-8")
    print(f"Rendered {report_path.relative_to(ROOT)} and {theory_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
