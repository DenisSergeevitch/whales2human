#!/usr/bin/env python3
"""Write report.md and the summary page in theories/ from results.json.

Every measured number comes from results.json, except one side calculation (S19A centred by REC),
which is written into the text and marked there. Stdlib only.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS_PATH = ROOT / "experiments/pre-post-pause-asymmetry/results.json"
REPORT_PATH = ROOT / "experiments/pre-post-pause-asymmetry/report.md"
REPO = "https://github.com/DenisSergeevitch/whales2human"
PLAN_COMMIT = "bfbe5d4423c824da1fc97f5bcddf966654e32063"
CREDIT = "@lebedevilya, plan and first version by an AI agent, corrected with an AI agent"

FAULTY = {
    "S19A_NO_SKIP_TAGS": "faulty, removed nothing",
    "S01_OVERLAP_CAP10": "faulty clusters: excerpts, not dates",
    "S01_OVERLAP_CAP5": "faulty clusters: excerpts, not dates",
    "S01_OVERLAP_CAP20": "faulty clusters: excerpts, not dates",
}
ADDED_NOTES = {
    "S19A_WITHIN_TYPE_DROP_BOTH": "centred within coda type, codas claimed by two tags left out",
    "S19A_NO_SKIP_TAGS_FIXED": "without `sw091a` and `sw078c`",
    "S01_BY_EXCERPT_CAP10": "S01, centred by excerpt, 13 real dates",
    "S01_BY_EXCERPT_CAP5": "the same, gaps up to 5 s",
    "S01_BY_EXCERPT_CAP20": "the same, gaps up to 20 s",
    "S01_BY_TAG_CAP10": "S01, centred by tag, 13 real dates",
    "S01_BY_TAG_CAP5": "the same, gaps up to 5 s",
    "S01_BY_TAG_CAP20": "the same, gaps up to 20 s",
    "S19A_START_TO_START": "primary codas, start to start instead of the gap",
    "S19A_END_TO_END": "primary codas, end to end instead of the gap",
    "S19A_NO_LONG_CODA": "no coda of more than 10 clicks in the three",
    "S19A_NO_OTHER_CODA": "no coda labelled `Focal == 0` starts during the three",
    "S19A_SHARED_WITH_S01": "only cases that S01 lists in the same way",
}
MEASURES = {
    "delta_asym": "length",
    "delta_asym_partial": "length, partial",
    "delta_asym_clicks": "click count",
    "delta_asym_clicks_partial": "click count, partial",
}


def fmt(v: float | None, digits: int = 4, signed: bool = True) -> str:
    if v is None:
        return "NA"
    return f"{v:+.{digits}f}" if signed else f"{v:.{digits}f}"


def fmt_ci(ci: list[float | None], digits: int = 4) -> str:
    return f"[{fmt(ci[0], digits)}, {fmt(ci[1], digits)}]"


def diff(run: dict, key: str = "delta_asym", digits: int = 3) -> str:
    """A difference with its 95% interval and p, for running text."""
    lo, hi = run["bootstrap_95ci"][key]
    return (
        f"{fmt(run['point'][key], digits)} (95% interval {fmt(lo, digits)} to {fmt(hi, digits)}, "
        f"p {fmt(run['time_reversal_perm_p'][key], digits, False)})"
    )


def off_zero(data: dict) -> list[tuple[str, str]]:
    """Runs and measures whose 95% interval does not contain zero."""
    return [
        (name, k)
        for name, run in data["analyses"].items()
        for k in MEASURES
        if run["bootstrap_95ci"][k][0] > 0 or run["bootstrap_95ci"][k][1] < 0
    ]


def smallest_p(data: dict) -> float:
    return min(p for run in data["analyses"].values() for p in run["time_reversal_perm_p"].values())


def most_moved(run: dict, key: str) -> dict:
    return max(run["lodo"]["per_date"], key=lambda r: abs(r[key] - run["point"][key]))


def corrections(data: dict) -> list[str]:
    a = data["analyses"]
    planned, dated = a["S01_OVERLAP_CAP10"], a["S01_BY_EXCERPT_CAP10"]
    clean = (
        a["S19A_PRIMARY"]["diagnostics"]["interior_codas_final"]
        - data["added_counts"]["triples_with_other_coda_start"]
    )
    return [
        "The [plan](PLAN) is frozen. Its only change since the freeze: commit `f6ea05c547` took out one local file path. A review on 27 December 2026 found these faults. "
        "All corrected numbers were computed after the outcomes were known.",
        "",
        f"1. **S01 excerpts were counted as days.** The plan took a date from `REC` by cutting a last letter. `REC` "
        f"names an excerpt, so {planned['diagnostics']['n_dates']} excerpts passed for days. "
        f"There are {dated['diagnostics']['n_dates']} dates. With gaps up to 10 s, p goes from "
        f"{fmt(planned['time_reversal_perm_p']['delta_asym'], 3, False)} to {fmt(dated['time_reversal_perm_p']['delta_asym'], 3, False)}, "
        f"and for the partial difference from {fmt(planned['time_reversal_perm_p']['delta_asym_partial'], 3, False)} to "
        f"{fmt(dated['time_reversal_perm_p']['delta_asym_partial'], 3, False)}.",
        "2. **The run without two tags removed nothing.** The plan used the S06 names `sw15_091a` and `sw15_078c`. "
        f"S19A writes `sw091a` and `sw078c`. Without them {a['S19A_NO_SKIP_TAGS_FIXED']['diagnostics']['n_demeaned']} codas "
        f"are left and the difference is {diff(a['S19A_NO_SKIP_TAGS_FIXED'])}.",
        "3. **The planned rows per coda type are not correlations.** The values were centred within date and tag, then "
        "split by type and not centred again. The report now shows two centred versions beside them.",
        "4. **The gap was called silent.** It is only the gap between two codas labelled `Focal`. In "
        f"{data['added_counts']['triples_with_other_coda_start']} of {a['S19A_PRIMARY']['diagnostics']['interior_codas_final']} "
        "cases a coda labelled as another whale's starts during the three codas, in "
        f"{data['added_counts']['triples_with_other_coda_start_in_a_gap']} inside one of the two gaps. The other "
        f"{clean} cases are free of one. {a['S19A_NO_OTHER_CODA']['diagnostics']['n_demeaned']} of them are used, because "
        f"{a['S19A_NO_OTHER_CODA']['diagnostics']['dropped_singleton_strata']} tags with a single case drop out.",
        "5. **A wrong reason was given for S01.** The first report said that S01 has no codas of more than 10 clicks. It has. "
        f"But {data['added_counts']['s19a_codas_longer_than_same_start_in_s01']} long codas of S19A stand in S01 as two or three "
        "shorter ones.",
    ]


def matching_rules(data: dict) -> list[str]:
    n_shared = data["analyses"]["S19A_SHARED_WITH_S01"]["diagnostics"]["n_demeaned"]
    n_long = data["added_counts"]["s19a_codas_longer_than_same_start_in_s01"]
    return [
        "These rules are not in the plan. They were set after scoring. They use S19A rows with `Focal == 1` and S01 rows with `Whale == 1`.",
        "",
        "- **Date of an S01 coda.** The first six characters of `REC` are the tag, for example `sw061b` in `sw061b001_124`. The date is the one S19A gives for that tag.",
        f"- **Listed in the same way ({n_shared} cases).** A case is a coda with the one before and the one after it, both gaps at most 10 s. It counts if S01 has a case with the same tag, the same click counts of the three codas, and the same gap before, gap after and length of the middle coda, each rounded to 0.01 s.",
        f"- **Long coda cut in S01 ({n_long} codas).** Same tag, same start rounded to 0.01 s, and the coda is more than 0.1 s longer in S19A.",
        "- **The recount matches in another way.** `check.py` first takes 7,446.3355 s off the S01 starts of `sw133a`, a known clock fault ([`dialogue-133a-clock`](../../tools/known-faults.csv)). It then pairs codas of the same tag whose starts differ by less than 0.005 s. For a case, all three codas need such a partner with the same click count. For a long coda, the 0.1 s rule is the same. Both ways give the same numbers.",
    ]


def run_table(data: dict, names: list[str], notes: dict[str, str]) -> list[str]:
    lines = [
        "| Analysis | `n` | Clusters | `r_pre` | `r_post` | `Delta_asym` (95% CI) | `p_rev` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` (95% CI) | `p_rev_partial` |",
        "| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: |",
    ]
    for name in names:
        r = data["analyses"][name]
        pt, ci, pv, dg = r["point"], r["bootstrap_95ci"], r["time_reversal_perm_p"], r["diagnostics"]
        label = f"`{name}`" + (f" ({notes[name]})" if name in notes else "")
        lines.append(
            f"| {label} | {dg['n_demeaned']:,} | {dg['n_dates']} | {fmt(pt['r_pre'])} | {fmt(pt['r_post'])} | "
            f"{fmt(pt['delta_asym'])} `{fmt_ci(ci['delta_asym'])}` | {fmt(pv['delta_asym'], 4, False)} | "
            f"{fmt(pt['r_pre_partial'])} | {fmt(pt['r_post_partial'])} | "
            f"{fmt(pt['delta_asym_partial'])} `{fmt_ci(ci['delta_asym_partial'])}` | {fmt(pv['delta_asym_partial'], 4, False)} |"
        )
    return lines


def group_table(head: str, rows: list[dict]) -> list[str]:
    cols = ("r_pre", "r_post", "delta_asym", "r_pre_partial", "r_post_partial", "delta_asym_partial")
    return [
        f"| {head} | `n` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *(f"| `{r['group']}` | {r['n']} | " + " | ".join(fmt(r[c]) for c in cols) + " |" for r in rows),
    ]


def render_report(data: dict) -> str:
    ver, ls, a = data["verdict"], data["load_stats"], data["analyses"]
    shas = data["meta"]["verified_shas"]
    p, wt = a["S19A_PRIMARY"], a["S19A_WITHIN_TYPE"]
    pt, ci, pv = p["point"], p["bootstrap_95ci"], p["time_reversal_perm_p"]
    dp, lodo, dg = p["date_paired"], p["lodo"], p["diagnostics"]
    s01 = a["S01_OVERLAP_CAP10"]
    added = data["added_after_scoring"]
    raw_move, part_move = most_moved(p, "delta_asym"), most_moved(p, "delta_asym_partial")
    b = data["breakdowns"]

    lines = [
        "# T-3593: gaps before and after a coda and the length of the coda, full report",
        "",
        f"- **Verdict by the plan:** `{ver['verdict']}`, see the [summary page](../../{ver['destination']}). The plan gives this verdict to every result that does not meet its rule, also to an unclear one.",
        f"- **Owner:** {CREDIT} · [PR #3593]({REPO}/pull/3593)",
        f"- **Plan:** [`plan.md`](plan.md), frozen in commit [`{PLAN_COMMIT[:9]}`]({REPO}/commit/{PLAN_COMMIT}) before `score.py` was written. Corrections are in section 7.",
        "- **Recount:** [`check.py`](check.py), a second program of the same agent. It follows the same plan, so it does not test the plan.",
        "- **Scope:** Exploratory. The tables are well known here, and S01 lists mostly the same codas as S19A.",
        "",
        "`r_pre` is the correlation of the log gap before a coda with the log length of that coda. `r_post` is the same for the gap after it. `Delta_asym = r_pre - r_post`. A gap is the time between two codas labelled `Focal` on one tag. It need not be silent.",
        "",
        "## 1. Main result",
        "",
        f"{dg['n_demeaned']:,} codas on {dg['n_dates']} dates and {dg['kept_strata']} tags of S19A have a gap of at most 10 s on both sides. A difference between the two gaps is **not shown**. A moderate difference in either direction is not excluded.",
        "",
        f"- **Centred within date and tag:** `r_pre = {fmt(pt['r_pre'])}` (95% CI `{fmt_ci(ci['r_pre'])}`), `r_post = {fmt(pt['r_post'])}` (`{fmt_ci(ci['r_post'])}`), `Delta_asym = {fmt(pt['delta_asym'])}` (`{fmt_ci(ci['delta_asym'])}`, `p_rev = {fmt(pv['delta_asym'], 4, False)}`).",
        f"- **Partial correlations.** Neighbouring codas have similar lengths (`r = {fmt(pt['r_autocorr_dur'])}`), and so do neighbouring gaps (`r = {fmt(pt['r_autocorr_gap'])}`). With the length of the neighbour held fixed: `r_pre_partial = {fmt(pt['r_pre_partial'])}` (`{fmt_ci(ci['r_pre_partial'])}`), `r_post_partial = {fmt(pt['r_post_partial'])}` (`{fmt_ci(ci['r_post_partial'])}`), `Delta_asym_partial = {fmt(pt['delta_asym_partial'])}` (`{fmt_ci(ci['delta_asym_partial'])}`, `p_rev = {fmt(pv['delta_asym_partial'], 4, False)}`).",
        f"- **Each date with equal weight ({dp['n_dates_ge_10']} dates with at least 10 codas):** mean `Delta_asym = {fmt(dp['delta_asym_date_mean'])}` ({dp['delta_asym_dates_pos']} positive, {dp['delta_asym_dates_neg']} negative), mean `Delta_asym_partial = {fmt(dp['delta_asym_partial_date_mean'])}` ({dp['delta_asym_partial_dates_pos']} positive, {dp['delta_asym_partial_dates_neg']} negative).",
        f"- **Click count instead of length:** `r_pre = {fmt(pt['r_pre_clicks'])}` (`{fmt_ci(ci['r_pre_clicks'])}`), `r_post = {fmt(pt['r_post_clicks'])}` (`{fmt_ci(ci['r_post_clicks'])}`), `Delta_asym_clicks = {fmt(pt['delta_asym_clicks'])}` (`{fmt_ci(ci['delta_asym_clicks'])}`, `p_rev = {fmt(pv['delta_asym_clicks'], 4, False)}`). **This interval leaves out zero.** Partial: `{fmt(pt['delta_asym_clicks_partial'])}` (`{fmt_ci(ci['delta_asym_clicks_partial'])}`, `p_rev = {fmt(pv['delta_asym_clicks_partial'], 4, False)}`).",
        f"- **Centred within date, tag and coda type (`n = {wt['diagnostics']['n_demeaned']}`):** `r_pre = {fmt(wt['point']['r_pre'])}`, `r_post = {fmt(wt['point']['r_post'])}`, `Delta_asym = {fmt(wt['point']['delta_asym'])}` (`{fmt_ci(wt['bootstrap_95ci']['delta_asym'])}`, `p_rev = {fmt(wt['time_reversal_perm_p']['delta_asym'], 4, False)}`), partial `{fmt(wt['point']['delta_asym_partial'])}` (`{fmt_ci(wt['bootstrap_95ci']['delta_asym_partial'])}`, `p_rev = {fmt(wt['time_reversal_perm_p']['delta_asym_partial'], 4, False)}`). Both correlations are near zero here, pooled over all types. Single types can differ (section 5.2). A mix of coda types is one explanation that fits. It is not shown to be the cause.",
        "",
        "## 2. Input and exclusions",
        "",
        f"- **S19A** (SHA-256 `{shas['s19a']}`): {ls['s19a']['total_rows']:,} rows, {ls['s19a']['focal_rows']:,} with `Focal == 1`, {ls['s19a']['eligible_rows']:,} usable. "
        f"Same coda claimed by two tags (intervals within 0.002 s): {ls['s19a_cross_tag_dups']['duplicate_pairs']} pairs in {ls['s19a_cross_tag_dups']['duplicate_components']} groups, "
        f"{ls['s19a_cross_tag_dups']['flagged_rows_keep_one_removed']} rows marked under keep-one, {ls['s19a_cross_tag_dups']['flagged_rows_drop_both']} under drop-both. "
        f"{dg['adjacent_pairs_total']:,} neighbouring pairs, {dg['adjacent_pairs_nonpositive_gap']} with a gap of 0 s or less, {dg['adjacent_pairs_gt_cap']} with a gap above 10 s, {dg['adjacent_pairs_valid']:,} valid, which gives {dg['interior_codas_final']} codas with a valid gap on both sides.",
        f"- **S01** `sperm-whale-dialogues.csv` (SHA-256 `{shas['s01_dialogues']}`): {ls['s01_dialogues']['total_rows']:,} rows, {ls['s01_dialogues']['whale1_rows']:,} with `Whale == 1`, {ls['s01_dialogues']['eligible_rows']:,} usable ({ls['s01_dialogues']['dropped_bad_timing_or_clicks']} dropped for length or clicks), {s01['diagnostics']['n_demeaned']} codas with a valid gap on both sides in {s01['diagnostics']['kept_strata']} excerpts.",
        "- **Not used:** `S01/DominicaCodas.csv`, S02, S03 and S782M have no column with the start time of a coda. The scripts do not open them.",
        "",
        "## 3. All runs, coda length",
        "",
        "### 3.1 Planned",
        "",
        *run_table(data, [k for k in a if k not in added], FAULTY),
        "",
        "Clusters are the units drawn in the bootstrap and flipped in the permutation test. They are dates in S19A. In the three faulty S01 rows they are excerpts.",
        "",
        "### 3.2 Added after scoring",
        "",
        *run_table(data, added, ADDED_NOTES),
        "",
        "### 3.3 Intervals that leave out zero",
        "",
        f"{len(a)} runs with four differences each were looked at, without a correction for the number of looks. **None meets the planned p < .01 rule.** The smallest p of all is {fmt(smallest_p(data), 4, False)}. These intervals leave out zero:",
        "",
        "| Run | Measure | Difference (95% CI) | `p_rev` | In the plan |",
        "| --- | --- | --- | ---: | --- |",
        *(
            f"| `{n}` | {MEASURES[k]} | {fmt(a[n]['point'][k])} `{fmt_ci(a[n]['bootstrap_95ci'][k])}` | {fmt(a[n]['time_reversal_perm_p'][k], 4, False)} | "
            + ("added after scoring" if n in added else FAULTY.get(n, "yes")) + " |"
            for n, k in off_zero(data)
        ),
        "",
        "The signs do not agree: negative for the click count in both tables and for start to start in S19A, positive for length at 20 s in S01.",
        "",
        "## 4. One date left out at a time, primary run",
        "",
        f"`Delta_asym` goes from `{fmt(lodo['delta_asym_min'])}` to `{fmt(lodo['delta_asym_max'])}` and `Delta_asym_partial` from `{fmt(lodo['delta_asym_partial_min'])}` to `{fmt(lodo['delta_asym_partial_max'])}`. "
        f"The date that moves the raw difference most is {raw_move['dropped_date']} (to `{fmt(raw_move['delta_asym'])}`). For the partial difference it is {part_move['dropped_date']} (to `{fmt(part_move['delta_asym_partial'])}`).",
        "",
        *group_table("Date left out", [{**r, "group": r["dropped_date"], "n": r["n_dropped"]} for r in lodo["per_date"]]),
        "",
        "Here `n` is the number of codas left out.",
        "",
        "## 5. By whale and by coda type, primary run, `n >= 30`",
        "",
        "### 5.1 By whale",
        "",
        "Centred within date and tag. Each tag has one whale, so these are correlations.",
        "",
        *group_table("Whale", b["S19A_PRIMARY_PER_WHALE"]),
        "",
        "### 5.2 By coda type",
        "",
        "**As planned.** Centred within date and tag over all types, then split by type without centring again. **These values are not correlations.** They also hold the distance of the type from the mean of its tag.",
        "",
        *group_table("Coda type", b["S19A_PRIMARY_PER_TYPE"]),
        "",
        "**Added after scoring, centred within date, tag and type.** Groups with one coda drop out.",
        "",
        *group_table("Coda type", b["ADDED_PER_TYPE_CENTRED"]),
        "",
        "**Added after scoring, planned values centred once more over the whole type.** Differences between dates and tags stay in.",
        "",
        *group_table("Coda type", b["ADDED_PER_TYPE_REGROUPED"]),
        "",
        "## 6. The rule of the plan",
        "",
        "| Direction | Raw difference | Partial difference | Same sign in all sensitivity runs |",
        "| --- | --- | --- | --- |",
        *(
            f"| {label} | " + " | ".join("met" if ok else "not met" for ok in ver[key].values()) + " |"
            for label, key in (("Gap before (planning)", "planning_criteria"), ("Gap after (recovery)", "recovery_criteria"))
        ),
        "",
        "The first two columns ask for a 95% interval on one side of zero and p < .01. Verdict: " + f"**`{ver['verdict']}`**.",
        "",
        "## 7. Corrections to the plan and to the first report, 27 December 2026",
        "",
        *[x.replace("(PLAN)", "(plan.md)") for x in corrections(data)],
        "",
        "## 8. Matching rules",
        "",
        *matching_rules(data),
        "",
    ]
    return "\n".join(lines)


def render_theory_note(data: dict) -> str:
    ver, a = data["verdict"], data["analyses"]
    p, wt = a["S19A_PRIMARY"], a["S19A_WITHIN_TYPE"]
    pt, ci = p["point"], p["bootstrap_95ci"]
    whales = data["breakdowns"]["S19A_PRIMARY_PER_WHALE"]
    w_pos = sum(w["delta_asym"] > 0 for w in whales)
    raw_move, part_move = most_moved(p, "delta_asym"), most_moved(p, "delta_asym_partial")
    here = "../../experiments/pre-post-pause-asymmetry"
    r5 = next(r for r in data["breakdowns"]["ADDED_PER_TYPE_CENTRED"] if r["group"] == "5R1")

    def row(label: str, name: str) -> str:
        r = a[name]
        return (
            f"| {label} | {r['diagnostics']['n_demeaned']} | {fmt(r['point']['r_pre'], 3)} | {fmt(r['point']['r_post'], 3)} | "
            f"{diff(r)} | {diff(r, 'delta_asym_partial')} |"
        )

    lines = [
        "# T-3593 · Is the gap before a coda tied to its length more than the gap after it?",
        "",
        f"[PR #3593]({REPO}/pull/3593) · {CREDIT} · 2026-12-26, corrected 2026-12-27",
        "",
        f"[Plan]({here}/plan.md), frozen in [`{PLAN_COMMIT[:9]}`]({REPO}/commit/{PLAN_COMMIT}) · [Full report]({here}/report.md) · [Results]({here}/results.json) · [Replay](../../experiments/README.md#t-3593-gaps-before-and-after-a-coda-and-its-length)",
        "",
        f"**Not shown.** The verdict is `{ver['verdict']}`. The plan gives it to every result that does not meet its rule, so it does not mean that the two gaps are equal. "
        f"The difference is {diff(p)}. With the length of the neighbouring coda held fixed it is {diff(p, 'delta_asym_partial')}. A moderate difference in either direction is not excluded. "
        "The work is exploratory and changes no discovery and no progress bar.",
        "",
        "## Question",
        "",
        "A speaker may need more time before a long phrase (planning) or after it (recovery). In a run of codas labelled as one whale's, is the gap before a coda tied to the length of that coda more, or less, than the gap after it?",
        "",
        "## Data and measure",
        "",
        "[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant), codas with `Focal == 1`, "
        f"{p['diagnostics']['n_demeaned']} codas on {p['diagnostics']['n_dates']} dates with a gap of at most 10 s on both sides. "
        "[S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al., Gero and the Dominica Sperm Whale Project) lists about 96% of the same codas, so it is a check of the table and not a second sample.",
        "",
        "A gap is the time from the end of one `Focal` coda to the start of the next one on the same tag. `r_pre` is the correlation of the log gap before a coda with the log length of the coda, `r_post` the same for the gap after it. The difference is `r_pre - r_post`. Intervals draw dates. The p value comes from turning the time order around, date by date.",
        "",
        "## Result",
        "",
        "| Run | Codas | `r_pre` | `r_post` | Difference | Partial difference |",
        "| --- | ---: | ---: | ---: | --- | --- |",
        row("**S19A, planned main run**", "S19A_PRIMARY"),
        row("S19A, centred within coda type, planned", "S19A_WITHIN_TYPE"),
        row("S01 by excerpt, planned, faulty clusters", "S01_OVERLAP_CAP10"),
        row("S01 by excerpt, real dates, added after scoring", "S01_BY_EXCERPT_CAP10"),
        row("S01 by tag, real dates, added after scoring", "S01_BY_TAG_CAP10"),
        row("S19A, start to start, added after scoring", "S19A_START_TO_START"),
        row("S19A, end to end, added after scoring", "S19A_END_TO_END"),
        row("S19A, no coda above 10 clicks, added after scoring", "S19A_NO_LONG_CODA"),
        row("S19A, no other whale's coda during the three, added after scoring", "S19A_NO_OTHER_CODA"),
        "",
        f"**None meets the planned p < .01 rule**, but not every interval contains zero. In S19A the raw difference for the click count is {diff(p, 'delta_asym_clicks')}, and at gaps up to 5 s it is {diff(a['S19A_CAP5'], 'delta_asym_clicks')}. "
        f"In S01 at gaps up to 20 s the difference for length is {diff(a['S01_BY_EXCERPT_CAP20'])} and the partial one {diff(a['S01_BY_EXCERPT_CAP20'], 'delta_asym_partial')} (by excerpt, real dates, added after scoring; the planned run gave p "
        f"{fmt(a['S01_OVERLAP_CAP20']['time_reversal_perm_p']['delta_asym'], 3, False)} and {fmt(a['S01_OVERLAP_CAP20']['time_reversal_perm_p']['delta_asym_partial'], 3, False)}). These signs differ: negative for the click count in both tables (S01 at 5 s), positive for length in S01. "
        f"The [report]({here}/report.md#33-intervals-that-leave-out-zero) lists all of them. The smallest p of {len(a)} runs is {fmt(smallest_p(data), 3, False)}.",
        "",
        f"Of {len(whales)} whales with at least 30 codas, {w_pos} have a positive and {len(whales) - w_pos} a negative difference. Leaving out {raw_move['dropped_date']} moves the raw difference most (to {fmt(raw_move['delta_asym'], 3)}). Leaving out {part_move['dropped_date']} moves the partial one most (to {fmt(part_move['delta_asym_partial'], 3)}).",
        "",
        "## Other explanations",
        "",
        f"- **Arithmetic, the strongest one.** A gap is the time from start to start minus the length of a coda. Neighbouring lengths are close to each other (r {fmt(pt['r_autocorr_dur'], 2)}). If starts come at a steady pace, long codas leave short gaps on both sides, and no whale has to plan or recover. From start to start the two correlations are {fmt(a['S19A_START_TO_START']['point']['r_pre'], 3)} and {fmt(a['S19A_START_TO_START']['point']['r_post'], 3)}, from end to end {fmt(a['S19A_END_TO_END']['point']['r_pre'], 3)} and {fmt(a['S19A_END_TO_END']['point']['r_post'], 3)}, against {fmt(pt['r_pre'], 3)} and {fmt(pt['r_post'], 3)} for the gaps. These two measures have their own arithmetic: each contains the coda on one side.",
        f"- **Turn-taking.** In {data['added_counts']['triples_with_other_coda_start']} of {p['diagnostics']['interior_codas_final']} cases a coda labelled as another whale's starts between the start of the first and the end of the last of the three codas. The gap may be the time of another voice. {p['diagnostics']['interior_codas_final'] - data['added_counts']['triples_with_other_coda_start']} cases have none. {a['S19A_NO_OTHER_CODA']['diagnostics']['dropped_singleton_strata']} tags with a single case drop out, and the {a['S19A_NO_OTHER_CODA']['diagnostics']['n_demeaned']} left keep the negative correlations and show no clear difference.",
        f"- **Mix of coda types.** Centred within type and pooled over all types, both correlations are near zero ({fmt(wt['point']['r_pre'], 3)} and {fmt(wt['point']['r_post'], 3)}). This does not hold for each type: `5R1` keeps {fmt(r5['r_pre'], 3)} before and {fmt(r5['r_post'], 3)} after ({r5['n']} codas, added after scoring). The pooled result fits a mix of types with different lengths and gaps. It does not show that the mix is the cause.",
        f"- **A few long codas.** Without cases that hold a coda of more than 10 clicks the partial difference goes from {fmt(pt['delta_asym_partial'], 3)} to {fmt(a['S19A_NO_LONG_CODA']['point']['delta_asym_partial'], 3)}.",
        "",
        "## S19A and S01 disagree on the sign",
        "",
        f"`r_pre` is {fmt(pt['r_pre'], 3)} in S19A, {fmt(a['S01_BY_TAG_CAP10']['point']['r_pre'], 3)} in S01 centred by tag and {fmt(a['S01_BY_EXCERPT_CAP10']['point']['r_pre'], 3)} in S01 centred by excerpt. The codas are mostly the same. We found two partial reasons.",
        "",
        "- **Centring by excerpt, for S01 only.** An excerpt is short. Its own mean takes away slow changes within a tag, such as a stretch of long codas with short gaps. This is only part of the reason: S19A centred by its own `REC` goes from -0.300 to -0.106 and keeps its sign (972 codas, a side calculation after scoring, not in `results.json` and not in the recount).",
        f"- **Where a coda ends.** {data['added_counts']['s19a_codas_longer_than_same_start_in_s01']} long codas of S19A stand in S01 as two or three shorter ones. On the {a['S19A_SHARED_WITH_S01']['diagnostics']['n_demeaned']} cases that both tables list in the same way, S19A gives `r_pre` {fmt(a['S19A_SHARED_WITH_S01']['point']['r_pre'], 3)}, a difference of {fmt(a['S19A_SHARED_WITH_S01']['point']['delta_asym'], 3)} and a partial difference of {fmt(a['S19A_SHARED_WITH_S01']['point']['delta_asym_partial'], 3)} (added after scoring).",
        "",
        "So the sign of the partial difference depends on how a few long codas are cut.",
        "",
        "## Earlier work",
        "",
        "[T-1105](size-wait.md) and [T-274](long-coda-long-pause.md) asked whether the length of a coda tells when another voice starts. [T-2680](coda-bout-tempo-drift.md) and [T02 pace reset](../current/pace-reset.md) ([#1748](" + f"{REPO}/pull/1748" + ")) asked whether a gap goes with a change of pace. New here: the two gaps around the same coda, both between codas labelled as one whale's, are compared by their link to the length of that coda.",
        "",
        "## Corrections, 27 December 2026",
        "",
        *[x.replace("(PLAN)", f"({here}/plan.md)") for x in corrections(data)],
        "",
        "## Matching rules",
        "",
        *matching_rules(data),
        "",
        "## Limits",
        "",
        f"- {p['diagnostics']['n_dates']} known dates from one place. One date, 2015-03-02, holds {next(r['n_dropped'] for r in p['lodo']['per_date'] if r['dropped_date'] == '2015-03-02')} of {p['diagnostics']['n_demeaned']} codas. Nothing here is a new sample.",
        "- `Focal` is a label in the table. Where there is sound it behaves like a loudness label ([known faults](../../tools/known-faults.md)). We did not check it. Some codas are claimed by two tags. Codas near the surface can be missing, and then a gap looks longer than it was.",
        f"- {len(a)} runs were looked at, {len(data['added_after_scoring'])} of them added after scoring. No correction was made for the number of looks.",
        "- The recount was done by a second program of the same agent with the same plan. Nobody else has repeated it.",
        "- A correlation of times does not show planning, recovery or intent.",
        "- `S01/DominicaCodas.csv`, S02, S03 and S782M have no start times and cannot be used.",
        "",
        "## Next step",
        "",
        "Use recordings from other dates in which the caller was checked on the sound. Fix in advance how long codas are cut, and require the same sign for the gap, from start to start and from end to end. The moments when a whale changes the coda type are one place to look.",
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
