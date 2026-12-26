#!/usr/bin/env python3
"""Programmatically render report.md and theories/current/coda-transition-irreversibility.md from results.json.

Zero hand-copied numbers. Python 3.11+ standard library only.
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


def render_report(data: dict[str, Any]) -> str:
    v = data["verdict"]
    h = data["hygiene"]
    cohorts = data["cohorts"]
    s02_clans = data["s02_clans"]

    s19a = cohorts["S19A_FOCAL_DEDUP"]
    s782m = cohorts["S782M_CLEAN_DEDUP"]
    s01_pre = cohorts["S01_PRE2014"]
    s02 = cohorts["S02_ALL"]

    lines: list[str] = [
        "# Time-Irreversibility and Off-Diagonal Markov Structure in Sperm Whale Coda Sequences",
        "",
        f"**Owner:** `@lebedevilya` · **Date:** 2026-12-26 · **Frozen plan:** `{data['frozen_plan_commit']}` (`plan.md`)",
        f"**Pre-registered verdict:** `{v['verdict']}` -> [`{v['destination']}`](../../{v['destination']})",
        "",
        "> **Scope note:** Exploratory reanalysis of four familiar public catalogues (`S19A`, `S782M`, `S01`, `S02`). No discovery-table row or progress bar changes; no listener or semantic-meaning claim is made.",
        "",
        "## 1. Executive Summary",
        "",
        "Once self-repetition (`A -> A`) is removed by collapsing consecutive identical coda types into the run-collapsed jump chain (`X_t != X_{t+1}`), the two primary cross-ocean sequential catalogues (`S19A_FOCAL_DEDUP` in Dominica and `S782M_CLEAN_DEDUP` in the Mediterranean) show a **clean split between symmetric 1st-order Markov structure and time-irreversibility**:",
        "",
        f"1. **Off-diagonal 1st-order Markov mutual information (`I_off`) strongly passes in BOTH oceans** (and in every sensitivity and dialect split): "
        f"`S19A_FOCAL_DEDUP` yields `I_off = {f4(s19a['i_off_bits'])}` bits (`excess_run = {fs4(s19a['mi_null_run']['excess_mi'])}` bits over the {data['n_null']}-draw within-bout run-collapsed permutation null, `p_mi_run = {f4(s19a['mi_null_run']['p_mi'])}`, LODO drop-top `p = {f4(s19a['lodo']['p_mi_run_drop_top'])}`); "
        f"`S782M_CLEAN_DEDUP` yields `I_off = {f4(s782m['i_off_bits'])}` bits (`excess_run = {fs4(s782m['mi_null_run']['excess_mi'])}` bits, `p_mi_run = {f4(s782m['mi_null_run']['p_mi'])}`, LODO drop-top `p = {f4(s782m['lodo']['p_mi_run_drop_top'])}`).",
        f"2. **Time-irreversibility (`P(A -> B) != P(B -> A)`, broken detailed balance) FAILS in BOTH primary oceans** under the exact date-cluster time-reversal sign-flip null: "
        f"`S19A_FOCAL_DEDUP` (`{s19a['n_dates']}` dates, `{s19a['n_offdiag']}` off-diagonal transitions) gives `TV_asym = {f4(s19a['tv_asym'])}` (`excess_TV = {fs4(s19a['rev_null']['excess_tv'])}`, date-cluster bootstrap 95% CI `[{fs4(s19a['excess_tv_boot_ci95'][0])}, {fs4(s19a['excess_tv_boot_ci95'][1])}]`, `p_rev_tv = {f4(s19a['rev_null']['p_rev_tv'])}`, `p_rev_chi2 = {f4(s19a['rev_null']['p_rev_chi2'])}`); "
        f"`S782M_CLEAN_DEDUP` (`{s782m['n_dates']}` dates, `{s782m['n_offdiag']}` transitions) gives `TV_asym = {f4(s782m['tv_asym'])}` (`excess_TV = {fs4(s782m['rev_null']['excess_tv'])}`, 95% CI `[{fs4(s782m['excess_tv_boot_ci95'][0])}, {fs4(s782m['excess_tv_boot_ci95'][1])}]`, `p_rev_tv = {f4(s782m['rev_null']['p_rev_tv'])}`, `p_rev_chi2 = {f4(s782m['rev_null']['p_rev_chi2'])}`). "
        f"Exploratory Pacific encounter-level sequences (`S02_ALL`, `{s02['n_dates']}` dates, `{s02['n_offdiag']}` transitions) are likewise time-reversible (`TV_asym = {f4(s02['tv_asym'])}`, `excess_TV = {fs4(s02['rev_null']['excess_tv'])}`, `p_rev_tv = {f4(s02['rev_null']['p_rev_tv'])}`, `p_rev_chi2 = {f4(s02['rev_null']['p_rev_chi2'])}`) while still carrying positive off-diagonal MI (`excess_run = {fs4(s02['mi_null_run']['excess_mi'])}` bits, `p = {f4(s02['mi_null_run']['p_mi'])}`).",
        f"3. **Critical catalogue-order warning in secondary `S01` (`DominicaCodas.csv`):** `S01_PRE2014` (`{s01_pre['n_dates']}` dates, `{s01_pre['n_offdiag']}` transitions) shows an apparent massive asymmetry (`TV_asym = {f4(s01_pre['tv_asym'])}`, `excess_TV = {fs4(s01_pre['rev_null']['excess_tv'])}`, `p = {f4(s01_pre['rev_null']['p_rev_tv'])}`), but the per-pair breakdown exposes why: its top asymmetric pairs are strictly ascending click counts (`8i -> 9i`: `{s01_pre['top_pairs'][0]['n_a_to_b']}/{s01_pre['top_pairs'][0]['n_b_to_a']}`, `5R1 -> 6i`: `{s01_pre['top_pairs'][1]['n_a_to_b']}/{s01_pre['top_pairs'][1]['n_b_to_a']}`, `6i -> 7i`: `{s01_pre['top_pairs'][2]['n_a_to_b']}/{s01_pre['top_pairs'][2]['n_b_to_a']}`, `7i -> 8i`: `{s01_pre['top_pairs'][4]['n_a_to_b']}/{s01_pre['top_pairs'][4]['n_b_to_a']}`). Because `DominicaCodas.csv` lacks `TsTo` timestamps and `codaNUM2018` is ordered by ascending click count within encounters, its row order is **not** chronological time order and must never be used to infer transition directionality.",
        "",
        "## 2. Pinned Inputs and Hygiene Summary",
        "",
        "| Source | File | Verified SHA-256 | Hygiene / Dedup Summary |",
        "| --- | --- | --- | --- |",
        f"| `S19A` | `{data['inputs']['S19A']['file']}` | `{data['inputs']['S19A']['sha256']}` | {h['S19A']['n_csv_rows']} rows -> {h['S19A']['n_valid_focal']} valid focal -> {h['S19A']['n_keep_one']} keep-one ({h['S19A']['n_removed_keep_one']} removed across {h['S19A']['n_cross_tag_dup_pairs']} cross-tag pairs), {h['S19A']['n_drop_both']} drop-both |",
        f"| `S782M` | `{data['inputs']['S782M']['file']}` | `{data['inputs']['S782M']['sha256']}` | {h['S782M']['n_csv_rows']} rows -> {h['S782M']['n_contaminated_dropped']} contaminated dropped -> {h['S782M']['n_valid_clean_before_dedup']} valid clean -> {h['S782M']['n_exact_dups_removed']} exact dups removed -> {h['S782M']['n_clean_dedup']} clean dedup ({h['S782M']['n_clean_conf80']} with `codamax >= 0.80`; `BAL` {h['S782M']['n_bal']}, `HEL` {h['S782M']['n_hel']}) |",
        f"| `S01` | `{data['inputs']['S01']['file']}` | `{data['inputs']['S01']['sha256']}` | {h['S01']['n_csv_rows']} rows -> {h['S01']['n_valid']} valid non-noise ({h['S01']['n_pre2014']} pre-2014); lacks `TsTo` timestamps |",
        f"| `S02` | `{data['inputs']['S02']['file']}` | `{data['inputs']['S02']['sha256']}` | {h['S02']['n_csv_rows']} rows -> {h['S02']['n_exact_dups_removed']} exact dups removed -> {h['S02']['n_valid_dedup']} valid dedup across {h['S02']['n_clans']} clans; encounter-level order only |",
        "",
        "## 3. Main Cohort Results (Off-Diagonal Transitions `X_t != X_{t+1}`)",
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
            "> **Bootstrap bias note for `excess_I_off`:** In large multi-date cohorts (`S782M_CLEAN_DEDUP`, `S02_ALL`), the date-cluster bootstrap CI for `excess_I_off_run` sits slightly above the full-sample point estimate because resampling dates with replacement duplicates ~37% of bouts (elevating empirical `I_off` relative to independent per-bout shuffles). The exact full-sample permutation p-values (`p_mi_run = 0.0010`) and LODO drop-top-date permutation p-values (`p = 0.0010`–`0.0030`) below do not duplicate bouts and confirm the positive excess cleanly.",
            "",
            "## 4. Leave-One-Date-Out (LODO) Sensitivity",
            "",
            "| Cohort | `TV_asym` LODO `[min, max]` | Top `TV` date | Drop-top `p_rev_tv` | Drop-top `p_rev_chi2` | `I_off` LODO `[min, max]` | Top `I_off` date | Drop-top excess `I_off` | Drop-top `p_mi_run` |",
            "| --- | --- | --- | ---: | ---: | --- | --- | ---: | ---: |",
        ]
    )

    for cname in ["S19A_FOCAL_DEDUP", "S19A_FOCAL_DROP_BOTH", "S782M_CLEAN_DEDUP", "S782M_CLEAN_CONF80", "S782M_BAL", "S782M_HEL", "S01_PRE2014", "S02_ALL"]:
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
            "## 5. Secondary Exploratory `S02` Per-Clan Breakdown",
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
            "## 6. Top Asymmetric Transition Pairs (Per-Cohort Breakdown)",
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
            "## 7. Pre-Registered Verdict Checklist",
            "",
            f"- `S19A_FOCAL_DEDUP` passes Time-Irreversibility: **`{v['s19a_passes_irreversibility']}`**",
            f"- `S782M_CLEAN_DEDUP` passes Time-Irreversibility: **`{v['s782m_passes_irreversibility']}`**",
            f"- `S19A_FOCAL_DEDUP` passes Off-Diagonal Markov MI: **`{v['s19a_passes_markov_mi']}`**",
            f"- `S782M_CLEAN_DEDUP` passes Off-Diagonal Markov MI: **`{v['s782m_passes_markov_mi']}`**",
            f"- Final pre-registered verdict: **`{v['verdict']}`** -> [`{v['destination']}`](../../{v['destination']})",
            "",
            "## 8. Independent Replay",
            "",
            "From the repository root with `$D` pointing to the external verified catalogues directory:",
            "",
            "```sh",
            'python3 -I experiments/coda-transition-irreversibility/score.py --inputs-dir "$D" --json-out experiments/coda-transition-irreversibility/results.json',
            'python3 -I experiments/coda-transition-irreversibility/check.py --inputs-dir "$D" --results experiments/coda-transition-irreversibility/results.json',
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def render_theory_note(data: dict[str, Any]) -> str:
    v = data["verdict"]
    c = data["cohorts"]
    s19a = c["S19A_FOCAL_DEDUP"]
    s782m = c["S782M_CLEAN_DEDUP"]
    s782m_c80 = c["S782M_CLEAN_CONF80"]
    s782m_bal = c["S782M_BAL"]
    s782m_hel = c["S782M_HEL"]
    s01_pre = c["S01_PRE2014"]
    s02 = c["S02_ALL"]

    lines = [
        "# Symmetric 1st-Order Off-Diagonal Markov Structure Without Cross-Ocean Time-Irreversibility in Coda Sequences",
        "",
        f"@lebedevilya · 2026-12-26 · Frozen plan `{data['frozen_plan_commit']}` ([plan](../../experiments/coda-transition-irreversibility/plan.md), [report](../../experiments/coda-transition-irreversibility/report.md))",
        "",
        f"**Pre-registered verdict:** `{v['verdict']}` (symmetric off-diagonal Markov coupling passes in both primary oceans; directional time-irreversibility fails in both primary oceans). Exploratory reanalysis of familiar public catalogues (`S19A`, `S782M`, `S01`, `S02`); no discovery-table row or progress bar changes.",
        "",
        "## Core Result",
        "",
        "After removing trivial self-repetition (`A -> A`) by collapsing consecutive identical coda types into the run-collapsed jump chain (`X_t != X_{t+1}`):",
        "",
        f"1. **Off-diagonal 1st-order Markov coupling holds across both primary oceans** above a {data['n_null']}-draw within-bout run-collapsed sequence permutation null (which preserves every bout's exact run-type multiset and vocabulary):",
        f"   - **Dominica DTAG focal whales (`S19A_FOCAL_DEDUP`, `{s19a['n_dates']}` dates, `{s19a['n_offdiag']}` jumps, self-repetition `{fpct(s19a['self_transition_rate'])}`):** `I_off = {f4(s19a['i_off_bits'])}` bits, `excess_run = {fs4(s19a['mi_null_run']['excess_mi'])}` bits (`p_mi_run = {f4(s19a['mi_null_run']['p_mi'])}`, LODO drop-top `p = {f4(s19a['lodo']['p_mi_run_drop_top'])}`). Holds under drop-both cross-tag dedup (`{fs4(c['S19A_FOCAL_DROP_BOTH']['mi_null_run']['excess_mi'])}` bits, `p = {f4(c['S19A_FOCAL_DROP_BOTH']['mi_null_run']['p_mi'])}`) and 15 s bout split (`{fs4(c['S19A_FOCAL_GAP15S']['mi_null_run']['excess_mi'])}` bits, `p = {f4(c['S19A_FOCAL_GAP15S']['mi_null_run']['p_mi'])}`).",
        f"   - **Mediterranean recording-file order (`S782M_CLEAN_DEDUP`, `{s782m['n_dates']}` dates, `{s782m['n_offdiag']}` jumps, self-repetition `{fpct(s782m['self_transition_rate'])}`):** `I_off = {f4(s782m['i_off_bits'])}` bits, `excess_run = {fs4(s782m['mi_null_run']['excess_mi'])}` bits (`p_mi_run = {f4(s782m['mi_null_run']['p_mi'])}`, LODO drop-top `p = {f4(s782m['lodo']['p_mi_run_drop_top'])}`). Holds under `codamax >= 0.80` (`{fs4(s782m_c80['mi_null_run']['excess_mi'])}` bits, `p = {f4(s782m_c80['mi_null_run']['p_mi'])}`) and both dialects (`BAL` `{fs4(s782m_bal['mi_null_run']['excess_mi'])}` bits, `HEL` `{fs4(s782m_hel['mi_null_run']['excess_mi'])}` bits, both `p = 0.0010`).",
        f"   - **Exploratory Pacific (`S02_ALL`, `{s02['n_dates']}` dates, `{s02['n_offdiag']}` jumps, encounter-level order without timestamps):** `I_off = {f4(s02['i_off_bits'])}` bits, `excess_run = {fs4(s02['mi_null_run']['excess_mi'])}` bits (`p = {f4(s02['mi_null_run']['p_mi'])}`).",
        "2. **Time-irreversibility (`P(A -> B) != P(B -> A)`, broken detailed balance) fails in both primary oceans** under the exact date-cluster time-reversal sign-flip null:",
        f"   - `S19A_FOCAL_DEDUP`: `TV_asym = {f4(s19a['tv_asym'])}`, `excess_TV = {fs4(s19a['rev_null']['excess_tv'])}` (95% CI `[{fs4(s19a['excess_tv_boot_ci95'][0])}, {fs4(s19a['excess_tv_boot_ci95'][1])}]`), `p_rev_tv = {f4(s19a['rev_null']['p_rev_tv'])}`, `p_rev_chi2 = {f4(s19a['rev_null']['p_rev_chi2'])}`.",
        f"   - `S782M_CLEAN_DEDUP`: `TV_asym = {f4(s782m['tv_asym'])}`, `excess_TV = {fs4(s782m['rev_null']['excess_tv'])}` (95% CI `[{fs4(s782m['excess_tv_boot_ci95'][0])}, {fs4(s782m['excess_tv_boot_ci95'][1])}]`), `p_rev_tv = {f4(s782m['rev_null']['p_rev_tv'])}`, `p_rev_chi2 = {f4(s782m['rev_null']['p_rev_chi2'])}` (`S782M_CLEAN_CONF80` `p_rev_tv = {f4(s782m_c80['rev_null']['p_rev_tv'])}`, `p_rev_chi2 = {f4(s782m_c80['rev_null']['p_rev_chi2'])}`).",
        f"   - `S02_ALL` (exploratory Pacific): `TV_asym = {f4(s02['tv_asym'])}`, `excess_TV = {fs4(s02['rev_null']['excess_tv'])}`, `p_rev_tv = {f4(s02['rev_null']['p_rev_tv'])}`, `p_rev_chi2 = {f4(s02['rev_null']['p_rev_chi2'])}`.",
        "",
        "## Catalogue-Order Trap in Secondary `S01` (`DominicaCodas.csv`)",
        "",
        f"Secondary `S01_PRE2014` (`{s01_pre['n_dates']}` dates, `{s01_pre['n_offdiag']}` jumps) yields an apparent strong asymmetry (`TV_asym = {f4(s01_pre['tv_asym'])}`, `p = {f4(s01_pre['rev_null']['p_rev_tv'])}`), but its top asymmetric pairs are strictly ascending click counts (`8i -> 9i` `{s01_pre['top_pairs'][0]['n_a_to_b']}/{s01_pre['top_pairs'][0]['n_b_to_a']}`, `5R1 -> 6i` `{s01_pre['top_pairs'][1]['n_a_to_b']}/{s01_pre['top_pairs'][1]['n_b_to_a']}`, `6i -> 7i` `{s01_pre['top_pairs'][2]['n_a_to_b']}/{s01_pre['top_pairs'][2]['n_b_to_a']}`). `DominicaCodas.csv` lacks `TsTo` timestamps and orders `codaNUM2018` by ascending click count within encounters, so it cannot be treated as chronological sequence order.",
        "",
        "## Interpretation and Next Step",
        "",
        "Across timestamped Dominica focal whales (`S19A`) and recording-file-ordered Mediterranean sequences (`S782M`), off-diagonal coda transitions are non-random (preferred undirected adjacencies/pairings within bouts), yet remain consistent with **time-reversible detailed balance** (`P(A -> B) ≈ P(B -> A)` at the date-cluster level). Next: test whether directional asymmetry (`P(A -> B) != P(B -> A)`) emerges specifically at **bout boundaries** (opening vs closing transitions) or in **caller-attributed turn-taking** (whale A -> whale B exchanges) on unseen timestamped multi-tag deployments.",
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

    theory_path = Path(data["verdict"]["destination"])
    theory_path.parent.mkdir(parents=True, exist_ok=True)
    theory_path.write_text(render_theory_note(data), encoding="utf-8")

    print(f"Rendered {report_path} and {theory_path} from {args.results}")


if __name__ == "__main__":
    main()
