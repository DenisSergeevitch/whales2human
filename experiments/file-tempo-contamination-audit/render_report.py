"""Programmatically generate the T-1882 file-tempo contamination audit report from results.json.

Standard library only (Python 3.11+). Reads experiments/file-tempo-contamination-audit/results.json
and seas.json (the comparison of the two seas, added 27 December 2026) and writes theories/current/file-tempo-contamination-audit.md (or theories/failed/ if collapsed).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def pct(val: float | None) -> str:
    return "NA" if val is None else f"{val * 100:.2f}%"


def pval(val: float | None) -> str:
    return "NA" if val is None else f"{val:.4f}"


def fmt_range(lo: float | None, hi: float | None) -> str:
    if lo is None or hi is None:
        return "NA"
    return f"{lo * 100:.2f}–{hi * 100:.2f}%"


def points(val: float, digits: int = 1) -> str:
    return f"{val * 100:+.{digits}f}".replace("-", "−")


def seas_section(seas: dict) -> list[str]:
    names = {
        "main": "**Both filters**",
        "without_date_in_both_seas": "Without the two dates recorded in both seas",
        "second_copies_out": "Only second copies of double rows left out ([T-3340](../../experiments/mediterranean-repeats/README.md))",
        "no_filter": "All calls, no filter",
    }
    rows = []
    for key, name in names.items():
        run = seas["runs"][key]
        for measure, label in (("equal_dates", "equal dates"), ("pooled", "pooled")):
            m = run[measure]
            rows.append(
                f"| {name}, {label} | {run['dates']['BAL']} / {run['dates']['HEL']} | {pct(m['BAL'])} | {pct(m['HEL'])} | "
                f"{points(m['difference'], 2)} | {points(m['difference_range'][0])} to {points(m['difference_range'][1])} | "
                f"{pval(m['p_seas_shuffled'])} | {pval(m['p_files_shuffled'])} |"
            )
    main = seas["runs"]["main"]
    eq, po = main["equal_dates"], main["pooled"]
    if eq["shown"] or po["shown"]:
        raise SystemExit("The text below says that no difference is shown. Rewrite it.")
    po_shared = seas["runs"]["without_date_in_both_seas"]["pooled"]
    return [
        "## Do the two seas differ?",
        "",
        "Added on 27 December 2026, after the results above were known, so exploratory. "
        "The plan was committed before these programs ran, but a rough result for equal dates was already known. "
        "[Plan](../../experiments/file-tempo-contamination-audit/seas-plan.md) · "
        "[program](../../experiments/file-tempo-contamination-audit/seas.py) · "
        "[output](../../experiments/file-tempo-contamination-audit/seas.json) · "
        "[second program](../../experiments/file-tempo-contamination-audit/seas_check.py). "
        "@sergey-nechaev had [tested equal dates in review](https://github.com/DenisSergeevitch/whales2human/pull/3185#issuecomment-8095428863) "
        "and proposed softer wording.",
        "",
        "**Neither measure shows a difference, and the ranges are too wide to exclude a large one.**",
        "",
        "| Calls and measure | Dates, Balearic / Hellenic | Balearic | Hellenic | Difference, points | 95% range | p, sea names shuffled over dates | p, files shuffled inside visits |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *rows,
        "",
        f"- **The date is the unit.** The range draws the dates of each sea again, {seas['draws']:,} times. The first p deals the names "
        f"of the seas anew to the dates, {seas['draws']:,} times. Both p values are two-sided.",
        f"- **The last column asks less.** It keeps the recorded dates and shuffles only the files, {seas['file_draws']:,} times. "
        f"There the pooled gap is larger than chance usually gives (p = {pval(po['p_files_shuffled'])}). So these recordings may differ, "
        f"which does not show that other dates would. Without the two dates recorded in both seas it is p = {pval(po_shared['p_files_shuffled'])}.",
        "- **Corrected on 27 December 2026 after review.** The plan leaves out every date recorded in both seas. Our first run left out only "
        "23 July 2006, the one date with comparisons in both, and kept 24 July 2006. It gave +18.22 points with equal dates (p = 0.1250, files 0.0955) "
        "and +10.45 pooled (p = 0.1751, files 0.0590).",
        f"- **Single dates weigh much in the pooled value.** The largest date gives {main['largest_date']['BAL']} of {main['comparisons']['BAL']} Balearic "
        f"and {main['largest_date']['HEL']} of {main['comparisons']['HEL']} Hellenic comparisons. With dates drawn again the pooled "
        f"agreement is {fmt_range(*po['BAL_range'])} in the Balearic and {fmt_range(*po['HEL_range'])} in the Hellenic calls. "
        "Both ranges include 50%.",
        f"- **No single date makes the difference.** Leaving out any one date gives {points(eq['one_date_left_out'][0])} to "
        f"{points(eq['one_date_left_out'][1])} points with equal dates and {points(po['one_date_left_out'][0])} to "
        f"{points(po['one_date_left_out'][1])} pooled.",
        "- **Which measure comes first.** The first plan calls a filter primary, not a measure. Its condition for the two seas (C4) uses "
        "equal dates only, and [T-1882](file-tempo.md) planned equal dates and added pooling afterwards.",
        "",
        "The two sets of recordings come from partly different years and share no group. Even a clear difference would not show a dialect.",
        "",
    ]


def render(data: dict, seas: dict) -> str:
    sub = data["subsets"]
    b0 = sub["BASELINE_UNFILTERED"]
    b1 = sub["BASELINE_UNFILTERED_DIFF_CLICKS"]
    cl = sub["CLEAN_ONLY"]
    c8 = sub["CONF80_ONLY"]
    pr = sub["CLEAN_AND_CONF80"]
    pd = sub["CLEAN_AND_CONF80_DIFF_CLICKS"]
    ba = sub["BAL_CLEAN_CONF80"]
    he = sub["HEL_CLEAN_CONF80"]
    lc = data["load_counts"]
    db = data["dedup_breakdown"]
    verdict = data["verdict"]
    vc = data["verdict_checks"]
    plan_sha = data["frozen_plan_commit"]
    plan_short = plan_sha[:9]
    main = seas["runs"]["main"]
    above = {sea: f"{v:+.0f}".replace("-", "−") for sea, v in main["score_above_half"].items()}
    unfiltered = seas["runs"]["no_filter"]["equal_dates"]
    he_sd = (he["perm_equal_date_null_mean"] - he["equal_date_mean"]) / he["perm_equal_date_null_sd"]

    table_rows = []
    labels = {
        "BASELINE_UNFILTERED": "`BASELINE_UNFILTERED` (T-1882 main)",
        "BASELINE_UNFILTERED_DIFF_CLICKS": "`BASELINE_UNFILTERED_DIFF_CLICKS` (T-1882 guard)",
        "CLEAN_ONLY": "`CLEAN_ONLY` (`codacontam == clean`)",
        "CONF80_ONLY": "`CONF80_ONLY` (`codamax >= 0.80`)",
        "CLEAN_AND_CONF80": "**`CLEAN_AND_CONF80` (Primary T-2168 gate)**",
        "CLEAN_AND_CONF80_DIFF_CLICKS": "`CLEAN_AND_CONF80_DIFF_CLICKS` (Diff-clicks guard)",
        "BAL_CLEAN_CONF80": "`BAL_CLEAN_CONF80` (Balearic LOO)",
        "HEL_CLEAN_CONF80": "`HEL_CLEAN_CONF80` (Hellenic LOO)",
    }
    for key in data["subset_order"]:
        s = sub[key]
        table_rows.append(
            f"| {labels[key]} | {s['dates']} | {s['file_pairs']} | "
            f"{s['agree']} / {s['opposite']} / {s['tie']} ({s['type_pairs']}) | "
            f"{pct(s['equal_date_mean'])} | {pval(s['perm_equal_date_p'])} | "
            f"{pct(s['pooled_mean'])} | {pval(s['perm_pooled_p'])} | "
            f"{fmt_range(s['lodo_min'], s['lodo_max'])} |"
        )

    null_rows = []
    for key in data["subset_order"]:
        s = sub[key]
        null_rows.append(
            f"| `{key}` | {pct(s['perm_equal_date_null_mean'])} ({pct(s['perm_equal_date_null_sd'])}) | "
            f"{pct(s['perm_equal_date_null_p95'])} | {s['perm_equal_date_ge_count']}/{s['perm_draws']} | "
            f"{pct(s['perm_pooled_null_mean'])} ({pct(s['perm_pooled_null_sd'])}) | "
            f"{pct(s['perm_pooled_null_p95'])} | {s['perm_pooled_ge_count']}/{s['perm_draws']} | "
            f"{fmt_range(s['boot_ci95_low'], s['boot_ci95_high'])} |"
        )

    lines = [
        f"# File-tempo contamination, confidence, and dialect-LOO audit of T-1882",
        "",
        f"@lebedevilya · 25 December 2026, corrected 27 December 2026 with an AI agent · pre-registered audit (exploratory reuse of S782M) · "
        f"[frozen plan `{plan_short}`](../../experiments/file-tempo-contamination-audit/plan.md) · "
        f"[parent T-1882](file-tempo.md)",
        "",
        f"**Pre-registered verdict: `{verdict}`.**",
        "",
        "> **Corrected on 27 December 2026. A difference between the two seas is not shown.** This page said that the pooled signal is "
        "\"driven entirely by a sharp dialect split\", that Hellenic agreement \"reverses below chance\" and that the signal is \"confined entirely to "
        "Balearic recordings\". It had compared each sea with 50% and never the seas with each other. "
        f"The [direct test](#do-the-two-seas-differ) gives {points(main['equal_dates']['difference'])} points with equal dates "
        f"(p = {pval(main['equal_dates']['p_seas_shuffled'])}) and {points(main['pooled']['difference'])} points pooled "
        f"(p = {pval(main['pooled']['p_seas_shuffled'])}). The numbers and the frozen verdict stay. "
        "@sergey-nechaev [pointed this out](https://github.com/DenisSergeevitch/whales2human/pull/3185#issuecomment-8095428863). "
        "How much of the fall under the filters comes from lost comparisons is another question, first measured by @sergey-nechaev in the same comment and studied by @weals-theater in "
        "[#3810](https://github.com/DenisSergeevitch/whales2human/pull/3810) (open).",
        "",
        f"We audited [T-1882](file-tempo.md) on [S782M](../../SOURCES.md#s782m-mediterranean-dialects) "
        f"(`{data['input_filename']}`, SHA-256 `{data['input_sha256']}`) against contamination (`codacontam == clean`), "
        f"type-assignment confidence (`codamax >= 0.80`, the [T-2168](med-asymmetry.md) quality gate), dialect "
        f"leave-one-out (`BAL` vs `HEL`), click-count separation, and an exact within-`(visit, codatype)` file-label "
        f"permutation null (`{pr['perm_draws']}` draws, seed `{pr['perm_seed']}`).",
        "",
        f"Under the primary **`CLEAN_AND_CONF80`** gate (`{pr['retained_calls']:,}` of `{lc['calls']:,}` deduplicated "
        f"calls retained; `{pr['dates']}` dates, `{pr['file_pairs']}` file pairs, `{pr['type_pairs']}` type-pair comparisons), "
        f"`T-1882`'s headline equal-date rank agreement drops from **{pct(b0['equal_date_mean'])}** "
        f"(permutation `p = {pval(b0['perm_equal_date_p'])}`) to **{pct(pr['equal_date_mean'])}** "
        f"(permutation `p = {pval(pr['perm_equal_date_p'])}`, 95% date bootstrap `{fmt_range(pr['boot_ci95_low'], pr['boot_ci95_high'])}`), "
        f"falling below `T-1882`'s `55%` threshold and becoming statistically indistinguishable from the permutation null "
        f"(`{pr['dates_above_50']}` dates above 50%, `{pr['dates_below_50']}` below, `{pr['dates_at_50']}` tied). "
        f"The different-click-count guard under `CLEAN_AND_CONF80` likewise drops from **{pct(b1['equal_date_mean'])}** "
        f"to **{pct(pd['equal_date_mean'])}** (`p = {pval(pd['perm_equal_date_p'])}` equal-date; "
        f"**{pct(pd['pooled_mean'])}**, `p = {pval(pd['perm_pooled_p'])}` pooled).",
        "",
        f"However, the effect does not collapse uniformly to chance: **pooled agreement** under `CLEAN_AND_CONF80` "
        f"rises to **{pct(pr['pooled_mean'])}** (`{pr['agree']}/{pr['type_pairs']}`, permutation `p = {pval(pr['perm_pooled_p'])}`), "
        f"and by count that surplus lies in the Balearic calls (`{above['BAL']}` above half, Hellenic `{above['HEL']}`). "
        f"A difference between the two seas is [not shown](#do-the-two-seas-differ). In the Balearic subset (`BAL_CLEAN_CONF80`, `{ba['dates']}` dates, "
        f"`{ba['file_pairs']}` file pairs, `{ba['type_pairs']}` type pairs), agreement is **{pct(ba['equal_date_mean'])}** "
        f"equal-date (`p = {pval(ba['perm_equal_date_p'])}`) and **{pct(ba['pooled_mean'])}** pooled (`p = {pval(ba['perm_pooled_p'])}`). "
        f"In the Hellenic subset (`HEL_CLEAN_CONF80`, `{he['dates']}` dates, `{he['file_pairs']}` file pairs, `{he['type_pairs']}` type pairs), "
        f"agreement is **{pct(he['equal_date_mean'])}** equal-date, {he_sd:.1f} standard deviations below the shuffled mean (`p = {pval(he['perm_equal_date_p'])}`, "
        f"LODO `{fmt_range(he['lodo_min'], he['lodo_max'])}`) and **{pct(he['pooled_mean'])}** pooled (`p = {pval(he['perm_pooled_p'])}`). "
        "Neither a signal nor a reversal is shown there.",
        "",
        "## Main audit results",
        "",
        "| Subset / Gate | Dates | File pairs | Agree / Opp / Tie (N) | Equal-date | Perm p (eq) | Pooled | Perm p (pool) | LODO range |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *table_rows,
        "",
        "## Permutation null diagnostics and date-bootstrap uncertainty",
        "",
        f"Each row below summarizes the exact within-`(visit, codatype, nclicks)` file-label permutation null "
        f"(`{b0['perm_draws']}` draws, `random.Random({b0['perm_seed']})`), which preserves the exact visit/file-pair "
        f"graph and per-type median distribution while breaking cross-type file ordering, alongside the `T-1882` "
        f"10,000-draw date bootstrap 95% CI (`random.Random(1882)`).",
        "",
        "| Subset | Null eq mean (SD) | Null eq p95 | Null eq ≥ obs | Null pool mean (SD) | Null pool p95 | Null pool ≥ obs | Date boot 95% CI |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *null_rows,
        "",
        *seas_section(seas),
        "## Pre-registered verdict criteria",
        "",
        f"Frozen plan commit `{plan_sha}` defined four strict survival criteria (`SURVIVES_STRICT_GATES`), three "
        f"collapse conditions (`COLLAPSES_UNDER_GATES`), and `PARTIAL_DIALECT_OR_WEIGHT` otherwise:",
        "",
        f"- **C1 (Primary equal-date ≥ 55%, perm p < 0.05, LODO min > 50%, ≥ 10 dates)**: "
        f"{'PASS' if vc['c1_primary_equal_date_pass'] else 'FAIL'} "
        f"(`{pct(pr['equal_date_mean'])}`, `p = {pval(pr['perm_equal_date_p'])}`, LODO min `{pct(pr['lodo_min'])}`, `{pr['dates']}` dates).",
        f"- **C2 (Primary pooled > 50%, perm p < 0.05)**: "
        f"{'PASS' if vc['c2_primary_pooled_pass'] else 'FAIL'} "
        f"(`{pct(pr['pooled_mean'])}`, `p = {pval(pr['perm_pooled_p'])}`).",
        f"- **C3 (Primary different-click-count guard equal-date > 50%, perm p < 0.05, ≥ 5 dates)**: "
        f"{'PASS' if vc['c3_diff_clicks_pass'] else 'FAIL'} "
        f"(`{pct(pd['equal_date_mean'])}`, `p = {pval(pd['perm_equal_date_p'])}`, `{pd['dates']}` dates).",
        f"- **C4 (Both dialects `BAL` and `HEL` equal-date > 50% with ≥ 5 dates)**: "
        f"{'PASS' if vc['c4_both_dialects_pass'] else 'FAIL'} "
        f"(`BAL` `{pct(ba['equal_date_mean'])}` on `{ba['dates']}` dates; `HEL` `{pct(he['equal_date_mean'])}` on `{he['dates']}` dates).",
        f"- **Collapse checks** (support < 10 dates: `{vc['collapse_support']}`; direction ≤ 50%: `{vc['collapse_direction']}`; "
        f"both equal-date and pooled null with eq < 55%: `{vc['collapse_null']}`): none triggered because `C2` passed.",
        "",
        "## Data attrition and interpretation",
        "",
        f"Of `{lc['rows']:,}` raw rows in `S782M`, `{lc.get('intervals', 0)}` had an invalid interval and "
        f"`{lc.get('duplicates', 0)}` belonged to same-date, same-area exact ICI duplicates, leaving `{lc['calls']:,}` "
        f"deduplicated calls (`{db['loc'].get('BAL', 0):,}` `BAL`, `{db['loc'].get('HEL', 0):,}` `HEL`; "
        f"`{db['codacontam'].get('clean', 0):,}` `clean`, `{db['codacontam'].get('contam', 0):,}` `contam`). "
        f"Applying `codamax >= 0.80` retains `{db['conf80_calls']:,}` calls (`CONF80_ONLY`), and intersecting with "
        f"`codacontam == clean` retains `{db['clean_and_conf80_calls']:,}` calls (`CLEAN_AND_CONF80`).",
        "",
        f"Removing contaminated rows alone (`CLEAN_ONLY`) trims equal-date agreement from `{pct(b0['equal_date_mean'])}` "
        f"to `{pct(cl['equal_date_mean'])}` (`p = {pval(cl['perm_equal_date_p'])}`) while pushing pooled agreement to "
        f"`{pct(cl['pooled_mean'])}` (`p = {pval(cl['perm_pooled_p'])}`). Removing low-confidence type assignments alone "
        f"(`CONF80_ONLY`) drops equal-date agreement to `{pct(c8['equal_date_mean'])}` (`p = {pval(c8['perm_equal_date_p'])}`) "
        f"while raising pooled agreement to `{pct(c8['pooled_mean'])}` (`p = {pval(c8['perm_pooled_p'])}`). Applying both "
        f"gates together (`CLEAN_AND_CONF80`) leaves `T-1882`'s equal-date agreement lower than with contaminated or "
        f"low-confidence calls included (`BAL` goes from `{pct(unfiltered['BAL'])}` to `{pct(ba['equal_date_mean'])}`, `HEL` from "
        f"`{pct(unfiltered['HEL'])}` to `{pct(he['equal_date_mean'])}`, and whether the two falls differ was not tested). "
        "Part of the fall comes from having fewer calls: @sergey-nechaev [removed as many calls at random](https://github.com/DenisSergeevitch/whales2human/pull/3185#issuecomment-8095428863) "
        "and got 59.4% on average, about 5 of the 12 points. "
        f"The residual pooled signal (`{pct(pr['pooled_mean'])}`, `p = {pval(pr['perm_pooled_p'])}`) is found in the "
        f"Balearic recordings and not detected in the Hellenic ones (`{ba['file_pairs']}` of `{pr['file_pairs']}` file pairs; `{pct(ba['pooled_mean'])}` pooled, "
        f"`p = {pval(ba['perm_pooled_p'])}`).",
        "",
        "As in `T-1882`, this audit reuses existing `S782M` annotations without caller IDs, clock calibration, or blind "
        "type relabeling; it cannot separate a Balearic-specific recording/clock artifact or repeated caller from a "
        "genuine Balearic tempo shift. Next: test Balearic (`BAL`) file-pair tempo coherence on calibrated, caller-resolved "
        "recordings with independent type assignments, and compare the two seas directly on more Hellenic and Balearic dates.",
        "",
        "## Replay and independent verification",
        "",
        "Save [S782M](../../SOURCES.md#s782m-mediterranean-dialects) outside the checkout as "
        "`$D/S782M/data_MedSpermWhales_AnalysedCodas.csv` (SHA-256 "
        f"`{data['input_sha256']}`). Python 3.11+ stdlib only from the repository root:",
        "",
        "```sh",
        "python3 -I experiments/file-tempo-contamination-audit/score.py \"$D/S782M/data_MedSpermWhales_AnalysedCodas.csv\" \\",
        "  --json-out experiments/file-tempo-contamination-audit/results.json",
        "python3 -I experiments/file-tempo-contamination-audit/check.py \"$D/S782M/data_MedSpermWhales_AnalysedCodas.csv\" \\",
        "  --results experiments/file-tempo-contamination-audit/results.json",
        "python3 -I experiments/file-tempo-contamination-audit/seas.py \"$D/S782M/data_MedSpermWhales_AnalysedCodas.csv\" \\",
        "  --json-out experiments/file-tempo-contamination-audit/seas.json",
        "python3 -I experiments/file-tempo-contamination-audit/seas_check.py \"$D/S782M/data_MedSpermWhales_AnalysedCodas.csv\" \\",
        "  experiments/file-tempo-contamination-audit/seas.json",
        "python3 -I experiments/file-tempo-contamination-audit/render_report.py \\",
        "  --results experiments/file-tempo-contamination-audit/results.json \\",
        "  --seas experiments/file-tempo-contamination-audit/seas.json \\",
        "  --out theories/current/file-tempo-contamination-audit.md",
        "```",
        "",
        "`check.py` has zero imports from `score.py`, uses exact integer nanosecond (`Fraction`) arithmetic and reversed "
        "traversal (label pairs before shared files), and verified all 8 subsets, exact `T-1882` baseline targets, "
        "1,000-draw permutation nulls, and verdict (`CHECK PASS`). `seas_check.py` imports no other program, uses other random "
        "numbers and found the comparison of the seas again (`PASS`).",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render report markdown from results.json.")
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--seas", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    data = json.loads(args.results.read_text(encoding="utf-8"))
    seas = json.loads(args.seas.read_text(encoding="utf-8"))
    md = render(data, seas)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(md, encoding="utf-8")
    print(f"Wrote {args.out} ({len(md)} bytes, verdict={data['verdict']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
