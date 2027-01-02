#!/usr/bin/env python3
"""Write the result page from results.json, so that no number is copied by hand.

  python3 -I experiments/bout-menzerath-compression/render_reports.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

HERE = Path("experiments/bout-menzerath-compression")
UP = "../../experiments/bout-menzerath-compression"
HEAD = (
    "| Run | Codas | {unit} | Dates | Slope (95% limits) | p | Equal-date slope (95% limits) | p | Dates below 0 | Leave one date out |\n"
    "| :--- | ---: | ---: | ---: | :--- | ---: | :--- | ---: | ---: | :--- |"
)


def num(x: float, nd: int = 4) -> str:
    return f"{x:+.{nd}f}".replace("-", "−")


def lim(ci: list[float], nd: int = 4) -> str:
    return f"{num(ci[0], nd)} to {num(ci[1], nd)}"


def slope(d: dict[str, Any], nd: int = 3) -> str:
    return f"{num(d['beta_pooled'], nd)} ({lim(d['boot_ci95_pooled'], nd)}, p {d['perm_p_pooled']:.3f})"


def row(label: str, d: dict[str, Any]) -> str:
    return (
        f"| {label} | {d['n_codas']:,} | {d['n_bouts']:,} | {d['n_dates']} "
        f"| {num(d['beta_pooled'])} ({lim(d['boot_ci95_pooled'])}) | {d['perm_p_pooled']:.4f} "
        f"| {num(d['beta_eq_date'])} ({lim(d['boot_ci95_eq_date'])}) | {d['perm_p_eq_date']:.4f} "
        f"| {d['n_dates_neg']} of {d['n_dates']} | {lim([d['lodo_pooled']['min'], d['lodo_pooled']['max']])} |"
    )


def small_table(name: str, fits: dict[str, Any]) -> list[str]:
    lines = [
        f"| {name} | Codas | Bouts | Dates | Median codas per bout | Slope | Equal-date slope | Dates below 0 |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for key, d in fits.items():
        lines.append(
            f"| `{key}` | {d['n_codas']:,} | {d['n_bouts']:,} | {d['n_dates']} | {d['median_bout_len']:.1f} "
            f"| {num(d['beta_pooled'])} | {num(d['beta_eq_date'])} | {d['n_dates_neg']} of {d['n_dates']} |"
        )
    return lines


def render(res: dict[str, Any]) -> str:
    p19 = res["S19A_primary_duration"]
    s19 = res["S19A_sensitivities"]
    s01 = res["S01_overlap_check"]
    s78 = res["S782M_coarse_file_proxy"]
    med = s78["primary_file_codatype"]
    h = res["hygiene_counts"]
    add = res["added_after_scoring"]
    order = add["order_control"]
    two = add["dates_with_two_or_more_tags"]
    kind = res["S19A_per_type"]["1+1+3"]
    zzz = add["units_below_the_cut"]["ZZZ"]
    shorter = 100 * (1 - 2 ** p19["beta_pooled"])
    checks = res["decision_checks"]

    return "\n".join(
        [
            "# T-3577 · Are codas shorter when a bout holds more of them?",
            "",
            f"**Off Dominica a little: about {shorter:.0f}% shorter when the bout has twice as many codas. No slope is shown outside one coda type, `1+1+3`, and the order of the codas in a bout may explain a part of it. The planned second test, in the Mediterranean, did not show it, but it had to use another measure.**",
            "",
            f"**Planned verdict: `{res['verdict']}`.** All the planned Dominica conditions were met (`s19a_neg_clear` is {str(checks['s19a_neg_clear']).lower()}). The verdict fails on the Mediterranean table (`s782m_neg_clear` is {str(checks['s782m_neg_clear']).lower()}). That table has no times, so its measure is the number of codas per file, and a file is not a bout.",
            "",
            "@lebedevilya with Antigravity, corrected with an AI agent · [#3577](https://github.com/DenisSergeevitch/whales2human/pull/3577) · exploratory, reused recordings · "
            f"[plan]({UP}/plan.md), frozen in `{res['frozen_plan_commit']}` before scoring · [scorer]({UP}/score.py) · [second program]({UP}/check.py) · [all numbers]({UP}/results.json) · "
            "[how to repeat](../../experiments/README.md#t-3577--bout-length-and-coda-duration)",
            "",
            "*Corrected on 27 December 2026 after a review. The verdict and the first numbers are the same. [What changed](#what-changed-after-the-review).*",
            "",
            "## What we compared",
            "",
            "A bout is a row of codas on one tag with at most 10 s from the end of one coda to the start of the next. We keep bouts of two codas or more. "
            "We ask if a coda is shorter when its bout holds more codas, among codas of the same date and the same type. "
            f"The slope is for ln(duration) on ln(number of codas in the bout). A slope of {num(p19['beta_pooled'], 3)} means about {shorter:.0f}% shorter when the number doubles.",
            "",
            f"Limits come from drawing whole dates again ({res['draws']['bootstrap']:,} draws). For p we shuffle the bout lengths among the bouts of one date ({res['draws']['permutation']:,} draws).",
            "",
            f"The main run uses codas labelled `Focal == 1`, compared within a date. The label belongs to a tag and behaves like a label of loudness. It does not prove which whale called (`python3 -I tools/known_faults.py S19A`). "
            f"On {two['all_valid_rows']} of 14 dates the table holds two or three tags. On {two['focal_rows']} dates two or more tags have codas with this label, and on {two['primary_bouts']} dates they have bouts in the main run. So a comparison within a date can mix whales.",
            "",
            "## Sources and credit",
            "",
            "| Source | Researchers | Rows | Used |",
            "| :--- | :--- | ---: | :--- |",
            f"| [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica tags | Assayag, Gero, Paradise and Diamant (2026), recordings by the Dominica Sperm Whale Project | {h['S19A']['raw_rows']:,} | {h['S19A']['valid_focal_rows']:,} valid rows with `Focal == 1` of {h['S19A']['valid_rows']:,} valid rows, 14 dates. {h['S19A']['dropped_ici_hygiene']} rows with a gap under 15 ms left out |",
            f"| [S01](../../SOURCES.md#s01-dominica-dialogues), Dominica dialogues | Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), with Project CETI and the Dominica Sperm Whale Project | {h['S01']['raw_rows']:,} | {h['S01']['valid_focal_rows']:,} rows with `Whale == 1`, 13 dates. Mostly the same codas as S19A, so not a second sample |",
            f"| [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Mediterranean | Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026) | {h['S782M']['raw_rows']:,} | {h['S782M']['clean_dedup_rows']:,} clean rows. {h['S782M']['dropped_contam']} contaminated rows and {h['S782M']['clean_exact_dups_removed']} clean exact copies left out ({h['S782M']['raw_exact_dups']} copies in the raw table) |",
            f"| [S03](../../SOURCES.md#s03-galapagos-codas), Galapagos | Beguš (2026) | {h['S03']['raw_rows']:,} | No slope. The table has no times and no recording names ({h['S03']['valid_rows']:,} valid rows, {h['S03']['n_dates']} dates) |",
            "",
            "## Planned results",
            "",
            "### Dominica, S19A",
            "",
            HEAD.format(unit="Bouts"),
            row("**Main run: `Focal == 1`, 10 s, same date and `guy_coda_type`**", p19),
            row("Mean gap between clicks in place of duration", res["S19A_primary_mean_ici"]),
            row("Bouts cut at 5 s", s19["T_bout_5s"]),
            row("Bouts cut at 20 s", s19["T_bout_20s"]),
            row("10 s from start to start", s19["onset_gap_10s"]),
            row("Single codas kept as bouts of one", s19["min_bout_len_1"]),
            row("The table's own `Bout` column", s19["native_bout_col"]),
            row("Codas on two tags left out (2 ms rule)", s19["cross_tag_dedup"]),
            row("Types from `decision_tree_coda_type`", s19["decision_tree_type"]),
            row("Same number of clicks in place of same type", s19["nClicks_stratum"]),
            row("All whales in the table", s19["all_whales_10s"]),
            "",
            "- **Similar under** a 5 s cut, without the codas on two tags, with the mean gap and with the planned control for position. These runs use mostly the same codas, so they do not repeat the result. The mean gap is no separate check: the type nearly fixes the number of clicks, so it is almost the same measure as duration.",
            f"- **At 20 s the slope is smaller and not distinguishable from zero, nor from the 10 s slope.** The limits are {lim(s19['T_bout_20s']['boot_ci95_pooled'], 3)} and contain {num(p19['beta_pooled'], 3)}. The same holds for the `Bout` column and for the slope in which every date weighs the same.",
            "- **The run with the same number of clicks does not count against the slope.** It puts different types in one group, such as `1+1+3` and `5R1`, so it also measures which type is used. Its limits are wide.",
            "",
            "### Dominica again, S01",
            "",
            "This table has no coda types, so the groups are date and number of clicks.",
            "",
            HEAD.format(unit="Bouts"),
            row("10 s", s01["primary_10s_nClicks"]),
            row("5 s", s01["T_bout_5s_nClicks"]),
            row("20 s", s01["T_bout_20s_nClicks"]),
            row("10 s, bouts inside one `REC` (not in the plan)", s01["within_REC_10s_nClicks"]),
            "",
            "### Mediterranean, S782M: codas per file, not bouts",
            "",
            HEAD.format(unit="Files"),
            row("**Main run: same date and `codatype`**", med),
            row("Same number of clicks", s78["file_nClicks"]),
            row("Types with `codamax` of 0.80 or more", s78["file_codamax_ge_080"]),
            row("Exact copies kept", s78["file_without_dedup"]),
            row("Balearic only", s78["BAL_file_codatype"]),
            row("Greek only", s78["HEL_file_codatype"]),
            "",
            "With the mean gap in place of duration the main run gives exactly the same numbers, because here the type fixes the number of clicks. It is not a second result.",
            "",
            "### By coda type, S19A main run",
            "",
            "Types with 20 codas or more on 3 dates or more, as planned.",
            "",
            *small_table("Type", res["S19A_per_type"]),
            "",
            "### By social unit, S19A main run",
            "",
            "The plan asks for a slope per unit and names no cut. The program shows units with 20 codas or more on 2 dates or more. "
            f"This cut is not in the plan. It hides unit `ZZZ` ({zzz['n_codas']} codas, {zzz['n_dates']} date, slope {num(zzz['beta_pooled'], 3)}) and unit `N`, where no group holds two bout lengths, so it has no slope.",
            "",
            *small_table("Unit", res["S19A_per_unit"]),
            "",
            "## Added after scoring",
            "",
            "None of these runs is in the plan, and none changes the verdict.",
            "",
            HEAD.format(unit="Bouts"),
            row("Same tag and type, 10 s", add["by_tag_10s"]),
            row("Same tag and type, 20 s", add["by_tag_20s"]),
            row("Only `1+1+3`, 10 s", add["only_1+1+3"]),
            row("Without `1+1+3`, 10 s", add["without_1+1+3"]),
            row("Codas on two tags left out by the project's list, 10 s", add["register_dedup"]),
            "",
            f"- **Within one tag** the slope is similar at 10 s. If we shuffle the bout lengths inside a tag and not inside a date, p is {add['by_tag_10s']['perm_p_pooled_within_tag']:.3f} at 10 s and {add['by_tag_20s']['perm_p_pooled_within_tag']:.3f} at 20 s. At 20 s the limits stay below zero but p does not support a slope, so this is unclear.",
            f"- **Without `1+1+3` no slope is shown:** {slope(add['without_1+1+3'])}. This type gives {kind['n_codas']} of the {p19['n_codas']:,} codas.",
            f"- **Codas on two tags.** The planned 2 ms rule leaves out {h['S19A']['cross_tag_dup_rows_dropped']} rows with `Focal == 1`. The project's list, [coda-pairs.csv](../../tools/coda-pairs.md), names {add['register_rows']} of them. With the list the slope is {num(add['register_dedup']['beta_pooled'])}, p {add['register_dedup']['perm_p_pooled']:.3f}.",
            "",
            "### The planned control for position cannot rule out drift inside a bout",
            "",
            f"The control is the place of a coda in its bout, from −0.5 for the first to +0.5 for the last. With it the slope is {num(p19['pos_controlled']['beta_len_given_pos'])}. "
            f"But every bout runs over the same range, so this place hardly goes with the number of codas (r = {num(order['r_pos_norm_with_len'], 3)}). The order number does (r = {num(order['r_ln_order_with_len'], 2)} for its log), because only long bouts have a tenth coda.",
            "",
            "We put a pure drift in place of the durations, −0.05 × ln(order), with no effect of the bout length:",
            "",
            "| Slope on bout length | No control | Planned control | Control ln(order) |",
            "| :--- | ---: | ---: | ---: |",
            f"| Pure drift | {num(order['drift_only_raw'])} | {num(order['drift_only_given_pos_norm'])} | {order['drift_only_given_ln_order']:.4f} |",
            f"| Real durations | {num(p19['beta_pooled'])} | {num(p19['pos_controlled']['beta_len_given_pos'])} | {num(order['real_given_ln_order'])} |",
            "",
            f"So the planned control passes a slope that is only drift. With ln(order) a slope of {num(order['real_given_ln_order'], 3)} is left on the real data. We give no limits for it. "
            "[T-2680](coda-bout-tempo-drift.md) looked for drift from the start to the end of a bout on the same dates and found none that is clear, but a small one fits its limits.",
            "",
            "## What this cannot exclude",
            "",
            "Added after scoring.",
            "",
            "- **Order in the bout.** Codas may get shorter one after the other, whatever the final number is. See the control above.",
            "- **Which whale wore the tag, and which whale called.** Whales may differ in tempo and in how long they go on. The run within one tag removes only the first part, because `Focal` does not prove the caller.",
            "- **Something else that changes both,** such as depth, a partner that answers or what the whales do at that time. We did not measure it.",
            "- **Missing annotation.** A gap in the list is not silence. The table lists few calls while the whale is at the surface ([T-1653](../../experiments/listing-share/README.md)), and a missing coda can split one bout into two.",
            "- **Another group of whales.** All codas with times are from Dominica. [T-1298](../current/longer-faster.md) asked another question, if codas with more clicks have shorter gaps, and the answer differed between groups.",
            "",
            "## Notes on the plan, 27 December 2026",
            "",
            "The plan stays as it was frozen. These points in it, or in the program, need a note.",
            "",
            "- The plan calls the S19A codas a “within-whale cohort” of a “focal whale”. Read: codas labelled `Focal == 1`, compared within a date.",
            "- The plan says the position control tests if drift explains the slope. It cannot, see above.",
            "- Not in the plan and not marked at first: the S01 run inside one `REC` (it gives the same slope as the run by tag) and the cut for units (20 codas, 2 dates).",
            "",
            "## What changed after the review",
            "",
            "- The first version said that the slope “vanishes” or “becomes null” at 20 s, that it was “replicated by” other runs of the same codas, that it was a “within-whale signal” and that it was “not an artifact” of drift. The numbers do not support these words.",
            "- It did not say plainly that the planned Dominica conditions were all met.",
            "- The runs under “Added after scoring” and the section on what we cannot exclude are new. The second program now compares every value in the results file.",
            "- The tables of the former `report.md` are now on this page, with four decimals. The results file has six.",
            "",
            "## Next",
            "",
            "Test `1+1+3` on new recordings with coda times and known callers, with bouts cut at 10 s. Fix ln(order) as a control before scoring.",
            "",
        ]
    )


def main() -> None:
    res = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    page = Path(res["destination"])
    page.write_text(render(res), encoding="utf-8")
    print(f"Wrote {page}")


if __name__ == "__main__":
    main()
