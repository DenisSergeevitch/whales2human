#!/usr/bin/env python3
"""Programmatically render experiments/frequency-precision-law/report.md and
theories/failed/frequency-precision-law.md directly from results.json (planned
analyses), added.json (analyses added after scoring) and knn_sim.json (check of
the next step on made-up calls)."""

from __future__ import annotations

import json
import math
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


def names(cids: list[str]) -> str:
    return ", ".join(f"`{c}`" for c in cids)


def positive(cohorts: list[dict], key: str) -> list[str]:
    return [c["cohort_id"] for c in cohorts if c["metrics"][key]["r_partial"] > 0]


def span(values: list[float], fmt: str = "{:+.2f}") -> str:
    lo, hi = (fmt.format(v) if fmt.format(v)[1:] != "0.00" else "0.00" for v in (min(values), max(values)))
    return lo if lo == hi else f"{lo} to {hi}"


def sim_lines(sim: dict) -> list[str]:
    """One row for each measure over all spreads of the made-up calls."""
    lines = [
        "| Measure | Needs type labels | Same true spread: mean r | False alarms in 100 sets | Common types truly looser: mean r | Sets that see it | Works |",
        "| --- | --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for name, works in sim["works"].items():
        equal = [r["equal"][name] for r in sim["results"].values()]
        looser = [r["looser"][name] for r in sim["results"].values()]
        label = f"Distance to the k-th nearest call, {name}" if name.startswith("k = ") else name[0].upper() + name[1:]
        lines.append(
            f"| {label} | {'yes' if 'type' in name else 'no'} | {span([r['mean_r'] for r in equal])} | "
            f"{span([r['negative_p05'] + r['positive_p05'] for r in equal], '{}')} | {span([r['mean_r'] for r in looser])} | "
            f"{span([r['positive_p05'] for r in looser], '{}')} | {'yes' if works else 'no'} |"
        )
    return lines


def sign_p(n_neg: int, n: int) -> float:
    k = min(n_neg, n - n_neg)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) * 0.5**n)


def why_not(data: dict) -> str:
    """The conditions of the plan that failed, under both readings of the sign condition."""
    lt = data["cross_cohort"]["ln_count_vs_tempo_mad"]
    lr = data["cross_cohort"]["ln_count_vs_rhythm_l2"]
    dt = data["cross_cohort"]["date_prevalence_vs_tempo_mad"]
    dr = data["cross_cohort"]["date_prevalence_vs_rhythm_l2"]
    return (
        f"The plan asks for `p_sign < 0.05` and adds \"at least 9/11 negative\". These two do not agree: "
        f"9/11 gives `p_sign = {fmt_p(sign_p(9, 11))}`, and only 10/11 gives less than 0.05 (`{fmt_p(sign_p(10, 11))}`). "
        f"**Read as `p_sign < 0.05`,** both outcomes fail the sign condition: tempo has {lt['n_negative']}/11 "
        f"(`{fmt_p(lt['p_sign_two_sided'])}`), rhythm {lr['n_negative']}/11 (`{fmt_p(lr['p_sign_two_sided'])}`). "
        f"**Read as 9/11,** tempo passes every condition on `ln_count` and fails only because of `date_prevalence`, "
        f"which had to be negative with `p_meta < 0.05` and is `{fmt_r(dt['mean_r_partial'])}` "
        f"(`p_meta = {fmt_p(dt['p_meta_perm_two_sided'])}`). Rhythm fails under both readings: it has only {lr['n_negative']}/11, "
        f"and `date_prevalence` is negative but not below 0.05 (`{fmt_r(dr['mean_r_partial'])}`, "
        f"`p_meta = {fmt_p(dr['p_meta_perm_two_sided'])}`). The verdict is `NULL_OR_MIXED` under both readings."
    )


