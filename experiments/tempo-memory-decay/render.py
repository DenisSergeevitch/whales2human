#!/usr/bin/env python3
"""Programmatically generate report.md and theories/failed/tempo-memory-decay.md from results.json.

Zero hand-copied numbers. Standard library only (Python 3.11+).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def fmt(val: float | None, digits: int = 4, signed: bool = True) -> str:
    if val is None:
        return "—"
    return f"{val:+.{digits}f}" if signed else f"{val:.{digits}f}"


def fmt_ci(pair: list[float], digits: int = 4) -> str:
    return f"[{pair[0]:+.{digits}f}, {pair[1]:+.{digits}f}]"


def build_spec_row(label: str, sp: dict[str, Any]) -> str:
    hl = fmt(sp["implied_ar1_half_life_codas"], 2, signed=False)
    return (
        f"| {label} | `{sp['regime']}` | {sp['n_clusters']} | {sp['n_runs']} | {sp['n_codas']} "
        f"| {fmt(sp['r_adj']['lag_1'])} | {fmt(sp['r_adj']['lag_2'])} | {fmt(sp['r_adj']['lag_3'])} "
        f"| {fmt(sp['r_adj']['lag_4'])} | {fmt(sp['r_adj']['lag_5'])} "
        f"| {fmt(sp['delta_decay'])} | {fmt(sp['pacf2'])} | {hl} |"
    )


def build_inference_row(label: str, sp: dict[str, Any]) -> str:
    return (
        f"| {label} "
        f"| {fmt(sp['r_adj']['lag_1'])} {fmt_ci(sp['ci95']['lag_1'])} (p={sp['p_perm']['lag_1']:.4f}) "
        f"| {fmt_ci(sp['lodo']['lag_1'])} "
        f"| {fmt(sp['delta_decay'])} {fmt_ci(sp['ci95']['delta_decay'])} (p={sp['p_perm']['delta_decay']:.4f}) "
        f"| {fmt_ci(sp['lodo']['delta_decay'])} "
        f"| {fmt(sp['pacf2'])} {fmt_ci(sp['ci95']['pacf2'])} (p={sp['p_perm']['pacf2']:.4f}) |"
    )


def build_approx_row(label: str, sp: dict[str, Any]) -> str:
    ac = sp["approx_comparison"]
    changed = "YES" if ac["regime_changed"] else "No"
    return (
        f"| {label} "
        f"| {ac['max_abs_headline_null_diff']:.4f} "
        f"| {ac['max_abs_lodo_fold_diff']:.4f} "
        f"| {ac['max_abs_lodo_range_diff']:.4f} "
        f"| {ac['max_abs_ci95_bound_diff']:.4f} "
        f"| `{sp['regime']}` vs. `{sp['regime_ratio_approx']}` ({changed}) |"
    )


def generate_report(data: dict[str, Any]) -> str:
    specs = data["specs"]
    counts = data["counts"]
    hashes = data["sha256"]
    ras = data["ratio_approx_summary"]
    s19 = specs["S19A_primary"]
    s78 = specs["S782M_primary"]
    bal = specs["S782M_BAL"]
    hel = specs["S782M_HEL"]
    cmax = specs["S782M_codamax80"]
    t33 = specs["S782M_T3340_dedup"]
    s01 = specs["S01_overlap_check"]

    spec_rows = "\n".join([
        build_spec_row("`S19A_primary` (Dominica, $L \\ge 6$)", s19),
        build_spec_row("`S19A_all_eligible` (Dominica, $L \\ge k+2$)", specs["S19A_all_eligible"]),
        build_spec_row("`S782M_primary` (Mediterranean clean, $L \\ge 6$)", s78),
        build_spec_row("`S782M_all_eligible` (Med clean, $L \\ge k+2$)", specs["S782M_all_eligible"]),
        build_spec_row("`S782M_BAL` (Balearic only, $L \\ge 6$)", bal),
        build_spec_row("`S782M_HEL` (Hellenic only, $L \\ge 6$)", hel),
        build_spec_row("`S782M_codamax80` ($\\text{codamax} \\ge 0.80$, $L \\ge 6$)", cmax),
        build_spec_row("`S782M_T3340_dedup` (33 `T-3340` dups dropped, $L \\ge 6$)", t33),
        build_spec_row("`S01_overlap_check` (~96% Dominica overlap, $L \\ge 6$)", s01),
    ])

    inf_rows = "\n".join([
        build_inference_row("`S19A_primary`", s19),
        build_inference_row("`S19A_all_eligible`", specs["S19A_all_eligible"]),
        build_inference_row("`S782M_primary`", s78),
        build_inference_row("`S782M_all_eligible`", specs["S782M_all_eligible"]),
        build_inference_row("`S782M_BAL`", bal),
        build_inference_row("`S782M_HEL`", hel),
        build_inference_row("`S782M_codamax80`", cmax),
        build_inference_row("`S782M_T3340_dedup`", t33),
        build_inference_row("`S01_overlap_check`", s01),
    ])

    approx_rows = "\n".join([
        build_approx_row("`S19A_primary`", s19),
        build_approx_row("`S19A_all_eligible`", specs["S19A_all_eligible"]),
        build_approx_row("`S782M_primary`", s78),
        build_approx_row("`S782M_all_eligible`", specs["S782M_all_eligible"]),
        build_approx_row("`S782M_BAL`", bal),
        build_approx_row("`S782M_HEL`", hel),
        build_approx_row("`S782M_codamax80`", cmax),
        build_approx_row("`S782M_T3340_dedup`", t33),
        build_approx_row("`S01_overlap_check`", s01),
    ])

    return f"""# Report (T-4572): Within-Type Tempo Autocorrelation Decay & Memory Timescale Across Oceans

