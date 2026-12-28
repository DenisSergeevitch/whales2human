#!/usr/bin/env python3
"""Programmatically generate theories/current/near-collision-cross-ocean.md from results.json.

Standard library only. The result tables are formatted from results.json and, for
the correction of 27 December 2026, from recount-by-year.json beside it. Counts
quoted from other pages are typed.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def pct(rate: float) -> str:
    return f"{100.0 * rate:.3f}%"


def pp(val: float) -> str:
    return f"{val:+.3f} pp"


def fmt_spec_row(label: str, d: dict[str, Any]) -> str:
    if d["status"] != "SCORED":
        return (
            f"| `{label}` | {d['retained_rows']:,} | {d['eligible_panels']:,} | "
            f"{d['qualifying_dates']} | {d['near_pairs']:,} / {d['eligible_pairs']:,} | "
            f"— | — | — | — | `INCONCLUSIVE` ({d.get('reason', '')}) |"
        )
    lodo = f"[{d['min_lodo_excess_pp']:+.3f}, {d['max_lodo_excess_pp']:+.3f}]" if "min_lodo_excess_pp" in d else "—"
    return (
        f"| `{label}` | {d['retained_rows']:,} | {d['eligible_panels']:,} | "
        f"{d['qualifying_dates']} | {d['near_pairs']:,} / {d['eligible_pairs']:,} | "
        f"{pct(d['observed_rate'])} | {pct(d['exact_null_mean'])} | "
        f"{pp(d['excess_pp'])} | `{d['p_one_sided']:.3f}` | {lodo} |"
    )


def atten_pct(coarse_pp: float, fine_pp: float) -> str:
    if coarse_pp <= 0:
        return "n/a"
    return f"{100.0 * (coarse_pp - fine_pp) / coarse_pp:.1f}%"


def fmt_dedup_row(label: str, mode: str, d: dict[str, Any]) -> str:
    lodo = f"[{d['min_lodo_excess_pp']:+.3f}, {d['max_lodo_excess_pp']:+.3f}]"
    return (
        f"| `{label}` | `{mode}` | {d['rows_removed']} | {d['retained_rows']:,} | "
        f"{d['near_pairs']:,} / {d['eligible_pairs']:,} | {pct(d['observed_rate'])} | "
        f"{pct(d['exact_null_mean'])} | {pp(d['excess_pp'])} | `{d['p_one_sided']:.3f}` | {lodo} |"
    )


def fmt_profile_row(label: str, p: dict[str, Any], thresholds: list[str]) -> str:
    cells = [f"{p['thresholds'][t]['obs_over_exp']:.2f}x ({p['thresholds'][t]['observed']:,})" for t in thresholds]
    return f"| {label} | {p['eligible_pairs']:,} | " + " | ".join(cells) + " |"


def fmt_recount_row(label: str, d: dict[str, Any]) -> str:
    return (
        f"| {label} | {d['near_pairs']:,} / {d['eligible_pairs']:,} | {d['exact_null_mean'] * d['eligible_pairs']:.1f} | "
        f"{pp(d['excess_pp'])} | `{d['p_one_sided']:.3f}` | [{d['min_lodo_excess_pp']:+.3f}, {d['max_lodo_excess_pp']:+.3f}] |"
    )


def render(data: dict[str, Any], rc: dict[str, Any]) -> str:
    inp = data["inputs"]
    sp = data["specs"]
    ma = data["matched_audits"]
    ph = data["post_hoc_sensitivities"]
    posthoc = data["posthoc"]
    inv = posthoc["s782m_duplicate_inventory"]
    dedup_eq = posthoc["dedup"]["equal_rows_once"]
    dedup_025 = posthoc["dedup"]["within_0.25ms_once"]
    dp = posthoc["distance_profile"]
    vs = data["verdict_summary"]
    prm = data["parameters"]
    plan_sha = data["frozen_plan_commit"]
    plan_short = plan_sha[:9]

    def dec_dist(d: dict[str, int]) -> str:
        return ", ".join(f"{k} dp: {v:,}" for k, v in d.items())

    s7_base = sp["S782M_BASE"]
    s7_loc = sp["S782M_PLUS_LOC"]
    s7_lu = sp["S782M_PLUS_LOC_UNIT"]
    s7_cb = sp["S782M_CLEAN_BASE"]
    s7_cl = sp["S782M_CLEAN_PLUS_LOC"]
    s7_clu = sp["S782M_CLEAN_PLUS_LOC_UNIT"]
    s7_ct = sp["S782M_CONTAM_BASE"]

    s1_base = sp["S01_BASE"]
    s1_u = sp["S01_PLUS_UNIT"]
    s1_ui = sp["S01_PLUS_UNIT_IDN"]

    s3_base = sp["S03_BASE"]

    m_s7_loc = ma["S782M_MATCHED_LOC"]
    m_s7_lu = ma["S782M_MATCHED_LOC_UNIT"]
    m_s7_hel = ma["S782M_HEL_UNIT"]
    m_s1_u = ma["S01_MATCHED_UNIT"]
    m_s1_ui = ma["S01_MATCHED_UNIT_IDN"]
    m_s1_kn = ma["S01_KNOWN_IDN"]

    ph_b = ph["S01_ALL_DATES_BASE"]
    ph_u = ph["S01_ALL_DATES_PLUS_UNIT"]
    ph_ui = ph["S01_ALL_DATES_PLUS_UNIT_IDN"]

    d7_lu_eq = dedup_eq["S782M_PLUS_LOC_UNIT"]
    d7_lu_025 = dedup_025["S782M_PLUS_LOC_UNIT"]
    d1_ui_eq = dedup_eq["S01_PLUS_UNIT_IDN"]
    d1_ui_025 = dedup_025["S01_PLUS_UNIT_IDN"]

    dp_s7_fc = dp["S782M_FORM_CLICKS"]["thresholds"]
    dp_s7_lu = dp["S782M_PLUS_LOC_UNIT"]["thresholds"]
    dp_s1_fc = dp["S01_FORM_CLICKS"]["thresholds"]
    dp_s1_ui = dp["S01_PLUS_UNIT_IDN"]["thresholds"]
    dp_keys = ["0.25", "1", "2", "4", "8", "16", "24"]
    named = rc["all_one_row"]["PLUS_UNIT_IDN_NAMED"]
    less, less_early = (rc["named_without"][k] for k in ("all_one_row", "years_2005_2012"))

    def left(d: dict[str, Any]) -> str:
        return f"{d['near_pairs']} against {d['exact_null_mean'] * d['eligible_pairs']:.1f} expected, `p = {d['p_one_sided']:.3f}`"


    lines = [
        "# Cross-ocean replication and place/unit/contamination audit of same-date near-collisions (T-2020)",
        "",
        "NEW · @lebedevilya with Antigravity · 2026-12-25 (post-hoc duplicate & distance-profile audit added after scoring, 2026-12-26; [corrected 2026-12-27](#correction-27-december-2026))",
        "",
        f"**Verdict:** `{vs['verdict']}` under the frozen rule ({vs['replicated_count']}/3 corpora replicate at `BASE`: "
        f"`S782M` = {vs['base_replications']['S782M']}, `S01` = {vs['base_replications']['S01']}, "
        f"`S03` = {vs['base_replications']['S03']}), **but post-hoc duplicate auditing shows the `p <= 0.01` residual "
        f"under finest conditioning stands on `S01` alone, in its years 2005–2012 and again in 2014–2016, within a unit only (for named whales it rests on one whale, 5562, in 2005–2012, and is not shown in 2014–2016):** once the {inv['exact_duplicate_rows']} exact-duplicate "
        f"Balearic rows in `S782M` count once (`equal_rows_once`, added after scoring), `S782M_PLUS_LOC_UNIT` drops to "
        f"{pp(d7_lu_eq['excess_pp'])} (`p = {d7_lu_eq['p_one_sided']:.3f} > 0.01`, and {pp(d7_lu_025['excess_pp'])}, "
        f"`p = {d7_lu_025['p_one_sided']:.3f}` at `<= 0.25 ms` dedup), leaving **no robust `S782M` residual at `p <= 0.01`**; "
        f"meanwhile `S01_PLUS_UNIT_IDN` remains significant under both exact-row ({pp(d1_ui_eq['excess_pp'])}, "
        f"`p = {d1_ui_eq['p_one_sided']:.3f}`) and `<= 0.25 ms` ({pp(d1_ui_025['excess_pp'])}, "
        f"`p = {d1_ui_025['p_one_sided']:.3f}`) deduplication.",
        "",
        "## Correction, 27 December 2026",
        "",
        "- **Wrong years.** This page called the rows with slash dates \"2005–2012\" and said that the dates of 2014–2016 have hyphens. "
        "But 1,713 rows of 2015 and 154 of 2016 have slashes too, on five days, four of which are written both ways "
        "([T-2793](../../experiments/one-day-two-names/README.md)). So the primary `S01` numbers, and all that say \"slash dates\" below, mix the two periods. "
        "They stay as frozen. A note inside `results.json` keeps the old label.",
        "- **Withdrawn: the all-dates reading is \"unchanged and even stronger\".** @alitsvin showed in [T-3187](id-coincide.md) "
        "([#3187](https://github.com/DenisSergeevitch/whales2human/pull/3187)) that 312 of its 492 `BASE` hits are one coda heard on two tags, by the "
        "[list](../../tools/coda-pairs.md) of @lemonleks ([#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)). "
        f"With one row per coda {pp(ph_b['excess_pp'])} becomes {pp(rc['all_one_row']['BASE']['excess_pp'])}.",
        "- **Changed: the `p <= 0.01` residual \"stands on `S01` (2005–2012) alone\".** It does stand in these years. "
        "With one row per coda it also stands in 2014–2016, but only within a unit: it rests on rows without a whale's name. "
        "The other two tables have none once equal rows count once, as before.",
        "- **Changed: \"a robust within-unit and within-whale residual survives\".** Within a unit it does. "
        f"For named whales the support was one test with `p = {m_s1_kn['fine']['p_one_sided']:.3f}`, above the limit of 0.01, on slash dates only. "
        f"The fuller sample passes: over all dates, one row per coda, they have {named['near_pairs']} near pairs of {named['eligible_pairs']:,} "
        f"against {named['exact_null_mean'] * named['eligible_pairs']:.1f} expected ({pp(named['excess_pp'])}, `p = {named['p_one_sided']:.3f}`). "
        "This rests mostly on 2005–2012 and on whale 5562: without it `p = "
        f"{less['whale 5562']['p_one_sided']:.2f}` ([below](#one-whale)). So for named whales in general it is not shown. 2014–2016 alone does not show it either. It does not say that a whale repeats itself: a coda marked twice would look the same.",
        "",
        "Recount, added after scoring. [Rules](../../experiments/near-collision-cross-ocean/recount-by-year.md) written before it ran, "
        "with the results of T-3183 and T-3187 known:",
        "",
        "| `S01` sample | Near / eligible pairs | Expected near pairs | Excess | One-sided `p` | Without any one date (pp) |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
        *[
            fmt_recount_row(f"{label}, `{spec}`", rc[name][spec])
            for name, label in (
                ("slash_one_row", "Slash dates, one row per coda"),
                ("years_2005_2012", "2005–2012"),
                ("years_2014_2016_one_row", "2014–2016, one row per coda"),
            )
            for spec in ("BASE", "PLUS_UNIT", "PLUS_UNIT_IDN")
        ],
        "",
        "**Named whales and rows without a name.** Added after the recount, after a review. `IDN` 0 means that no name is given, and `PLUS_UNIT_IDN` "
        "puts all such rows of a unit into one group. It splits exactly into these two parts:",
        "",
        "| `PLUS_UNIT_IDN` | Near / eligible pairs | Expected near pairs | Excess | One-sided `p` | Without any one date (pp) |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
        *[
            fmt_recount_row(f"{label}, {part}", rc[name][f"PLUS_UNIT_IDN_{key}"])
            for name, label in (
                ("all_one_row", "All dates, one row per coda"),
                ("years_2005_2012", "2005–2012"),
                ("years_2014_2016_one_row", "2014–2016, one row per coda"),
            )
            for key, part in (("NAMED", "named whales"), ("UNNAMED", "no name"))
        ],
        "",
        "- **2005–2012:** the excess is there in both parts, for named whales by one whale (see below). For them `p` is 0.010 with 999 shuffles at the fixed seed, exactly at the limit. "
        "One run of the same test in `score.py` with 19,999 shuffles and seed 1 gives 0.00745. It was added after the review and is not in the saved output.",
        f"- **2014–2016:** it is there only without a name. {rc['years_2014_2016_one_row']['PLUS_UNIT_IDN_NAMED']['eligible_pairs']} pairs of named whales "
        "are few, so this does not show that named whales have none.",
        "- **Without a name another cause is open:** different whales of one unit called on different days. Then two calls of one day are more often by the same whale, "
        "and more alike, than two calls of different days.",
        "",
        "<a id=\"one-whale\"></a>**One whale carries the result for named whales.** Added on 27 December after a review by @crimeacs in "
        "[#3843](https://github.com/DenisSergeevitch/whales2human/pull/3843), who found it with a separate program. The checks were chosen after the score was seen. "
        "Same test and seed, with 9,999 shuffles:",
        "",
        "| Named whales | All dates, one row per coda | 2005–2012 |",
        "| --- | --- | --- |",
        *[
            f"| {label} | {left(less[k])} | {left(less_early[k])} |"
            for k, label in (
                ("nothing", "All"),
                ("whale 5562", "Without whale 5562 of unit U"),
                ("2010-02-11", "Without 11 February 2010"),
                ("2010-03-04", "Without 4 March 2010"),
            )
        ],
        *[
            f"| Without any one of the other whales | `p` {a['min_p']:.3f} to {a['max_p']:.3f} | `p` {b['min_p']:.3f} to {b['max_p']:.3f} |"
            for a, b in [(less["any other whale"], less_early["any other whale"])]
        ],
        "",
        f"5562 has {less['nothing']['near_pairs'] - less['whale 5562']['near_pairs']} of the {less['nothing']['near_pairs']} near pairs. "
        "Without it the count is still above the expected one, but it does not pass the limit of 0.01, and neither does it without one of the two days. These two days move `p` most. Over all dates some other single days or whales also lift it above 0.01, at most to 0.026, but only without 5562 is it above 0.1. @crimeacs also found that with a limit of 10 ms the excess stays without 5562 (`p = 0.0005`), so this holds for the 2 ms rule. We got the same. The 0.026 and the 10 ms result come from checks during the review and are not in the saved output. "
        "The last column of the table above shows only that the excess stays positive.",
        "",
        "**How to read the counts.** The two periods do not add up to the counts for all dates (`BASE` 96 and 45, not 143). Panels are built anew for each period "
        "and need two dates in it. For the same reason the rules say 97 for 2005–2012, counted in the panels of all dates. "
        "An excess in points depends on how the pairs are spread over groups and dates, so do not compare the periods by it.",
        "",
        "The list has no pair in 2005–2012, because it needs two tags with a clock. So doubles of those years, if there are any, are still in, and the list can miss one in 2014–2016. "
        "Of the 32 slash rows left out, 28 have their other row under a hyphen date. If these 28 stay, `PLUS_UNIT_IDN` gives "
        f"{pp(rc['slash_one_row_inside']['PLUS_UNIT_IDN']['excess_pp'])} (`p = {rc['slash_one_row_inside']['PLUS_UNIT_IDN']['p_one_sided']:.3f}`).",
        "",
        "**`S782M`.** [T-3340](../../experiments/mediterranean-repeats/README.md) by @sergey-nechaev "
        "([#3340](https://github.com/DenisSergeevitch/whales2human/pull/3340)) lists 33 codas that stand twice. 26 of them are our 19 exact and 7 near pairs. "
        "The other seven differ by 1 to 8 ms and were found by their place in the recording, six on 19 July 2005 and one on 8 June 2021. "
        "We did not leave these seven out. Use the longer list.",
        "",
        "## Question",
        "",
        "Does the same-date `<= 2 ms` coda near-collision excess reported in "
        "[T-2020](s02-collision.md) ([#2020](https://github.com/DenisSergeevitch/whales2human/pull/2020)) "
        "on S02 Pacific codas replicate across three independent ocean-basin coda catalogues — "
        "Mediterranean [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Eastern Caribbean "
        "[S01](../../SOURCES.md#s01-dominica-dialogues), and Galápagos 2023 "
        "[S03](../../SOURCES.md#s03-galapagos-codas) — and how much of the excess is accounted for by "
        "location (`loc`), social unit (`socunit` / `Unit`), individual identity (`IDN`), or "
        "contamination (`codacontam`)?",
        "",
        "As in T-2020, a near-collision means every corresponding inter-click interval (ICI) differs "
        "by at most 0.002 s inclusive. It is a catalogue collision audit and does not establish that "
        "either row is a copy, false mark, or annotation error.",
        "",
        "## Pre-registered protocol and inputs",
        "",
        f"The selection rules, panel keys, 999 panel-wise date-label permutations (fixed seed `{prm['seed']}`), "
        f"exact permutation expectation, leave-one-date-out bounds, and verdict rule were frozen in "
        f"[plan.md](../../experiments/near-collision-cross-ocean/plan.md) at standalone commit `{plan_short}` "
        f"(`{plan_sha}`) before any scoring code was written or executed. All three CSVs were verified "
        f"against pinned SHA-256 digests and kept outside Git:",
        "",
        "| Source | File | Pinned SHA-256 | Total rows | Admitted | Excluded | Max ICI decimal places (admitted) |",
        "| --- | --- | --- | ---: | ---: | --- | --- |",
        f"| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | `{inp['S782M']['filename']}` | `{inp['S782M']['sha256'][:16]}…` | {inp['S782M']['total_rows']:,} | {inp['S782M']['admitted_rows']:,} | `{inp['S782M']['excluded']}` | {dec_dist(inp['S782M']['max_decimal_places'])} |",
        f"| [S01](../../SOURCES.md#s01-dominica-dialogues) | `{inp['S01']['filename']}` | `{inp['S01']['sha256'][:16]}…` | {inp['S01']['total_rows']:,} | {inp['S01']['admitted_rows']:,} | `{inp['S01']['excluded']}` | {dec_dist(inp['S01']['max_decimal_places'])} |",
        f"| [S03](../../SOURCES.md#s03-galapagos-codas) | `{inp['S03']['filename']}` | `{inp['S03']['sha256'][:16]}…` | {inp['S03']['total_rows']:,} | {inp['S03']['admitted_rows']:,} | `{inp['S03']['excluded']}` | {dec_dist(inp['S03']['max_decimal_places'])} |",
        "",
        "## Primary pre-registered results",
        "",
        "| Specification | Retained rows | Panels | Dates | Near / Eligible pairs | Observed | Exact null | Excess | One-sided `p` | LODO excess range (pp) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
        fmt_spec_row("S782M_BASE", s7_base),
        fmt_spec_row("S782M_PLUS_LOC", s7_loc),
        fmt_spec_row("S782M_PLUS_LOC_UNIT", s7_lu),
        fmt_spec_row("S782M_CLEAN_BASE", s7_cb),
        fmt_spec_row("S782M_CLEAN_PLUS_LOC", s7_cl),
        fmt_spec_row("S782M_CLEAN_PLUS_LOC_UNIT", s7_clu),
        fmt_spec_row("S782M_CONTAM_BASE", s7_ct),
        fmt_spec_row("S01_BASE", s1_base),
        fmt_spec_row("S01_PLUS_UNIT", s1_u),
        fmt_spec_row("S01_PLUS_UNIT_IDN", s1_ui),
        fmt_spec_row("S03_BASE", s3_base),
        "",
        "### Key findings from the primary specifications",
        "",
        f"1. **Cross-ocean replication at `BASE` (2/3 pass the pre-registered `p <= 0.01` & LODO `> 0` gate, "
        f"with `S782M` strongly inflated by exact Balearic duplicates):** "
        f"Under the frozen rules, `S782M_BASE` gives {s7_base['near_pairs']:,}/{s7_base['eligible_pairs']:,} "
        f"({pct(s7_base['observed_rate'])} vs {pct(s7_base['exact_null_mean'])} exact null, "
        f"**{pp(s7_base['excess_pp'])}**, `p = {s7_base['p_one_sided']:.3f}`, LODO "
        f"`[{s7_base['min_lodo_excess_pp']:+.3f}, {s7_base['max_lodo_excess_pp']:+.3f}]` pp; "
        f"top date `{s7_base['top_collision_date']}` holds {100*s7_base['top_collision_date_share']:.1f}% of hits), "
        f"and `S782M_PLUS_LOC_UNIT` gives {pp(s7_lu['excess_pp'])} (`p = {s7_lu['p_one_sided']:.3f}`). "
        f"However, post-hoc duplicate auditing (added after scoring, below) shows that `S782M` contains "
        f"**{inv['exact_duplicate_rows']} exact-duplicate Balearic rows** — codas 121–134 repeated as 135–148 on `2004-07-31` "
        f"(previously noted in [T-44](../../discoveries/balearic-pace.md) / [#44](https://github.com/DenisSergeevitch/whales2human/pull/44) "
        f"and audited in [T-2244](../../experiments/discovery-numbers/README.md) / [#2244](https://github.com/DenisSergeevitch/whales2human/pull/2244)), "
        f"plus 5 other exact-interval Balearic pairs (269/278, 270/279 on `2004-08-01`; 947/1030, 953/1034, 1006/1035 on `2005-07-19`) — "
        f"and {inv['nonzero_within_0.15ms_pairs_count']} additional `<= 0.15 ms` pairs. Once those {inv['exact_duplicate_rows']} exact-duplicate "
        f"rows count once, `S782M_PLUS_LOC_UNIT` drops to {pp(d7_lu_eq['excess_pp'])} (`p = {d7_lu_eq['p_one_sided']:.3f} > 0.01`, "
        f"and {pp(d7_lu_025['excess_pp'])}, `p = {d7_lu_025['p_one_sided']:.3f}` at `<= 0.25 ms` dedup), so `S782M` has **no robust "
        f"residual at `p <= 0.01`**, and the `p <= 0.01` residual stands on `S01` alone. "
        f"`S01_BASE` replicates cleanly ({s1_base['near_pairs']:,}/{s1_base['eligible_pairs']:,}, "
        f"{pct(s1_base['observed_rate'])} vs {pct(s1_base['exact_null_mean'])}, "
        f"**{pp(s1_base['excess_pp'])}**, `p = {s1_base['p_one_sided']:.3f}`, LODO "
        f"`[{s1_base['min_lodo_excess_pp']:+.3f}, {s1_base['max_lodo_excess_pp']:+.3f}]` pp; "
        f"top date `{s1_base['top_collision_date']}` holds {100*s1_base['top_collision_date_share']:.1f}% of hits). "
        f"`S03_BASE` (high-precision 7–9 decimal places, small sample of {s3_base['eligible_pairs']:,} pairs "
        f"across {s3_base['qualifying_dates']} dates) is positive in the same direction "
        f"({s3_base['near_pairs']}/{s3_base['eligible_pairs']}, {pct(s3_base['observed_rate'])} vs "
        f"{pct(s3_base['exact_null_mean'])}, **{pp(s3_base['excess_pp'])}**, LODO "
        f"`[{s3_base['min_lodo_excess_pp']:+.3f}, {s3_base['max_lodo_excess_pp']:+.3f}]` pp), "
        f"but `p = {s3_base['p_one_sided']:.3f}` does not clear the pre-registered `p <= 0.01` threshold.",
        f"2. **Contamination (`clean` vs `contam`) in `S782M` does not drive the excess:** "
        f"Restricting `S782M` to `codacontam == \"clean\"` ({s7_cb['admitted_rows']:,} rows) leaves the raw excess "
        f"virtually unchanged: `S782M_CLEAN_BASE` gives **{pp(s7_cb['excess_pp'])}** (`p = {s7_cb['p_one_sided']:.3f}`) "
        f"and `S782M_CLEAN_PLUS_LOC_UNIT` gives **{pp(s7_clu['excess_pp'])}** (`p = {s7_clu['p_one_sided']:.3f}`). "
        f"The `contam` subset (`S782M_CONTAM_BASE`, {s7_ct['admitted_rows']:,} admitted rows) yields only "
        f"{s7_ct['near_pairs']}/{s7_ct['eligible_pairs']} pairs (`p = {s7_ct['p_one_sided']:.3f}`).",
        "",
        "## Matched-sample place, social-unit, and identity audits",
        "",
        "To separate panel-key conditioning from row-attrition effects, each finer panel's retained rows "
        "were merged back into the coarser key(s) on the exact same row set:",
        "",
        "| Matched audit | Fine spec excess (`p`) | Merged intermediate (`p`) | Merged `BASE` (`p`) | Attenuation vs `BASE` | Same pair set? |",
        "| --- | --- | --- | --- | ---: | --- |",
        f"| `S782M_MATCHED_LOC` ({m_s7_loc['fine']['retained_rows']:,} rows) | {pp(m_s7_loc['fine']['excess_pp'])} (`{m_s7_loc['fine']['p_one_sided']:.3f}`) | — | {pp(m_s7_loc['merged_base']['excess_pp'])} (`{m_s7_loc['merged_base']['p_one_sided']:.3f}`) | {atten_pct(m_s7_loc['merged_base']['excess_pp'], m_s7_loc['fine']['excess_pp'])} | {m_s7_loc['same_pair_set']} |",
        f"| `S782M_MATCHED_LOC_UNIT` ({m_s7_lu['fine']['retained_rows']:,} rows) | {pp(m_s7_lu['fine']['excess_pp'])} (`{m_s7_lu['fine']['p_one_sided']:.3f}`) | `LOC`: {pp(m_s7_lu['merged_loc']['excess_pp'])} (`{m_s7_lu['merged_loc']['p_one_sided']:.3f}`) | {pp(m_s7_lu['merged_base']['excess_pp'])} (`{m_s7_lu['merged_base']['p_one_sided']:.3f}`) | {atten_pct(m_s7_lu['merged_base']['excess_pp'], m_s7_lu['fine']['excess_pp'])} | {m_s7_lu['same_pair_set_vs_base']} |",
        f"| `S782M_HEL_UNIT` (`HEL` only, {m_s7_hel['fine']['retained_rows']:,} rows) | {pp(m_s7_hel['fine']['excess_pp'])} (`{m_s7_hel['fine']['p_one_sided']:.3f}`) | — | {pp(m_s7_hel['merged_base']['excess_pp'])} (`{m_s7_hel['merged_base']['p_one_sided']:.3f}`) | **{atten_pct(m_s7_hel['merged_base']['excess_pp'], m_s7_hel['fine']['excess_pp'])}** | {m_s7_hel['same_pair_set']} |",
        f"| `S01_MATCHED_UNIT` ({m_s1_u['fine']['retained_rows']:,} rows) | {pp(m_s1_u['fine']['excess_pp'])} (`{m_s1_u['fine']['p_one_sided']:.3f}`) | — | {pp(m_s1_u['merged_base']['excess_pp'])} (`{m_s1_u['merged_base']['p_one_sided']:.3f}`) | **{atten_pct(m_s1_u['merged_base']['excess_pp'], m_s1_u['fine']['excess_pp'])}** | {m_s1_u['same_pair_set']} |",
        f"| `S01_MATCHED_UNIT_IDN` ({m_s1_ui['fine']['retained_rows']:,} rows) | {pp(m_s1_ui['fine']['excess_pp'])} (`{m_s1_ui['fine']['p_one_sided']:.3f}`) | `UNIT`: {pp(m_s1_ui['merged_unit']['excess_pp'])} (`{m_s1_ui['merged_unit']['p_one_sided']:.3f}`) | {pp(m_s1_ui['merged_base']['excess_pp'])} (`{m_s1_ui['merged_base']['p_one_sided']:.3f}`) | **{atten_pct(m_s1_ui['merged_base']['excess_pp'], m_s1_ui['fine']['excess_pp'])}** | {m_s1_ui['same_pair_set_vs_base']} |",
        f"| `S01_KNOWN_IDN` (`IDN != \"0\"`, {m_s1_kn['fine']['retained_rows']:,} rows) | {pp(m_s1_kn['fine']['excess_pp'])} (`{m_s1_kn['fine']['p_one_sided']:.3f}`) | `UNIT`: {pp(m_s1_kn['merged_unit']['excess_pp'])} (`{m_s1_kn['merged_unit']['p_one_sided']:.3f}`) | {pp(m_s1_kn['merged_base']['excess_pp'])} (`{m_s1_kn['merged_base']['p_one_sided']:.3f}`) | {atten_pct(m_s1_kn['merged_base']['excess_pp'], m_s1_kn['fine']['excess_pp'])} | {m_s1_kn['same_pair_set_vs_base']} |",
        "",
        "### What the place/unit/identity decomposition shows",
        "",
        f"- **In `S782M`, `loc` (`BAL` vs `HEL`) barely shifts the raw excess** ({pp(m_s7_loc['merged_base']['excess_pp'])} -> "
        f"{pp(m_s7_loc['fine']['excess_pp'])}, {atten_pct(m_s7_loc['merged_base']['excess_pp'], m_s7_loc['fine']['excess_pp'])} attenuation), "
        f"because `codatype` already separates most Balearic and Hellenic panels. Within `HEL` (`S782M_HEL_UNIT`, "
        f"{m_s7_hel['fine']['near_pairs']}/{m_s7_hel['fine']['eligible_pairs']} pairs), conditioning on `socunit` cuts the "
        f"matched-row excess by **{atten_pct(m_s7_hel['merged_base']['excess_pp'], m_s7_hel['fine']['excess_pp'])}** "
        f"(from {pp(m_s7_hel['merged_base']['excess_pp'])} to {pp(m_s7_hel['fine']['excess_pp'])}, `p = {m_s7_hel['fine']['p_one_sided']:.3f}`, "
        f"LODO `[{m_s7_hel['fine']['min_lodo_excess_pp']:+.3f}, {m_s7_hel['fine']['max_lodo_excess_pp']:+.3f}]` pp), "
        f"mirroring T-2020's five-sixths attenuation in `S02`. Crucially, the apparent pooled `S782M_PLUS_LOC_UNIT` residual "
        f"({pp(s7_lu['excess_pp'])}, `p = {s7_lu['p_one_sided']:.3f}`) is **not** simply an artefact of unlabelled Balearic social units: "
        f"**all {inv['exact_duplicate_rows']} exact-duplicate rows in `S782M` are Balearic (`BAL`)**, and once they are counted once "
        f"(see post-hoc duplicate audit below), `S782M_PLUS_LOC_UNIT` falls below the `p <= 0.01` gate ({pp(d7_lu_eq['excess_pp'])}, "
        f"`p = {d7_lu_eq['p_one_sided']:.3f}`; and {pp(d7_lu_025['excess_pp'])}, `p = {d7_lu_025['p_one_sided']:.3f}` at `<= 0.25 ms` dedup).",
        f"- **In `S01`, conditioning on `Unit` and `IDN` cuts the matched-row excess roughly in half, and a robust within-unit residual survives both conditioning and deduplication** (corrected 27 December 2026, before: \"within-unit and within-whale\")**:** "
        f"adding `Unit` cuts the matched-row excess by **{atten_pct(m_s1_u['merged_base']['excess_pp'], m_s1_u['fine']['excess_pp'])}** "
        f"({pp(m_s1_u['merged_base']['excess_pp'])} -> {pp(m_s1_u['fine']['excess_pp'])}, `p = {m_s1_u['fine']['p_one_sided']:.3f}`), and "
        f"adding `Unit + IDN` cuts it by **{atten_pct(m_s1_ui['merged_base']['excess_pp'], m_s1_ui['fine']['excess_pp'])}** "
        f"({pp(m_s1_ui['merged_base']['excess_pp'])} -> {pp(m_s1_ui['fine']['excess_pp'])}, `p = {m_s1_ui['fine']['p_one_sided']:.3f}`, "
        f"LODO `[{s1_ui['min_lodo_excess_pp']:+.3f}, {s1_ui['max_lodo_excess_pp']:+.3f}]` pp). "
        f"Restricted to identified individuals (`IDN != \"0\"`, `S01_KNOWN_IDN`), same-date same-whale codas show "
        f"{m_s1_kn['fine']['near_pairs']}/{m_s1_kn['fine']['eligible_pairs']} near-collisions "
        f"({pct(m_s1_kn['fine']['observed_rate'])} vs {pct(m_s1_kn['fine']['exact_null_mean'])}, **{pp(m_s1_kn['fine']['excess_pp'])}**, "
        f"`p = {m_s1_kn['fine']['p_one_sided']:.3f}`, LODO `[{m_s1_kn['fine']['min_lodo_excess_pp']:+.3f}, {m_s1_kn['fine']['max_lodo_excess_pp']:+.3f}]` pp).",
        "",
        "## Post-hoc duplicate and distance-profile audits (added after scoring)",
        "",
        "In response to scientific review, we audited exact and near-zero same-date duplicates and measured the "
        "multi-threshold `L_infinity` distance profile without the 10 ms duration bin (all stored under `\"posthoc\"` in "
        "[results.json](../../experiments/near-collision-cross-ocean/results.json) and independently verified by `check.py`; "
        "frozen primary counts above are unchanged):",
        "",
        f"- **Exact & `<= 0.15 ms` duplicate inventory in `S782M`:** `S782M` contains **{inv['exact_duplicate_rows']} exact-duplicate rows**, "
        f"all in `BAL` (`2004-07-31`: 14 rows, codas 121–134 repeated as 135–148, previously documented in "
        f"[T-44](../../discoveries/balearic-pace.md) / [T-2244](../../experiments/discovery-numbers/README.md); "
        f"`2004-08-01`: 2 rows, codas 269/278 and 270/279; `2005-07-19`: 3 rows, codas 947/1030, 953/1034, and 1006/1035), "
        f"plus **{inv['nonzero_within_0.15ms_pairs_count']} non-zero `<= 0.15 ms` pairs** (including `3087–3089` / `3090–3092` "
        f"and `3093/3095` on `2021-06-08` in `BAL`, `2971/2976` on `2019-05-15` in `BAL`, and `6100/6101`, `5869/5917` in `HEL`; "
        f"no additional pairs fall between `0.15` and `0.25 ms`).",
        "",
        "### Post-hoc deduplication audit (added after scoring, 999 permutations)",
        "",
        "Deduplicating within each `(date, panel_key)` in file order so exact-equal rows (`equal_rows_once`) or "
        "`<= 0.25 ms` rows (`within_0.25ms_once`) count once removes the `p <= 0.01` residual in `S782M_PLUS_LOC_UNIT` "
        "while leaving `S01_PLUS_UNIT_IDN` significant:",
        "",
        "| Specification | Dedup rule | Rows removed | Retained rows | Near / Eligible pairs | Observed | Exact null | Excess | One-sided `p` | LODO excess range (pp) |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
        fmt_dedup_row("S782M_BASE", "equal_rows_once", dedup_eq["S782M_BASE"]),
        fmt_dedup_row("S782M_PLUS_LOC", "equal_rows_once", dedup_eq["S782M_PLUS_LOC"]),
        fmt_dedup_row("S782M_PLUS_LOC_UNIT", "equal_rows_once", dedup_eq["S782M_PLUS_LOC_UNIT"]),
        fmt_dedup_row("S01_BASE", "equal_rows_once", dedup_eq["S01_BASE"]),
        fmt_dedup_row("S01_PLUS_UNIT_IDN", "equal_rows_once", dedup_eq["S01_PLUS_UNIT_IDN"]),
        fmt_dedup_row("S782M_BASE", "within_0.25ms_once", dedup_025["S782M_BASE"]),
        fmt_dedup_row("S782M_PLUS_LOC", "within_0.25ms_once", dedup_025["S782M_PLUS_LOC"]),
        fmt_dedup_row("S782M_PLUS_LOC_UNIT", "within_0.25ms_once", dedup_025["S782M_PLUS_LOC_UNIT"]),
        fmt_dedup_row("S01_BASE", "within_0.25ms_once", dedup_025["S01_BASE"]),
        fmt_dedup_row("S01_PLUS_UNIT_IDN", "within_0.25ms_once", dedup_025["S01_PLUS_UNIT_IDN"]),
        "",
        "### Post-hoc multi-threshold distance profile without 10 ms duration bin (added after scoring)",
        "",
        "Comparing observed same-date pair counts against exact panel-wise permutation expectations across "
        "`0.25, 1, 2, 4, 8, 16, 24 ms` (without the 10 ms duration bin) separates duplicate spikes from smooth same-day "
        "timing similarity. `S782M` exhibits a sharp zero-distance duplicate spike "
        f"(`{dp_s7_fc['0.25']['obs_over_exp']:.2f}x` at `<= 0.25 ms` for `form+clicks`, `{dp_s7_lu['0.25']['obs_over_exp']:.2f}x` "
        f"for `+loc+unit`) followed by a flat plateau (`{dp_s7_lu['24']['obs_over_exp']:.2f}x`–`{dp_s7_fc['4']['obs_over_exp']:.2f}x`) "
        f"from `2` to `24 ms`, whereas `S01` (slash dates) rises smoothly toward small differences "
        f"(`+unit+idn`: `{dp_s1_ui['24']['obs_over_exp']:.2f}x` at `24 ms` -> `{dp_s1_ui['8']['obs_over_exp']:.2f}x` at `8 ms` -> "
        f"`{dp_s1_ui['2']['obs_over_exp']:.2f}x` at `2 ms` -> `{dp_s1_ui['1']['obs_over_exp']:.2f}x` at `1 ms` -> "
        f"`{dp_s1_ui['0.25']['obs_over_exp']:.2f}x` at `0.25 ms`):",
        "",
        "| Panel definition (no 10 ms duration bin) | Eligible pairs | `<= 0.25 ms` | `<= 1 ms` | `<= 2 ms` | `<= 4 ms` | `<= 8 ms` | `<= 16 ms` | `<= 24 ms` |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        fmt_profile_row("`S782M` (`codatype + nclicks`)", dp["S782M_FORM_CLICKS"], dp_keys),
        fmt_profile_row("`S782M` (`+ loc + socunit`)", dp["S782M_PLUS_LOC_UNIT"], dp_keys),
        fmt_profile_row("`S01` slash dates (`Clan + CodaType + nClicks`)", dp["S01_FORM_CLICKS"], dp_keys),
        fmt_profile_row("`S01` slash dates (`+ Unit + IDN`)", dp["S01_PLUS_UNIT_IDN"], dp_keys),
        "",
        "*Cell format: `observed / exact_expected` ratio (`observed` same-date pairs).*",
        "",
        "## Post-hoc date-format sensitivity on `S01` (discovered after scoring)",
        "",
        f"During post-scoring exclusion inspection, we discovered that `DominicaCodas.csv` writes the date of 6,797 rows as `DD/MM/YYYY` "
        f"(slashes, 2005–2012 and part of 2015 and 2016) and 1,922 as `DD-MM-YYYY` (hyphens, 13 dates of 2014–2016). Under the frozen `plan.md` slash-only rule, "
        f"those 1,922 rows were excluded as `\"date\"`. Rather than altering the frozen primary counts, we report the all-dates reading "
        f"(`DD/MM/YYYY` and `DD-MM-YYYY`, {ph['s01_all_dates_admitted_rows']:,} admitted rows, excluded `{ph['s01_all_dates_excluded']}`) "
        f"alongside the primary results. It counts many codas twice and is no stronger evidence, see the [correction](#correction-27-december-2026):",
        "",
        "| Post-hoc `S01` sensitivity | Retained rows | Panels | Dates | Near / Eligible pairs | Observed | Exact null | Excess | One-sided `p` | LODO excess range (pp) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
        fmt_spec_row("S01_ALL_DATES_BASE", ph_b),
        fmt_spec_row("S01_ALL_DATES_PLUS_UNIT", ph_u),
        fmt_spec_row("S01_ALL_DATES_PLUS_UNIT_IDN", ph_ui),
        "",
        "## Limits and next test",
        "",
        "- **No audio or annotation-provenance ground truth:** Even within a single identified whale (`S01_KNOWN_IDN`), "
        "a `<= 2 ms` same-date excess cannot distinguish genuine short-term rhythmic repetition "
        "(a whale repeating its own timing closely within one bout) from double-marked codas or rounding-grid clustering.",
        "- **Balearic duplicates and missing unit labels in `S782M`:** All 19 exact-duplicate rows in `S782M` are in `BAL`, "
        "and `socunit` is only recorded in `HEL`. Once exact duplicates are counted once, `S782M_PLUS_LOC_UNIT` no longer clears "
        "`p <= 0.01`, so `S782M` provides no independent residual beyond social-unit structure and duplicate rows.",
        "- **Precision and power in `S03`:** `S03` has 7–9 decimal places (avoiding 1 ms grid coarsening) and shows a positive excess "
        f"({pp(s3_base['excess_pp'])}, `p = {s3_base['p_one_sided']:.3f}`), but with only {s3_base['eligible_pairs']} eligible pairs "
        "it is underpowered at `alpha = 0.01`.",
        "- **What stays open** (changed 27 December 2026). The next test named here before was to set near pairs beside their start times. "
        "For codas on two tags T-3074 has done it with clocks. For named whales of 2005–2012 nobody can yet tell a double mark from a whale that repeats itself. "
        "For rows without a name there is a third reading, other whales of the unit on other days. "
        "[S82R](../../SOURCES.md#s82r-recording-identifiers) names the recording of each coda of 2005–2012, but its start times are empty in all 4,930 rows "
        "([T-3160](historical-count-clock.md)). The names could show how many near pairs lie in one recording. The rest needs the original marks. "
        "Near pairs of 2014–2016 on one tag have start times in `S19A` and are not sorted here.",
        "",
        "## Reproduction",
        "",
        f"Frozen plan: [plan.md](../../experiments/near-collision-cross-ocean/plan.md) (commit `{plan_short}`). "
        "Scoring script: [score.py](../../experiments/near-collision-cross-ocean/score.py). "
        "Independent verifier (zero imports from `score.py`, exact picosecond integer grid, brute-force pairwise scan): "
        "[check.py](../../experiments/near-collision-cross-ocean/check.py) (`CHECK PASS`). "
        "Derived results: [results.json](../../experiments/near-collision-cross-ocean/results.json). "
        "Report generator: [make_report.py](../../experiments/near-collision-cross-ocean/make_report.py). "
        "Recount of 27 December: [recount_by_year.py](../../experiments/near-collision-cross-ocean/recount_by_year.py), "
        "[recount_by_year_check.py](../../experiments/near-collision-cross-ocean/recount_by_year_check.py), "
        "[recount-by-year.json](../../experiments/near-collision-cross-ocean/recount-by-year.json). "
        "Commands: [experiments/README.md](../../experiments/README.md#cross-ocean-replication-of-t-2020-same-date-near-collisions).",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    data = json.loads(args.results.read_text(encoding="utf-8"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    recount = json.loads(args.results.with_name("recount-by-year.json").read_text(encoding="utf-8"))
    args.out.write_text(render(data, recount), encoding="utf-8")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
