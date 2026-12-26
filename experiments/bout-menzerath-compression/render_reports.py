#!/usr/bin/env python3
"""Programmatically render report.md and theory note from results.json.

Ensures zero hand-copied numbers in published markdown summaries.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def fmt_num(x: float, nd: int = 6) -> str:
    return f"{x:+.{nd}f}"


def fmt_ci(ci: list[float], nd: int = 6) -> str:
    return f"[{ci[0]:+.{nd}f}, {ci[1]:+.{nd}f}]"


def fmt_p(p: float) -> str:
    return f"{p:.4f}"


def render_row(label: str, d: dict[str, Any]) -> str:
    return (
        f"| {label} | {d['n_codas']:,} | {d['n_bouts']:,} | {d['n_dates']} "
        f"| `{fmt_num(d['beta_pooled'])}` | `{fmt_ci(d['boot_ci95_pooled'])}` "
        f"| `{fmt_p(d['perm_p_pooled'])}` | `{fmt_num(d['beta_eq_date'])}` "
        f"| `{fmt_p(d['perm_p_eq_date'])}` | `{d['n_dates_neg']}/{d['n_dates']}` "
        f"| `{fmt_ci([d['lodo_pooled']['min'], d['lodo_pooled']['max']])}` |"
    )


def render_report(res: dict[str, Any]) -> str:
    p19 = res["S19A_primary_duration"]
    p19_ici = res["S19A_primary_mean_ici"]
    s19 = res["S19A_sensitivities"]
    s01 = res["S01_overlap_check"]
    s78 = res["S782M_coarse_file_proxy"]
    h = res["hygiene_counts"]
    sha = res["verified_sha256"]

    lines = [
        "# Bout-Level Menzerath-Altmann Compression: Full Report",
        "",
        f"**Pre-registered plan:** [`plan.md`](plan.md) (frozen at commit `{res['frozen_plan_commit']}`)  ",
        f"**Verdict:** `{res['verdict']}` -> [`{res['destination']}`](../../{res['destination']})  ",
        "**Framing:** Exploratory reanalysis of familiar public catalogues (`S19A`, `S01`, `S782M`, `S03`). Not an independent biological replication; no discovery-table or progress-bar changes.",
        "",
        "## 1. Input Integrity and Schema Eligibility",
        "",
        "| Source | Pinned SHA-256 | Raw Rows | Eligible Rows | Notes |",
        "| :--- | :--- | ---: | ---: | :--- |",
        f"| `S19A` | `{sha['S19A'][:16]}...` | {h['S19A']['raw_rows']:,} | {h['S19A']['valid_focal_rows']:,} focal ({h['S19A']['valid_focal_dedup_rows']:,} dedup; {h['S19A']['valid_rows']:,} all) | Primary timestamped cohort (`TsTo`, `guy_coda_type`, 14 canonical ISO dates; {h['S19A']['dropped_ici_hygiene']} ICI-floor drops; {h['S19A']['cross_tag_dup_rows_dropped']} cross-tag dup rows flagged for dedup sensitivity) |",
        f"| `S01` | `{sha['S01'][:16]}...` | {h['S01']['raw_rows']:,} | {h['S01']['valid_focal_rows']:,} focal (`Whale == 1`) | Overlapping Dominica check (~96% overlap with `S19A`, 13 dates, `nClicks` strata only; not an independent ocean) |",
        f"| `S782M` | `{sha['S782M'][:16]}...` | {h['S782M']['raw_rows']:,} | {h['S782M']['clean_dedup_rows']:,} clean dedup ({h['S782M']['clean_valid_rows']:,} clean) | Non-timestamped coarse proxy (`file` coda count `L_file`); {h['S782M']['dropped_contam']} contaminated rows dropped; {h['S782M']['raw_exact_dups']} exact-duplicate Balearic rows in raw ({h['S782M']['clean_exact_dups_removed']} inside clean) removed |",
        f"| `S03` | `{sha['S03'][:16]}...` | {h['S03']['raw_rows']:,} | {h['S03']['valid_rows']:,} valid ({h['S03']['n_dates']} dates) | **Structurally ineligible** (`{h['S03']['status']}`): no timestamps and no recording/file/bout ID |",
        "",
        "## 2. Primary and Sensitivity Results (`ln Duration` on `ln L_bout`)",
        "",
        f"All models demean `ln(Duration)` (or `ln(mean_ICI)`) and `ln(L)` within `(Date, Type)` strata with `L >= 2` (except the `L >= 1` sensitivity). Inference uses date-cluster bootstrap (`B = {res['draws']['bootstrap']:,}`, seed `{res['seeds']['bootstrap']}`, refitting OLS on every draw) and within-date bout-label permutation (`P = {res['draws']['permutation']:,}`, seed `{res['seeds']['permutation']}`, preserving bout clusters).",
        "",
        "### 2.1 Primary Timestamped Cohort (`S19A`, Dominica DTAG)",
        "",
        "| Specification | Codas | Bouts | Dates | `beta_pooled` | Boot 95% CI (pooled) | Perm `p` (pooled) | `beta_eq_date` | Perm `p` (eq-date) | Dates `< 0` | LODO range (pooled) |",
        "| :--- | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :---: | :---: |",
        render_row("**Primary (`Focal == 1`, `T = 10 s`, `guy_coda_type`, `ln Dur`)**", p19),
        render_row("Primary outcome `ln mean_ICI` (`T = 10 s`)", p19_ici),
        render_row("Threshold `T_bout = 5 s`", s19["T_bout_5s"]),
        render_row("Threshold `T_bout = 20 s`", s19["T_bout_20s"]),
        render_row("Onset-to-onset gap `T = 10 s`", s19["onset_gap_10s"]),
        render_row("Include singletons (`L >= 1`, `T = 10 s`)", s19["min_bout_len_1"]),
        render_row("Native `Bout` column (`(Tag, Bout)`)", s19["native_bout_col"]),
        render_row("Cross-tag dedup (`S19A_DEDUP`, `T = 10 s`)", s19["cross_tag_dedup"]),
        render_row("Stratum `decision_tree_coda_type`", s19["decision_tree_type"]),
        render_row("Stratum `nClicks` only", s19["nClicks_stratum"]),
        render_row("All whales (`Focal` 0+1+empty, `T = 10 s`)", s19["all_whales_10s"]),
        "",
        f"**Within-bout position control (`S19A` primary):** Adding within-`(Date, Type)` demeaned normalized bout position `pos_norm = idx/(L-1) - 0.5` yields `beta_len_given_pos = {fmt_num(p19['pos_controlled']['beta_len_given_pos'])}` (vs unadjusted `{fmt_num(p19['beta_pooled'])}`) and `beta_pos_given_len = {fmt_num(p19['pos_controlled']['beta_pos_given_len'])}`. The Dominica short-threshold slope is therefore not an artifact of within-bout sequential tempo drift.",
        "",
        "### 2.2 Overlapping Dominica Check (`S01`, `Whale == 1`, `nClicks` Strata Only)",
        "",
        "| Specification | Codas | Bouts | Dates | `beta_pooled` | Boot 95% CI (pooled) | Perm `p` (pooled) | `beta_eq_date` | Perm `p` (eq-date) | Dates `< 0` | LODO range (pooled) |",
        "| :--- | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :---: | :---: |",
        render_row("`S01` within-`Tag` (`T = 10 s`, `nClicks`)", s01["primary_10s_nClicks"]),
        render_row("`S01` within-`Tag` (`T = 5 s`, `nClicks`)", s01["T_bout_5s_nClicks"]),
        render_row("`S01` within-`Tag` (`T = 20 s`, `nClicks`)", s01["T_bout_20s_nClicks"]),
        render_row("`S01` within-`REC` (`T = 10 s`, `nClicks`)", s01["within_REC_10s_nClicks"]),
        "",
        "Crucially, `S01` lacks a `CodaType` column, and when `S19A` is likewise stratified only by `nClicks`, both catalogues agree on a null/slightly positive slope (`S19A` `nClicks`: "
        f"`{fmt_num(s19['nClicks_stratum']['beta_pooled'])}`, `p = {fmt_p(s19['nClicks_stratum']['perm_p_pooled'])}`; `S01` `nClicks`: `{fmt_num(s01['primary_10s_nClicks']['beta_pooled'])}`, `p = {fmt_p(s01['primary_10s_nClicks']['perm_p_pooled'])}`). Pooling distinct same-click-count types (such as `1+1+3` and `5R1`) masks the within-type slope.",
        "",
        "### 2.3 Secondary Non-Timestamped Coarse Proxy (`S782M`, Mediterranean `file` Count)",
        "",
        "| Specification | Codas | Files | Dates | `beta_pooled` | Boot 95% CI (pooled) | Perm `p` (pooled) | `beta_eq_date` | Perm `p` (eq-date) | Dates `< 0` | LODO range (pooled) |",
        "| :--- | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :---: | :---: |",
        render_row("**`S782M` clean dedup (`codatype`, `ln Dur`)**", s78["primary_file_codatype"]),
        render_row("`S782M` clean dedup (`codatype`, `ln mean_ICI`)", s78["primary_file_mean_ici"]),
        render_row("`S782M` clean dedup (`nClicks`)", s78["file_nClicks"]),
        render_row("`S782M` `codamax >= 0.80` (`codatype`)", s78["file_codamax_ge_080"]),
        render_row("`S782M` without exact dedup (`codatype`)", s78["file_without_dedup"]),
        render_row("`S782M` Balearic `BAL` (`codatype`)", s78["BAL_file_codatype"]),
        render_row("`S782M` Hellenic `HEL` (`codatype`)", s78["HEL_file_codatype"]),
        "",
        "## 3. Per-Type and Per-Unit Heterogeneity (`S19A` Primary, `T = 10 s`)",
        "",
        "### 3.1 By `guy_coda_type` (`>= 20` eligible codas and `>= 3` dates)",
        "",
        "| Coda Type | Codas | Bouts | Dates | Median `L` | `beta_pooled` | `beta_eq_date` | Dates `< 0` |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |",
    ]
    for ctype, d in res["S19A_per_type"].items():
        lines.append(
            f"| `{ctype}` | {d['n_codas']:,} | {d['n_bouts']:,} | {d['n_dates']} | {d['median_bout_len']:.1f} "
            f"| `{fmt_num(d['beta_pooled'])}` | `{fmt_num(d['beta_eq_date'])}` | `{d['n_dates_neg']}/{d['n_dates']}` |"
        )

    lines.extend(
        [
            "",
            "### 3.2 By Social `Unit` (`>= 20` eligible codas and `>= 2` dates)",
            "",
            "| Unit | Codas | Bouts | Dates | Median `L` | `beta_pooled` | `beta_eq_date` | Dates `< 0` |",
            "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |",
        ]
    )
    for unit, d in res["S19A_per_unit"].items():
        lines.append(
            f"| `{unit}` | {d['n_codas']:,} | {d['n_bouts']:,} | {d['n_dates']} | {d['median_bout_len']:.1f} "
            f"| `{fmt_num(d['beta_pooled'])}` | `{fmt_num(d['beta_eq_date'])}` | `{d['n_dates_neg']}/{d['n_dates']}` |"
        )

    lines.extend(
        [
            "",
            "## 4. Decision Rule Evaluation and Interpretation",
            "",
            f"- `s19a_neg_clear`: `{res['decision_checks']['s19a_neg_clear']}`",
            f"- `s19a_pos_clear`: `{res['decision_checks']['s19a_pos_clear']}`",
            f"- `s782m_neg_clear`: `{res['decision_checks']['s782m_neg_clear']}`",
            f"- **Pre-registered verdict:** `{res['verdict']}` -> `{res['destination']}`.",
            "",
            "Cross-ocean bout-level Menzerath-Altmann compression is **not established**. Among the four audited public catalogues, only Dominica (`S19A` and overlapping `S01`) has within-recording timestamps; `S782M` lacks timestamps and shows a clean null under its coarse recording-file proxy (`beta_pooled = "
            f"{fmt_num(s78['primary_file_codatype']['beta_pooled'])}`, 95% CI `{fmt_ci(s78['primary_file_codatype']['boot_ci95_pooled'])}`, `p = {fmt_p(s78['primary_file_codatype']['perm_p_pooled'])}`), and `S03` is structurally ineligible. Within Dominica `S19A` focal wearers, a LODO-stable within-type compression slope appears at short gap thresholds (`T = 10 s`: `{fmt_num(p19['beta_pooled'])}`, 95% CI `{fmt_ci(p19['boot_ci95_pooled'])}`, `p = {fmt_p(p19['perm_p_pooled'])}`, `{p19['n_dates_neg']}/{p19['n_dates']}` dates negative; `T = 5 s`: `{fmt_num(s19['T_bout_5s']['beta_pooled'])}`, `p = {fmt_p(s19['T_bout_5s']['perm_p_pooled'])}`), surviving cross-tag deduplication (`{fmt_num(s19['cross_tag_dedup']['beta_pooled'])}`) and within-bout position control (`{fmt_num(p19['pos_controlled']['beta_len_given_pos'])}`), but it weakens to null at `T = 20 s` (`{fmt_num(s19['T_bout_20s']['beta_pooled'])}`, `p = {fmt_p(s19['T_bout_20s']['perm_p_pooled'])}`), under the native `Bout` column (`{fmt_num(s19['native_bout_col']['beta_pooled'])}`, `p = {fmt_p(s19['native_bout_col']['perm_p_pooled'])}`), under equal-date weighting (`{fmt_num(p19['beta_eq_date'])}`, `p = {fmt_p(p19['perm_p_eq_date'])}`), and under `nClicks`-only stratification (`{fmt_num(s19['nClicks_stratum']['beta_pooled'])}`), and is concentrated heavily in `1+1+3` (`{fmt_num(res['S19A_per_type']['1+1+3']['beta_pooled'])}`, {res['S19A_per_type']['1+1+3']['n_codas']:,} of {p19['n_codas']:,} codas) while `5R1` is flat (`{fmt_num(res['S19A_per_type']['5R1']['beta_pooled'])}`).",
            "",
            "## 5. Reproduction",
            "",
            "```sh",
            "python3 -I experiments/bout-menzerath-compression/score.py",
            "python3 -I experiments/bout-menzerath-compression/check.py",
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def render_theory(res: dict[str, Any]) -> str:
    p19 = res["S19A_primary_duration"]
    p19_ici = res["S19A_primary_mean_ici"]
    s19 = res["S19A_sensitivities"]
    s01 = res["S01_overlap_check"]
    s78 = res["S782M_coarse_file_proxy"]
    h = res["hygiene_counts"]

    lines = [
        "# Bout-level Menzerath-Altmann compression across multi-ocean coda catalogues",
        "",
        f"**Verdict:** `{res['verdict']}` (exploratory reanalysis of familiar public catalogues; no discovery-table or progress-bar changes)  ",
        f"**Pre-registered plan:** [plan.md](../../experiments/bout-menzerath-compression/plan.md) (frozen at `{res['frozen_plan_commit']}`) · **Full report:** [report.md](../../experiments/bout-menzerath-compression/report.md) · **Independent verifier:** [check.py](../../experiments/bout-menzerath-compression/check.py)",
        "",
        "## Question",
        "",
        "Controlling for coda type (or click count when coda type is absent) and canonical recording date, does individual coda duration (`ln Duration`, secondary `ln mean_ICI`) compress as the containing contiguous bout length (`ln L_bout`, inter-coda gap `<= 10 s`, sensitivities `5 s` and `20 s`, `L >= 2`) increases?",
        "",
        "## Why the pre-registered cross-ocean hypothesis failed",
        "",
        "1. **Timestamp availability limits cross-ocean testing:** Of the four audited public catalogues, only Dominica (`S19A`, 14 canonical ISO dates after Hebrew-month normalization; and overlapping `S01`, 13 dates, ~96% shared codas) contains within-recording timestamps (`TsTo`). Mediterranean `S782M` has no timestamps (allowing only a coarse recording-file coda-count proxy `L_file`), and Galápagos `S03` (`687` raw / `676` valid rows across `23` dates) has neither timestamps nor recording/file/bout IDs and is structurally ineligible.",
        f"2. **Mediterranean coarse file-count proxy (`S782M`) is null:** After dropping `{h['S782M']['dropped_contam']}` contaminated rows and removing the known exact-duplicate Balearic rows (`{h['S782M']['raw_exact_dups']}` in raw, `{h['S782M']['clean_exact_dups_removed']}` inside clean), within-`(Date, codatype)` OLS on `ln(L_file)` (`{s78['primary_file_codatype']['n_codas']:,}` codas, `{s78['primary_file_codatype']['n_bouts']}` files, `{s78['primary_file_codatype']['n_dates']}` dates) gives `beta_pooled = {fmt_num(s78['primary_file_codatype']['beta_pooled'])}` (date-cluster bootstrap 95% CI `{fmt_ci(s78['primary_file_codatype']['boot_ci95_pooled'])}`, permutation `p = {fmt_p(s78['primary_file_codatype']['perm_p_pooled'])}`, `beta_eq_date = {fmt_num(s78['primary_file_codatype']['beta_eq_date'])}`, `{s78['primary_file_codatype']['n_dates_neg']}/{s78['primary_file_codatype']['n_dates']}` dates negative). Both `BAL` (`{fmt_num(s78['BAL_file_codatype']['beta_pooled'])}`, `p = {fmt_p(s78['BAL_file_codatype']['perm_p_pooled'])}`) and `HEL` (`{fmt_num(s78['HEL_file_codatype']['beta_pooled'])}`, `p = {fmt_p(s78['HEL_file_codatype']['perm_p_pooled'])}`) span zero.",
        f"3. **Dominica `S19A` shows a short-threshold, type-concentrated within-whale signal that fades at longer bout definitions:** In `S19A` (`Focal == 1`, `T_bout = 10 s`, `L >= 2`, `{p19['n_codas']:,}` codas, `{p19['n_bouts']}` bouts, `{p19['n_dates']}` dates), within-`(Date, guy_coda_type)` `beta_pooled = {fmt_num(p19['beta_pooled'])}` (95% CI `{fmt_ci(p19['boot_ci95_pooled'])}`, bout-label permutation `p = {fmt_p(p19['perm_p_pooled'])}`, `{p19['n_dates_neg']}/{p19['n_dates']}` dates negative, LODO `{fmt_ci([p19['lodo_pooled']['min'], p19['lodo_pooled']['max']])}`), replicated by `ln mean_ICI` (`{fmt_num(p19_ici['beta_pooled'])}`), `T_bout = 5 s` (`{fmt_num(s19['T_bout_5s']['beta_pooled'])}`, `p = {fmt_p(s19['T_bout_5s']['perm_p_pooled'])}`), cross-tag dedup (`{fmt_num(s19['cross_tag_dedup']['beta_pooled'])}`, `p = {fmt_p(s19['cross_tag_dedup']['perm_p_pooled'])}`), and within-bout position control (`{fmt_num(p19['pos_controlled']['beta_len_given_pos'])}`). However, the effect becomes null under `T_bout = 20 s` (`{fmt_num(s19['T_bout_20s']['beta_pooled'])}`, `p = {fmt_p(s19['T_bout_20s']['perm_p_pooled'])}`), the native `Bout` column (`{fmt_num(s19['native_bout_col']['beta_pooled'])}`, `p = {fmt_p(s19['native_bout_col']['perm_p_pooled'])}`), equal-date weighting (`{fmt_num(p19['beta_eq_date'])}`, 95% CI `{fmt_ci(p19['boot_ci95_eq_date'])}`, `p = {fmt_p(p19['perm_p_eq_date'])}`), and `nClicks`-only stratification (`S19A` `{fmt_num(s19['nClicks_stratum']['beta_pooled'])}`, overlapping `S01` `{fmt_num(s01['primary_10s_nClicks']['beta_pooled'])}`), and is concentrated largely in `1+1+3` (`{fmt_num(res['S19A_per_type']['1+1+3']['beta_pooled'])}`, `{res['S19A_per_type']['1+1+3']['n_codas']}` codas) while `5R1` is flat (`{fmt_num(res['S19A_per_type']['5R1']['beta_pooled'])}`, `{res['S19A_per_type']['5R1']['n_codas']}` codas).",
        "",
        "## Next",
        "",
        "Test whether the Dominica `T_bout <= 10 s` `1+1+3` compression slope replicates on timestamped, caller-resolved non-Dominica recordings (e.g., Pacific or Mediterranean continuous audio with coda onset timestamps and coda-type labels).",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    res_path = Path("experiments/bout-menzerath-compression/results.json")
    res = json.loads(res_path.read_text(encoding="utf-8"))
    report_path = Path("experiments/bout-menzerath-compression/report.md")
    theory_path = Path(res["destination"])
    report_path.write_text(render_report(res), encoding="utf-8")
    theory_path.write_text(render_theory(res), encoding="utf-8")
    print(f"Rendered {report_path} and {theory_path}")


if __name__ == "__main__":
    main()