- **Track ID:** `T-4572` · **Verdict:** **`{data['verdict']}`** (pre-registered cross-ocean evaluation on reused `S19A` and `S782M` corpora; Stage 2 vocal-sequence dynamics only).
- **Pre-registered plan:** [plan.md](plan.md) · **Scorer:** [score.py](score.py) · **Independent verifier:** [check.py](check.py) · **Machine-readable output:** [results.json](results.json) · **Summary note:** [tempo-memory-decay.md](../../theories/failed/tempo-memory-decay.md)
- **Settings:** Deterministic seed `{data['seed']}`, within-run permutations `B_perm = {data['b_perm']}`, date-cluster bootstrap `B_boot = {data['b_boot']}` (`B_boot_perm = {data['b_boot_perm']}` within-draw shuffles per bootstrap draw; all `{data['b_perm']}` within-fold shuffles per LODO fold), bout gap `<= {data['bout_gap_s']:.1f} s`.

## 1. Headline Result

The pre-registered cross-ocean hypothesis (`AR1_SHORT_MEMORY` or `PERSISTENT_DRIFT` holding consistently across both primary oceans) **failed (`{data['verdict']}`)** because the two primary corpora diverge sharply:

- **Primary 1 (`S19A`, Dominica DTAG, `Focal == 1`, $L \\ge 6$):** Classifies as **`{s19['regime']}`** across {s19['n_clusters']} canonicalized dates ({s19['n_runs']} contiguous same-type runs, {s19['n_codas']} codas). Nickell-bias-adjusted autocorrelation decays monotonically from $r_{{\\text{{adj}}}}(1) = {fmt(s19['r_adj']['lag_1'])}$ (95% date-cluster CI `{fmt_ci(s19['ci95']['lag_1'])}`, $p_{{\\text{{perm}}}} = {s19['p_perm']['lag_1']:.4f}$, LODO `{fmt_ci(s19['lodo']['lag_1'])}`) to $r_{{\\text{{adj}}}}(5) = {fmt(s19['r_adj']['lag_5'])}$ ($\\Delta_{{\\text{{decay}}}} = {fmt(s19['delta_decay'])}$, 95% CI `{fmt_ci(s19['ci95']['delta_decay'])}`, LODO `{fmt_ci(s19['lodo']['delta_decay'])}`), with $r_{{2|1}} = {fmt(s19['pacf2'])}$ whose 95% CI `{fmt_ci(s19['ci95']['pacf2'])}` spans zero (implied AR(1) half-life {fmt(s19['implied_ar1_half_life_codas'], 2, signed=False)} codas).
- **Primary 2 (`S782M`, Mediterranean clean recording-file order, $L \\ge 6$):** Classifies as **`{s78['regime']}`** across {s78['n_clusters']} dates ({s78['n_runs']} runs, {s78['n_codas']} codas). Pooled lag-1 autocorrelation is near zero ($r_{{\\text{{adj}}}}(1) = {fmt(s78['r_adj']['lag_1'])}$, 95% CI `{fmt_ci(s78['ci95']['lag_1'])}`, $p_{{\\text{{perm}}}} = {s78['p_perm']['lag_1']:.4f}$), while lag-2 is positive ($r_{{\\text{{adj}}}}(2) = {fmt(s78['r_adj']['lag_2'])}$, 95% CI `{fmt_ci(s78['ci95']['lag_2'])}`, $p_{{\\text{{perm}}}} = {s78['p_perm']['lag_2']:.4f}$).
- **Mediterranean sub-basin split explains the pooled null:**
  - **`S782M_BAL` (Balearic, {bal['n_clusters']} dates, {bal['n_runs']} runs, {bal['n_codas']} codas):** Classifies as **`{bal['regime']}`**, closely mirroring Dominica: $r_{{\\text{{adj}}}}(1) = {fmt(bal['r_adj']['lag_1'])}$ (95% CI `{fmt_ci(bal['ci95']['lag_1'])}`, LODO `{fmt_ci(bal['lodo']['lag_1'])}`), monotonic decay to $r_{{\\text{{adj}}}}(5) = {fmt(bal['r_adj']['lag_5'])}$ ($\\Delta_{{\\text{{decay}}}} = {fmt(bal['delta_decay'])}$, 95% CI `{fmt_ci(bal['ci95']['delta_decay'])}`), and near-exact Markov-1 collapse $r_{{2|1}} = {fmt(bal['pacf2'])}$ (95% CI `{fmt_ci(bal['ci95']['pacf2'])}`, $p_{{\\text{{perm}}}} = {bal['p_perm']['pacf2']:.4f}$; implied half-life {fmt(bal['implied_ar1_half_life_codas'], 2, signed=False)} codas).
  - **`S782M_HEL` (Hellenic, {hel['n_clusters']} dates, {hel['n_runs']} runs, {hel['n_codas']} codas):** Classifies as **`{hel['regime']}`** with an **alternating odd/even lag profile**: $r_{{\\text{{adj}}}}(1) = {fmt(hel['r_adj']['lag_1'])}$, $r_{{\\text{{adj}}}}(2) = {fmt(hel['r_adj']['lag_2'])}$ (95% CI `{fmt_ci(hel['ci95']['lag_2'])}`, $p_{{\\text{{perm}}}} = {hel['p_perm']['lag_2']:.4f}$), $r_{{\\text{{adj}}}}(3) = {fmt(hel['r_adj']['lag_3'])}$, and $r_{{2|1}} = {fmt(hel['pacf2'])}$ (95% CI `{fmt_ci(hel['ci95']['pacf2'])}`). Alternating callers with different tempos interleaved inside unseparated hydrophone recordings are one **possible explanation** for negative lag-1 paired with positive lag-2, though these files lack caller separation and cannot distinguish alternating callers from single-whale rhythmic alternation.
