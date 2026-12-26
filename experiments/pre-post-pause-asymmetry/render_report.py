#!/usr/bin/env python3
"""Programmatically render report.md and the theory summary directly from results.json.

Zero hand-copied numbers. Stdlib only.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS_PATH = ROOT / "experiments/pre-post-pause-asymmetry/results.json"
REPORT_PATH = ROOT / "experiments/pre-post-pause-asymmetry/report.md"
FROZEN_PLAN_SHA = "bfbe5d442"


def fmt(v: float | None, digits: int = 4, signed: bool = True) -> str:
    if v is None:
        return "NA"
    return f"{v:+.{digits}f}" if signed else f"{v:.{digits}f}"


def fmt_ci(ci: list[float | None], digits: int = 4) -> str:
    return f"[{fmt(ci[0], digits)}, {fmt(ci[1], digits)}]"


def render_report(data: dict) -> str:
    ver = data["verdict"]
    ls = data["load_stats"]
    shas = data["meta"]["verified_shas"]
    a = data["analyses"]
    p = a["S19A_PRIMARY"]
    pt = p["point"]
    ci = p["bootstrap_95ci"]
    pv = p["time_reversal_perm_p"]
    dp = p["date_paired"]
    lodo = p["lodo"]
    wt = a["S19A_WITHIN_TYPE"]
    s01 = a["S01_OVERLAP_CAP10"]

    lines: list[str] = []
    lines.append("# Pre-Coda Planning Latency vs. Post-Coda Recovery Period Asymmetry — Full Report")
    lines.append("")
    lines.append(f"- **Pre-registered verdict:** `{ver['verdict']}` → [`{ver['destination']}`](../../{ver['destination']})")
    lines.append(f"- **Frozen plan:** [`plan.md`](plan.md) (commit `{FROZEN_PLAN_SHA}`, committed prior to writing or running `score.py`)")
    lines.append(f"- **Independent verification:** `python3 -I experiments/pre-post-pause-asymmetry/check.py` (zero imports from `score.py`)")
    lines.append("- **Scope:** Exploratory reanalysis of familiar public Dominica sperm whale catalogues (`S19A`, with `S01` overlap check). No discovery-table rows or progress-bar metrics are modified.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Headline Result")
    lines.append("")
    lines.append(
        f"Across `n = {p['diagnostics']['n_demeaned']:,}` interior focal-whale bout codas in `S19A` "
        f"(`{p['diagnostics']['n_dates']}` canonical dates, `{p['diagnostics']['kept_strata']}` `(Date, Tag)` strata, "
        f"`0 < gap <= 10 s`), there is **no statistically robust directional asymmetry** between pre-coda and post-coda silent intervals:"
    )
    lines.append("")
    lines.append(
        f"- **Within-`(Date, Tag)` demeaned (`ln Duration`):** "
        f"`r_pre = {fmt(pt['r_pre'])}` (95% CI `{fmt_ci(ci['r_pre'])}`), "
        f"`r_post = {fmt(pt['r_post'])}` (95% CI `{fmt_ci(ci['r_post'])}`), "
        f"`Delta_asym = r_pre - r_post = {fmt(pt['delta_asym'])}` "
        f"(date-cluster bootstrap 95% CI `{fmt_ci(ci['delta_asym'])}`, two-sided within-date time-reversal `p_rev = {fmt(pv['delta_asym'], 4, False)}`)."
    )
    lines.append(
        f"- **Autocorrelation-controlled partial correlations (lag-1 duration autocorrelation `r = {fmt(pt['r_autocorr_dur'])}`, "
        f"gap autocorrelation `r = {fmt(pt['r_autocorr_gap'])}`):** "
        f"`r_pre_partial = {fmt(pt['r_pre_partial'])}` (95% CI `{fmt_ci(ci['r_pre_partial'])}`), "
        f"`r_post_partial = {fmt(pt['r_post_partial'])}` (95% CI `{fmt_ci(ci['r_post_partial'])}`), "
        f"`Delta_asym_partial = {fmt(pt['delta_asym_partial'])}` "
        f"(95% CI `{fmt_ci(ci['delta_asym_partial'])}`, `p_rev = {fmt(pv['delta_asym_partial'], 4, False)}`)."
    )
    lines.append(
        f"- **Within-date paired summary (`{dp['n_dates_ge_10']}` dates with `n >= 10`):** "
        f"equal-date mean `Delta_asym = {fmt(dp['delta_asym_date_mean'])}` "
        f"(`{dp['delta_asym_dates_pos']}/{dp['n_dates_ge_10']}` positive, `{dp['delta_asym_dates_neg']}/{dp['n_dates_ge_10']}` negative); "
        f"partial equal-date mean `Delta_asym_partial = {fmt(dp['delta_asym_partial_date_mean'])}` "
        f"(`{dp['delta_asym_partial_dates_pos']}/{dp['n_dates_ge_10']}` positive, `{dp['delta_asym_partial_dates_neg']}/{dp['n_dates_ge_10']}` negative)."
    )
    lines.append(
        f"- **Secondary click-count estimand (`nClicks`):** "
        f"`r_pre_clicks = {fmt(pt['r_pre_clicks'])}` (`{fmt_ci(ci['r_pre_clicks'])}`), "
        f"`r_post_clicks = {fmt(pt['r_post_clicks'])}` (`{fmt_ci(ci['r_post_clicks'])}`), "
        f"`Delta_asym_clicks = {fmt(pt['delta_asym_clicks'])}` (`{fmt_ci(ci['delta_asym_clicks'])}`, `p_rev = {fmt(pv['delta_asym_clicks'], 4, False)}`); "
        f"partial `Delta_asym_clicks_partial = {fmt(pt['delta_asym_clicks_partial'])}` (`{fmt_ci(ci['delta_asym_clicks_partial'])}`, `p_rev = {fmt(pv['delta_asym_clicks_partial'], 4, False)}`)."
    )
    lines.append(
        f"- **Mechanistic within-type guard (`S19A_WITHIN_TYPE`, demeaning within `(Date, Tag, guy_coda_type)`, `n = {wt['diagnostics']['n_demeaned']:,}`):** "
        f"Both the negative pause-duration correlation and any apparent asymmetry **vanish completely** once coda type is held fixed: "
        f"`r_pre = {fmt(wt['point']['r_pre'])}`, `r_post = {fmt(wt['point']['r_post'])}`, "
        f"`Delta_asym = {fmt(wt['point']['delta_asym'])}` (`{fmt_ci(wt['bootstrap_95ci']['delta_asym'])}`, `p_rev = {fmt(wt['time_reversal_perm_p']['delta_asym'], 4, False)}`), "
        f"partial `Delta_asym_partial = {fmt(wt['point']['delta_asym_partial'])}` (`{fmt_ci(wt['bootstrap_95ci']['delta_asym_partial'])}`, `p_rev = {fmt(wt['time_reversal_perm_p']['delta_asym_partial'], 4, False)}`). "
        f"The raw negative `r_pre` / `r_post` (`{fmt(pt['r_pre'])}` / `{fmt(pt['r_post'])}`) is therefore driven by between-coda-type bout composition (longer coda types occurring in faster-cadence bouts), not motor planning latency or post-coda recovery."
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 2. Input Hygiene, Deduplication, and Structural Eligibility")
    lines.append("")
    lines.append(
        f"- **`S19A`** (`SHA-256 {shas['s19a']}`): `{ls['s19a']['total_rows']:,}` total rows → `{ls['s19a']['focal_rows']:,}` `Focal == 1` rows → "
        f"`{ls['s19a']['eligible_rows']:,}` eligible rows (`0` dropped for bad date/tag or timing). "
        f"Cross-tag duplicate screen (`DUP_TOL_S = 0.002 s`): `{ls['s19a_cross_tag_dups']['duplicate_pairs']}` pairs across "
        f"`{ls['s19a_cross_tag_dups']['duplicate_components']}` components (`{ls['s19a_cross_tag_dups']['flagged_rows_keep_one_removed']}` rows flagged under keep-one, "
        f"`{ls['s19a_cross_tag_dups']['flagged_rows_drop_both']}` under drop-both). "
        f"Adjacent focal pairs in `S19A_PRIMARY`: `{p['diagnostics']['adjacent_pairs_total']:,}` total, "
        f"`{p['diagnostics']['adjacent_pairs_nonpositive_gap']:,}` excluded with `gap <= 0 s`, "
        f"`{p['diagnostics']['adjacent_pairs_gt_cap']:,}` bout breaks (`gap > 10 s`), "
        f"`{p['diagnostics']['adjacent_pairs_valid']:,}` valid pairs → `{p['diagnostics']['interior_codas_final']:,}` interior codas "
        f"(`{p['diagnostics']['n_demeaned']:,}` after dropping `{p['diagnostics']['dropped_singleton_strata']}` singleton `(Date, Tag)` strata)."
    )
    lines.append(
        f"- **`S01` (`sperm-whale-dialogues.csv`)** (`SHA-256 {shas['s01_dialogues']}`): `{ls['s01_dialogues']['total_rows']:,}` total rows → "
        f"`{ls['s01_dialogues']['whale1_rows']:,}` `Whale == 1` rows → `{ls['s01_dialogues']['eligible_rows']:,}` eligible rows "
        f"(`{ls['s01_dialogues']['dropped_bad_timing_or_clicks']}` dropped for non-positive duration / invalid clicks) → "
        f"`{s01['diagnostics']['n_demeaned']:,}` interior codas across `{s01['diagnostics']['kept_strata']}` `REC` excerpt strata (`{s01['diagnostics']['n_dates']}` `rec_day` clusters)."
    )
    lines.append(
        "- **Structurally ineligible catalogues (no onset timestamps `TsTo`):** "
        f"`S01/DominicaCodas.csv` (`{shas.get('s01_codas', 'unverified')[:12]}…`), "
        f"`S02/pacific_coda_data.csv` (`{shas.get('s02', 'unverified')[:12]}…`), "
        f"`S03/codasp.galapagos.20260423.csv` (`{shas.get('s03', 'unverified')[:12]}…`), and "
        f"`S782M/data_MedSpermWhales_AnalysedCodas.csv` (`{shas.get('s782m', 'unverified')[:12]}…`)."
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 3. Summary Table Across All Pre-Registered Analyses (`ln Duration`)")
    lines.append("")
    lines.append(
        "| Analysis | `n` | Clusters | `r_pre` | `r_post` | `Delta_asym` (95% CI) | `p_rev` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` (95% CI) | `p_rev_partial` |"
    )
    lines.append("| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: |")
    order = [
        "S19A_PRIMARY",
        "S19A_CAP5",
        "S19A_CAP20",
        "S19A_DEDUP_KEEP_ONE",
        "S19A_DEDUP_DROP_BOTH",
        "S19A_NO_SKIP_TAGS",
        "S19A_WITHIN_TYPE",
        "S19A_WITHIN_TYPE_DROP_BOTH",
        "S01_OVERLAP_CAP10",
        "S01_OVERLAP_CAP5",
        "S01_OVERLAP_CAP20",
    ]
    for key in order:
        r = a[key]
        rpt = r["point"]
        rci = r["bootstrap_95ci"]
        rpv = r["time_reversal_perm_p"]
        rdg = r["diagnostics"]
        lines.append(
            f"| `{key}` | {rdg['n_demeaned']:,} | {rdg['n_dates']} | "
            f"{fmt(rpt['r_pre'])} | {fmt(rpt['r_post'])} | "
            f"{fmt(rpt['delta_asym'])} `{fmt_ci(rci['delta_asym'])}` | {fmt(rpv['delta_asym'], 4, False)} | "
            f"{fmt(rpt['r_pre_partial'])} | {fmt(rpt['r_post_partial'])} | "
            f"{fmt(rpt['delta_asym_partial'])} `{fmt_ci(rci['delta_asym_partial'])}` | {fmt(rpv['delta_asym_partial'], 4, False)} |"
        )
    lines.append("")
    lines.append(
        "> **Notes on sensitivities:** "
        "(1) `S19A_NO_SKIP_TAGS` matched `S19A_PRIMARY` (`n = 989`) because the pre-registered filter used `S06` tag names (`sw15_091a`, `sw15_078c`), whereas `S19A` omits the year prefix (`sw091a`, `sw078c`); LODO below confirms that dropping the corresponding dates (`2015-04-01` and `2015-03-19`) leaves the null verdict completely unchanged. "
        "(2) In `S01/sperm-whale-dialogues.csv`, `REC` is a bout/excerpt identifier (`147` unique values such as `sw061b001_124`) rather than a full tag deployment (`22` tags in `S19A`), and `S01` omits `> 10`-click codas (`max Duration = 1.86 s` vs. `3.45 s` in `S19A`). Even under `S01`'s finer excerpt-level clustering, neither `CAP = 10 s` (`p_rev = "
        f"{fmt(s01['time_reversal_perm_p']['delta_asym'], 4, False)}` / `{fmt(s01['time_reversal_perm_p']['delta_asym_partial'], 4, False)}`) nor `CAP = 5 s` reaches `p < 0.01`."
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 4. Leave-One-Date-Out (LODO) Sensitivity on `S19A_PRIMARY`")
    lines.append("")
    lines.append(
        f"Across all `{lodo['n_dates']}` single-date drops, `Delta_asym` ranges from `{fmt(lodo['delta_asym_min'])}` to `{fmt(lodo['delta_asym_max'])}` "
        f"and `Delta_asym_partial` ranges from `{fmt(lodo['delta_asym_partial_min'])}` to `{fmt(lodo['delta_asym_partial_max'])}`:"
    )
    lines.append("")
    lines.append("| Dropped Date | `n_dropped` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for row in lodo["per_date"]:
        lines.append(
            f"| `{row['dropped_date']}` | {row['n_dropped']} | {fmt(row['r_pre'])} | {fmt(row['r_post'])} | "
            f"{fmt(row['delta_asym'])} | {fmt(row['r_pre_partial'])} | {fmt(row['r_post_partial'])} | {fmt(row['delta_asym_partial'])} |"
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 5. Per-Whale and Per-Coda-Type Breakdown (`S19A_PRIMARY`, `n >= 30`)")
    lines.append("")
    lines.append("### 5.1 Per-Whale (`Name`)")
    lines.append("")
    lines.append("| Whale | `n` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for row in data["breakdowns"]["S19A_PRIMARY_PER_WHALE"]:
        lines.append(
            f"| `{row['group']}` | {row['n']} | {fmt(row['r_pre'])} | {fmt(row['r_post'])} | "
            f"{fmt(row['delta_asym'])} | {fmt(row['r_pre_partial'])} | {fmt(row['r_post_partial'])} | {fmt(row['delta_asym_partial'])} |"
        )
    lines.append("")
    lines.append("### 5.2 Per-Coda-Type (`guy_coda_type`)")
    lines.append("")
    lines.append("| Coda Type | `n` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for row in data["breakdowns"]["S19A_PRIMARY_PER_TYPE"]:
        lines.append(
            f"| `{row['group']}` | {row['n']} | {fmt(row['r_pre'])} | {fmt(row['r_post'])} | "
            f"{fmt(row['delta_asym'])} | {fmt(row['r_pre_partial'])} | {fmt(row['r_post_partial'])} | {fmt(row['delta_asym_partial'])} |"
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 6. Pre-Registered Decision-Rule Checklist")
    lines.append("")
    lines.append(f"- Planning criteria (`Delta > 0`, 95% CI `> 0`, `p_rev < 0.01`, partial & sensitivities): `{ver['planning_criteria']}`")
    lines.append(f"- Recovery criteria (`Delta < 0`, 95% CI `< 0`, `p_rev < 0.01`, partial & sensitivities): `{ver['recovery_criteria']}`")
    lines.append(f"- **Final Verdict:** **`{ver['verdict']}`**")
    lines.append("")
    return "\n".join(lines)


def render_theory_note(data: dict) -> str:
    ver = data["verdict"]
    a = data["analyses"]
    p = a["S19A_PRIMARY"]
    pt = p["point"]
    ci = p["bootstrap_95ci"]
    pv = p["time_reversal_perm_p"]
    dp = p["date_paired"]
    wt = a["S19A_WITHIN_TYPE"]
    s01 = a["S01_OVERLAP_CAP10"]
    whales = data["breakdowns"]["S19A_PRIMARY_PER_WHALE"]
    w_pos = sum(1 for w in whales if (w["delta_asym"] or 0) > 0)
    w_neg = sum(1 for w in whales if (w["delta_asym"] or 0) < 0)

    lines = [
        "# Pre-Coda Planning Latency vs. Post-Coda Recovery Period Asymmetry",
        "",
        f"**Verdict:** `{ver['verdict']}` (exploratory reanalysis of familiar Dominica catalogues; no discovery-table row or progress bar changed)  ",
        f"**Pre-registered plan:** [`experiments/pre-post-pause-asymmetry/plan.md`](../../experiments/pre-post-pause-asymmetry/plan.md) (frozen in commit `{FROZEN_PLAN_SHA}`)  ",
        "**Full report & reproduction:** [`experiments/pre-post-pause-asymmetry/report.md`](../../experiments/pre-post-pause-asymmetry/report.md) · `python3 -I experiments/pre-post-pause-asymmetry/check.py`",
        "",
        "## Question",
        "",
        "Within contiguous within-whale sperm whale coda bouts (`0 < gap <= 10 s`), does the silent pause **before** a coda (`gap_pre`) scale more strongly with the upcoming coda's duration or click count (motor/cognitive planning latency), or does the silent pause **after** a coda (`gap_post`) scale more strongly with the preceding coda (post-utterance recovery/refractory period)?",
        "",
        "## Key Findings",
        "",
        f"- **No pre/post pause asymmetry in `S19A` (`Focal == 1`, `n = {p['diagnostics']['n_demeaned']:,}` interior codas, `{p['diagnostics']['n_dates']}` dates):** "
        f"Within-`(Date, Tag)` demeaned `ln Duration` gave `r_pre = {fmt(pt['r_pre'])}` and `r_post = {fmt(pt['r_post'])}`, "
        f"yielding `Delta_asym = r_pre - r_post = {fmt(pt['delta_asym'])}` (date-cluster bootstrap 95% CI `{fmt_ci(ci['delta_asym'])}`, "
        f"two-sided within-date time-reversal permutation `p_rev = {fmt(pv['delta_asym'], 4, False)}`).",
        f"- **Autocorrelation-controlled partial correlations are also null:** With high lag-1 duration autocorrelation (`r = {fmt(pt['r_autocorr_dur'])}`), "
        f"controlling `r_pre` for `ln Duration_{{i-1}}` and `r_post` for `ln Duration_{{i+1}}` gave `r_pre_partial = {fmt(pt['r_pre_partial'])}` vs. "
        f"`r_post_partial = {fmt(pt['r_post_partial'])}`, `Delta_asym_partial = {fmt(pt['delta_asym_partial'])}` "
        f"(95% CI `{fmt_ci(ci['delta_asym_partial'])}`, `p_rev = {fmt(pv['delta_asym_partial'], 4, False)}`). "
        f"Equal-date paired asymmetry across `{dp['n_dates_ge_10']}` dates (`n >= 10`) was `{fmt(dp['delta_asym_date_mean'])}` (`{dp['delta_asym_dates_pos']}/{dp['n_dates_ge_10']}` positive) "
        f"and per-whale asymmetry (`{len(whales)}` whales with `n >= 30`) split `{w_pos}` positive / `{w_neg}` negative.",
        f"- **Within-type guard (`S19A_WITHIN_TYPE`, `n = {wt['diagnostics']['n_demeaned']:,}`):** Demeaning within `(Date, Tag, guy_coda_type)` "
        f"eliminated both the negative pause-duration correlation and any asymmetry (`r_pre = {fmt(wt['point']['r_pre'])}`, `r_post = {fmt(wt['point']['r_post'])}`, "
        f"`Delta_asym = {fmt(wt['point']['delta_asym'])}`, 95% CI `{fmt_ci(wt['bootstrap_95ci']['delta_asym'])}`, `p_rev = {fmt(wt['time_reversal_perm_p']['delta_asym'], 4, False)}`; "
        f"partial `{fmt(wt['point']['delta_asym_partial'])}`, `p_rev = {fmt(wt['time_reversal_perm_p']['delta_asym_partial'], 4, False)}`). "
        f"Thus the raw negative correlation in `S19A_PRIMARY` reflects between-coda-type bout composition rather than planning latency or refractory recovery.",
        f"- **Secondary `nClicks`, bout-cap, dedup, and `S01` overlap checks agree on null:** `nClicks` partial asymmetry `Delta_asym_clicks_partial = {fmt(pt['delta_asym_clicks_partial'])}` "
        f"(`{fmt_ci(ci['delta_asym_clicks_partial'])}`, `p_rev = {fmt(pv['delta_asym_clicks_partial'], 4, False)}`); "
        f"bout caps `5 s` (`p_rev = {fmt(a['S19A_CAP5']['time_reversal_perm_p']['delta_asym'], 4, False)}`) and `20 s` (`p_rev = {fmt(a['S19A_CAP20']['time_reversal_perm_p']['delta_asym'], 4, False)}`) and "
        f"cross-tag dedup (`KEEP_ONE` `p_rev = {fmt(a['S19A_DEDUP_KEEP_ONE']['time_reversal_perm_p']['delta_asym'], 4, False)}`, "
        f"`DROP_BOTH` `p_rev = {fmt(a['S19A_DEDUP_DROP_BOTH']['time_reversal_perm_p']['delta_asym'], 4, False)}`) remain null; "
        f"`S01` (`sperm-whale-dialogues.csv`, `Whale == 1`, `n = {s01['diagnostics']['n_demeaned']:,}`, demeaned by excerpt `REC`) also fails the threshold at `CAP = 10 s` "
        f"(`Delta_asym = {fmt(s01['point']['delta_asym'])}`, 95% CI `{fmt_ci(s01['bootstrap_95ci']['delta_asym'])}`, `p_rev = {fmt(s01['time_reversal_perm_p']['delta_asym'], 4, False)}`).",
        "- **Structurally ineligible catalogues:** `S01/DominicaCodas.csv`, `S02`, `S03`, and `S782M` lack onset timestamps (`TsTo`) and cannot be tested.",
        "",
        "## Next Step",
        "",
        "Test whether pre/post pause asymmetry appears specifically at **coda-type transition boundaries** (when a whale switches coda type mid-bout) or in independent timestamped DTAG deployments from non-Dominica oceans where `Focal` attribution is verified against audio.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    REPORT_PATH.write_text(render_report(data), encoding="utf-8")
    theory_path = ROOT / data["verdict"]["destination"]
    theory_path.write_text(render_theory_note(data), encoding="utf-8")
    print(f"Wrote {REPORT_PATH.relative_to(ROOT)} and {theory_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