def unadjusted_lines(cohorts: list[dict]) -> list[str]:
    keys = [f"{p}_vs_{o}" for p in ("ln_count", "date_prevalence") for o in ("tempo_mad", "rhythm_l2")]
    lines = [
        "| Cohort | `ln_count` tempo | `ln_count` rhythm | `date_prev` tempo | `date_prev` rhythm |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for c in cohorts:
        cells = [f"`{fmt_r(c['metrics'][k]['r_pearson'])}` / `{fmt_r(c['metrics'][k]['rho_spearman'])}`" for k in keys]
        lines.append(f"| `{c['cohort_id']}` | " + " | ".join(cells) + " |")
    for label, f in (("Mean", "mean"), ("Negative cohorts (sign `p`)", "neg")):
        cells = []
        for k in keys:
            part = []
            for field in ("r_pearson", "rho_spearman"):
                vals = [c["metrics"][k][field] for c in cohorts]
                n_neg = sum(v < 0 for v in vals)
                part.append(
                    f"`{fmt_r(sum(vals) / len(vals))}`" if f == "mean" else f"{n_neg}/{len(vals)} (`{fmt_p(sign_p(n_neg, len(vals)))}`)"
                )
            cells.append(" / ".join(part))
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    return lines


def build_experiment_report(data: dict, added: dict, sim: dict) -> str:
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

    pos_tempo = positive(cohorts, "ln_count_vs_tempo_mad")
    pos_rhythm = positive(cohorts, "ln_count_vs_rhythm_l2")
    s782m_dups = inputs["S782M"]["hygiene"].get("drop_near_dup", 0)

    lines: list[str] = []
    lines.append(
        "# T-3550 · Usage Frequency vs. Within-Type Timing Precision Across Three Oceans (`S02`, `S782M`, `S01`): `NULL_OR_MIXED`"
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
    lines.append("- **Owner:** `@lebedevilya` with Antigravity, corrected with an AI agent · 2026-12-26, corrected 2026-12-27.")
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
        f"Tempo is positive in {names(pos_tempo)}. Rhythm is positive in {names(pos_rhythm)}."
    )
    lines.append(
        f"2. **`date_prevalence` (secondary predictor) shows no detectable association:** "
        f"tempo `{fmt_r(dt['mean_r_partial'])}` (`{dt['n_positive']}/{dt['n_cohorts']}` cohorts positive, "
        f"`p_sign = {fmt_p(dt['p_sign_two_sided'])}`, `p_meta = {fmt_p(dt['p_meta_perm_two_sided'])}`), "
        f"rhythm `{fmt_r(dr['mean_r_partial'])}` (`{dr['n_negative']}/{dr['n_cohorts']}` negative, "
        f"`p_sign = {fmt_p(dr['p_sign_two_sided'])}`, `p_meta = {fmt_p(dr['p_meta_perm_two_sided'])}`)."
    )
    lines.append(f"3. **Why the plan's rule is not met:** {why_not(data)}")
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

    ps = added["plan_seed"]
    loo = added["leave_one_cohort_out"]
    co = added["coarse_timing"]
    wc = added["without_coarse_timing"]
    sh = added["shared_pacific_types"]
    by_id = {c["cohort_id"]: c for c in cohorts}

    lines.append("### Correlations Without the Covariates")
    lines.append("")
    lines.append(
        "The plan promised these. They were in [results.json](results.json) from the start but missing on this page until 2026-12-27. "
        "Each cell is Pearson `r` / Spearman `rho`, without control for `nclicks` and `mean_ln_dur`."
    )
    lines.append("")
    lines.extend(unadjusted_lines(cohorts))
    lines.append("")
    flips = [
        c for c in cohorts
        if c["metrics"]["ln_count_vs_tempo_mad"]["r_partial"] * c["metrics"]["ln_count_vs_tempo_mad"]["r_pearson"] < 0
    ]
    n_raw_neg = sum(c["metrics"]["ln_count_vs_rhythm_l2"]["r_pearson"] < 0 for c in cohorts)
    lines.append(
        f"**The result depends on the covariates.** With Pearson `r`, `ln_count` and rhythm are negative in {n_raw_neg}/11 cohorts "
        f"(sign `p = {fmt_p(sign_p(n_raw_neg, 11))}`), against {lr['n_negative']}/11 after adjustment. For tempo the sign changes in "
        + ", ".join(
            f"`{c['cohort_id']}` (`{fmt_r(c['metrics']['ln_count_vs_tempo_mad']['r_pearson'])}` to "
            f"`{fmt_r(c['metrics']['ln_count_vs_tempo_mad']['r_partial'])}`)"
            for c in flips
        )
        + ". The plan fixed the adjusted values as the test, so the verdict uses those."
    )
    lines.append("")

    lines.append("## Corrections and Departures From the Plan (2026-12-27)")
    lines.append("")
    lines.append("The plan stays as frozen. These points came from the review of [#3550](https://github.com/DenisSergeevitch/whales2human/pull/3550).")
    lines.append("")
    lines.append(
        "1. **Sign condition.** \"At least 9/11\" and `p_sign < 0.05` in the plan do not agree. Point 3 of the summary gives both readings. "
        "The first version gave the sign test and `date_prevalence` as the reasons, but did not mention the 9/11 reading."
    )
    lines.append(
        "2. **Seeds of the shuffles.** The plan fixes `random.Random(20261226)` for every cohort. The program used `20261226` plus the place "
        "of the cohort in the table (0 to 10), and `20261226 + 100` plus that place for the date-balanced check. "
        "Both sets are below. No condition of the plan changes."
    )
    lines.append("")
    lines.append("   | Predictor -> Outcome | `p_meta`, published seeds | `p_meta`, seed of the plan |")
    lines.append("   | --- | ---: | ---: |")
    for key, s in cross.items():
        lines.append(
            f"   | `{key.replace('_vs_', '` -> `')}` | `{fmt_p(s['p_meta_perm_two_sided'])}` | `{fmt_p(ps[key]['p_meta_perm_two_sided'])}` |"
        )
    for key, x in db_cross.items():
        lines.append(
            f"   | Date-balanced `{key.replace('_vs_', '` -> `')}` | `{fmt_p(x['p_meta_perm_two_sided'])}` | "
            f"`{fmt_p(added['plan_seed_date_balanced'][key]['p_meta_perm_two_sided'])}` |"
        )
    lines.append("")
    reg = by_id["S02:REG"]
    lines.append(
        f"3. **Deleted sentence.** The first version said that well-sampled cohorts were positive or near zero. This is false: `S02:REG` has the most calls "
        f"({reg['n_calls_kept']:,}) and gives `{fmt_r(reg['metrics']['ln_count_vs_tempo_mad']['r_partial'])}` for tempo and "
        f"`{fmt_r(reg['metrics']['ln_count_vs_rhythm_l2']['r_partial'])}` for rhythm."
    )
    lines.append(
        "4. **`date_prevalence`.** The first version said that it \"failed completely and reversed sign\" for tempo. "
        "The value is small and not separable from zero, so we now say that no association was detected."
    )
    lines.append("")

    lines.append("## Added After Scoring")
    lines.append("")
    lines.append("None of this was in the plan. The numbers are in [added.json](added.json). They do not change the verdict.")
    lines.append("")
    lines.append("### One Cohort Left Out")
    lines.append("")
    lines.append("| Left out | Tempo mean `r_partial` | Negative | `p_meta` | Rhythm mean `r_partial` | Negative | `p_meta` |")
    lines.append("| --- | ---: | :---: | ---: | ---: | :---: | ---: |")
    for cid, v in loo.items():
        cells = [
            f"`{fmt_r(x['mean_r_partial'])}` | {x['n_negative']}/{x['n_cohorts']} | `{fmt_p(x['p_meta_perm_two_sided'])}`"
            for x in (v["ln_count_vs_tempo_mad"], v["ln_count_vs_rhythm_l2"])
        ]
        lines.append(f"| `{cid}` | " + " | ".join(cells) + " |")
    lines.append("")
    po = loo["S02:PO"]["ln_count_vs_tempo_mad"]
    fp = loo["S02:FP"]["date_prevalence_vs_rhythm_l2"]
    lines.append(
        f"The tempo result leans on one clan: without `S02:PO` the mean goes from `{fmt_r(lt['mean_r_partial'])}` to "
        f"`{fmt_r(po['mean_r_partial'])}` and `p_meta` from `{fmt_p(lt['p_meta_perm_two_sided'])}` to `{fmt_p(po['p_meta_perm_two_sided'])}`. "
        f"The rhythm result does not depend on one cohort. Without `S02:FP`, `date_prevalence` and rhythm reach "
        f"`{fmt_r(fp['mean_r_partial'])}` (`p_meta = {fmt_p(fp['p_meta_perm_two_sided'])}`). "
        f"With `p_sign < 0.05` as the sign condition, the verdict is `NULL_OR_MIXED` in all {len(loo)} cases."
    )
    lines.append("")
    ti = added["t_interval_95"]
    lines.append("### Interval for the Pooled Means")
    lines.append("")
    lines.append(
        "A 95% t interval over the 11 cohort values gives "
        + " and ".join(
            f"`{fmt_r(ti[k][0])}` to `{fmt_r(ti[k][1])}` for {name}"
            for k, name in (("ln_count_vs_tempo_mad", "tempo"), ("ln_count_vs_rhythm_l2", "rhythm"))
        )
        + " (`ln_count`). These intervals are too narrow: they count the cohorts as 11 independent groups, and they are not (limit 5 below)."
    )
    lines.append("")
    lines.append("### Pacific Recordings With Coarse Timing")
    lines.append("")
    n_win = co["n_kept"] + co["n_near_equal_dropped"]
    n_oth = inputs["S02"]["hygiene"]["kept_rows"] + inputs["S02"]["hygiene"]["drop_near_dup"] - n_win
    d_oth = co["n_near_equal_dropped_all_s02"] - co["n_near_equal_dropped"]
    lines.append(
        f"Most `S02` calls of June 1992 to April 1993 ({co['n_dates']} dates) are timed in steps of about 12.5 ms, written to 5 ms "
        f"(noted in [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399)): {co['share_gaps_on_steps']:.0%} of their gaps are on these steps, "
        f"against {co['share_gaps_on_steps_other_dates']:.0%} on other dates. A gap counts as on a step when it is within 0.05 ms of a multiple of 12.5 ms, or of such a multiple plus 2.5 ms "
        f"(137.5 ms is written as 140). #3399 lists 21 of the {co['n_dates']} dates. The other is "
        + ", ".join(f"{d} ({v['calls']} calls, {v['share_gaps_on_steps']:.0%} of gaps on a step)" for d, v in co["finely_timed_dates"].items())
        + f": it is finely timed, but we left out the whole period. Such steps make different calls look equal. The 2 ms rule dropped "
        f"{co['n_near_equal_dropped']:,} of {n_win:,} calls there ({co['n_near_equal_dropped'] / n_win:.0%}), and {d_oth:,} of {n_oth:,} "
        f"on other dates ({d_oth / n_oth:.1%}). The steps can also change the measured spread."
    )
    lines.append("")
    lines.append(f"Without these months, five Pacific clans change ({names(list(wc['changed_cohorts']))}). All 11 cohorts stay eligible:")
    lines.append("")
    lines.append("| Predictor -> Outcome | Mean `r_partial`, all dates | Mean `r_partial`, without | Negative, without | `p_meta`, without |")
    lines.append("| --- | ---: | ---: | :---: | ---: |")
    for key, s in cross.items():
        w = wc[key]
        lines.append(
            f"| `{key.replace('_vs_', '` -> `')}` | `{fmt_r(s['mean_r_partial'])}` | `{fmt_r(w['mean_r_partial'])}` | "
            f"{w['n_negative']}/{w['n_cohorts']} | `{fmt_p(w['p_meta_perm_two_sided'])}` |"
        )
    lines.append("")
    lines.append(
        "So the coarse timing does not create the negative `ln_count` result. `date_prevalence` still shows no detectable association, "
        "so the verdict is `NULL_OR_MIXED` under both readings of the sign condition."
    )
    lines.append("")

    lines.append("## Input Hygiene & Exclusions")
    lines.append("")
    lines.append(
        f"The planned `<= 2 ms` step drops a row when all its gaps are within 2 ms of an earlier row of the same date, cohort and click count. "
        f"These are near-equal rows, not proven copies. In `S02`, {co['n_near_equal_dropped']:,} of the {co['n_near_equal_dropped_all_s02']:,} "
        f"dropped rows are from the months with coarse timing (see above). The `{s782m_dups}` near-equal rows dropped in `S782M` "
        f"include 17 exact copies of Balearic rows (corrected: the first version said 19, which also counts 2 rows that the clean filter had already removed)."
    )
    lines.append("")
    lines.append("| Source | File | SHA-256 (prefix) | Raw rows | Dropped (cohort/contam) | Dropped (type/noise) | Dropped (date/ICI) | Dropped (`<=2ms` near-equal) | Kept calls |")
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
        f"1. **`ln_count` and `date_prevalence` do not agree:** we do not know why. One guess is that types heard on many dates "
        f"mix more days, groups and situations, which widens their tempo. We did not test this, and `date_prevalence` itself shows no "
        f"detectable association (tempo `{fmt_r(dt['mean_r_partial'])}`, `p_meta = {fmt_p(dt['p_meta_perm_two_sided'])}`)."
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
        f"(`{fmt_r(bal_t)}` tempo, `{fmt_r(bal_r)}` rhythm) trend positive, while `S01:EC2`, `S02:PALI`, `S02:PO`, `S02:REG`, `S02:SI`, and `S782M:HEL` "
        f"drive the negative pooled average. A single universal cross-ocean law does not describe all cohorts."
    )
    lines.append(
        "4. **Reanalysis of familiar catalogues:** This study reanalyzes existing catalogues (`S02`, `S782M`, `S01`) "
        "and therefore does not provide independent biological replication or advance the translation progress bar."
    )
    lines.append(
        f"5. **The 11 cohorts are not 11 independent groups:** 7 of them come from one catalogue (`S02`) with shared type definitions. "
        f"Its {sh['units']} units are only {sh['distinct_types']} different types. For types that two clans share, the rhythm spread goes together "
        f"between the clans (mean `r = {sh['mean_r_rhythm_spread']:.2f}` over {sh['clan_pairs']} pairs of clans, each with at least 3 shared types; added after scoring). "
        f"The clans were also named from their codas ([T-2419](../../theories/current/clan-name-leak.md)). "
        f"So the sign test and `p_meta` look more certain than they are."
    )
    k10 = "k = 10"
    k10_equal = [r["equal"][k10] for r in sim["results"].values()]
    k10_looser = [r["looser"][k10] for r in sim["results"].values()]
    assert all(r["negative_p05"] == sim["sets"] for r in k10_equal + k10_looser)
    whales = sim["single_callers_s01"]
    lines.append(
        "6. **Next step (corrected 2026-12-27):** no test without type labels that works is known to us, and single callers are weak in these tables. See the next section."
    )
    lines.append("")
    lines.append("## Correction of the Next Step (2026-12-27)")
    lines.append("")
    lines.append(
        "**Wrong text.** Until this correction, limit 6 said: \"Test cluster-free local acoustic-neighbourhood density (e.g., k-NN dispersion in relative-ICI "
        "space without discrete coda-type labels) and individual-caller longitudinal recordings to separate clustering-boundary artifacts from genuine "
        "within-caller motor precision.\" The first half does not work. The last sentence on the strongest competing explanation in [plan.md](plan.md) hints at the same test. That plan stays as frozen."
    )
    lines.append("")
    lines.append(
        "**Why.** Where there are more calls, the nearest ones are closer, even if the timing is equally loose. So the distance mostly measures the number of calls, "
        f"and that is the usage itself. We made up calls with the real numbers of calls and clicks of the {sim['types']} types in the {sim['groups']} groups, "
        f"and gave all types the same true spread. The right answer is then zero. The distance to the 10th nearest call gave a mean correlation of "
        f"{span([r['mean_r'] for r in k10_equal])}, and all {sim['sets']} sets at each spread looked like clear proof that common types are tighter. "
        f"When we made common types truly looser, about 1.4 times the spread for four times the calls, it still said tighter ({span([r['mean_r'] for r in k10_looser])}). "
        "A much stronger effect can turn the sign: with twice the spread for four times the calls, k = 3 and k = 10 gave about +0.4, k = 30 stayed negative. "
        "This was found in review and is not in the saved output."
    )
    lines.append("")
    lines.extend(sim_lines(sim))
    lines.append("")
    lines.append(
        f"Each cell gives the range over four true spreads ({', '.join(sim['results'])} of the call length), {sim['sets']} made-up sets each. "
        "r is the mean over the groups after adjustment for click count, as in T-3550 but without call length, which was not made up. "
        "A false alarm is p < 0.05 of either sign. \"Sets that see it\" have p < 0.05 with the right sign. "
        "The usage of a made-up type is its true number of calls, also for the distances without labels. The rule for \"works\" was fixed in [knn_plan.md](knn_plan.md) before the run: mean r within 0.10 of zero, at most 10 false alarms, and at least 80 sets that see the looser types, at every spread."
    )
    lines.append("")
    r05 = {s: r["equal"]["samples of 10 in regions, radius 0.05"]["mean_r"] for s, r in sim["results"].items()}
    lines.append(
        "- **Regions instead of types do not work either.** They err in the other direction, probably because a region with many calls more often holds parts of several types. "
        f"Radius 0.05 gave {span([r05['0.035']])} at a true spread of 0.035, but {r05['0.02']:+.2f} and {r05['0.055']:+.2f} at the two spreads beside it. "
        "One good value at a spread that nobody knows in advance is no working measure. "
        "The program lets only calls that are still unused be the centre of a region, which the plan did not say. With any call as centre, radius 0.05 gave about -0.08 instead at 0.035, "
        "and at every spread together -0.08 to +0.14 with 15 to 43 false alarms, so it fails there too (run in review, not in the saved output)."
    )
    lines.append(
        "- **Only equal samples of 10 calls inside the true types worked.** This is the idea of the T-3550 score. It needs type borders that do not come from the timing itself. "
        "The labels in these tables do come from it, so limit 2 stays."
    )
    lines.append(
        "- **What this does not show.** It is a check of methods. It does not say whether common types are timed more tightly, and it does not change the T-3550 numbers. "
        "The places of the made-up types are random. Real types may lie closer together or have other shapes. We tried only these measures, so another one may work."
    )
    both = whales["their_counts"]
    lines.append(
        f"- **Single callers are weak.** The `S01` table has {whales['named_whales']} whales with one clear number. "
        f"{whales['with_10_of_both_1+1+3_and_5R1']} of them have 10 or more calls of both `1+1+3` and `5R1`, {sum(w['dates'] == 1 for w in both)} of these on one date only. "
        f"{whales['with_5_types_of_15_calls'] or 'None'} has the 5 types of 15 calls that the T-3550 score needs. So these tables can compare two types in a few whales, but cannot test usage against tightness inside a whale."
    )
    lines.append(
        "- **Checks with a known answer.** For points at random on a circle the mean distance to the k-th nearest is exactly k / (2n). The program gives "
        + " and ".join(f"{v['program']} for {v['exact']}" for n, v in sim["known_answers"].items() if n.startswith("circle"))
        + ". The pair distance of one made-up type is right within "
        + f"{max(abs(v['program'] / v['exact'] - 1) for n, v in sim['known_answers'].items() if n.startswith('pair')):.1%}. There is no second program."
    )
    lines.append("")
    lines.append(
        "Program [knn_sim.py](knn_sim.py), output [knn_sim.json](knn_sim.json). Plan and program were committed before the scoring run. "
        "What we had seen before is in the plan."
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
    lines.append("")
    lines.append("# analyses added after scoring: needs the same files and results.json")
    lines.append("python3 -I experiments/frequency-precision-law/score.py \\")
    lines.append("  --s02 \"$INPUTS_DIR/S02/pacific_coda_data.csv\" \\")
    lines.append("  --s782m \"$INPUTS_DIR/S782M/data_MedSpermWhales_AnalysedCodas.csv\" \\")
    lines.append("  --s01 \"$INPUTS_DIR/S01/DominicaCodas.csv\" \\")
    lines.append("  --added experiments/frequency-precision-law/results.json --out experiments/frequency-precision-law/added.json")
    lines.append("```")
    lines.append("")
    lines.append(
        "Expected verifier output: `CHECK PASS`. [check.py](check.py) imports nothing from `score.py`. It recomputes the planned numbers and derives "
        "the verdicts from them. It does not check [added.json](added.json)."
    )
    lines.append("")
    lines.append(
        "The first version of `check.py` compared the verdict with a fixed text instead of deriving it. This was changed on 2026-12-27. "
        "The changed program was then run on all three files and gave `CHECK PASS`. Without the `S01` file, `--without-s01` takes the `S01` "
        "values from `results.json`, does not check the date-balanced `p_meta`, and gives `PARTIAL CHECK PASS`."
    )
    lines.append("")
    lines.append(
        "The check of the next step needs NumPy. [Command](../README.md#t-3550-correction--can-the-distance-to-the-nearest-calls-replace-type-labels)."
    )
    lines.append("")
    lines.append(
        "Regenerate this report and the short theory note from [results.json](results.json), [added.json](added.json) and [knn_sim.json](knn_sim.json) with "
        "`python3 -I experiments/frequency-precision-law/render_report.py`."
    )
    lines.append("")
    return "\n".join(lines)


def build_theory_note(data: dict, added: dict, sim: dict) -> str:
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
        "# T-3550 · Usage frequency vs. within-type timing precision across three oceans (`S02`, `S782M`, `S01`): `NULL_OR_MIXED`"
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
    lines.append("- **Owner:** `@lebedevilya` with Antigravity, corrected with an AI agent · 2026-12-26, corrected 2026-12-27.")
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
        f"- **The plan's rule is not met.** {why_not(data)} (Corrected 2026-12-27.)"
    )
    lines.append(
        f"- **Positive cohorts:** tempo {names(positive(cohorts, 'ln_count_vs_tempo_mad'))}; "
        f"rhythm {names(positive(cohorts, 'ln_count_vs_rhythm_l2'))}."
    )
    n_raw_neg = sum(c["metrics"]["ln_count_vs_rhythm_l2"]["r_pearson"] < 0 for c in cohorts)
    lines.append(
        f"- **The result depends on the covariates.** Without them, `ln_count` and rhythm are negative in {n_raw_neg}/11 cohorts "
        f"(Pearson, sign `p = {fmt_p(sign_p(n_raw_neg, 11))}`), and tempo changes sign in three cohorts."
    )
    po = added["leave_one_cohort_out"]["S02:PO"]["ln_count_vs_tempo_mad"]
    wc = added["without_coarse_timing"]
    lines.append(
        f"- **Added after scoring.** Without `S02:PO` the tempo mean is `{fmt_r(po['mean_r_partial'])}` "
        f"(`p_meta = {fmt_p(po['p_meta_perm_two_sided'])}`); rhythm does not depend on one cohort. Without the `S02` months with coarse timing "
        f"(June 1992 to April 1993) the means are `{fmt_r(wc['ln_count_vs_tempo_mad']['mean_r_partial'])}` and "
        f"`{fmt_r(wc['ln_count_vs_rhythm_l2']['mean_r_partial'])}`, both negative in 9/11 cohorts. The verdict stays the same."
    )
    lines.append(
        "- **Not 11 independent groups.** 7 of the 11 cohorts share one catalogue and its type definitions, and its clans were named from their codas. "
        "So the sign test looks more certain than it is."
    )
    lines.append(
        "- **Clustering circularity caveat:** Even the negative `ln_count` signal cannot distinguish biological motor practice "
        "from ICI-clustering geometry (dense high-count canonical clusters vs. broad rare residual bins). "
        "See the [full report](../../experiments/frequency-precision-law/report.md) for per-cohort tables, hygiene counts, and replay instructions."
    )
    k10 = [r["equal"]["k = 10"]["mean_r"] for r in sim["results"].values()]
    whales = sim["single_callers_s01"]
    lines.append(
        "- **Next (corrected 2026-12-27):** we know of no working test without type labels. This page used to advise: \"Test cluster-free local k-NN acoustic dispersion "
        "in relative-ICI space and individual-caller longitudinal tracks.\" The first half was wrong. The distance to the nearest calls gets smaller simply because there are more calls. "
        f"On made-up calls with the same true spread for every type it gave a correlation of {span(k10)} (10th nearest call), where zero is right. "
        "Two measures with regions instead of types failed too. Equal samples inside true types work, but need type borders that do not come from the timing. "
        f"Single callers are weak: only {whales['with_10_of_both_1+1+3_and_5R1']} named whales in `S01` have 10 or more calls of both `1+1+3` and `5R1`. "
        "This checks the method only and leaves the verdict as it is. "
        "[Table and limits](../../experiments/frequency-precision-law/report.md#correction-of-the-next-step-2026-12-27)."
    )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    root = pathlib.Path(__file__).resolve().parents[2]
    res_path = root / "experiments/frequency-precision-law/results.json"
    data = json.loads(res_path.read_text(encoding="utf-8"))

    added = json.loads((root / "experiments/frequency-precision-law/added.json").read_text(encoding="utf-8"))
    sim = json.loads((root / "experiments/frequency-precision-law/knn_sim.json").read_text(encoding="utf-8"))

    report_path = root / "experiments/frequency-precision-law/report.md"
    theory_path = root / "theories/failed/frequency-precision-law.md"

    report_path.write_text(build_experiment_report(data, added, sim), encoding="utf-8")
    theory_path.write_text(build_theory_note(data, added, sim), encoding="utf-8")
    print(f"Wrote {report_path}")
    print(f"Wrote {theory_path}")


if __name__ == "__main__":
    main()