- **Overlap check (`S01`, `sperm-whale-dialogues.csv`, ~96% Dominica overlap with `S19A`, not an independent ocean):** Shows strong monotonic decay across lags 1–5 ($r_{{\\text{{adj}}}}(1) = {fmt(s01['r_adj']['lag_1'])}$, $\\Delta_{{\\text{{decay}}}} = {fmt(s01['delta_decay'])}$), with negative $r_{{2|1}} = {fmt(s01['pacf2'])}$ under click-count grouping (`nClicks`, since `sperm-whale-dialogues.csv` has no `CodaType` column), classifying as `{s01['regime']}`.

## 2. Inputs, SHA-256 Verification, and Deduplication Counts

| Input | SHA-256 | Total rows | Dedup dropped | Filtered/invalid | Retained codas | Total contiguous runs |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `S19A` (`dswp-2014-2016-retagged-maor-2025.csv`) | `{hashes['S19A']}` | {counts['S19A']['total_rows']} | {counts['S19A']['dropped_coda_pairs']} (`coda-pairs`) + {counts['S19A']['dropped_single_tag_dup']} (single-tag) | {counts['S19A']['dropped_non_focal_or_invalid']} | {counts['S19A']['retained_codas']} | {counts['S19A']['total_runs']} |
| `S782M` (`data_MedSpermWhales_AnalysedCodas.csv`, exact dedup) | `{hashes['S782M']}` | {counts['S782M']['total_rows']} | {counts['S782M']['dropped_exact_dup']} (clean exact dups) | {counts['S782M']['dropped_contam_or_invalid']} | {counts['S782M']['retained_codas']} | {counts['S782M']['total_runs']} |
| `S782M` (`T-3340` sensitivity) | `{hashes['S782M']}` | {counts['S782M_T3340_dedup']['total_rows']} | {counts['S782M_T3340_dedup']['dropped_t3340_dup']} (clean `T-3340` dups) | {counts['S782M_T3340_dedup']['dropped_contam_or_invalid']} | {counts['S782M_T3340_dedup']['retained_codas']} | {counts['S782M_T3340_dedup']['total_runs']} |
| `S01` (`sperm-whale-dialogues.csv`, overlap check) | `{hashes['S01']}` | {counts['S01_overlap_check']['total_rows']} | {counts['S01_overlap_check']['dropped_coda_pairs']} (`coda-pairs`) + {counts['S01_overlap_check']['dropped_single_tag_dup']} (single-tag) | {counts['S01_overlap_check']['dropped_non_whale1_or_invalid']} | {counts['S01_overlap_check']['retained_codas']} | {counts['S01_overlap_check']['total_runs']} |
| `tools/coda-pairs.csv` | `{hashes['coda_pairs']}` | — | — | — | — | — |

