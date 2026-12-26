#!/usr/bin/env python3
"""Programmatically render experiments/frequency-precision-law/report.md and
theories/failed/frequency-precision-law.md directly from results.json."""

from __future__ import annotations

import json
import pathlib


def fmt_r(val: float) -> str:
    return f"{val:+.4f}"


def fmt_p(val: float) -> str:
    if val < 0.001:
        return "<0.001"
    return f"{val:.4f}"


def synth_row(label: str, s: dict) -> str:
    oc = s["ocean_means"]
    return (
        f"| {label} | {s['n_cohorts']} | `{fmt_r(s['mean_r_partial'])}` | `{fmt_r(s['median_r_partial'])}` | "
        f"{s['n_positive']} / {s['n_negative']} | {s['n_sig_pos_p05']} / {s['n_sig_neg_p05']} | "
        f"`{fmt_p(s['p_sign_two_sided'])}` | `{fmt_p(s['p_meta_perm_two_sided'])}` | "
        f"`{fmt_r(oc['Pacific'])}` | `{fmt_r(oc['Mediterranean'])}` | `{fmt_r(oc['Caribbean'])}` |"
    )


def build_experiment_report(data: dict) -> str:
    inputs = data["inputs"]
    cross = data["cross_cohort"]
    db_cross = data["date_balanced_cross_cohort"]
    cohorts = data["cohorts"]
    verdicts = data["verdicts"]

    total_raw = sum(v["hygiene"]["total_rows"] for v in inputs.values())
    total_kept = sum(c["n_calls_kept"] for c in cohorts)
    total_elig_types = sum(c["n_types_eligible"] for c in cohorts)
    total_types = sum(c["n_types_total"] for c in cohorts)

    lt = cross["ln_count_vs_tempo_mad"]
    lr = cross["ln_count_vs_rhythm_l2"]
    dt = cross["date_prevalence_vs_tempo_mad"]
    dr = cross["date_prevalence_vs_rhythm_l2"]
    dbt = db_cross["ln_count_vs_tempo_mad"]
    dbr = db_cross["ln_count_vs_rhythm_l2"]

    pos_tempo = [c["cohort_id"] for c in cohorts if c["metrics"]["ln_count_vs_tempo_mad"]["r_partial"] > 0]
    pos_rhythm = [c["cohort_id"] for c in cohorts if c["metrics"]["ln_count_vs_rhythm_l2"]["r_partial"] > 0]
    s782m_dups = inputs["S782M"]["hygiene"].get("drop_near_dup", 0)

    lines: list[str] = []
    lines.append(
        "# Usage Frequency vs. Within-Type Timing Precision Across Three Oceans (`S02`, `S782M`, `S01`): `NULL_OR_MIXED`"
    )
    lines.append("")
    lines.append(
        f"- **Status:** Pre-registered reanalysis of familiar coda catalogues "
        f"([S02](../../SOURCES.md#s02-pacific-codas), "
        f"[S782M](../../SOURCES.md#s782m-mediterranean-dialects), "
        f"[S01](../../SOURCES.md#s01-dominica-dialogues)) — **does not advance the translation progress bar**."
    )
    lines.append(
        f"- **Pre-registered plan:** [plan.md](plan.md) (frozen at commit `{data['plan_commit']}` before any scoring code was written or executed)."
    )
    lines.append("- **Summary note:** [theories/failed/frequency-precision-law.md](../../theories/failed/frequency-precision-law.md).")
    lines.append("- **Owner:** `@lebedevilya` with Antigravity · 2026-12-26.")
    lines.append(
        f"- **Verdict:** **`{verdicts['overall']}`** "
        f"(tempo spread `tempo_mad`: `{verdicts['tempo_mad']}`; "
        f"rhythm-shape spread `rhythm_l2`: `{verdicts['rhythm_l2']}`)."
    )
    lines.append("")
    lines.append("## Scientific Question")
    lines.append("")
    lines.append(
        "Does coda-type usage frequency (`ln_count` primary; `date_prevalence` secondary) "
        "negatively correlate (**motor-practice law**: frequent types produced with tighter precision) "
        "or positively correlate (**phonetic-reduction law**: frequent types produced with broader spread) "
        "with **equal-sample rarefied** (`k = 10`, `R = 200`, seed `20261226`) within-type timing variability — "
        "(a) **tempo spread** (`MAD(ln Duration)`) and "
        "(b) **rhythm-shape spread** (mean pairwise L2 distance of relative ICI vectors) — "
        "after controlling for `nclicks` and mean `ln Duration`, across **11 cohorts in 3 oceans** "
        "(7 Pacific clans in `S02`, 2 Mediterranean regions in `S782M`, 2 Caribbean clans in `S01`)?"
    )
    lines.append("")
    lines.append("## Summary Result (`NULL_OR_MIXED`)")
    lines.append("")
    lines.append(
        f"Across `{total_kept:,}` kept calls (`{total_raw:,}` raw rows) and `{total_elig_types}` eligible "
        f"`(coda_type, nclicks)` units (`n >= 15`, out of `{total_types}` total) spanning all **11/11** cohorts, "
        f"neither a universal motor-practice law nor a universal phonetic-reduction law passed the pre-registered criteria:"
    )
    lines.append("")
    lines.append(
        f"1. **Total call count (`ln_count`, primary predictor)** showed a negative pooled partial correlation "
        f"in both tempo (`mean r_partial = {fmt_r(lt['mean_r_partial'])}`, median `{fmt_r(lt['median_r_partial'])}`, "
        f"`{lt['n_negative']}/{lt['n_cohorts']}` cohorts negative, cross-cohort permutation `p_meta = {fmt_p(lt['p_meta_perm_two_sided'])}`) "
        f"and rhythm shape (`mean r_partial = {fmt_r(lr['mean_r_partial'])}`, median `{fmt_r(lr['median_r_partial'])}`, "
        f"`{lr['n_negative']}/{lr['n_cohorts']}` cohorts negative, `p_meta = {fmt_p(lr['p_meta_perm_two_sided'])}`), "
        f"with negative means in all 3 oceans and under date-balanced rarefaction (`k = 5` dates, 1 call/date: "
        f"tempo `{fmt_r(dbt['mean_r_partial'])}`, `p_meta = {fmt_p(dbt['p_meta_perm_two_sided'])}`; "
        f"rhythm `{fmt_r(dbr['mean_r_partial'])}`, `p_meta = {fmt_p(dbr['p_meta_perm_two_sided'])}`; "
        f"both `{dbt['n_negative']}/{dbt['n_cohorts']}` negative). "
        f"However, **exact two-sided sign consistency failed `< 0.05`** for both outcomes "
        f"(`p_sign = {fmt_p(lt['p_sign_two_sided'])}` for `{lt['n_negative']}/{lt['n_cohorts']}` tempo; "
        f"`p_sign = {fmt_p(lr['p_sign_two_sided'])}` for `{lr['n_negative']}/{lr['n_cohorts']}` rhythm; "
        f"with 11 cohorts, 10/11 is required for exact two-sided `p < 0.05`). "
        f"Well-sampled cohorts were positive or near zero: tempo positive in {', '.join(f'`{c}`' for c in pos_tempo)}; "
        f"rhythm positive in {', '.join(f'`{c}`' for c in pos_rhythm)}."
    )
    lines.append(
        f"2. **Date prevalence (`date_prevalence`, pre-registered secondary predictor) failed completely and reversed sign for tempo:** "
        f"tempo spread shifted to positive (`mean r_partial = {fmt_r(dt['mean_r_partial'])}`, "
        f"`{dt['n_positive']}/{dt['n_cohorts']}` positive, `p_sign = {fmt_p(dt['p_sign_two_sided'])}`, "
        f"`p_meta = {fmt_p(dt['p_meta_perm_two_sided'])}`, positive in all 3 oceans: "
        f"Pacific `{fmt_r(dt['ocean_means']['Pacific'])}`, Mediterranean `{fmt_r(dt['ocean_means']['Mediterranean'])}`, "
        f"Caribbean `{fmt_r(dt['ocean_means']['Caribbean'])}`), and rhythm-shape spread collapsed to null "
        f"(`mean r_partial = {fmt_r(dr['mean_r_partial'])}`, `{dr['n_negative']}/{dr['n_cohorts']}` negative, "
        f"`p_sign = {fmt_p(dr['p_sign_two_sided'])}`, `p_meta = {fmt_p(dr['p_meta_perm_two_sided'])}`)."
    )
    lines.append("")
    lines.append("### Cross-Cohort Synthesis")
    lines.append("")
    lines.append(
        "| Predictor -> Outcome | Cohorts | Mean `r_partial` | Median `r_partial` | Pos / Neg | Sig `p<0.05` (+ / -) | Sign `p` (2-sided) | Meta perm `p` | Pacific | Med. | Carib. |"
    )
    lines.append("| --- | ---: | ---: | ---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: |")
    lines.append(synth_row("**`ln_count` -> `tempo_mad`** (primary)", lt))
    lines.append(synth_row("**`ln_count` -> `rhythm_l2`** (primary)", lr))
    lines.append(synth_row("`date_prevalence` -> `tempo_mad` (secondary)", dt))
    lines.append(synth_row("`date_prevalence` -> `rhythm_l2` (secondary)", dr))
    lines.append(synth_row("Date-balanced `ln_count` -> `tempo_mad` (`k=5` dates)", dbt))
    lines.append(synth_row("Date-balanced `ln_count` -> `rhythm_l2` (`k=5` dates)", dbr))
    lines.append("")

    lines.append("### Per-Cohort Breakdown & Heterogeneity (11 Cohorts Across 3 Oceans)")
    lines.append("")
    lines.append(
        "| Cohort | Ocean | Calls | Dates | Eligible types | `ln_count` tempo `r` (`p`) | `ln_count` rhythm `r` (`p`) | `date_prev` tempo `r` (`p`) | `date_prev` rhythm `r` (`p`) | Date-bal. tempo / rhythm `r` |"
    )
    lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for c in cohorts:
        m = c["metrics"]
        db = c["date_balanced_metrics"]
        lines.append(
            f"| `{c['cohort_id']}` | {c['ocean']} | {c['n_calls_kept']:,} | {c['n_dates_kept']} | "
            f"{c['n_types_eligible']} / {c['n_types_total']} | "
            f"`{fmt_r(m['ln_count_vs_tempo_mad']['r_partial'])}` (`{fmt_p(m['ln_count_vs_tempo_mad']['p_perm'])}`) | "
            f"`{fmt_r(m['ln_count_vs_rhythm_l2']['r_partial'])}` (`{fmt_p(m['ln_count_vs_rhythm_l2']['p_perm'])}`) | "
            f"`{fmt_r(m['date_prevalence_vs_tempo_mad']['r_partial'])}` (`{fmt_p(m['date_prevalence_vs_tempo_mad']['p_perm'])}`) | "
            f"`{fmt_r(m['date_prevalence_vs_rhythm_l2']['r_partial'])}` (`{fmt_p(m['date_prevalence_vs_rhythm_l2']['p_perm'])}`) | "
            f"`{fmt_r(db['ln_count_vs_tempo_mad']['r_partial'])}` / `{fmt_r(db['ln_count_vs_rhythm_l2']['r_partial'])}` ({c['n_types_date_balanced']} types) |"
        )
    lines.append("")

    lines.append("## Input Hygiene & Exclusions")
    lines.append("")
    lines.append(
        f"The pre-registered `<= 2 ms` within-`(date, cohort, nclicks)` deduplication step automatically removes "
        f"exact and near-duplicate rows across all three catalogues (including the `{s782m_dups}` dropped near/exact-duplicate "
        f"rows in `S782M`, which subsumes the 19 known exact-duplicate Balearic rows)."
    )
    lines.append("")
    lines.append("| Source | File | SHA-256 (prefix) | Raw rows | Dropped (cohort/contam) | Dropped (type/noise) | Dropped (date/ICI) | Dropped (`<=2ms` dup) | Kept calls |")
    lines.append("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for sid in ("S02", "S782M", "S01"):
        inf = inputs[sid]
        h = inf["hygiene"]
        d_coh = h.get("drop_bad_cohort", 0) + h.get("drop_contam", 0)
        d_typ = h.get("drop_bad_type", 0)
        d_di = h.get("drop_bad_date", 0) + h.get("drop_bad_ici", 0) + h.get("drop_lt3_clicks", 0) + h.get("drop_bad_nclicks", 0)
        d_dup = h.get("drop_near_dup", 0)
        lines.append(
            f"| `{sid}` | `{inf['filename']}` | `{inf['sha256'][:12]}...` | {h['total_rows']:,} | "
            f"{d_coh:,} | {d_typ:,} | {d_di:,} | {d_dup:,} | {h['kept_rows']:,} |"
        )
    lines.append("")

    lines.append("## Honest Limitations, Competing Explanations & Caveats")
    lines.append("")
    lines.append(
        f"1. **Divergence between total count (`ln_count`) and cross-day prevalence (`date_prevalence`):** "
        f"Types observed across many dates accumulate cross-day, cross-unit, and contextual tempo variation "
        f"(pushing `date_prevalence` vs. `tempo_mad` slightly positive in all 3 oceans, `mean r_partial = {fmt_r(dt['mean_r_partial'])}`), "
        f"whereas types with high total call count (`ln_count`) show tighter rarefied rhythm and tempo scatter "
        f"even under date-balanced rarefaction (`k = 5` dates: `{fmt_r(dbt['mean_r_partial'])}` tempo, `{fmt_r(dbr['mean_r_partial'])}` rhythm)."
    )
    lines.append(
        "2. **Coda-type clustering circularity caveat (strongest competing explanation):** "
        "Coda-type labels in `S02`, `S782M`, and `S01` are outputs of ICI clustering/classification pipelines. "
        "High-count canonical archetypes sit at dense cluster cores, while rare types (`n = 15–30`) can act as "
        "residual or stray bins that inflate rare-type spread without reflecting biological motor practice. "
        "Because `ln_count` is directly tied to cluster size, catalogue-defined types cannot separate motor practice "
        "from clustering geometry."
    )
    by_cid = {c["cohort_id"]: c for c in cohorts}
    ec1_t = by_cid["S01:EC1"]["metrics"]["ln_count_vs_tempo_mad"]["r_partial"]
    bal_t = by_cid["S782M:BAL"]["metrics"]["ln_count_vs_tempo_mad"]["r_partial"]
    bal_r = by_cid["S782M:BAL"]["metrics"]["ln_count_vs_rhythm_l2"]["r_partial"]
    lines.append(
        f"3. **Substantial per-ocean and per-clan heterogeneity:** "
        f"Even within `ln_count`, individual cohorts diverge sharply — `S01:EC1` (`{fmt_r(ec1_t)}` tempo) and `S782M:BAL` "
        f"(`{fmt_r(bal_t)}` tempo, `{fmt_r(bal_r)}` rhythm) trend positive, while `S02:PALI`, `S02:PO`, `S02:REG`, `S02:SI`, and `S782M:HEL` "
        f"drive the negative pooled average. A single universal cross-ocean law does not describe all cohorts."
    )
    lines.append(
        "4. **Reanalysis of familiar catalogues:** This study reanalyzes existing catalogues (`S02`, `S782M`, `S01`) "
        "and therefore does not provide independent biological replication or advance the translation progress bar."
    )
    lines.append(
        "5. **Next step:** Test cluster-free local acoustic-neighbourhood density (e.g., k-NN dispersion in relative-ICI "
        "space without discrete coda-type labels) and individual-caller longitudinal recordings to separate "
        "clustering-boundary artifacts from genuine within-caller motor precision."
    )
    lines.append("")
    lines.append("## Reproduce & Verify")
    lines.append("")
    lines.append("Python 3.11+, standard library only. Place the three pinned CSV files outside git under `$INPUTS_DIR` (or `~/whales2human-inputs`).")
    lines.append("")
    lines.append("```sh")
    lines.append("python3 -I experiments/frequency-precision-law/score.py \\")
    lines.append("  --s02 \"$INPUTS_DIR/S02/pacific_coda_data.csv\" \\")
    lines.append("  --s782m \"$INPUTS_DIR/S782M/data_MedSpermWhales_AnalysedCodas.csv\" \\")
    lines.append("  --s01 \"$INPUTS_DIR/S01/DominicaCodas.csv\" \\")
    lines.append("  --out experiments/frequency-precision-law/results.json")
    lines.append("")
    lines.append("python3 -I experiments/frequency-precision-law/check.py \\")
    lines.append("  --s02 \"$INPUTS_DIR/S02/pacific_coda_data.csv\" \\")
    lines.append("  --s782m \"$INPUTS_DIR/S782M/data_MedSpermWhales_AnalysedCodas.csv\" \\")
    lines.append("  --s01 \"$INPUTS_DIR/S01/DominicaCodas.csv\" \\")
    lines.append("  --results experiments/frequency-precision-law/results.json")
    lines.append("```")
    lines.append("")
    lines.append(
        "Expected verifier output: `CHECK PASS` (independent Gram-Schmidt verifier with zero imports from `score.py`). "
        "Regenerate this report and the concise theory note from [results.json](results.json) with "
        "`python3 -I experiments/frequency-precision-law/render_report.py`."
    )
    lines.append("")
    return "\n".join(lines)


def build_theory_note(data: dict) -> str:
    inputs = data["inputs"]
    cross = data["cross_cohort"]
    db_cross = data["date_balanced_cross_cohort"]
    cohorts = data["cohorts"]
    verdicts = data["verdicts"]

    total_raw = sum(v["hygiene"]["total_rows"] for v in inputs.values())
    total_kept = sum(c["n_calls_kept"] for c in cohorts)
    total_elig_types = sum(c["n_types_eligible"] for c in cohorts)

    lt = cross["ln_count_vs_tempo_mad"]
    lr = cross["ln_count_vs_rhythm_l2"]
    dt = cross["date_prevalence_vs_tempo_mad"]
    dr = cross["date_prevalence_vs_rhythm_l2"]
    dbt = db_cross["ln_count_vs_tempo_mad"]
    dbr = db_cross["ln_count_vs_rhythm_l2"]

    lines: list[str] = []
    lines.append(
        "# Usage frequency vs. within-type timing precision across three oceans (`S02`, `S782M`, `S01`): `NULL_OR_MIXED`"
    )
    lines.append("")
    lines.append(
        f"- **Status:** Pre-registered reanalysis of familiar coda catalogues "
        f"([S02](../../SOURCES.md#s02-pacific-codas), "
        f"[S782M](../../SOURCES.md#s782m-mediterranean-dialects), "
        f"[S01](../../SOURCES.md#s01-dominica-dialogues)) — **does not advance the translation progress bar**."
    )
    lines.append(
        f"- **Plan & full report:** [plan.md](../../experiments/frequency-precision-law/plan.md) "
        f"(frozen at `{data['plan_commit']}`) · "
        f"[report.md](../../experiments/frequency-precision-law/report.md) · "
        f"[results.json](../../experiments/frequency-precision-law/results.json)."
    )
    lines.append("- **Owner:** `@lebedevilya` with Antigravity · 2026-12-26.")
    lines.append(
        f"- **Verdict:** **`{verdicts['overall']}`** "
        f"(tempo `tempo_mad`: `{verdicts['tempo_mad']}`; rhythm `rhythm_l2`: `{verdicts['rhythm_l2']}`)."
    )
    lines.append("")
    lines.append("## Concise Summary")
    lines.append("")
    lines.append(
        f"Across `{total_kept:,}` kept calls (`{total_raw:,}` raw rows) and `{total_elig_types}` eligible "
        f"`(coda_type, nclicks)` units (`n >= 15`) in **11/11** cohorts across 3 oceans (7 Pacific clans in `S02`, "
        f"2 Mediterranean regions in `S782M`, 2 Caribbean clans in `S01`), equal-sample rarefied timing precision "
        f"(`k = 10`, `R = 200`, controlling for `nclicks` and `mean_ln_dur`) **failed** the pre-registered criteria "
        f"for both a universal motor-practice law and a universal phonetic-reduction law:"
    )
    lines.append("")
    lines.append(
        "| Predictor -> Outcome | Cohorts | Mean `r_partial` | Median `r_partial` | Pos / Neg | Sig `p<0.05` (+ / -) | Sign `p` (2-sided) | Meta perm `p` | Pacific | Med. | Carib. |"
    )
    lines.append("| --- | ---: | ---: | ---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: |")
    lines.append(synth_row("**`ln_count` -> `tempo_mad`** (primary)", lt))
    lines.append(synth_row("**`ln_count` -> `rhythm_l2`** (primary)", lr))
    lines.append(synth_row("`date_prevalence` -> `tempo_mad` (secondary)", dt))
    lines.append(synth_row("`date_prevalence` -> `rhythm_l2` (secondary)", dr))
    lines.append(synth_row("Date-balanced `ln_count` -> `tempo_mad` (`k=5` dates)", dbt))
    lines.append(synth_row("Date-balanced `ln_count` -> `rhythm_l2` (`k=5` dates)", dbr))
    lines.append("")
    lines.append("## Why It Failed & Key Caveats")
    lines.append("")
    lines.append(
        f"- **Sign consistency failed `< 0.05`:** `ln_count` was negative on average (`{fmt_r(lt['mean_r_partial'])}` tempo, "
        f"`p_meta = {fmt_p(lt['p_meta_perm_two_sided'])}`; `{fmt_r(lr['mean_r_partial'])}` rhythm, "
        f"`p_meta = {fmt_p(lr['p_meta_perm_two_sided'])}`), but only `{lt['n_negative']}/{lt['n_cohorts']}` cohorts were negative "
        f"for tempo (`p_sign = {fmt_p(lt['p_sign_two_sided'])}`) and `{lr['n_negative']}/{lr['n_cohorts']}` for rhythm "
        f"(`p_sign = {fmt_p(lr['p_sign_two_sided'])}`), with `S01:EC1` and `S782M:BAL` trending positive."
    )
    lines.append(
        f"- **Secondary predictor reversed / collapsed:** `date_prevalence` shifted slightly positive for tempo in all 3 oceans "
        f"(`{fmt_r(dt['mean_r_partial'])}`, `p_meta = {fmt_p(dt['p_meta_perm_two_sided'])}`) and null for rhythm "
        f"(`{fmt_r(dr['mean_r_partial'])}`, `p_meta = {fmt_p(dr['p_meta_perm_two_sided'])}`)."
    )
    lines.append(
        "- **Clustering circularity caveat:** Even the negative `ln_count` signal cannot distinguish biological motor practice "
        "from ICI-clustering geometry (dense high-count canonical clusters vs. broad rare residual bins). "
        "See the [full report](../../experiments/frequency-precision-law/report.md) for per-cohort tables, hygiene counts, and replay instructions."
    )
    lines.append(
        "- **Next:** Test cluster-free local k-NN acoustic dispersion in relative-ICI space and individual-caller longitudinal tracks."
    )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    root = pathlib.Path(__file__).resolve().parents[2]
    res_path = root / "experiments/frequency-precision-law/results.json"
    data = json.loads(res_path.read_text(encoding="utf-8"))

    report_path = root / "experiments/frequency-precision-law/report.md"
    theory_path = root / "theories/failed/frequency-precision-law.md"

    report_path.write_text(build_experiment_report(data), encoding="utf-8")
    theory_path.write_text(build_theory_note(data), encoding="utf-8")
    print(f"Wrote {report_path}")
    print(f"Wrote {theory_path}")


if __name__ == "__main__":
    main()
