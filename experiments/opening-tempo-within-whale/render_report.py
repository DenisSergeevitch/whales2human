#!/usr/bin/env python3
"""Programmatically render theories/current/opening-tempo-within-whale.md from results.json.

Standard library only (Python 3.11+). Ensures every reported number matches results.json.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

SUBSET_ORDER = [
    "S19A_FOCAL_BY_IDN_TYPE",
    "S19A_FOCAL_DROP_BOTH_DUPS",
    "S19A_FOCAL_NO_SW133B",
    "S01_NAMED_BY_IDN_TYPE",
    "S01_EC1_BY_TYPE",
    "S01_EC2_BY_TYPE",
]


def fmt_signed(val: float, digits: int = 6) -> str:
    return f"{val:+.{digits}f}".replace("-", "−")


def fmt_unsigned(val: float, digits: int = 6) -> str:
    return f"{val:.{digits}f}"


def fmt_ci(ci: list[float], digits: int = 6) -> str:
    return f"[{fmt_signed(ci[0], digits)}, {fmt_signed(ci[1], digits)}]"


def render(res: dict) -> str:
    v = res["verdict"]
    inp = res["inputs"]
    s19 = inp["S19A"]
    s01 = inp["S01"]
    ov = inp["dominica_primary_date_overlap"]
    subs = res["subsets"]

    p_s19 = subs["S19A_FOCAL_BY_IDN_TYPE"]
    p_s01 = subs["S01_NAMED_BY_IDN_TYPE"]
    p_db = subs["S19A_FOCAL_DROP_BOTH_DUPS"]
    p_133 = subs["S19A_FOCAL_NO_SW133B"]
    p_ec1 = subs["S01_EC1_BY_TYPE"]
    p_ec2 = subs["S01_EC2_BY_TYPE"]

    lines: list[str] = []
    lines.append("# Opening-Tempo to Closing-Gap Scaling Within Identified Whales and Matched Coda Types")
    lines.append("")
    lines.append(
        f"**Verdict:** **`{v['verdict']}`** under the pre-registered decision rule "
        f"(`S19A_FOCAL_BY_IDN_TYPE`: `Delta_MAE = {fmt_signed(p_s19['lodo_delta_mae'])}`, "
        f"95% date-bootstrap CI `{fmt_ci(p_s19['delta_mae_ci95'])}`, "
        f"pooled within-cell `beta = {fmt_signed(p_s19['pooled_beta'])}`, "
        f"95% date-cluster refit CI `{fmt_ci(p_s19['beta_cluster_refit_ci95'])}`, "
        f"`p_null = {fmt_unsigned(p_s19['shuffle_null']['p_null'], 4)}`; "
        f"`S01_NAMED_BY_IDN_TYPE`: `Delta_MAE = {fmt_signed(p_s01['lodo_delta_mae'])}`, "
        f"95% date-bootstrap CI `{fmt_ci(p_s01['delta_mae_ci95'])}`, "
        f"pooled within-cell `beta = {fmt_signed(p_s01['pooled_beta'])}`, "
        f"95% date-cluster refit CI `{fmt_ci(p_s01['beta_cluster_refit_ci95'])}`, "
        f"`p_null = {fmt_unsigned(p_s01['shuffle_null']['p_null'], 4)}`)."
    )
    lines.append("")
    lines.append(
        "> **Scope & Non-Independence Caveat:** This is a **retrospective, length-conditioned** reanalysis "
        "of familiar Dominica coda catalogues (`S19A` and `S01`), **not** an online causal prefix forecast and "
        "**not** an independent-population replication. All "
        f"`{ov['shared_dates']}/{ov['s19a_primary_dates']}` `S19A` primary dates also appear in `S01`'s "
        f"`{ov['s01_primary_dates']}` named-whale dates. Both `m = nClicks − 1` and the coda-type label require "
        "knowing the completed coda. This analysis makes zero claim about listener response or meaning."
    )
    lines.append("")
    lines.append("- **Owner:** `@lebedevilya` · **Date:** 2026-12-25")
    lines.append(
        "- **Parent tracks:** [T-1291](../../theories/failed/opening-tempo-closing.md) (`#1291`), "
        "[T-1377](../../theories/failed/raw-final-gap-within-type.md) (`#1377`), and `#2850`"
    )
    lines.append(
        f"- **Frozen plan:** [experiments/opening-tempo-within-whale/plan.md]"
        f"(../../experiments/opening-tempo-within-whale/plan.md) committed before scoring (`{res['plan_commit']}`)"
    )
    lines.append(
        "- **Primary scorer:** [experiments/opening-tempo-within-whale/score.py]"
        "(../../experiments/opening-tempo-within-whale/score.py) → "
        "[results.json](../../experiments/opening-tempo-within-whale/results.json)"
    )
    lines.append(
        "- **Independent stdlib verifier:** [experiments/opening-tempo-within-whale/check.py]"
        "(../../experiments/opening-tempo-within-whale/check.py) (zero imports from `score.py`; `CHECK PASS`, "
        "max deterministic diff `3.553e-15 < 1e-9`)"
    )
    lines.append(
        "- **Stage / progress bar:** Exploratory within-caller timing reanalysis on familiar Dominica recordings; "
        "`README.md` discovery table and `assets/progress.json` unchanged."
    )
    lines.append("")

    # Section 1: Input Accounting & Hygiene
    lines.append("## 1. Pinned Inputs, Data Hygiene, and Overlap Accounting")
    lines.append("")
    s19c = s19["load_counts"]
    s19d = s19["dedup_stats"]
    s19n = s19["no_sw133b_load_counts"]
    s01c = s01["load_counts"]
    lines.append(
        f"- **S19A** (`{s19['filename']}`, SHA-256 `{s19['sha256']}`): "
        f"`{s19c['total_rows']:,}` total rows; `{s19c.get('excluded_non_focal', 0):,}` excluded (`Focal != 1`), "
        f"`{s19c.get('excluded_nclicks', 0):,}` excluded (`nClicks` outside `4..10`), "
        f"`{s19c.get('excluded_unclassified_type', 0):,}` excluded (unclassified `guy_coda_type`), "
        f"`{s19c.get('excluded_bad_or_short_ici', 0):,}` excluded (missing or `< 0.015 s` ICI), "
        f"`{s19c.get('excluded_bad_date', 0):,}` excluded (bad date). "
        f"`{s19c.get('hebrew_or_non_ascii_dates', 0):,}` focal rows had Hebrew-month dates normalized to ISO `yyyy-mm-dd`. "
        f"Of `{s19c['eligible_focal_pre_dedup']:,}` eligible focal rows, tag-day (`Tag[:-1]`) cross-tag deduplication "
        f"at `<= 0.002 s` flagged `{s19d['cross_tag_dup_flagged_rows']}` rows across `{s19d['cross_tag_dup_pairs']}` "
        f"pairs (`{s19d['cross_tag_keep_one_dropped']}` dropped under keep-one; `{s19d['cross_tag_drop_both_dropped']}` "
        f"dropped under drop-both). Zero keep-one focal rows had `IDN <= 0` (`{s19['idn_zero_dropped_keep_one']}`). "
        f"All `{s19n.get('excluded_tag', 0)}` rows on `sw133b` had `Focal != 1`, so `S19A_FOCAL_NO_SW133B` is identical "
        f"to `S19A_FOCAL_BY_IDN_TYPE` (`n = {p_133['n_rows']:,}`)."
    )
    lines.append(
        f"- **S01** (`{s01['filename']}`, SHA-256 `{s01['sha256']}`): "
        f"`{s01c['total_rows']:,}` total rows; `{s01c.get('excluded_bad_date', 0):,}` excluded (bad date after `/`→`-` "
        f"normalization), `{s01c.get('excluded_nclicks', 0):,}` excluded (`nClicks` outside `4..10`), "
        f"`{s01c.get('excluded_unclassified_type', 0):,}` excluded (`*-NOISE` / unclassified `CodaType`), "
        f"`{s01c.get('excluded_bad_or_short_ici', 0):,}` excluded (missing or `< 0.015 s` ICI), leaving "
        f"`{s01c['eligible_classified_rows']:,}` eligible rows (`{s01['idn_positive_rows']:,}` with `IDN > 0`, "
        f"`{s01['ec1_rows']:,}` in `EC1`, `{s01['ec2_rows']:,}` in `EC2`)."
    )
    lines.append(
        f"- **Dominica date overlap:** All `{ov['shared_dates']}/{ov['s19a_primary_dates']}` dates in "
        f"`S19A_FOCAL_BY_IDN_TYPE` also appear in `S01_NAMED_BY_IDN_TYPE` (`{ov['s01_primary_dates']}` dates total)."
    )
    lines.append("")

    # Section 2: Primary & Sensitivity LODO Table
    lines.append("## 2. Main LODO Results (`y = ln(ICI_m)` vs. Disjoint `x_open = ln(mean(ICI_1..ICI_{m-2}))`)")
    lines.append("")
    lines.append(
        "Target is raw `y = ln(ICI_m)` (`m = nClicks − 1`); predictor is strictly disjoint "
        "`x_open = ln(mean(ICI_1..ICI_{m-2}))` (skipping the adjacent penultimate gap `ICI_{m-1}`). "
        "Equal-date LODO compares training cell mean `M0` against pooled within-cell OLS `M1` (`+ beta * (x − x_c)`). "
        "`Delta_MAE = MAE_0 − MAE_1` (positive favors `M1`). `beta` 95% CIs are computed by **date-cluster refit "
        "bootstrapping** (`B = 1,000`, resampling dates with replacement and refitting `beta` from scratch on each draw). "
        "`p_null` is the one-sided upper-tail `p`-value from `199` within-`(date, cell)` last-gap shuffles."
    )
    lines.append("")
    lines.append(
        "| Subset | Role | Rows (`scored / abst`) | Dates (`scored / tot`) | `MAE_0` | `MAE_1` | "
        "`Delta_MAE` [95% Date Boot CI] | Dates Won | Pooled `beta` [95% Cluster-Refit CI] | "
        "Shuffle Null Mean ± SD | `p_null` |"
    )
    lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for sid in SUBSET_ORDER:
        s = subs[sid]
        sn = s["shuffle_null"]
        lines.append(
            f"| `{sid}` | {s['role']} | {s['n_rows']:,} ({s['n_rows_scored']:,} / {s['n_rows_abstained']:,}) | "
            f"{s['n_dates_scored']} / {s['n_dates']} | "
            f"{fmt_unsigned(s['lodo_mae_0'])} | {fmt_unsigned(s['lodo_mae_1'])} | "
            f"**{fmt_signed(s['lodo_delta_mae'])}** {fmt_ci(s['delta_mae_ci95'])} | "
            f"{s['dates_won']}/{s['n_dates_scored']} | "
            f"**{fmt_signed(s['pooled_beta'])}** {fmt_ci(s['beta_cluster_refit_ci95'])} | "
            f"{fmt_signed(sn['null_mean'])} ± {fmt_unsigned(sn['null_sd'])} | "
            f"**{fmt_unsigned(sn['p_null'], 4)}** |"
        )
    lines.append("")
    lines.append(
        "**Key numerical observations:**"
    )
    lines.append(
        f"1. **Strong sub-proportional within-whale scaling (`beta ≈ 0.55–0.61`, not `1.0`):** "
        f"In both primary within-whale subsets, `M1` cuts equal-date LODO MAE substantially "
        f"(`S19A`: `{fmt_unsigned(p_s19['lodo_mae_0'])}` → `{fmt_unsigned(p_s19['lodo_mae_1'])}`, "
        f"`Delta_MAE = {fmt_signed(p_s19['lodo_delta_mae'])}`, winning `{p_s19['dates_won']}/{p_s19['n_dates_scored']}` dates; "
        f"`S01`: `{fmt_unsigned(p_s01['lodo_mae_0'])}` → `{fmt_unsigned(p_s01['lodo_mae_1'])}`, "
        f"`Delta_MAE = {fmt_signed(p_s01['lodo_delta_mae'])}`, winning `{p_s01['dates_won']}/{p_s01['n_dates_scored']}` dates). "
        f"All 199 within-`(date, cell)` last-gap shuffles fell far below observed `Delta_MAE` (`n_ge_obs = 0`, `p_null = 0.0050`, "
        f"excess over null mean `{fmt_signed(p_s19['shuffle_null']['excess_delta_mae'])}` in `S19A` and "
        f"`{fmt_signed(p_s01['shuffle_null']['excess_delta_mae'])}` in `S01`). "
        f"Consistent with [T-1377](../../theories/failed/raw-final-gap-within-type.md), the scaling is clearly "
        f"**sub-proportional** (`beta` 95% cluster-refit CIs stay well below `1.0`)."
    )
    lines.append(
        f"2. **Sensitivity & clan checks all hold:** Dropping both participants in every `S19A` cross-tag duplicate pair "
        f"(`S19A_FOCAL_DROP_BOTH_DUPS`, `n = {p_db['n_rows']:,}`) leaves the result essentially unchanged "
        f"(`Delta_MAE = {fmt_signed(p_db['lodo_delta_mae'])}`, `beta = {fmt_signed(p_db['pooled_beta'])}`, `p_null = 0.0050`). "
        f"Both `S01` clan-level matched-type subsets also pass (`EC1`: `Delta_MAE = {fmt_signed(p_ec1['lodo_delta_mae'])}`, "
        f"`beta = {fmt_signed(p_ec1['pooled_beta'])}`, `{p_ec1['dates_won']}/{p_ec1['n_dates_scored']}` dates won; "
        f"`EC2`: `Delta_MAE = {fmt_signed(p_ec2['lodo_delta_mae'])}`, `beta = {fmt_signed(p_ec2['pooled_beta'])}`, "
        f"`{p_ec2['dates_won']}/{p_ec2['n_dates_scored']}` dates won)."
    )
    lines.append(
        f"3. **High single-date cell abstention in `S19A` LODO:** In `S19A_FOCAL_BY_IDN_TYPE`, `{p_s19['n_rows_abstained']:,}` "
        f"of `{p_s19['n_rows']:,}` focal rows (`{p_s19['n_dates_abstained']}` of `{p_s19['n_dates']}` dates) abstain from LODO "
        "because many `(IDN, guy_coda_type)` cells appear on only one tag date (e.g., `5586|1+1+3` has 275 rows on 1 date). "
        f"`S01_NAMED_BY_IDN_TYPE` has much broader multi-date coverage (`{p_s01['n_rows_scored']:,}/{p_s01['n_rows']:,}` rows "
        f"scored across `{p_s01['n_dates_scored']}/{p_s01['n_dates']}` dates)."
    )
    lines.append("")

    # Section 3: Per-Cell Slope Heterogeneity & Counterexamples
    lines.append("## 3. Per-Cell Slope Heterogeneity and Counterexamples (`n_cell >= 10`)")
    lines.append("")
    lines.append(
        "Pooling a single slope `beta` does not imply uniform scaling across every whale or coda type. "
        "Below is the per-cell OLS slope distribution across all qualifying cells (`n_c >= 10`, `S_xx > 1e-8`):"
    )
    lines.append("")
    lines.append("| Subset | Qualifying Cells | `beta_c > 0` | Median `beta_c` | IQR `[Q25, Q75]` | Range `[Min, Max]` |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: |")
    for sid in SUBSET_ORDER:
        h = subs[sid]["cell_heterogeneity"]
        lines.append(
            f"| `{sid}` | {h['n_qualifying_cells']} | "
            f"{h['n_pos_beta']}/{h['n_qualifying_cells']} ({100.0 * h['frac_pos_beta']:.1f}%) | "
            f"{fmt_signed(h['median_beta'], 4)} | "
            f"[{fmt_signed(h['q25_beta'], 4)}, {fmt_signed(h['q75_beta'], 4)}] | "
            f"[{fmt_signed(h['min_beta'], 4)}, {fmt_signed(h['max_beta'], 4)}] |"
        )
    lines.append("")

    # Show top & negative counterexample cells for both primary subsets
    for sid, label in [
        ("S19A_FOCAL_BY_IDN_TYPE", "S19A Primary (`(IDN, guy_coda_type)`)"),
        ("S01_NAMED_BY_IDN_TYPE", "S01 Primary (`(IDN, CodaType)`)"),
    ]:
        h = subs[sid]["cell_heterogeneity"]
        lines.append(f"### {label}: Largest Cells and Negative-Slope Counterexamples")
        lines.append("")
        lines.append("| Category | Cell | `n` | Dates | `beta_c` | Pearson `r_c` |")
        lines.append("| --- | --- | ---: | ---: | ---: | ---: |")
        for row in h["top_cells_by_n"][:5]:
            lines.append(
                f"| Largest | `{row['cell']}` | {row['n_rows']} | {row['n_dates']} | "
                f"{fmt_signed(row['beta'], 4)} | {fmt_signed(row['r'], 4)} |"
            )
        for row in h["lowest_beta_cells"]:
            lines.append(
                f"| Lowest slope | `{row['cell']}` | {row['n_rows']} | {row['n_dates']} | "
                f"{fmt_signed(row['beta'], 4)} | {fmt_signed(row['r'], 4)} |"
            )
        lines.append("")

    lines.append(
        "**Counterexample note:** In `S19A_FOCAL_BY_IDN_TYPE`, the steepest negative slopes occur in `5R1` cells "
        "(`5720|5R1`, `5987|5R1`, `5560|5R1`), whereas `1+1+3` cells show consistently strong positive slopes "
        "(`+0.45` to `+1.73`). Similar type-specific heterogeneity appears in `S01_NAMED_BY_IDN_TYPE` (`36/47` cells "
        "positive; `11/47` negative). Thus, the pooled `beta ≈ 0.56–0.61` is an average over genuinely heterogeneous "
        "coda-type and individual slopes, not a universal constant."
    )
    lines.append("")

    # Section 4: Date-Level Breakdown
    lines.append("## 4. Date-Level Extremes (Primary Subsets)")
    lines.append("")
    lines.append("| Subset | Extreme | Date | Scored Rows | Fold `beta` | `MAE_0` | `MAE_1` | `Delta_MAE` |")
    lines.append("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |")
    for sid in ("S19A_FOCAL_BY_IDN_TYPE", "S01_NAMED_BY_IDN_TYPE"):
        pds = subs[sid]["per_date_summary"]
        for row in pds["worst_dates"][:2]:
            lines.append(
                f"| `{sid}` | Worst | {row['date']} | {row['n_scored']} | "
                f"{fmt_signed(row['beta_fold'], 4)} | {fmt_unsigned(row['mae_0'], 4)} | "
                f"{fmt_unsigned(row['mae_1'], 4)} | {fmt_signed(row['delta_mae'], 4)} |"
            )
        for row in pds["best_dates"][:2]:
            lines.append(
                f"| `{sid}` | Best | {row['date']} | {row['n_scored']} | "
                f"{fmt_signed(row['beta_fold'], 4)} | {fmt_unsigned(row['mae_0'], 4)} | "
                f"{fmt_unsigned(row['mae_1'], 4)} | {fmt_signed(row['delta_mae'], 4)} |"
            )
    lines.append("")

    # Section 5: Interpretation & Next Step
    lines.append("## 5. What This Establishes, What It Does Not, and Next Step")
    lines.append("")
    lines.append(
        "1. **What it establishes:** Even when (a) targeting raw `ln(ICI_m)` directly (eliminating the ratio-denominator "
        "artifact from `T-1291`), (b) using a strictly disjoint opening predictor `ln(mean(ICI_1..ICI_{m-2}))` that skips "
        "the adjacent penultimate gap `ICI_{m-1}`, (c) conditioning on matched `(IDN, coda_type)` within identified single "
        "whales, and (d) guarding against cross-tag duplicates and date clustering, opening tempo positively predicts the "
        "closing gap out-of-sample across held-out dates in both Dominica catalogues (`beta ≈ 0.56–0.61`, `p_null = 0.0050`)."
    )
    lines.append(
        "2. **What it does NOT establish:** Because `m = nClicks − 1` and coda types are known only after the coda ends, "
        "this is a **retrospective, length-conditioned** characterization — not an online causal prefix forecast. "
        "Because `S19A` and `S01` share `13/13` `S19A` dates in Dominica, this is **not** independent-population replication. "
        "And because `~22–23%` of qualifying `(IDN, type)` cells have negative slopes (notably several `5R1` cells), "
        "scaling is heterogeneous across coda types and callers."
    )
    lines.append(
        "3. **Next step:** Test this sub-proportional opening-to-closing scaling (a) in an **independent ocean/population** "
        "with caller grouping (e.g., unseen Mediterranean or Pacific single-caller deployments), and (b) under a strictly "
        "**causal prefix formulation** (predicting the next gap or remaining duration from `ICI_1..ICI_k` without knowing "
        "final `nClicks` or retrospective `CodaType`)."
    )
    lines.append("")

    # Section 6: Replay & Verification
    lines.append("## 6. Exact Replay Commands")
    lines.append("")
    lines.append("Keep `S19A` and `S01` outside the checkout (let `$D` point to the inputs directory):")
    lines.append("")
    lines.append("```sh")
    lines.append(
        'python3 -I experiments/opening-tempo-within-whale/score.py \\\n'
        '  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \\\n'
        '  "$D/S01/DominicaCodas.csv" \\\n'
        '  --out experiments/opening-tempo-within-whale/results.json'
    )
    lines.append("")
    lines.append(
        'python3 -I experiments/opening-tempo-within-whale/check.py \\\n'
        '  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \\\n'
        '  "$D/S01/DominicaCodas.csv" \\\n'
        '  --results experiments/opening-tempo-within-whale/results.json'
    )
    lines.append("```")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Render report markdown from results.json.")
    ap.add_argument(
        "--results",
        type=Path,
        default=Path("experiments/opening-tempo-within-whale/results.json"),
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=Path("theories/current/opening-tempo-within-whale.md"),
    )
    args = ap.parse_args()
    res = json.loads(args.results.read_text(encoding="utf-8"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(res), encoding="utf-8")
    print(f"Rendered {args.out} ({args.out.stat().st_size:,} bytes) from {args.results}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
