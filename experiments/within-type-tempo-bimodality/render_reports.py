#!/usr/bin/env python3
"""Render report.md and theories/failed/within-type-tempo-bimodality.md.

Result counts come from results.json; dates and cited facts are typed in.
The S19A dates are copied by hand from its table and are not covered by check.py.
"""

from __future__ import annotations

import json
import math
from pathlib import Path


def pct(x: float) -> str:
    return f"{x * 100.0:.2f}%"


TITLE = "T-3594 · Two tempos inside one coda type: not detected by this test"
OWNER = "@lebedevilya with Antigravity, corrected with an AI agent · [#3594](https://github.com/DenisSergeevitch/whales2human/pull/3594)"
SOURCES = (
    "[S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), "
    "[S01](../../SOURCES.md#s01-dominica-dialogues)"
)
# The 14 dates in the `Date` column of the S19A table (pinned as 17b37605... in SOURCES.md).
S19A_DATES = {
    "2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31",
    "2015-04-01", "2015-04-07", "2015-04-10", "2016-04-12", "2016-04-24", "2016-05-12", "2016-05-13",
}


def fails_on(m: dict) -> str:
    """Which of the plan's criteria a cell misses."""
    out = []
    if m["delta_bic"] < 10.0:
        out.append("`Delta_BIC`")
    if m["ashman_d"] < 2.0:
        out.append("`D`")
    if m["pi_min"] < 0.10:
        out.append("`pi_min`")
    if m["p_unimodal"] >= 0.05:
        out.append("`p`")
    return ", ".join(out) or "none"


