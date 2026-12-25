"""Programmatically generate theories/current/coda-profile-transfer-cross-ocean.md from results.json.

Standard library only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def f6(v: float | None) -> str:
    return "n/a" if v is None else f"{v:.6f}"


def fpct(v: float | None) -> str:
    return "n/a" if v is None else f"{v:+.1f}%"


def fci(pair: list[float | None]) -> str:
    if pair[0] is None or pair[1] is None:
        return "n/a"
    return f"[{pair[0]:+.6f}, {pair[1]:+.6f}]"


def render(data: dict[str, Any]) -> str:
    s = data["subsets"]
    c80 = s["S782M_CLEAN_CONF80"]
    all_clean = s["S782M_ALL_CLEAN"]
    x_dial = s["S782M_CROSS_DIALECT"]
    s01 = s["S01_ALL"]
    x_clan = s["S01_CROSS_CLAN"]

    plan_sha = data["plan_commit"]
    plan_short = plan_sha[:9]
    s782m_sha = data["inputs"]["S782M_sha256"]
    s01_sha = data["inputs"]["S01_sha256"]
    overall = data["overall_verdict"]

    order = [
        ("S782M_CLEAN_CONF80", "S782M clean, `codamax >= 0.80` (LODO)"),
        ("S782M_ALL_CLEAN", "S782M all `clean` (LODO)"),
        ("S782M_CROSS_DIALECT", "S782M `clean`, `BAL <-> HEL` (LODO + cross-region)"),
        ("S01_ALL", "S01 non-noise `CodaType` (LODO)"),
        ("S01_CROSS_CLAN", "S01 non-noise, `EC1 <-> EC2` (LODO + cross-clan)"),
    ]

    table_rows = []
    for key, desc in order:
        d = s[key]
        m = d["loss_mae_equal_date"]
        g = d["paired_gain"]
        ci = d["date_bootstrap_ci95"]
        pn = d["permutation_null"]
        table_rows.append(
            f"| `{key}` ({desc}) | {d['eligible_cells']} / {d['eligible_dates']} | "
            f"{f6(m['exact_form'])} | {f6(m['count_only'])} | {f6(m['zero'])} | "
            f"{fpct(g['pct_reduction_vs_count'])} / {fpct(g['pct_reduction_vs_zero'])} | "
            f"{fci(ci['count_only_minus_exact'])} | "
            f"{pn['p_null']:.4f} ({pn['exceed_count_vs_count']}/{pn['draws']}; null mean {pn['perm_gain_vs_count_mean']:+.4f}) | "
            f"**{d['verdict']}** |"
        )

    lines = [
        "# Cross-ocean replication and permutation-null audit of within-coda log-ICI profile transfer",
        "",
        f"Overall pre-registered verdict: **`{overall}`** (primary within-catalogue transfer passes in both Mediterranean `S782M` and Caribbean `S01`, while cross-clan transfer `EC1 <-> EC2` in `S01` fails). "
        "This is a pre-registered reanalysis of familiar, previously examined catalogues (`S782M` and `S01`), not an independent biological replication on new recordings and not evidence of caller intent, listener response, or communication rules.",
        "",
        f"Follow-up to [T-2018](coda-profile-transfer.md) · @lebedevilya with Antigravity · 2026-12-25 · "
        f"[plan](../../experiments/coda-profile-transfer-cross-ocean/plan.md), frozen in `{plan_sha}` (`{plan_short}`) · "
        "[scorer](../../experiments/coda-profile-transfer-cross-ocean/score.py) · "
        "[independent check](../../experiments/coda-profile-transfer-cross-ocean/check.py) · "
        "[results](../../experiments/coda-profile-transfer-cross-ocean/results.json) · "
        "[replay](../../experiments/README.md#cross-ocean-within-coda-profile-transfer).",
        "",
        "## Summary across pre-registered subsets",
        "",
        "Using T-2018's exact within-coda log-ICI OLS slope (`b`, invariant to uniform tempo scaling), duplicate ICI collapse within `(date, group, form, nclicks)`, equal-date MAE, 10,000-draw date bootstrap (seed `52052`), and a 199-draw within-`(date, nclicks)` form-label permutation null (seed `52053`):",
        "",
        "| Subset | Cells / Dates | Exact-form MAE | Count-only MAE | Zero MAE | Reduction vs count / zero | 95% date-bootstrap CI (count - exact) | Permutation `p_null` | Verdict |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |",
        *table_rows,
        "",
        "## Key findings",
        "",
        "1. **Primary cross-ocean catalogue transfer holds in both basins.**",
        f"   - **`S782M_CLEAN_CONF80`** ({c80['load_counts']['valid_vectors']} unique vectors from {c80['load_counts']['rows']} rows after excluding {c80['load_counts']['excluded_contam']} contaminated, {c80['load_counts']['excluded_conf80']} with `codamax < 0.80`, {c80['load_counts'].get('bad_intervals', 0)} bad-interval, and {c80['load_counts']['collapsed_repeat']} duplicate vectors): across {c80['eligible_cells']} cells on {c80['eligible_dates']} dates ({c80['eligible_years']} years), `exact_form` equal-date MAE is **{f6(c80['loss_mae_equal_date']['exact_form'])}** vs **{f6(c80['loss_mae_equal_date']['count_only'])}** (`count_only`, {fpct(c80['paired_gain']['pct_reduction_vs_count'])}) and **{f6(c80['loss_mae_equal_date']['zero'])}** (`zero`, {fpct(c80['paired_gain']['pct_reduction_vs_zero'])}). Date-bootstrap 95% CIs are {fci(c80['date_bootstrap_ci95']['count_only_minus_exact'])} vs count-only and {fci(c80['date_bootstrap_ci95']['zero_minus_exact'])} vs zero. Exact-form wins {c80['paired_cell_wins']['vs_count_only']['exact_wins']}/{c80['eligible_cells']} cells vs count-only and {c80['paired_cell_wins']['vs_zero']['exact_wins']}/{c80['eligible_cells']} vs zero, passes all {c80['omissions']['year']['n_omissions']} year and {c80['omissions']['date']['n_omissions']} date omissions (min gain vs count-only {f6(c80['omissions']['year']['min_gain_vs_count'])}), and beats all 199 within-`(date, nclicks)` permutations (`p_null = {c80['permutation_null']['p_null']:.4f}`).",
        f"   - **`S01_ALL`** ({s01['load_counts']['valid_vectors']} unique vectors from {s01['load_counts']['rows']} rows after excluding {s01['load_counts']['excluded_noise']} `-NOISE` rows and {s01['load_counts']['collapsed_repeat']} duplicate vectors, with mixed `dd/mm/yyyy` and `dd-mm-yyyy` dates parsed): across {s01['eligible_cells']} cells on {s01['eligible_dates']} dates ({s01['eligible_years']} years), `exact_form` equal-date MAE is **{f6(s01['loss_mae_equal_date']['exact_form'])}** vs **{f6(s01['loss_mae_equal_date']['count_only'])}** (`count_only`, {fpct(s01['paired_gain']['pct_reduction_vs_count'])}) and **{f6(s01['loss_mae_equal_date']['zero'])}** (`zero`, {fpct(s01['paired_gain']['pct_reduction_vs_zero'])}). Date-bootstrap 95% CIs are {fci(s01['date_bootstrap_ci95']['count_only_minus_exact'])} vs count-only and {fci(s01['date_bootstrap_ci95']['zero_minus_exact'])} vs zero. Exact-form wins {s01['paired_cell_wins']['vs_count_only']['exact_wins']}/{s01['eligible_cells']} cells vs count-only, has sign agreement {s01['sign_agreement']['exact_form']*100:.1f}% vs {s01['sign_agreement']['count_only']*100:.1f}%, passes all {s01['omissions']['year']['n_omissions']} year and {s01['omissions']['date']['n_omissions']} date omissions, and beats all 199 permutations (`p_null = {s01['permutation_null']['p_null']:.4f}`).",
        "",
        "2. **Label-quality audit (`S782M_CLEAN_CONF80` vs `S782M_ALL_CLEAN`).**",
        f"   - Retaining lower-confidence clean rows (`codamax < 0.80`) increases coverage from {c80['eligible_cells']} to {all_clean['eligible_cells']} cells ({c80['eligible_dates']} to {all_clean['eligible_dates']} dates) while slightly degrading `exact_form` MAE from {f6(c80['loss_mae_equal_date']['exact_form'])} to {f6(all_clean['loss_mae_equal_date']['exact_form'])} and reducing the relative gain over `count_only` from {fpct(c80['paired_gain']['pct_reduction_vs_count'])} to {fpct(all_clean['paired_gain']['pct_reduction_vs_count'])}. Both pass all pre-registered criteria (`p_null = {all_clean['permutation_null']['p_null']:.4f}`), and higher model-assignment confidence sharpens within-form profile predictability.",
        "",
        "3. **Cross-region transfer passes in `S782M`, but cross-clan transfer fails in `S01`.**",
        f"   - **`S782M_CROSS_DIALECT` (`BAL <-> HEL`):** Across {x_dial['eligible_cells']} cells on {x_dial['eligible_dates']} dates, predicting Balearic from Hellenic donors (and vice versa, with same-date exclusion) achieves `exact_form` MAE **{f6(x_dial['loss_mae_equal_date']['exact_form'])}** vs **{f6(x_dial['loss_mae_equal_date']['count_only'])}** ({fpct(x_dial['paired_gain']['pct_reduction_vs_count'])}) and **{f6(x_dial['loss_mae_equal_date']['zero'])}** ({fpct(x_dial['paired_gain']['pct_reduction_vs_zero'])}), `p_null = {x_dial['permutation_null']['p_null']:.4f}`. Both directions gain: `BAL` targets ({x_dial['group_breakdown']['BAL']['eligible_cells']} cells, {x_dial['group_breakdown']['BAL']['eligible_dates']} dates) gain {f6(x_dial['group_breakdown']['BAL']['gain_vs_count'])} vs count-only; `HEL` targets ({x_dial['group_breakdown']['HEL']['eligible_cells']} cells, {x_dial['group_breakdown']['HEL']['eligible_dates']} dates) gain {f6(x_dial['group_breakdown']['HEL']['gain_vs_count'])}.",
        f"   - **`S01_CROSS_CLAN` (`EC1 <-> EC2`):** **`FAILED_NULL`**. Across {x_clan['eligible_cells']} cells on {x_clan['eligible_dates']} dates, `exact_form` MAE (**{f6(x_clan['loss_mae_equal_date']['exact_form'])}**) is *worse* than both `count_only` (**{f6(x_clan['loss_mae_equal_date']['count_only'])}**, {fpct(x_clan['paired_gain']['pct_reduction_vs_count'])}) and `zero` (**{f6(x_clan['loss_mae_equal_date']['zero'])}**, {fpct(x_clan['paired_gain']['pct_reduction_vs_zero'])}), with 95% CIs {fci(x_clan['date_bootstrap_ci95']['count_only_minus_exact'])} vs count-only and {fci(x_clan['date_bootstrap_ci95']['zero_minus_exact'])} vs zero, and `p_null = {x_clan['permutation_null']['p_null']:.4f}` ({x_clan['permutation_null']['exceed_count_vs_count']}/{x_clan['permutation_null']['draws']} permutations beat or matched observed). Breakdown shows an asymmetry: predicting `EC1` from `EC2` ({x_clan['group_breakdown']['EC1']['eligible_cells']} cells across {x_clan['group_breakdown']['EC1']['eligible_dates']} dates, drawn from only 6 `EC2` donor dates) loses against both baselines (`gain_vs_count = {x_clan['group_breakdown']['EC1']['gain_vs_count']:+.6f}`, `gain_vs_zero = {x_clan['group_breakdown']['EC1']['gain_vs_zero']:+.6f}`), while predicting `EC2` from `EC1` ({x_clan['group_breakdown']['EC2']['eligible_cells']} cells across {x_clan['group_breakdown']['EC2']['eligible_dates']} dates) beats `count_only` ({x_clan['group_breakdown']['EC2']['gain_vs_count']:+.6f}) but still loses to `zero` ({x_clan['group_breakdown']['EC2']['gain_vs_zero']:+.6f}).",
        "",
        "4. **Why the permutation null matters.**",
        f"   - Under within-`(date, nclicks)` form-label permutation, the mean null `gain_vs_count` is positive in `S782M_CLEAN_CONF80` ({c80['permutation_null']['perm_gain_vs_count_mean']:+.6f}), `S782M_ALL_CLEAN` ({all_clean['permutation_null']['perm_gain_vs_count_mean']:+.6f}), `S782M_CROSS_DIALECT` ({x_dial['permutation_null']['perm_gain_vs_count_mean']:+.6f}), and `S01_ALL` ({s01['permutation_null']['perm_gain_vs_count_mean']:+.6f}) because equal-date averaging over the subset of donor dates where a form appears differs structurally from taking the median across all forms on all donor dates. Even above that positive structural baseline, observed gains in all four passing subsets exceed every single one of 199 permutations (`p_null = 0.0050`), whereas `S01_CROSS_CLAN` falls below its null mean ({x_clan['permutation_null']['perm_gain_vs_count_mean']:+.6f}, `p_null = {x_clan['permutation_null']['p_null']:.4f}`).",
        "",
        "## Limits and next test",
        "",
        "- **Retrospective label circularity remains unresolved.** Both `S782M` (`codatype`, model-based clustering of relative ICIs) and `S01` (`CodaType`, catalogue classification from relative click timing) derive form labels from the same inter-click intervals whose log-slope is scored. Passing the `count_only` baseline and the 199-draw within-`(date, nclicks)` permutation null rules out click-count confounding and date-stratification artifacts, and `codamax >= 0.80` confirms sensitivity to label confidence, but none of these controls makes the form label independent of the interval vector.",
        "- **Cross-clan fragility.** The `S01_CROSS_CLAN` failure shows that shared catalogue names do not automatically transfer timing profiles across clans when donor-clan coverage is sparse (`EC2` has 6 dates) or clan-specific slope realizations differ.",
        "- **Not biological replication or communication.** Both `S782M` and `S01` are previously examined catalogues without independent non-acoustic form labels or listener-outcome measurements. A decisive next test requires new recordings where form assignment is fixed independently of the scored intervals (or tested on caller-grouped longitudinal sequences).",
        "",
        "## Data",
        "",
        f"- Hersh et al. (2026) [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`data_MedSpermWhales_AnalysedCodas.csv`, OSF CC BY-SA 4.0), SHA-256 `{s782m_sha}`.",
        f"- Sharma et al. (2024) [S01](../../SOURCES.md#s01-dominica-dialogues) (`DominicaCodas.csv`, Project CETI / DSWP), SHA-256 `{s01_sha}`.",
        "- No source rows or coordinates are included; only code and aggregate summary JSON are published.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="Render cross-ocean T-2018 report from results.json.")
    ap.add_argument("--results", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    data = json.loads(args.results.read_text(encoding="utf-8"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(data), encoding="utf-8")
    print(f"Rendered {args.out}")


if __name__ == "__main__":
    main()