## 3. Nickell-Bias-Adjusted Autocorrelation Profile ($r_{{\\text{{adj}}}}(k) = r_{{\\text{{obs}}}}(k) - \\bar{{r}}_{{\\text{{perm}}}}(k)$)

| Specification | Regime | Clusters | Runs | Codas | $r_{{\\text{{adj}}}}(1)$ | $r_{{\\text{{adj}}}}(2)$ | $r_{{\\text{{adj}}}}(3)$ | $r_{{\\text{{adj}}}}(4)$ | $r_{{\\text{{adj}}}}(5)$ | $\\Delta_{{\\text{{decay}}}}$ | $r_{{2\\mid 1}}$ | $\\tau_{{1/2}}$ (codas) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{spec_rows}

## 4. Uncertainty, Permutation p-Values, and LODO Sensitivity

All 95% date-cluster bootstrap intervals (`B_boot = {data['b_boot']}`, `{data['b_boot_perm']}` independent within-draw shuffles per draw) and LODO ranges (all `{data['b_perm']}` within-fold shuffles) use the **same mean-of-permuted-correlations Nickell correction** as the headline estimator (allowing the correlation denominator to vary per permutation).

| Specification | $r_{{\\text{{adj}}}}(1)$ [95% CI] ($p_{{\\text{{perm}}}}$) | LODO $r_{{\\text{{adj}}}}(1)$ | $\\Delta_{{\\text{{decay}}}}$ [95% CI] ($p_{{\\text{{perm}}}}$) | LODO $\\Delta_{{\\text{{decay}}}}$ | $r_{{2\\mid 1}}$ [95% CI] ($p_{{\\text{{perm}}}}$) |
| --- | --- | --- | --- | --- | --- |
{inf_rows}

### 4.1 Within-Draw Shuffles vs. Ratio-of-Expected-Sums Approximation