def counted_once() -> tuple[str, list[str]]:
    """Correction of 27 December 2026, numbers from experiments/coda-copies-recount/numbers.json: a short line and a section."""
    runs = json.loads(Path("experiments/coda-copies-recount/numbers.json").read_text(encoding="utf-8"))["3594"]
    old, new = runs["all"], runs["once"]
    a, b = old["overall"], new["overall"]
    n_new = b["n_single_date_cells"]

    def flips(run: dict) -> int:
        return sum(k / run["overall"]["n_single_date_cells"] >= 0.10 for k in run["added_after_scoring/seed_counts_single_date"])

    def cell(run: dict, kind: str, ctype: str, date: str | None = None) -> dict:
        return next(
            c for p, c in run.items()
            if p.startswith(kind) and (c["cohort"], c["coda_type"], c.get("iso_date")) == ("EC1", ctype, date)
        )

    fast = [cell(r, "single_date_cells", "1+1+3", "2015-03-31") for r in (old, new)]
    lost = cell(old, "single_date_cells", "5R1", "2015-03-31")
    dem = cell(new, "primary_cells", "1+1+3")["within_date_demeaned"]
    n4000 = sum(c["p_unimodal"] < 0.05 for c in new["added_after_scoring/p_4000_resamples"])
    whales = [r["added_after_scoring/by_whale_ec1_113"] for r in (old, new)]
    line = (
        f"**With each coda counted once it is `{new['verdict']}`** ([corrected on 27 December 2026](#counted-again-each-coda-once)). "
        f"Neither verdict is firm: {flips(new)} of 20 other seeds give the new one, 4,000 resamples the old one."
    )
    single = json.loads(Path("experiments/within-type-tempo-bimodality/results.json").read_text(encoding="utf-8"))["single_date_cells"]
    p4000 = {(c["cell"], c["iso_date"]): c["p_unimodal"] for c in new["added_after_scoring/p_4000_resamples"]}
    seeds = new["seeds_by_group"]

    def untouched(cell: str, date: str) -> tuple[int, float, int, float]:
        """A group in which no row was left out, so the published cell is that of both counts"""
        c = next(c for c in single if (f"{c['catalogue']}:{c['cohort']}:{c['coda_type']}", c["iso_date"]) == (cell, date))
        return c["n_calls"], c["metrics"]["p_unimodal"], seeds[f"{cell}:{date}"], p4000[cell, date]

    feb, may = untouched("S01:EC1:1+1+3", "2007-02-15"), untouched("S02:REG:81", "1989-05-01")
    rest = sorted(v for k, v in seeds.items() if 0 < v < 20 and v not in (feb[2], may[2]))
    rows = [
        ("Day averages removed (primary)", "n_bimodal_demeaned", "n_primary_cells"),
        ("All dates pooled", "n_bimodal_pooled_raw", "n_primary_cells"),
        ("Single dates, 30 calls or more", "n_bimodal_single_date", "n_single_date_cells"),
    ]
    section = [
        "## Counted again: each coda once",
        "",
        f"*27 December 2026, [#4056](https://github.com/DenisSergeevitch/whales2human/pull/4056), after the result was known.* "
        f"The program had removed only rows with the same gaps. A coda that two tags recorded has slightly different gaps on each, so it was counted twice. "
        f"We left out {old['hygiene_stats/S01']['kept_rows'] - new['hygiene_stats/S01']['kept_rows']} such rows of the Dominica table with the "
        f"[list](../../tools/coda-pairs.md) of @lemonleks and changed nothing else ([rules](../../experiments/coda-copies-recount/plan.md), "
        f"[all numbers](../../experiments/coda-copies-recount/numbers.md)).",
        "",
        "| Calls compared | First count | Each coda once |",
        "| --- | ---: | ---: |",
        *(f"| {t} | {a[x]} of {a[y]} ({pct(a[x] / a[y])}) | {b[x]} of {b[y]} ({pct(b[x] / b[y])}) |" for t, x, y in rows),
        f"| Verdict of the plan | `{old['verdict']}` | `{new['verdict']}` |",
        "",
        f"**The verdict of the plan changes, but neither verdict is firm.** The limit is 10% of the single dates. One group makes the difference, `1+1+3` on 31 March 2015. "
        f"It now passes, because its smaller mode holds {fast[1]['metrics']['pi_min'] * 100:.1f}% of the calls and not {fast[0]['metrics']['pi_min'] * 100:.1f}%, "
        f"and the plan asks for 10%. That alone is enough ({b['n_bimodal_single_date']} of {a['n_single_date_cells']} is {pct(b['n_bimodal_single_date'] / a['n_single_date_cells'])}). `5R1` of the same day had {lost['n_calls']} calls and drops out with fewer than 30. "
        f"With 20 other random seeds {flips(new)} give the new verdict, before it was {flips(old)}. With 4,000 resamples {n4000} of {n_new} pass ({pct(n4000 / n_new)}), which gives the old one.",
        "",
        f"*Added on 28 December 2026 after [the review](https://github.com/DenisSergeevitch/whales2human/pull/4056) by @siriusfreak, who recounted this with two programs of their own and named the first of these two groups.* "
        f"**The new verdict also needs two groups from which no row was left out and which pass only with some seeds.** Of the {b['n_bimodal_single_date']} groups, {sum(v == 20 for v in seeds.values())} pass with each of the 20 other seeds, `1+1+3` on 31 March 2015 among them. "
        f"`EC1 1+1+3` on 15 February 2007 ({feb[0]} calls, `p` {feb[1]:.4f}, limit .05) passes with {feb[2]}, and the Pacific `REG 81` on 1 May 1989 ({may[0]} calls, `p` {may[1]:.4f}) with only {may[2]}. "
        f"If one of them fails and nothing else changes, it is {b['n_bimodal_single_date'] - 1} of {n_new} and the old verdict. That is what happens with 4,000 resamples: there the first still passes ({feb[3]:.4f}) and the second fails ({may[3]:.4f}). "
        f"Three groups that fail here pass with {rest[0]}, {rest[1]} and {rest[2]} of the 20 seeds.",
        "",
        "The list names codas on two tags, not a coda that stands twice on one tag. @siriusfreak found six of those in S19A, three on `sw061b` (2 March 2015) and three on `sw133b` (12 May 2016). Our own search gives the same: two rows of one tag that start less than 0.1 s apart, with every gap within 5 ms. In `DominicaCodas.csv` they are lines 5379 and 5393, 5780 and 5795, 5781 and 5796, 8575 and 8579, 8576 and 8580, 8591 and 8607. Without the later line of each no verdict of the three studies changes, and here the counts stay 0 and 6 of 108 and 18 of 178. We ran this once beside `recount.py`, which does not leave these rows out.",
        "",
        f"The main finding stays: no group passes once day averages are removed. `1+1+3` comes closer there and now fails only on Silverman's `p` ({dem['p_unimodal']:.4f}). "
        f"With dates pooled `EC1 9i` no longer passes. For one whale on one date it is {sum(w['metrics']['is_bimodal'] for w in whales[1])} of {len(whales[1])} groups, before {sum(w['metrics']['is_bimodal'] for w in whales[0])} of {len(whales[0])}. "
        "The test still misses many planted pairs of tempos. **All other numbers on this page are those of the first count.**",
        "",
    ]
    return line, section


