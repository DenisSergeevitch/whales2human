#!/usr/bin/env python3
"""Render report.md and theories/failed/coda-transition-irreversibility.md from results.json.

Numbers of this study come from results.json. Numbers of other studies are typed in and linked. Python 3.11+ standard library only.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def f4(x: float) -> str:
    return f"{x:.4f}"


def fs4(x: float) -> str:
    return f"{x:+.4f}"


def fpct(x: float) -> str:
    return f"{100.0 * x:.2f}%"


CREDIT = "@lebedevilya, corrected with an AI agent"
PAGE = "theories/failed/coda-transition-irreversibility.md"
PULL = "https://github.com/DenisSergeevitch/whales2human/pull/"
NAMES = {
    "S19A_FOCAL_DEDUP": "Dominica, `S19A`",
    "S782M_CLEAN_DEDUP": "Mediterranean, `S782M`",
    "S782M_BAL": "`S782M`, Balearic",
    "S782M_HEL": "`S782M`, Hellenic",
    "S02_ALL": "Pacific, `S02`",
}


def f3(x: float) -> str:
    return f"{x:.3f}"


def fs3(x: float) -> str:
    return f"{x:+.3f}"


def added_table(data: dict[str, Any], names: list[str]) -> list[str]:
    """Planned excess beside the excess with a shuffle that keeps equal types apart."""
    added = data["added_after_scoring"]
    planned = data["cohorts"] | {f"S02_{c}": r for c, r in data["s02_clans"].items()}
    lines = [
        "| Set | Jumps | Planned excess, **invalid** | New shuffle | Without the top date | Inside blocks of ten | Jumps within one click | Types over one click apart: jumps, excess, p |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for name in names:
        t = added["tests"][name]
        far = t["over_one_click_apart"]
        cells = [f"{fs3(t[k]['excess_mi'])} (p {f3(t[k]['p_mi'])})" for k in ("no_equal_neighbours", "without_top_date", "blocks_of_ten")]
        lines.append(
            f"| {NAMES.get(name, f'`{name}`')} | {planned[name]['n_offdiag']:,} | {fs3(planned[name]['mi_null_run']['excess_mi'])} | "
            + " | ".join(cells)
            + f" | {100 * added['share_of_jumps_within_one_click'][name]:.0f}% | {far['n_jumps']:,}, {fs3(far['excess_mi'])}, {f3(far['p_mi'])} |"
        )
    return lines


def render_report(data: dict[str, Any]) -> str:
    v = data["verdict"]
    h = data["hygiene"]
    cohorts = data["cohorts"]
    s02_clans = data["s02_clans"]

    lines: list[str] = [
        "# T-3592 · Order and direction of coda types: all numbers",
        "",
        f"{CREDIT} · [#3592]({PULL}3592) · 2026-12-26, corrected 2026-12-27 · frozen plan `{data['frozen_plan_commit']}` ([plan](plan.md)) · [result page](../../{PAGE})",
        "",
        f"**Verdict of the plan:** `{v['verdict']}`. It stays on record and is **invalid**, because it rests on a faulty shuffle. See section 1.",
        "",
        "> **Scope note:** Exploratory reanalysis of four familiar public catalogues (`S19A`, `S782M`, `S01`, `S02`). No discovery-table row or progress bar changes; no listener or semantic-meaning claim is made.",
        "",
        *render_added(data),
        "## 2. Pinned Inputs and Hygiene Summary",
        "",
        "| Source | File | Verified SHA-256 | Hygiene / Dedup Summary |",
        "| --- | --- | --- | --- |",
        f"| `S19A` | `{data['inputs']['S19A']['file']}` | `{data['inputs']['S19A']['sha256']}` | {h['S19A']['n_csv_rows']} rows -> {h['S19A']['n_valid_focal']} valid focal -> {h['S19A']['n_keep_one']} keep-one ({h['S19A']['n_removed_keep_one']} removed across {h['S19A']['n_cross_tag_dup_pairs']} cross-tag pairs), {h['S19A']['n_drop_both']} drop-both |",
        f"| `S782M` | `{data['inputs']['S782M']['file']}` | `{data['inputs']['S782M']['sha256']}` | {h['S782M']['n_csv_rows']} rows -> {h['S782M']['n_contaminated_dropped']} contaminated dropped -> {h['S782M']['n_valid_clean_before_dedup']} valid clean -> {h['S782M']['n_exact_dups_removed']} exact dups removed -> {h['S782M']['n_clean_dedup']} clean dedup ({h['S782M']['n_clean_conf80']} with `codamax >= 0.80`; `BAL` {h['S782M']['n_bal']}, `HEL` {h['S782M']['n_hel']}) |",
        f"| `S01` | `{data['inputs']['S01']['file']}` | `{data['inputs']['S01']['sha256']}` | {h['S01']['n_csv_rows']} rows -> {h['S01']['n_valid']} valid non-noise ({h['S01']['n_pre2014']} pre-2014); lacks `TsTo` timestamps |",
        f"| `S02` | `{data['inputs']['S02']['file']}` | `{data['inputs']['S02']['sha256']}` | {h['S02']['n_csv_rows']} rows -> {h['S02']['n_exact_dups_removed']} exact dups removed -> {h['S02']['n_valid_dedup']} valid dedup across {h['S02']['n_clans']} clans; encounter-level order only |",
        "",
        "## 3. Planned results (jumps `X_t != X_{t+1}`)",
        "",
        "**Invalid here:** `Excess I_off run`, its interval, `p_mi_run` and `p_mi_raw`. Both shuffles drop pairs of equal types. The order of rows in `S01` is not time from 2005 to 2010. The direction columns of the other sets stand.",
        "",
        "| Cohort | Dates | Bouts w/ jumps | Off-diag `N` | Self rate | `TV_asym` | Excess `TV` [95% CI] | `p_rev_tv` | `p_rev_chi2` | `I_off` (bits) | Excess `I_off` run [95% CI] | `p_mi_run` | `p_mi_raw` |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |",
    ]

    order = [
        "S19A_FOCAL_DEDUP",
        "S19A_FOCAL_DROP_BOTH",
        "S19A_FOCAL_RAW",
        "S19A_FOCAL_GAP15S",
        "S782M_CLEAN_DEDUP",
        "S782M_CLEAN_CONF80",
        "S782M_BAL",
        "S782M_HEL",
        "S01_ALL",
        "S01_PRE2014",
        "S02_ALL",
    ]
    for cname in order:
        r = cohorts[cname]
        rn = r["rev_null"]
        mr = r["mi_null_run"]
        mw = r["mi_null_raw"]
        etv_ci = f"{fs4(rn['excess_tv'])} [{fs4(r['excess_tv_boot_ci95'][0])}, {fs4(r['excess_tv_boot_ci95'][1])}]"
        emi_ci = f"{fs4(mr['excess_mi'])} [{fs4(r['excess_mi_run_boot_ci95'][0])}, {fs4(r['excess_mi_run_boot_ci95'][1])}]"
        lines.append(
            f"| `{cname}` | {r['n_dates']} | {r['n_bouts_with_jumps']} | {r['n_offdiag']} | {fpct(r['self_transition_rate'])} | "
            f"{f4(r['tv_asym'])} | {etv_ci} | {f4(rn['p_rev_tv'])} | {f4(rn['p_rev_chi2'])} | "
            f"{f4(r['i_off_bits'])} | {emi_ci} | {f4(mr['p_mi'])} | {f4(mw['p_mi'])} |"
        )

    lines.extend(
        [
            "",
            "> **The intervals for `I_off` give no support.** Those of `S782M`, `S782M_CLEAN_CONF80`, `S782M_HEL` and `S02` lie above their own estimate. A date drawn twice repeats its bouts and raises `I_off`, and the faulty shuffle was used here too.",
            "",
            "## 4. Planned results without the top date",
            "",
            "The last two columns use the faulty shuffle and are **invalid**.",
            "",
            "| Cohort | `TV_asym` LODO `[min, max]` | Top `TV` date | Drop-top `p_rev_tv` | Drop-top `p_rev_chi2` | `I_off` LODO `[min, max]` | Top `I_off` date | Drop-top excess `I_off` | Drop-top `p_mi_run` |",
            "| --- | --- | --- | ---: | ---: | --- | --- | ---: | ---: |",
        ]
    )

    for cname in ["S19A_FOCAL_DEDUP", "S19A_FOCAL_DROP_BOTH", "S19A_FOCAL_RAW", "S19A_FOCAL_GAP15S", "S782M_CLEAN_DEDUP", "S782M_CLEAN_CONF80", "S782M_BAL", "S782M_HEL", "S01_PRE2014", "S02_ALL"]:
        r = cohorts[cname]
        lo = r["lodo"]
        lines.append(
            f"| `{cname}` | [{f4(lo['tv_min'])}, {f4(lo['tv_max'])}] | `{lo['top_leverage_tv_date']}` | "
            f"{f4(lo['p_rev_tv_drop_top'])} | {f4(lo['p_rev_chi2_drop_top'])} | "
            f"[{f4(lo['mi_min'])}, {f4(lo['mi_max'])}] | `{lo['top_leverage_mi_date']}` | "
            f"{fs4(lo['excess_mi_run_drop_top'])} | {f4(lo['p_mi_run_drop_top'])} |"
        )

    lines.extend(
        [
            "",
            "## 5. Planned results by clan in `S02`",
            "",
            "The last two columns use the faulty shuffle and are **invalid**.",
            "",
            "| Clan | Dates | Off-diag `N` | `TV_asym` | Excess `TV` | `p_rev_tv` | `p_rev_chi2` | `I_off` (bits) | Excess `I_off` run | `p_mi_run` |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for clan, r in sorted(s02_clans.items()):
        rn = r["rev_null"]
        mr = r["mi_null_run"]
        lines.append(
            f"| `{clan}` | {r['n_dates']} | {r['n_offdiag']} | {f4(r['tv_asym'])} | {fs4(rn['excess_tv'])} | "
            f"{f4(rn['p_rev_tv'])} | {f4(rn['p_rev_chi2'])} | {f4(r['i_off_bits'])} | {fs4(mr['excess_mi'])} | {f4(mr['p_mi'])} |"
        )

    lines.extend(
        [
            "",
            "## 6. Pairs with the most uneven order",
            "",
        ]
    )
    for cname in ["S19A_FOCAL_DEDUP", "S782M_CLEAN_DEDUP", "S782M_BAL", "S01_PRE2014", "S02_ALL"]:
        r = cohorts[cname]
        lines.extend(
            [
                f"### `{cname}`",
                "",
                "| Pair (`A <-> B`) | `N(A -> B)` | `N(B -> A)` | Pair `Chi2` | Dates (`A->B` / `B->A` / tie) |",
                "| --- | ---: | ---: | ---: | --- |",
            ]
        )
        for p in r["top_pairs"][:5]:
            lines.append(
                f"| `{p['type_a']}` <-> `{p['type_b']}` | {p['n_a_to_b']} | {p['n_b_to_a']} | "
                f"{p['chi2_contrib']:.2f} | {p['n_dates_a_to_b']} / {p['n_dates_b_to_a']} / {p['n_dates_tied_nonzero']} |"
            )
        lines.append("")

    lines.extend(
        [
            "## 7. Verdict of the plan, as scored (invalid)",
            "",
            f"- `S19A_FOCAL_DEDUP` passes Time-Irreversibility: **`{v['s19a_passes_irreversibility']}`**",
            f"- `S782M_CLEAN_DEDUP` passes Time-Irreversibility: **`{v['s782m_passes_irreversibility']}`**",
            f"- `S19A_FOCAL_DEDUP` passes Off-Diagonal Markov MI: **`{v['s19a_passes_markov_mi']}`**",
            f"- `S782M_CLEAN_DEDUP` passes Off-Diagonal Markov MI: **`{v['s782m_passes_markov_mi']}`**",
            f"- Verdict of the plan: **`{v['verdict']}`**, planned folder `{v['destination']}`. The page now stands in `{PAGE}`.",
            "",
            "## 8. Replay",
            "",
            "From the repository root. `$D` holds the source tables outside the repository. The first command writes the planned numbers, the second adds the rest.",
            "",
            "```sh",
            'python3 -I experiments/coda-transition-irreversibility/score.py --inputs-dir "$D" --json-out experiments/coda-transition-irreversibility/results.json',
            'python3 -I experiments/coda-transition-irreversibility/score.py --inputs-dir "$D" --added-only',
            'python3 -I experiments/coda-transition-irreversibility/render_report.py',
            'python3 -I experiments/coda-transition-irreversibility/check.py --inputs-dir "$D" --results experiments/coda-transition-irreversibility/results.json',
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def render_added(data: dict[str, Any]) -> list[str]:
    added = data["added_after_scoring"]
    tests, cal = added["tests"], added["calibration"]
    names = {"S19A_FOCAL_DEDUP": "`S19A`", "S782M_CLEAN_DEDUP": "`S782M`", "S02_ALL": "`S02`"}
    lines = [
        "## 1. Added after scoring, 27 December 2026",
        "",
        "Nothing in this section is in the frozen plan. Added after review.",
        "",
        "**The fault.** The plan says the shuffle keeps `X_t != X_(t+1)`. It does not. It puts equal types side by side and then drops these pairs. The new shuffle swaps two calls, or turns a stretch round, only if no equal types meet. The swaps are those of [T-1852](../coda_order_reversibility.py). Swaps alone miss some orders when near types are forbidden too.",
        "",
        "**Test on random order.** Each sequence was put in random order without repeats. A sound test gives p < .05 in about 5% of such sets.",
        "",
        "| Set | Pairs the planned shuffle lost | Planned shuffle, p < .05 | New shuffle, p < .05 |",
        "| --- | ---: | ---: | ---: |",
    ]
    for name, label in names.items():
        c = cal[name]
        low = c["sets_with_p_below_05"]
        lines.append(
            f"| {label} | {100 * c['planned_shuffle_lost_share']:.0f}% | {low['planned_shuffle']} of {c['n_sets']} | {low['no_equal_neighbours']} of {c['n_sets']} |"
        )
    lines += ["", f"**Excess of `I_off` in bits.** {N_TEXT}", "", *added_table(data, list(tests)), ""]
    lines += [
        "**The label `10i` in `S19A`** means ten clicks or more. The table above counts it as 10. Most of these calls have 15 or more clicks. Counted as 18:",
        "",
        "| Set | Jumps over one click apart | Excess | p |",
        "| --- | ---: | ---: | ---: |",
    ]
    for name, t in tests.items():
        r = t.get("over_one_click_apart_10i_as_18")
        if r:
            lines.append(f"| `{name}` | {r['n_jumps']} | {fs3(r['excess_mi'])} | {f3(r['p_mi'])} |")
    return lines + [""]


N_TEXT = (
    "1,000 shuffles, 200 for `S02` and its clans, so the lowest possible p is .001 and .005. "
    "In the last column each call within one click of the last kept call is cut, and the shuffle never puts such types side by side."
)


def render_theory_note(data: dict[str, Any]) -> str:
    v = data["verdict"]
    c = data["cohorts"]
    clans = data["s02_clans"]
    added = data["added_after_scoring"]
    tests, cal, share = added["tests"], added["calibration"], added["share_of_jumps_within_one_click"]
    s19a, med, bal = c["S19A_FOCAL_DEDUP"], c["S782M_CLEAN_DEDUP"], c["S782M_BAL"]
    drop, pac, si = c["S19A_FOCAL_DROP_BOTH"], c["S02_ALL"], clans["SI"]
    med_far = tests["S782M_CLEAN_DEDUP"]["over_one_click_apart"]
    s19_far = tests["S19A_FOCAL_DEDUP"]["over_one_click_apart"]
    s19_18 = tests["S19A_FOCAL_DEDUP"]["over_one_click_apart_10i_as_18"]
    pac_far = tests["S02_ALL"]["over_one_click_apart"]
    med_cal, s19_cal, pac_cal = (cal[k]["sets_with_p_below_05"]["planned_shuffle"] for k in ("S782M_CLEAN_DEDUP", "S19A_FOCAL_DEDUP", "S02_ALL"))
    new_low = [cal[k]["sets_with_p_below_05"]["no_equal_neighbours"] for k in ("S782M_CLEAN_DEDUP", "S02_ALL", "S19A_FOCAL_DEDUP")]
    ci = med["excess_mi_run_boot_ci95"]

    def p2(r: dict[str, Any]) -> str:
        return f"p {f3(r['rev_null']['p_rev_tv'])} and {f3(r['rev_null']['p_rev_chi2'])}"

    lines = [
        "# T-3592 · Do coda types follow each other in one direction?",
        "",
        "**No direction was detected. Neighbouring types are associated within a bout, but wrong labels are not excluded as the cause.** In the Mediterranean no excess is shown between types more than one click apart. Nothing here is supported beyond [T-1852](../current/coda-order-reversibility.md) and [T-1805](../current/call-entropy.md), so the page stands with the failed theories.",
        "",
        f"2026-12-26, corrected 2026-12-27 · exploratory, on tables used many times · {CREDIT} · [#3592]({PULL}3592) · Parent: [T-1852](../current/coda-order-reversibility.md) · [Plan before scoring](../../experiments/coda-transition-irreversibility/plan.md) in `{data['frozen_plan_commit']}` · [All numbers](../../experiments/coda-transition-irreversibility/report.md) · [S19A](../../SOURCES.md#s19a-retagged-deployment), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues), [S02](../../SOURCES.md#s02-pacific-codas)",
        "",
        "**What is new against T-1852.** That study turned whole days round in `S19A` and `S782M` and named calls by click count and a simple rhythm. Here the calls have the type names published with the tables, and the measures are the mutual information of two neighbouring types and the asymmetry of the whole table. The type names are not new for direction: [T-1751](order-arrow.md) used them in the Pacific and the Mediterranean, and [T-3106](../../experiments/listed-types/README.md#t-1751-a-lead) in Dominica.",
        "",
        "## Neighbouring types",
        "",
        "Repeats of one type are cut. The table gives how much more a type tells about the next one than in shuffled order, in bits. The columns after the planned one were **added after scoring**.",
        "",
        *added_table(data, list(NAMES)),
        "",
        N_TEXT,
        "",
        f"**The planned shuffle was wrong.** It put equal types side by side and then dropped these pairs. On sequences in random order it gave p < .05 in {med_cal} of {cal['S782M_CLEAN_DEDUP']['n_sets']} sets for `S782M`, {pac_cal} of {cal['S02_ALL']['n_sets']} for `S02` and {s19_cal} of {cal['S19A_FOCAL_DEDUP']['n_sets']} for `S19A`. The new shuffle never lets equal types meet and gave {new_low[0]}, {new_low[1]} and {new_low[2]}.",
        "",
        "**The strongest rival is a wrong label.** One missed click, or a call on the border of two types, makes a new type out of the same call. "
        f"{100 * share['S782M_CLEAN_DEDUP']:.0f}% of the jumps in `S782M` and {100 * share['S19A_FOCAL_DEDUP']:.0f}% in `S19A` are between types at most one click apart. Without them:",
        "",
        f"- **`S782M`:** {fs3(med_far['excess_mi'])} (p {f3(med_far['p_mi'])}). An excess of {fs3(med_far['excess_needed'])} would have reached p < .05. T-1852 found the same with other names.",
        f"- **`S19A`:** undecided. {fs3(s19_far['excess_mi'])} (p {f3(s19_far['p_mi'])}) on {s19_far['n_jumps']} jumps if the type `10i` counts as ten clicks. It means ten or more, and most of these calls have 15 or more. Counted as 18 it gives {fs3(s19_18['excess_mi'])} (p {f3(s19_18['p_mi'])}, {s19_18['n_jumps']} jumps). We chose this reading after seeing the result.",
        f"- **`S02`:** a smaller part is left, {fs3(pac_far['excess_mi'])} (p {f3(pac_far['p_mi'])}). For all clans together T-1805 had found this in the same table. By clan the two differ: T-1805 has RI -0.004 and REG 0.000, here RI is {fs3(tests['S02_RI']['over_one_click_apart']['excess_mi'])} and REG {fs3(tests['S02_REG']['over_one_click_apart']['excess_mi'])}. T-1805 used click counts as letters, another measure and blocks of ten. [#2315](../../experiments/call-entropy-local/README.md) also asked in this table, with the published types, if the last type helps to predict the next. Its planned score failed (-0.286 bits). A fit chosen after that gave +0.158.",
        "",
        "**Slow drift** explains a part. Inside blocks of ten the excess in `S782M` and `S02` is smaller. In `S19A` nothing changes, because its sequences are no longer than a block. *Added 28 December 2026 ([#3870](https://github.com/DenisSergeevitch/whales2human/pull/3870), after a review by crimeacs):* blocks of ten do not remove drift inside a block, and `S19A` was not tested for drift. A small p here can also mean that the mix of types changes inside a list.",
        "",
        "**Two whales taking turns** is another rival. `Focal == 1` is a label for the tagged whale and no proof of one caller. A file of `S782M` or a group of `S02` can hold several whales. In T-1852, 155 of 233 returns (66.5%) in the mixed voices of `S19A` were two whales in turn.",
        "",
        "## Direction",
        "",
        f"Whole days were turned round at random. `S19A`: {p2(s19a)}. `S782M`: {p2(med)}. `S02`: {p2(pac)}. **No direction detected. This does not show that there is none.** In T-1852 a planted cycle of 30% was found only 18% of the time in the click counts of `S19A` focal calls. In [T-1751](order-arrow.md) an order of 56 in 100 was found in about half of the planted Mediterranean worlds. We did not measure the power of our own test.",
        "",
        f"**An earlier test in Dominica did find a lean.** [T-3106](../../experiments/listed-types/README.md#t-1751-a-lead) ran the test of T-1751 again with the listed types: 58.7% of neighbours came the way that other days suggest (p .003). Its plan gave this small set no verdict, the dates had been used many times, and without the first call of each voice p is .055. The tests differ. There all voices count, each followed by itself, and a pair is guessed from its other days. Here only calls labelled `Focal == 1` count, and the asymmetry of the whole table is tested. Both name `8R` before `5R1`: 8 of 10 there, {s19a['top_pairs'][0]['n_b_to_a']} of {s19a['top_pairs'][0]['n_total']} here, on five dates each. These are overlapping recordings and **no replication**.",
        "",
        f"Small p-values, not corrected for 16 sets with two tests each (`S01` left out): `S782M` Balearic {f3(bal['rev_null']['p_rev_tv'])} and {f3(bal['rev_null']['p_rev_chi2'])} (without its top date {f3(bal['lodo']['p_rev_tv_drop_top'])} and {f3(bal['lodo']['p_rev_chi2_drop_top'])}), clan SI {f3(si['rev_null']['p_rev_tv'])} and {f3(si['rev_null']['p_rev_chi2'])}, and the second test in `S19A` with both copies of a double call dropped {f3(drop['rev_null']['p_rev_chi2'])}, without its top date {f3(s19a['lodo']['p_rev_chi2_drop_top'])}, with both changes {f3(drop['lodo']['p_rev_chi2_drop_top'])}, and with no double call dropped but without its top date {f3(c['S19A_FOCAL_RAW']['lodo']['p_rev_chi2_drop_top'])}.",
        "",
        "## Note of 27 December 2026 on the plan",
        "",
        f"- **The verdict of the plan is invalid.** It was `{v['verdict']}`. Gates 2 and 4 used the wrong shuffle. With the new one they would pass. Gate 3 gives no support: the interval for `S782M`, {fs3(ci[0])} to {fs3(ci[1])}, lies above its own estimate of {fs3(med['mi_null_run']['excess_mi'])}, and the one for `S19A` comes from the same procedure.",
        "- **One whale.** The plan calls `S19A` sequences \"within-whale\". Read it as calls labelled `Focal == 1`.",
        f"- **Removed rows.** {added['s782m_jumps_over_removed_row']} of {med['n_offdiag']:,} jumps in `S782M` pass over a row that the filters removed.",
        f"- **`S01` is not used.** Its uneven pairs, such as `8i` before `9i` {c['S01_PRE2014']['top_pairs'][0]['n_a_to_b']} to {c['S01_PRE2014']['top_pairs'][0]['n_b_to_a']}, come from rows sorted by click count. This is the known fault `dominica-row-order` ([list](../../tools/known-faults.csv)), found by @boris-timofeenko in [T-1459](session-trend.md#warning-for-anyone-who-uses-the-order-of-rows). It holds for 2005 to 2010 only. Later rows are largely grouped by caller and are in time order only within one whale (@egbred, in T-1459).",
        "- **`S782M`** still holds the four days that T-1852 screened out as possibly sorted. T-1852 later found that only one of them, 22 July 2005, looks so.",
        f"- **`S02`** still holds the coarsely timed rows of draft [#3399]({PULL}3399) and the five days that T-1751 left out because they look sorted.",
        "- **A dead link.** Line 67 of the plan links `#s02-pacific-clans`. The right entry is [S02](../../SOURCES.md#s02-pacific-codas).",
        "",
        "## What to preserve",
        "",
        "**A shuffle must obey the same rule as the data.** If repeats are cut before the test, they must not come back in the shuffle. Test a new shuffle on random order first.",
        "",
        "**Next test.** Calls with known callers and click counts checked by ear, so that a missed click cannot make a new type.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--results",
        type=Path,
        default=Path("experiments/coda-transition-irreversibility/results.json"),
    )
    args = parser.parse_args()
    data = json.loads(args.results.read_text(encoding="utf-8"))

    report_path = Path("experiments/coda-transition-irreversibility/report.md")
    report_path.write_text(render_report(data), encoding="utf-8")

    theory_path = Path(PAGE)
    theory_path.parent.mkdir(parents=True, exist_ok=True)
    theory_path.write_text(render_theory_note(data), encoding="utf-8")

    print(f"Rendered {report_path} and {theory_path} from {args.results}")


if __name__ == "__main__":
    main()