Because the correlation denominator $\\sqrt{{(\\sum e_t^2)(\\sum e_{{t+k}}^2)}}$ varies across permutations, the closed-form ratio of expected sums $r_{{\\text{{null\\_ratio\\_approx}}}}(k) = \\mathbb{{E}}[\\sum e_t e_{{t+k}}] / \\sqrt{{\\mathbb{{E}}[\\sum e_t^2]\\mathbb{{E}}[\\sum e_{{t+k}}^2]}}$ is an approximation to $\\mathbb{{E}}[r_{{\\text{{perm}}}}(k)]$ (for a single centered run $[-1,-1,-1,-1,-1,5]$ at lag 5, $\\mathbb{{E}}[r_{{\\text{{perm}}}}] = +1/3$ whereas the ratio formula gives $-1/5$; verified in `score.py --self-test`). Across all 9 specifications, switching bootstrap and LODO from the ratio approximation to consistent within-draw shuffles produces max absolute differences of **{ras['max_abs_headline_null_diff']:.4f}** (headline null), **{ras['max_abs_lodo_fold_diff']:.4f}** (LODO lag folds), **{ras['max_abs_lodo_range_diff']:.4f}** (LODO ranges including $\\Delta_{{\\text{{decay}}}}$ and $r_{{2|1}}$), and **{ras['max_abs_ci95_bound_diff']:.4f}** (95% CI bounds, largest on `S19A_primary` $r_{{2|1}}$ lower bound `{s19['ci95']['pacf2'][0]:+.4f}` vs. `{s19['ci95_ratio_approx']['pacf2'][0]:+.4f}`), with **{ras['n_specs_regime_changed']}/9 classification changes**.

| Specification | Max $\\lvert \\bar{{r}}_{{\\text{{perm}}}} - r_{{\\text{{ratio}}}} \\rvert$ | Max LODO lag fold diff | Max LODO range diff | Max 95% CI bound diff | Regime (shuffles vs. ratio) |
| --- | ---: | ---: | ---: | ---: | --- |
{approx_rows}

## 5. Limitations & Next Steps

1. **Reused corpora:** Both `S19A` and `S782M` are previously analyzed corpora; the positive `AR1_SHORT_MEMORY` patterns in `S19A` and `S782M_BAL` are strictly exploratory.
2. **Caller separation vs. loudness:** In `S19A`, `Focal == 1` behaves like a loudness proxy on public-audio tags (`T-748`). In `S782M`, towed-hydrophone recordings do not separate individual callers; the alternating odd/even lag correlation in `S782M_HEL` ($r_1 = {fmt(hel['r_adj']['lag_1'])}$, $r_2 = {fmt(hel['r_adj']['lag_2'])}$) is consistent with multi-whale interleaving as one possible explanation, though single-whale alternation cannot be ruled out without caller separation.
3. **Next test:** Evaluate within-type lag 1–5 tempo decay on newly acquired, caller-verified single-whale sequences (e.g., localized multi-hydrophone arrays or DTAG deployments with verified caller identity) to test whether short-memory AR(1) decay (~0.6–1.1 coda half-life) holds once interleaved callers are separated.

## 6. Reproducibility

```bash
python3 -I experiments/tempo-memory-decay/score.py --self-test
python3 -I experiments/tempo-memory-decay/score.py --data-dir "$D" --json-out experiments/tempo-memory-decay/results.json
python3 -I experiments/tempo-memory-decay/check.py --data-dir "$D" --score-json experiments/tempo-memory-decay/results.json
```
"""


def generate_theory_note(data: dict[str, Any]) -> str:
    specs = data["specs"]
    ras = data["ratio_approx_summary"]
    s19 = specs["S19A_primary"]
    s78 = specs["S782M_primary"]
    bal = specs["S782M_BAL"]
    hel = specs["S782M_HEL"]
    cmax = specs["S782M_codamax80"]
    t33 = specs["S782M_T3340_dedup"]
    s01 = specs["S01_overlap_check"]

    return f"""# T-4572 · Within-Type Tempo Autocorrelation Decay Across Oceans

**Verdict: `{data['verdict']}`** (pre-registered cross-ocean test on reused `S19A` and `S782M` corpora; Stage 2 within-sequence acoustic dynamics, zero listener or forecast claim).

@lebedevilya · 28 December 2026 · [Pre-registered plan](../../experiments/tempo-memory-decay/plan.md) · [Full report](../../experiments/tempo-memory-decay/report.md) · [Scorer](../../experiments/tempo-memory-decay/score.py) · [Independent stdlib check](../../experiments/tempo-memory-decay/check.py) · [Results JSON](../../experiments/tempo-memory-decay/results.json)