def main() -> None:
    once_line, once_section = counted_once()
    res_path = Path("experiments/within-type-tempo-bimodality/results.json")
    d = json.loads(res_path.read_text(encoding="utf-8"))

    ov = d["overall"]
    po = d["per_ocean"]
    hyg = d["hygiene_stats"]
    tg = d["s02_timing_guards"]
    tg_stats = tg["stats"]
    p93 = tg["S02_POST1993"]
    fg = tg["S02_FINE_GRID"]

    pooled_bi = [c for c in d["primary_cells"] if c["pooled_raw"]["is_bimodal"]]
    top_dem = sorted(d["primary_cells"], key=lambda c: c["within_date_demeaned"]["delta_bic"], reverse=True)[:10]
    sd_bi = [c for c in d["single_date_cells"] if c["metrics"]["is_bimodal"]]
    s01_sd_bi = [c for c in sd_bi if c["catalogue"] == "S01"]
    s01_sd_bi_113 = [c for c in s01_sd_bi if c["cohort"] == "EC1" and c["coda_type"] == "1+1+3"]
    s02_sd_bi = [c for c in sd_bi if c["catalogue"] == "S02"]
    s02_sd_bi_pre94 = [c for c in s02_sd_bi if int(c["iso_date"][:4]) <= 1993]

    dem = [c["within_date_demeaned"] for c in d["primary_cells"]]
    dem_bic = sum(m["delta_bic"] >= 10.0 for m in dem)
    dem_d = sum(m["ashman_d"] >= 2.0 for m in dem)
    dem_pi = sum(m["pi_min"] >= 0.10 for m in dem)
    dem_p = sum(m["p_unimodal"] < 0.05 for m in dem)
    dem_both = [c for c in d["primary_cells"] if c["within_date_demeaned"]["delta_bic"] >= 10.0 and c["within_date_demeaned"]["ashman_d"] >= 2.0]

    def single_dates(c: dict) -> tuple[int, int]:
        cells = [s for s in d["single_date_cells"] if all(s[k] == c[k] for k in ("catalogue", "cohort", "coda_type"))]
        return sum(s["metrics"]["is_bimodal"] for s in cells), len(cells)

    pooled_also_single = [c for c in pooled_bi if single_dates(c)[0]]
    n113_bi, n113 = single_dates({"catalogue": "S01", "cohort": "EC1", "coda_type": "1+1+3"})
    shared_s19a = [c for c in s01_sd_bi_113 if c["iso_date"] in S19A_DATES]

    ad = d["added_after_scoring"]
    whales = ad["by_whale_ec1_113"]
    whales_bi = [w for w in whales if w["metrics"]["is_bimodal"]]
    seeds = ad["seed_counts_single_date"]
    n_sd = ov["n_single_date_cells"]
    n_flip = sum(k / n_sd >= 0.10 for k in seeds)
    n_4000 = sum(c["p_unimodal"] < 0.05 for c in ad["p_4000_resamples"])
    p_4000 = {(c["cell"], c["iso_date"]): c["p_unimodal"] for c in ad["p_4000_resamples"]}
    coarse = ad["s02_without_coarse_rows"]
    planted = ad["planted_two_modes"]
    draws = ad["planted_ec1_113"]["draws"]
    mixes = list(dict.fromkeys(r["mix"] for r in draws))
    planted_table = [
        "| Distance between the modes (`D`, in widths of one mode) | Share of slow calls on a date | Found, day averages removed | Found, single dates |",
        "| ---: | --- | ---: | ---: |",
    ] + [
        f"| {r['d']:g} | {r['mix']} | {r['demeaned']} of {ov['n_primary_cells']} | {r['single_date']} of {n_sd} |" for r in planted
    ]

    # Build report.md
    lines: list[str] = []
    lines.append(f"# {TITLE}")
    lines.append("")
    lines.append(f"Tables for [the result page](../../{d['destination']}). {OWNER}.")
    lines.append("")
    lines.append(f"- **Planned verdict:** `{d['verdict']}`, the plan's name for under 10% on both counts. It does not show that calls have one tempo ([section 7](#7-added-after-scoring)).")
    once_link = once_line.replace("](#", "](../../" + d["destination"] + "#")
    lines.append(f"- {once_link} All tables below are those of the first count, in which a coda on two tags counts twice.")
    lines.append(f"- **Frozen plan commit:** `{d['plan_commit']}` ([`plan.md`](plan.md))")
    lines.append(f"- **Framing:** Exploratory reanalysis of three familiar public coda catalogues ({SOURCES}). Does not change any discovery or the progress bar.")
    lines.append("- **Inputs (SHA-256 verified, never redistributed):**")
    for k, h in d["inputs_sha256"].items():
        lines.append(f"  - `{k}`: `{h}`")
    lines.append("")
    lines.append("## 1. Corpus Hygiene & Deduplication Summary")
    lines.append("")
    lines.append("| Catalogue | Raw rows | Contaminated dropped | Exact duplicates dropped | Kept rows |")
    lines.append("| --- | ---: | ---: | ---: | ---: |")
    lines.append(f"| `S02` (Pacific, 7 clans) | {hyg['S02']['raw_rows']} | — | {hyg['S02']['exact_dups_dropped']} | {hyg['S02']['kept_rows']} |")
    lines.append(
        f"| `S782M` (Mediterranean, `BAL`/`HEL`) | {hyg['S782M']['raw_rows']} | {hyg['S782M']['contam_dropped']} | "
        f"{hyg['S782M']['exact_dups_dropped']} (`BAL` {hyg['S782M']['exact_dups_bal']}, `HEL` {hyg['S782M']['exact_dups_hel']}) | {hyg['S782M']['kept_rows']} |"
    )
    lines.append(f"| `S01` (Caribbean, `EC1`/`EC2`) | {hyg['S01']['raw_rows']} | — | {hyg['S01']['exact_dups_dropped']} | {hyg['S01']['kept_rows']} |")
    lines.append("")
    lines.append(
        f"The plan names 19 exact duplicates in `S782M`. Two of them are marked contaminated in both copies, so the clean filter "
        f"removed them first and {hyg['S782M']['exact_dups_dropped']} were left to drop."
    )
    lines.append("")
    lines.append("## 2. Overall & Per-Ocean Summary")
    lines.append("")
    lines.append(
        f"Across **{ov['n_primary_cells']}** groups (one coda type in one clan or region), called cells below "
        f"(`n >= 50` calls across `>= 5` dates with `>= 3` calls/date):"
    )
    lines.append(
        f"- **Primary (`WITHIN_DATE_DEMEANED`):** **{ov['n_bimodal_demeaned']} / {ov['n_primary_cells']}** "
        f"(`{pct(ov['frac_bimodal_demeaned'])}`) pass all criteria, in **{ov['oceans_with_bimodal_demeaned']} / 3** oceans. "
        f"Median `Delta_BIC = {ov['median_delta_bic_demeaned']:+.4f}`, median Sarle `BC = {ov['median_sarle_bc_demeaned']:.4f}`."
    )
    lines.append(
        f"- **Secondary (`POOLED_RAW`, matched calls/dates):** **{ov['n_bimodal_pooled_raw']} / {ov['n_primary_cells']}** "
        f"(`{pct(ov['frac_bimodal_pooled_raw'])}`) appear bimodal when dates are pooled. "
        f"Median `Delta_BIC = {ov['median_delta_bic_pooled_raw']:+.4f}`, median Sarle `BC = {ov['median_sarle_bc_pooled_raw']:.4f}`, "
        f"median between-date variance share `R^2_date = {ov['median_r2_date']:.4f}` (`{pct(ov['median_r2_date'])}`)."
    )
    lines.append(
        f"- **Within-single-date guard (`SINGLE_DATE`, `n >= 30`):** **{ov['n_bimodal_single_date']} / {ov['n_single_date_cells']}** "
        f"(`{pct(ov['frac_bimodal_single_date'])}`) pass all criteria."
    )
    lines.append("")
    lines.append("| Scope | Primary cells | Bimodal (Within-Date Demeaned) | Bimodal (Pooled Raw) | Single-Date cells (`n >= 30`) | Bimodal (Single-Date) |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: |")
    for oc, label in (("S02", "`S02` (Pacific)"), ("S782M", "`S782M` (Mediterranean)"), ("S01", "`S01` (Caribbean)")):
        r = po[oc]
        lines.append(
            f"| {label} | {r['n_primary_cells']} | {r['n_bimodal_demeaned']} ({pct(r['frac_bimodal_demeaned'])}) | "
            f"{r['n_bimodal_pooled_raw']} ({pct(r['frac_bimodal_pooled_raw'])}) | {r['n_single_date_cells']} | "
            f"{r['n_bimodal_single_date']} ({pct(r['frac_bimodal_single_date'])}) |"
        )
    lines.append(
        f"| **All 3 oceans** | **{ov['n_primary_cells']}** | **{ov['n_bimodal_demeaned']} ({pct(ov['frac_bimodal_demeaned'])})** | "
        f"**{ov['n_bimodal_pooled_raw']} ({pct(ov['frac_bimodal_pooled_raw'])})** | **{ov['n_single_date_cells']}** | "
        f"**{ov['n_bimodal_single_date']} ({pct(ov['frac_bimodal_single_date'])})** |"
    )
    lines.append("")
    lines.append("## 3. `S02` Timing-Grid Quantization Sensitivity")
    lines.append("")
    lines.append(
        f"Restricting `S02` from all `{tg_stats['s02_all_rows']}` kept rows to `year >= 1994` (`S02_POST1993`: "
        f"`{tg_stats['s02_post1993_rows']}` rows) and further excluding `{tg_stats['s02_coarse_date_cohort_pairs']}` "
        f"coarse `>= 50%` 10-ms-grid `(date, clan)` pairs (`S02_FINE_GRID`: `{tg_stats['s02_fine_grid_rows']}` rows):"
    )
    lines.append("")
    lines.append("| `S02` Guard | Primary cells | Bimodal (Demeaned) | Bimodal (Pooled Raw) | Single-Date cells | Bimodal (Single-Date) |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: |")
    lines.append(
        f"| `S02` (all years) | {po['S02']['n_primary_cells']} | {po['S02']['n_bimodal_demeaned']} ({pct(po['S02']['frac_bimodal_demeaned'])}) | "
        f"{po['S02']['n_bimodal_pooled_raw']} ({pct(po['S02']['frac_bimodal_pooled_raw'])}) | {po['S02']['n_single_date_cells']} | "
        f"{po['S02']['n_bimodal_single_date']} ({pct(po['S02']['frac_bimodal_single_date'])}) |"
    )
    lines.append(
        f"| `S02_POST1993` (`year >= 1994`) | {p93['n_primary_cells']} | {p93['n_bimodal_demeaned']} ({pct(p93['frac_bimodal_demeaned'])}) | "
        f"{p93['n_bimodal_pooled_raw']} ({pct(p93['frac_bimodal_pooled_raw'])}) | {p93['n_single_date_cells']} | "
        f"{p93['n_bimodal_single_date']} ({pct(p93['frac_bimodal_single_date'])}) |"
    )
    lines.append(
        f"| `S02_FINE_GRID` (`year >= 1994` & fine grid) | {fg['n_primary_cells']} | {fg['n_bimodal_demeaned']} ({pct(fg['frac_bimodal_demeaned'])}) | "
        f"{fg['n_bimodal_pooled_raw']} ({pct(fg['frac_bimodal_pooled_raw'])}) | {fg['n_single_date_cells']} | "
        f"{fg['n_bimodal_single_date']} ({pct(fg['frac_bimodal_single_date'])}) |"
    )
    lines.append("")
    lines.append(
        f"In `S02`, **{len(s02_sd_bi_pre94)} of {len(s02_sd_bi)}** bimodal single-date cells were recorded in `year <= 1993`, "
        f"leaving **{fg['n_bimodal_single_date']} / {fg['n_single_date_cells']}** (`{pct(fg['frac_bimodal_single_date'])}`) from 1994 on. "
        f"`S02_FINE_GRID` is not a second check: its {tg_stats['s02_coarse_date_cohort_pairs']} pairs are from 1993, so it removes nothing beyond the year filter."
    )
    lines.append("")
    lines.append(
        f"*Added after scoring.* The year filter also drops well-timed years. The coarse rows run from June 1992 to April 1993, in steps of 12.5 ms "
        f"rounded to 5 ms (reported by @sergey-nechaev in draft [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399), see "
        f"[the 4-click audit](../../theories/current/weber-4click-audit.md#timing-grid-sensitivity-added-after-scoring)). The planned 10 ms rule misses most of them. "
        f"Without only these rows **{coarse['n_bimodal_single_date']} / {coarse['n_single_date_cells']}** `S02` single-date cells pass. "
        f"The one that goes is `FP` `49` on 1992-10-22."
    )
    lines.append("")
    lines.append("## 4. Pooled-Raw Bimodal Cells That Collapse After Within-Date Demeaning")
    lines.append("")
    lines.append("| Catalogue | Cohort | CodaType | `n` | Dates | `R^2_date` | Raw `Delta_BIC` | Raw `D` | Raw `p` | Demeaned `Delta_BIC` | Demeaned `D` | Demeaned `p` | Single dates that pass |")
    lines.append("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for c in pooled_bi:
        rw = c["pooled_raw"]
        dm = c["within_date_demeaned"]
        lines.append(
            f"| `{c['catalogue']}` | `{c['cohort']}` | `{c['coda_type']}` | {c['n_calls']} | {c['n_dates']} | "
            f"{c['r2_date']:.4f} | {rw['delta_bic']:+.4f} | {rw['ashman_d']:.4f} | {rw['p_unimodal']:.4f} | "
            f"{dm['delta_bic']:+.4f} | {dm['ashman_d']:.4f} | {dm['p_unimodal']:.4f} | {single_dates(c)[0]} of {single_dates(c)[1]} |"
        )
    lines.append("")
    lines.append(
        f"{len(pooled_also_single)} of the {len(pooled_bi)} also pass inside single dates, so mixing of dates cannot be their whole cause. "
        f"For `FP` `49` that date is one with coarse timing."
    )
    lines.append("")
    lines.append("## 5. Top 10 Within-Date Demeaned Cells by `Delta_BIC`")
    lines.append("")
    lines.append(
        f"Of the {ov['n_primary_cells']} cells, {dem_bic} reach `Delta_BIC >= 10`, {dem_d} reach `D >= 2`, {dem_pi} reach `pi_min >= 0.10` and "
        f"{dem_p} reject one mode at `p < 0.05`. None does all four. Where `Delta_BIC` is high and `D` is close to 0, the two fitted parts share a centre "
        f"and differ mainly in width. That is not true of the {len(dem_both)} cells with `Delta_BIC >= 10` and `D >= 2`: "
        + "; ".join(
            f"`{c['catalogue']} {c['cohort']} {c['coda_type']}` (`D = {c['within_date_demeaned']['ashman_d']:.2f}`, "
            f"`pi_min = {c['within_date_demeaned']['pi_min']:.3f}`, fails on {fails_on(c['within_date_demeaned'])})"
            for c in dem_both
        )
        + "."
    )
    lines.append("")
    lines.append("| Catalogue | Cohort | CodaType | `n` | Dates | `Delta_BIC` | Ashman `D` | `pi_min` | Sarle `BC` | Silverman `p` | Fails on |")
    lines.append("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |")
    for c in top_dem:
        dm = c["within_date_demeaned"]
        lines.append(
            f"| `{c['catalogue']}` | `{c['cohort']}` | `{c['coda_type']}` | {c['n_calls']} | {c['n_dates']} | "
            f"{dm['delta_bic']:+.4f} | {dm['ashman_d']:.4f} | {dm['pi_min']:.4f} | {dm['sarle_bc']:.4f} | "
            f"{dm['p_unimodal']:.4f} | {fails_on(dm)} |"
        )
    lines.append("")
    lines.append("## 6. Single-Date Bimodal Cells (`n >= 30`)")
    lines.append("")
    lines.append(
        f"Across all `{ov['n_single_date_cells']}` single-date cells, `{ov['n_bimodal_single_date']}` (`{pct(ov['frac_bimodal_single_date'])}`) "
        f"pass the joint bimodality criteria: `{po['S782M']['n_bimodal_single_date']}/{po['S782M']['n_single_date_cells']}` in `S782M`, "
        f"`{po['S02']['n_bimodal_single_date']}/{po['S02']['n_single_date_cells']}` in `S02` (`{fg['n_bimodal_single_date']}/{fg['n_single_date_cells']}` from 1994 on), "
        f"and `{len(s01_sd_bi)}/{po['S01']['n_single_date_cells']}` in `S01` — where **all `{len(s01_sd_bi_113)}/{len(s01_sd_bi)}` bimodal `S01` single-date cells** "
        f"belong to a single coda type (`EC1 1+1+3`)."
    )
    lines.append("")
    lines.append("| Catalogue | Cohort | CodaType | Date | `n` | `Delta_BIC` | Ashman `D` | `pi_min` | Sarle `BC` | Silverman `p` |")
    lines.append("| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for c in sd_bi:
        m = c["metrics"]
        lines.append(
            f"| `{c['catalogue']}` | `{c['cohort']}` | `{c['coda_type']}` | {c['iso_date']} | {c['n_calls']} | "
            f"{m['delta_bic']:+.4f} | {m['ashman_d']:.4f} | {m['pi_min']:.4f} | {m['sarle_bc']:.4f} | {m['p_unimodal']:.4f} |"
        )
    lines.append("")
    lines.append("## 7. Added after scoring")
    lines.append("")
    lines.append("None of this is in the plan. It was added on review and does not change the planned verdict.")
    lines.append("")
    lines.append("**Can the test find two tempos?** We planted two equally wide modes in cells of the real size and ran the same rule.")
    lines.append("")
    lines.extend(planted_table)
    lines.append("")
    lines.append(
        f"With the real date sizes of `EC1 1+1+3`, modes 5 widths apart and four draws each "
        f"({ad['planted_ec1_113']['n_single_date_cells']} single dates per draw):"
    )
    lines.append("")
    lines.append("| Share of slow calls on a date | Found, dates pooled | Found, day averages removed | Single dates found, per draw |")
    lines.append("| --- | ---: | ---: | --- |")
    for mix in mixes:
        ds = [r for r in draws if r["mix"] == mix]
        lines.append(
            f"| {mix} | {sum(r['pooled_raw'] for r in ds)} of {len(ds)} | {sum(r['demeaned'] for r in ds)} of {len(ds)} | "
            f"{', '.join(str(r['single_date']) for r in ds)} |"
        )
    lines.append("")
    lines.append(
        f"**Other random draws.** With 20 other bootstrap seeds the single-date count runs from {min(seeds)} to {max(seeds)} of {n_sd}, "
        f"and {n_flip} of the 20 reach 10% and would change the verdict. With 4,000 resamples it is {n_4000} of {n_sd}: "
        f"`REG` `81` on 1989-05-01 has `p = {p_4000[('S02:REG:81', '1989-05-01')]:.3f}` there. "
        f"Without `EC1 1+1+3` the planned count is {len(sd_bi) - n113_bi} of {n_sd - n113}."
    )
    lines.append("")
    lines.append(
        "**One whale on one date.** `EC1 1+1+3` by date and `IDN` (30 calls or more, `IDN` 0 left out). "
        "`IDN` is a name given to the call afterwards, not proof of who made it."
    )
    lines.append("")
    lines.append("| Date | `IDN` | `n` | Two tempos (s) | `Delta_BIC` | `D` | `pi_min` | `p` | Fails on |")
    lines.append("| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | --- |")
    for w in whales:
        m = w["metrics"]
        lines.append(
            f"| {w['iso_date']} | {w['idn']} | {w['n_calls']} | {math.exp(m['mu1']):.2f} and {math.exp(m['mu2']):.2f} | {m['delta_bic']:+.2f} | "
            f"{m['ashman_d']:.2f} | {m['pi_min']:.3f} | {m['p_unimodal']:.3f} | {fails_on(m)} |"
        )
    lines.append("")
    lines.append("## 8. Replay & Independent Verification")
    lines.append("")
    lines.append("```sh")
    lines.append('python3 -I experiments/within-type-tempo-bimodality/score.py --s02 "$D/S02/pacific_coda_data.csv" --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --s01 "$D/S01/DominicaCodas.csv" --out experiments/within-type-tempo-bimodality/results.json')
    lines.append('python3 -I experiments/within-type-tempo-bimodality/check.py --s02 "$D/S02/pacific_coda_data.csv" --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --s01 "$D/S01/DominicaCodas.csv"')
    lines.append("python3 -I experiments/within-type-tempo-bimodality/render_reports.py")
    lines.append("```")
    lines.append("")

    report_path = Path("experiments/within-type-tempo-bimodality/report.md")
    report_path.write_text("\n".join(lines), encoding="utf-8")

    # Build concise summary note in theories/failed/within-type-tempo-bimodality.md
    note: list[str] = []
    only_p = " and ".join(
        f"`{c['catalogue']} {c['cohort']} {c['coda_type']}`" for c in dem_both if fails_on(c["within_date_demeaned"]) == "`p`"
    ) + " fails only"
    note.append(f"# {TITLE}")
    note.append("")
    note.append(f"{OWNER} · exploratory, reused recordings")
    note.append("")
    note.append(
        f"**Once each day's average is taken out, {ov['n_bimodal_demeaned']} of {ov['n_primary_cells']} groups (one coda type in one clan or region) pass the plan's test for two tempos. "
        f"The test often misses two tempos that are there, so this does not show that a group has one tempo.** "
        f"Dominica's `1+1+3` does show two inside single days, as [T-1895](../current/exchange-state.md#one-call-at-two-speeds) had found."
    )
    note.append("")
    note.append(f"- **Planned verdict:** `{d['verdict']}`. This is the plan's name for under 10% on both counts below, not a finding of one tempo. {once_line}")
    note.append(
        f"- **Plan:** [frozen](../../experiments/within-type-tempo-bimodality/plan.md) in `{d['plan_commit']}` before scoring. "
        f"[All tables](../../experiments/within-type-tempo-bimodality/report.md), [results](../../experiments/within-type-tempo-bimodality/results.json), "
        f"[second program](../../experiments/within-type-tempo-bimodality/check.py)."
    )
    note.append(f"- **Recordings:** {SOURCES}, all used before. No discovery and no progress bar change.")
    note.append("")
    note.append("## Planned result")
    note.append("")
    note.append(
        f"{ov['n_primary_cells']} groups qualified, with {len({c['coda_type'] for c in d['primary_cells']})} different type labels. "
        "A group needs 50 calls or more on 5 dates or more, counting only dates with 3 of its calls or more. "
        "A single-date group needs 30 calls or more. A group passes when two bell curves fit the log durations much better than one (`Delta_BIC >= 10`), lie well apart (`D >= 2`), "
        "each hold 10% of the calls or more, and Silverman's test rejects one mode (`p < 0.05`)."
    )
    note.append("")
    note.append("| Calls compared | Pacific | Mediterranean | Dominica | All |")
    note.append("| --- | ---: | ---: | ---: | ---: |")
    for label, num, den in (
        ("Day averages removed (primary)", "n_bimodal_demeaned", "n_primary_cells"),
        ("All dates pooled", "n_bimodal_pooled_raw", "n_primary_cells"),
        ("Single dates, 30 calls or more", "n_bimodal_single_date", "n_single_date_cells"),
    ):
        note.append(f"| {label} | " + " | ".join(f"{x[num]} of {x[den]}" for x in (po["S02"], po["S782M"], po["S01"], ov)) + " |")
    note.append("")
    note.append(
        f"With day averages removed, {dem_bic} of {ov['n_primary_cells']} groups reach `Delta_BIC`, {dem_d} reach `D`, {dem_pi} the 10% share and {dem_p} reject one mode. "
        f"None does all four. {only_p} on Silverman's `p`. The day averages hold a median {pct(ov['median_r2_date'])} of the variance."
    )
    note.append("")
    note.extend(once_section)
    note.append("## What this cannot show")
    note.append("")
    note.append("*Added after scoring.* We planted two equally wide modes in cells of the real size and counted how often the same rule found them.")
    note.append("")
    note.extend(planted_table)
    note.append("")
    wide = [r for r in draws if r["mix"] == mixes[-1]]
    note.append(
        f"The more the mix changes from day to day, the more the primary test misses. Removing a day's average moves both modes by a different amount each day and blurs them. "
        f"With modes 5 widths apart, the real date sizes of `EC1 1+1+3` and a share anywhere from 0 to 1, "
        f"it found them in {sum(r['demeaned'] for r in wide)} of {len(wide)} draws, and pooled dates in {sum(r['pooled_raw'] for r in wide)} of {len(wide)}."
    )
    note.append("")
    note.append(
        f"**The verdict is one cell from changing.** {ov['n_bimodal_single_date']} of {n_sd} is {pct(ov['frac_bimodal_single_date'])}, "
        f"one more would be {pct((ov['n_bimodal_single_date'] + 1) / n_sd)}, over the limit of 10%. *Added after scoring:* with 20 other random seeds the count runs from "
        f"{min(seeds)} to {max(seeds)}, and {n_flip} of 20 change the verdict. With 4,000 resamples it is {n_4000}. "
        f"Without `EC1 1+1+3` it is {len(sd_bi) - n113_bi} of {n_sd - n113}."
    )
    note.append("")
    note.append("## Where two tempos do show")
    note.append("")
    ns = [c["n_calls"] for c in s01_sd_bi_113]
    note.append(
        f"- **Dominica `1+1+3` (`EC1`):** {n113_bi} of {n113} dates pass ({min(ns)} to {max(ns)} calls), and no other Dominica type does. "
        f"This is not new. [Sharma et al. 2024](https://doi.org/10.1038/s41467-024-47221-8) sort codas into tempo categories, "
        f"[T-474](../current/chorus-dive.md) saw groups of `1+1+3` near 0.8, 1.0 and 1.25 s, and T-1895 found a fast and a slow form in 8 of 8 encounters and inside five single whales. "
        f"{len(shared_s19a)} of our {n113_bi} dates are also in their table ([S19A](../../SOURCES.md#s19a-retagged-deployment)), so this is a reproduction on shared recordings."
    )
    note.append(
        f"- **Inside one whale** (*added after scoring*): {len(whales_bi)} of {len(whales)} groups of one whale on one date pass, both whale {whales_bi[0]['idn']}: "
        + " and ".join(
            f"{w['iso_date']} ({w['n_calls']} calls, about {math.exp(w['metrics']['mu1']):.2f} and {math.exp(w['metrics']['mu2']):.2f} s)" for w in whales_bi
        )
        + ". The table's `IDN` is a name given to a call afterwards, not proof of who made it. If it is right, mixing of whales cannot be the whole cause."
    )
    s02_txt = ", ".join(f"`{c['cohort']} {c['coda_type']}` on {c['iso_date']} ({c['n_calls']} calls)" for c in s02_sd_bi)
    note.append(
        f"- **Pacific:** {len(s02_sd_bi)} single-date groups of {len({(c['cohort'], c['coda_type']) for c in s02_sd_bi})} types pass: {s02_txt}. The first has coarse timing. "
        f"`REG 81` on 1989-05-01 is borderline: `p = {p_4000[('S02:REG:81', '1989-05-01')]:.3f}` with 4,000 resamples. "
        f"`REG 63` holds (`p = {p_4000[('S02:REG:63', '2003-08-09')]:.3f}`)."
    )
    note.append("")
    note.append("## Corrected on 27 December 2026")
    note.append("")
    note.append("The planned numbers stay. These readings on the first version of this page were wrong:")
    note.append("")
    note.append('- *"Consistent with unimodal continuous rubato"* and *"unimodal heavy-tailed scale mixtures"*: the test cannot show one mode.')
    note.append(
        f'- *"Recording-date mixing explains pooled bimodality"* for all {len(pooled_bi)} groups: {len(pooled_also_single)} of the {len(pooled_bi)} also pass inside single dates ('
        + ", ".join(f"`{c['cohort']} {c['coda_type']}` {single_dates(c)[0]} of {single_dates(c)[1]}" for c in pooled_also_single)
        + "; the `FP 49` date has coarse timing)."
    )
    note.append(
        f'- *"{fg["n_bimodal_single_date"]} of {fg["n_single_date_cells"]}"* Pacific dates as the count without coarse timing: that filter drops every year before 1994. '
        f"The coarse rows run only from June 1992 to April 1993 (@sergey-nechaev, draft [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399)). "
        f"Without them it is {coarse['n_bimodal_single_date']} of {coarse['n_single_date_cells']}. Three of the four passing cells it drops are from 1989 and 1991. "
        f"The plan's 10 ms rule misses most 12.5 ms steps, and `S02_FINE_GRID` removes nothing more than the year filter."
    )
    note.append('- *"The table pools callers"*: `DominicaCodas.csv` has `Unit` and `IDN` columns.')
    note.append("")
    note.append("Notes on the plan, which stays as it was:")
    note.append("")
    note.append(
        f"- It names 19 exact duplicates in `S782M`, and {hyg['S782M']['exact_dups_dropped']} were dropped. The clean filter had already removed the other two, "
        f"marked contaminated in both copies."
    )
    note.append("- Both programs also drop types with `UNCLASS` in the name. The plan does not say so. No row in the three tables has such a type.")
    note.append("")
    note.append("## Next")
    note.append("")
    note.append(
        f"New recordings with a known caller, to see whether each whale uses two tempos of `1+1+3`. S19A cannot serve, as it shares {len(shared_s19a)} of the {n113_bi} dates. "
        f"T-1895 has a [plan and program ready for new tags](../../experiments/exchange-state/plan-new-tags.md). "
        f"For the other types, first find a test that detects planted modes when the mix changes by day."
    )
    note.append("")

    dest_path = Path(d["destination"])
    dest_path.write_text("\n".join(note), encoding="utf-8")
    print(f"Rendered {report_path} and {dest_path} from {res_path}")


if __name__ == "__main__":
    main()