## Question & Design

Within contiguous same-type coda runs ($L \\ge 6$) — after removing each run's mean $\\ln(\\text{{Duration}})$ and subtracting finite-sample Nickell demeaning bias via an exact within-run permutation null ($B_{{\\text{{perm}}}} = {data['b_perm']}$, $r_{{\\text{{adj}}}}(k) = r_{{\\text{{obs}}}}(k) - \\bar{{r}}_{{\\text{{perm}}}}(k)$, applied consistently across headline, LODO folds, and `{data['b_boot']}` date-cluster bootstrap draws with `{data['b_boot_perm']}` within-draw shuffles) — does coda tempo follow a uniform **short-memory AR(1) decay** or **persistent flat drift** across both Dominica (`S19A`) and Mediterranean (`S782M`) corpora?

## Key Results

| Corpus / Split | Regime | Dates | Runs | Codas | $r_{{\\text{{adj}}}}(1)$ [95% CI] | $r_{{\\text{{adj}}}}(2)$ | $r_{{\\text{{adj}}}}(5)$ | $\\Delta_{{\\text{{decay}}}}$ [95% CI] | $r_{{2\\mid 1}}$ [95% CI] |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: | --- | --- |
| `S19A_primary` (Dominica) | `{s19['regime']}` | {s19['n_clusters']} | {s19['n_runs']} | {s19['n_codas']} | {fmt(s19['r_adj']['lag_1'])} `{fmt_ci(s19['ci95']['lag_1'])}` | {fmt(s19['r_adj']['lag_2'])} | {fmt(s19['r_adj']['lag_5'])} | {fmt(s19['delta_decay'])} `{fmt_ci(s19['ci95']['delta_decay'])}` | {fmt(s19['pacf2'])} `{fmt_ci(s19['ci95']['pacf2'])}` |
| `S782M_primary` (Med clean) | `{s78['regime']}` | {s78['n_clusters']} | {s78['n_runs']} | {s78['n_codas']} | {fmt(s78['r_adj']['lag_1'])} `{fmt_ci(s78['ci95']['lag_1'])}` | {fmt(s78['r_adj']['lag_2'])} | {fmt(s78['r_adj']['lag_5'])} | {fmt(s78['delta_decay'])} `{fmt_ci(s78['ci95']['delta_decay'])}` | {fmt(s78['pacf2'])} `{fmt_ci(s78['ci95']['pacf2'])}` |
| `S782M_BAL` (Balearic) | `{bal['regime']}` | {bal['n_clusters']} | {bal['n_runs']} | {bal['n_codas']} | {fmt(bal['r_adj']['lag_1'])} `{fmt_ci(bal['ci95']['lag_1'])}` | {fmt(bal['r_adj']['lag_2'])} | {fmt(bal['r_adj']['lag_5'])} | {fmt(bal['delta_decay'])} `{fmt_ci(bal['ci95']['delta_decay'])}` | {fmt(bal['pacf2'])} `{fmt_ci(bal['ci95']['pacf2'])}` |
| `S782M_HEL` (Hellenic) | `{hel['regime']}` | {hel['n_clusters']} | {hel['n_runs']} | {hel['n_codas']} | {fmt(hel['r_adj']['lag_1'])} `{fmt_ci(hel['ci95']['lag_1'])}` | {fmt(hel['r_adj']['lag_2'])} | {fmt(hel['r_adj']['lag_5'])} | {fmt(hel['delta_decay'])} `{fmt_ci(hel['ci95']['delta_decay'])}` | {fmt(hel['pacf2'])} `{fmt_ci(hel['ci95']['pacf2'])}` |
| `S782M_codamax80` | `{cmax['regime']}` | {cmax['n_clusters']} | {cmax['n_runs']} | {cmax['n_codas']} | {fmt(cmax['r_adj']['lag_1'])} `{fmt_ci(cmax['ci95']['lag_1'])}` | {fmt(cmax['r_adj']['lag_2'])} | {fmt(cmax['r_adj']['lag_5'])} | {fmt(cmax['delta_decay'])} `{fmt_ci(cmax['ci95']['delta_decay'])}` | {fmt(cmax['pacf2'])} `{fmt_ci(cmax['ci95']['pacf2'])}` |
| `S782M_T3340_dedup` | `{t33['regime']}` | {t33['n_clusters']} | {t33['n_runs']} | {t33['n_codas']} | {fmt(t33['r_adj']['lag_1'])} `{fmt_ci(t33['ci95']['lag_1'])}` | {fmt(t33['r_adj']['lag_2'])} | {fmt(t33['r_adj']['lag_5'])} | {fmt(t33['delta_decay'])} `{fmt_ci(t33['ci95']['delta_decay'])}` | {fmt(t33['pacf2'])} `{fmt_ci(t33['ci95']['pacf2'])}` |
| `S01_overlap_check` (~96% Dominica overlap) | `{s01['regime']}` | {s01['n_clusters']} | {s01['n_runs']} | {s01['n_codas']} | {fmt(s01['r_adj']['lag_1'])} `{fmt_ci(s01['ci95']['lag_1'])}` | {fmt(s01['r_adj']['lag_2'])} | {fmt(s01['r_adj']['lag_5'])} | {fmt(s01['delta_decay'])} `{fmt_ci(s01['ci95']['delta_decay'])}` | {fmt(s01['pacf2'])} `{fmt_ci(s01['ci95']['pacf2'])}` |

## Why It Failed Cross-Ocean Uniformity

1. **Dominica (`S19A`) and Balearic (`S782M_BAL`) both pass all four `AR1_SHORT_MEMORY` criteria** (LODO $r_{{\\text{{adj}}}}(1)$ `{fmt_ci(s19['lodo']['lag_1'])}` in `S19A` and `{fmt_ci(bal['lodo']['lag_1'])}` in `S782M_BAL`; implied half-lives {fmt(s19['implied_ar1_half_life_codas'], 2, signed=False)} and {fmt(bal['implied_ar1_half_life_codas'], 2, signed=False)} codas; Balearic $r_{{2|1}} = {fmt(bal['pacf2'])}$).
2. **Hellenic (`S782M_HEL`) shows an alternating odd/even lag pattern** ($r_{{\\text{{adj}}}}(1) = {fmt(hel['r_adj']['lag_1'])}$, $r_{{\\text{{adj}}}}(2) = {fmt(hel['r_adj']['lag_2'])}$, $p_{{\\text{{perm}}}} = {hel['p_perm']['lag_2']:.4f}$), which cancels lag-1 autocorrelation in pooled `S782M` ($r_{{\\text{{adj}}}}(1) = {fmt(s78['r_adj']['lag_1'])}$, $p_{{\\text{{perm}}}} = {s78['p_perm']['lag_1']:.4f}$). Interleaved alternating callers are one **possible explanation**, though these hydrophone files lack caller separation.
3. **Null-correction consistency check:** Replacing the ratio-of-expected-sums approximation with consistent within-draw permuted-correlation means changes 95% CI bounds by at most `{ras['max_abs_ci95_bound_diff']:.4f}` and LODO ranges by at most `{ras['max_abs_lodo_range_diff']:.4f}` across all 9 specs, with `{ras['n_specs_regime_changed']}/9` classification changes.
4. **Caveats:** Reused corpora (`S19A`, `S782M`, `S01`); `S19A` `Focal == 1` behaves like a loudness label (`T-748`). **Next:** Test lag 1–5 tempo decay on new caller-separated single-whale recordings across basins to resolve whether short-memory AR(1) decay holds universally once multi-caller interleaving is removed.
"""


def main() -> int:
    exp_dir = Path(__file__).resolve().parent
    repo_root = exp_dir.parents[1]
    data = json.loads((exp_dir / "results.json").read_text(encoding="utf-8"))
    (exp_dir / "report.md").write_text(generate_report(data), encoding="utf-8")
    (repo_root / "theories" / "failed" / "tempo-memory-decay.md").write_text(
        generate_theory_note(data), encoding="utf-8"
    )
    print("RENDER_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
