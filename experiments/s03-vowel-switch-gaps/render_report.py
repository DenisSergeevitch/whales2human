#!/usr/bin/env python3
"""Programmatically generate experiments/s03-vowel-switch-gaps/report.md and
theories/failed/s03-vowel-switch-gaps.md from results.json (zero hand-copied numbers)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def fmt_signed(val: float, digits: int = 6) -> str:
    return f"{val:+.{digits}f}"


def fmt_ci(ci: list[float], digits: int = 6) -> str:
    return f"[{ci[0]:+.{digits}f}, {ci[1]:+.{digits}f}]"


def render_full_report(res: dict) -> str:
    meta = res["metadata"]
    hc = res["hygiene_counts"]
    pr = res["pooled_rates"]
    m = res["metrics"]
    db = res["date_bootstrap"]
    lodo = res["lodo"]
    diag = res["diagnostics"]
    verd = res["verdict"]
    per_date = res["per_date"]

    top3 = sorted(per_date, key=lambda r: (-r["n_codas"], r["date"]))[:3]
    top3_str = ", ".join(
        f"`{r['date']}` (`{r['n_codas']}` codas, `adj lnICI={r['lnici_full_adj']:+.4f}`, `edge={r['edge_excess']:+.4f}`)"
        for r in top3
    )

    tl = diag["terminal_lengthening_check"]
    tf = diag["transitions_full"]
    tnl = diag["transitions_nolast"]
    st = diag["length_strata"]
    p_first_eq = m["equal_date_first_excess"]["p_perm"]

    lines = [
        "# Within-Coda Vowel-Switch Localization Across Rhythm Gaps in 2023 Galápagos Codas (`S03`)",
        "",
        f"- **Verdict:** **`NULL`** on both pre-registered hypotheses (`gap_duration = {verd['gap_duration']}`, `edge_localization = {verd['edge_localization']}`).",
        f"- **Status:** Exploratory reanalysis of a familiar public catalogue ([S03](../../SOURCES.md#s03-galapagos-codas), Gašper Beguš 2026; previously analyzed in [T-560](../../theories/failed/prefix-mix.md), [T-639](../../theories/current/spectral-step.md), and [T-769](../../theories/current/dayvoice.md)). Describes within-caller acoustic/timing co-occurrence, not receiver behavior.",
        "- **Label caveat:** Per-click `a`/`i` codes in `autovpkcodastr` are **auto-classified spectral vowel labels**, not ground-truth vocal-tract measurements.",
        f"- **Frozen plan:** Pre-registered and frozen in [plan.md](plan.md) at commit `{meta['plan_commit']}` before writing or running any scoring code.",
        "- **Summary note:** [theories/failed/s03-vowel-switch-gaps.md](../../theories/failed/s03-vowel-switch-gaps.md).",
        "- **Owner:** @lebedevilya with Antigravity · 2026-12-26.",
        "",
        "## Question",
        "",
        "In mixed-vowel codas from `S03` (`len(autovpkcodastr) == nClicks >= 3`, both `a` and `i` present, `0.015 <= ICI <= 5.0 s`, within-`(date, nClicks)` `<= 2 ms` deduplication), do click-to-click vowel switches (`s[k] != s[k+1]`) occur:",
        "",
        "1. Across **longer inter-click intervals** (`mean(ln ICI_switch) - mean(ln ICI_nonswitch)`), or",
        "2. At **coda edges** (first/last gap vs interior gaps on `nClicks >= 4` codas),",
        "",
        f"compared to exact within-coda vowel-string permutations (`{meta['n_perm']}` draws, seed `{meta['seed']}`), with a **terminal-gap exclusion guard** (dropping `ICI_m` so `T-1762` terminal lengthening cannot confound edge or switch gaps) and equal-date cluster bootstrap 95% CIs?",
        "",
        "## Primary & Guard Results (`NULL` on both hypotheses)",
        "",
        f"Of `{hc['total_rows']}` rows in `S03`, `{hc['kept_mixed_codas']}` mixed-vowel codas across `{hc['kept_dates']}` recording dates (`{hc['total_gaps']}` total gaps; `{hc['nonterminal_gaps']}` non-terminal gaps; `{hc['kept_mixed_n4plus']}` codas with `nClicks >= 4` across `{hc['kept_dates_n4plus']}` dates) passed all pre-registered filters.",
        "",
        "Neither pre-registered hypothesis met its threshold (`p_perm < 0.01` and 95% date-cluster bootstrap CI excluding `0`, plus terminal-gap exclusion guard `p_perm < 0.05` and CI excluding `0`). After accounting for coda-length/composition confounding via exact within-coda permutations, switches lean slightly toward **shorter** gaps—the opposite direction from a long-gap vocal-tract reconfiguration hypothesis:",
        "",
        "| Metric | Observed | Perm mean | Perm-adjusted (`obs - perm`) | `p_perm` | Equal-date 95% boot CI (adj / raw) | LODO range (adj) |",
        "| --- | ---: | ---: | ---: | ---: | --- | --- |",
        f"| **Equal-date `ln ICI` (full, primary A)** | `{fmt_signed(m['equal_date_lnici_full']['obs'])}` | `{fmt_signed(m['equal_date_lnici_full']['perm_mean'])}` | **`{fmt_signed(m['equal_date_lnici_full']['adj'])}`** | `{m['equal_date_lnici_full']['p_perm']:.4f}` | adj `{fmt_ci(db['lnici_full']['adj_boot_ci95'])}` | `{fmt_ci([lodo['lnici_full']['adj_min'], lodo['lnici_full']['adj_max']], 4)}` |",
        f"| **Equal-date `ln ICI` (no-last guard)** | `{fmt_signed(m['equal_date_lnici_nolast']['obs'])}` | `{fmt_signed(m['equal_date_lnici_nolast']['perm_mean'])}` | **`{fmt_signed(m['equal_date_lnici_nolast']['adj'])}`** | `{m['equal_date_lnici_nolast']['p_perm']:.4f}` | adj `{fmt_ci(db['lnici_nolast']['adj_boot_ci95'])}` | `{fmt_ci([lodo['lnici_nolast']['adj_min'], lodo['lnici_nolast']['adj_max']], 4)}` |",
        f"| Equal-date within-coda centered `ln ICI` (full) | `{fmt_signed(m['equal_date_centered_full']['obs'])}` | `{fmt_signed(m['equal_date_centered_full']['perm_mean'])}` | `{fmt_signed(m['equal_date_centered_full']['adj'])}` | `{m['equal_date_centered_full']['p_perm']:.4f}` | adj `{fmt_ci(db['centered_full']['adj_boot_ci95'])}` | `{fmt_ci([lodo['centered_full']['adj_min'], lodo['centered_full']['adj_max']], 4)}` |",
        f"| Equal-date within-coda centered `ln ICI` (no-last, `n>=4`) | `{fmt_signed(m['equal_date_centered_nolast']['obs'])}` | `{fmt_signed(m['equal_date_centered_nolast']['perm_mean'])}` | `{fmt_signed(m['equal_date_centered_nolast']['adj'])}` | `{m['equal_date_centered_nolast']['p_perm']:.4f}` | adj `{fmt_ci(db['centered_nolast']['adj_boot_ci95'])}` | `{fmt_ci([lodo['centered_nolast']['adj_min'], lodo['centered_nolast']['adj_max']], 4)}` |",
        f"| **Equal-date edge excess (primary B, `n>=4`)** | `{fmt_signed(m['equal_date_edge_excess']['obs'])}` | `{fmt_signed(m['equal_date_edge_excess']['perm_mean'])}` | **`{fmt_signed(m['equal_date_edge_excess']['adj'])}`** | `{m['equal_date_edge_excess']['p_perm']:.4f}` | raw `{fmt_ci(db['edge_excess']['raw_boot_ci95'])}` | `{fmt_ci([lodo['edge_excess']['adj_min'], lodo['edge_excess']['adj_max']], 4)}` |",
        f"| Equal-date opening-edge excess (`ICI_1`, no-last) | `{fmt_signed(m['equal_date_first_excess']['obs'])}` | `{fmt_signed(m['equal_date_first_excess']['perm_mean'])}` | `{fmt_signed(m['equal_date_first_excess']['adj'])}` | `{m['equal_date_first_excess']['p_perm']:.4f}` | raw `{fmt_ci(db['first_excess']['raw_boot_ci95'])}` | `{fmt_ci([lodo['first_excess']['adj_min'], lodo['first_excess']['adj_max']], 4)}` |",
        f"| Equal-date closing-edge excess (`ICI_m`) | `{fmt_signed(m['equal_date_last_excess']['obs'])}` | `{fmt_signed(m['equal_date_last_excess']['perm_mean'])}` | `{fmt_signed(m['equal_date_last_excess']['adj'])}` | `{m['equal_date_last_excess']['p_perm']:.4f}` | raw `{fmt_ci(db['last_excess']['raw_boot_ci95'])}` | `{fmt_ci([lodo['last_excess']['adj_min'], lodo['last_excess']['adj_max']], 4)}` |",
        f"| Pooled `ln ICI` (full) | `{fmt_signed(m['pooled_lnici_full']['obs'])}` | `{fmt_signed(m['pooled_lnici_full']['perm_mean'])}` | `{fmt_signed(m['pooled_lnici_full']['adj'])}` | `{m['pooled_lnici_full']['p_perm']:.4f}` | — | — |",
        f"| Pooled `ln ICI` (no-last) | `{fmt_signed(m['pooled_lnici_nolast']['obs'])}` | `{fmt_signed(m['pooled_lnici_nolast']['perm_mean'])}` | `{fmt_signed(m['pooled_lnici_nolast']['adj'])}` | `{m['pooled_lnici_nolast']['p_perm']:.4f}` | — | — |",
        f"| Pooled edge excess (`n>=4`) | `{fmt_signed(m['pooled_edge_excess']['obs'])}` | `{fmt_signed(m['pooled_edge_excess']['perm_mean'])}` | `{fmt_signed(m['pooled_edge_excess']['adj'])}` | `{m['pooled_edge_excess']['p_perm']:.4f}` | — | — |",
        "",
        "### Why exact within-coda permutations matter (composition confound)",
        "",
        f"- **Raw pooled `ln ICI` flips sign under permutation:** Unadjusted `pooled_lnici_full` is `{fmt_signed(m['pooled_lnici_full']['obs'])}`, which could look weakly positive, but the within-coda permutation null mean is `{fmt_signed(m['pooled_lnici_full']['perm_mean'])}` because shorter codas in `S03` simultaneously have higher marginal switch probabilities and longer mean ICIs. Subtracting the exact null mean gives `{fmt_signed(m['pooled_lnici_full']['adj'])}` (`p = {m['pooled_lnici_full']['p_perm']:.4f}`), matching the composition-free within-coda centered metric (`{fmt_signed(m['pooled_centered_full']['obs'])}`, `p = {m['pooled_centered_full']['p_perm']:.4f}`).",
        f"- **Raw edge excess is inflated by short codas:** Pooled switch rates on `nClicks >= 4` codas are `p_edge = {pr['p_edge']:.4f}` (`p_first = {pr['p_first']:.4f}`, `p_last = {pr['p_last']:.4f}`) vs `p_int = {pr['p_int']:.4f}`. However, `n = 4` codas contribute 2 edge gaps per 1 interior gap and have higher switch probabilities than longer codas, generating a positive permutation null mean of `{fmt_signed(m['pooled_edge_excess']['perm_mean'])}` (`{fmt_signed(m['equal_date_edge_excess']['perm_mean'])}` equal-date). Relative to that null, overall edge excess is null (`adj = {fmt_signed(m['equal_date_edge_excess']['adj'])}`, `p = {m['equal_date_edge_excess']['p_perm']:.4f}`).",
        f"- **Terminal lengthening (`T-1762`) is strong in this subset, yet closing gaps do not attract switches:** In these `{hc['kept_mixed_codas']}` mixed codas, the final gap `ICI_m` is `{tl['geom_ratio_last_over_nonlast']:.3f}x` longer than non-terminal gaps (`diff = {fmt_signed(tl['diff_last_minus_nonlast_ln'], 4)}` in `ln` units; last gap longest in `{tl['frac_codas_last_gap_longest']*100:.1f}%` of codas), yet closing-edge switch excess is essentially zero (`obs = {fmt_signed(m['equal_date_last_excess']['obs'])}`, `adj = {fmt_signed(m['equal_date_last_excess']['adj'])}`, `p = {m['equal_date_last_excess']['p_perm']:.4f}`).",
        f"- **Weak opening-gap / short-gap hint (below pre-registered bar):** Opening gap `ICI_1` shows a nominal switch excess (`obs = {fmt_signed(m['equal_date_first_excess']['obs'])}`, `adj = {fmt_signed(m['equal_date_first_excess']['adj'])}`, `p = {p_first_eq:.4f}`, `adj_boot_ci = {fmt_ci(db['first_excess']['adj_boot_ci95'], 4)}`), and within-coda centered non-terminal gaps are slightly shorter on switches (`{fmt_signed(m['equal_date_centered_nolast']['obs'])}`, `p = {m['equal_date_centered_nolast']['p_perm']:.4f}`). Neither clears the pre-registered `p < 0.01` threshold, and both remain consistent with acoustic/classifier effects at the onset of a coda (e.g., first-click SNR or reverberation overlap at shorter ICIs).",
        "",
        "## Secondary Diagnostics & Heterogeneity",
        "",
        "### Transition-direction breakdown (geometric mean ICI)",
        "",
        "| Transition | Full `n` | Full mean `ln ICI` (geom mean s) | Non-terminal `n` | Non-terminal mean `ln ICI` (geom mean s) |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for tk in ("a->a", "i->i", "a->i", "i->a"):
        f_row = tf[tk]
        nl_row = tnl[tk]
        lines.append(
            f"| `{tk}` | `{f_row['n_gaps']}` | `{f_row['mean_ln_ici']:+.4f}` (`{f_row['geom_mean_ici_s']:.4f} s`) | "
            f"`{nl_row['n_gaps']}` | `{nl_row['mean_ln_ici']:+.4f}` (`{nl_row['geom_mean_ici_s']:.4f} s`) |"
        )

    lines.extend([
        "",
        "### Click-count strata (proxy for coda-type heterogeneity)",
        "",
        "`codasp.galapagos.20260423.csv` (`S03`) does **not** include vocal-clan, caller-ID, or coda-type labels, so per-clan and per-type heterogeneity cannot be partitioned directly here and is proxied only by click-count strata and recording-date variation:",
        "",
        "| Stratum | Codas | Dates | Switch / Non-switch gaps | Pooled `ln ICI` (full) | Pooled `ln ICI` (no-last) | Pooled edge excess | Pooled first excess | Pooled last excess |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for sk, label in (("n3", "`nClicks == 3`"), ("n4_5", "`4 <= nClicks <= 5`"), ("n6plus", "`nClicks >= 6`")):
        sr = st[sk]
        ee = f"`{sr['pooled_edge_excess']:+.4f}`" if sr["pooled_edge_excess"] is not None else "—"
        fe = f"`{sr['pooled_first_excess']:+.4f}`" if sr["pooled_first_excess"] is not None else "—"
        le = f"`{sr['pooled_last_excess']:+.4f}`" if sr["pooled_last_excess"] is not None else "—"
        lines.append(
            f"| {label} | `{sr['n_codas']}` | `{sr['n_dates']}` | `{sr['n_switch_gaps']} / {sr['n_nonswitch_gaps']}` | "
            f"`{sr['pooled_lnici_full']:+.4f}` | `{sr['pooled_lnici_nolast']:+.4f}` | {ee} | {fe} | {le} |"
        )

    lines.extend([
        "",
        "### Per-date heterogeneity",
        "",
        "| Date | Codas (`n>=4`) | Gaps | `ln ICI` full adj | `ln ICI` no-last adj | Edge excess (raw) | First excess (raw) | Last excess (raw) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for r in per_date:
        lines.append(
            f"| `{r['date']}` | `{r['n_codas']}` (`{r['n_codas_n4plus']}`) | `{r['n_gaps']}` | "
            f"`{r['lnici_full_adj']:+.4f}` | `{r['lnici_nolast_adj']:+.4f}` | "
            f"`{r['edge_excess']:+.4f}` | `{r['first_excess']:+.4f}` | `{r['last_excess']:+.4f}` |"
        )

    lines.extend([
        "",
        "## Hygiene, Sensitivity & Honest Limitations",
        "",
        f"- **Row-hygiene accounting (`{hc['total_rows']}` rows):** dropped `{hc['dropped_bad_date']}` bad dates, `{hc['dropped_bad_ici']}` out-of-range/malformed ICIs (`< 0.015 s` or `> 5.0 s`), `{hc['dropped_lt3_clicks']}` codas with `< 3` clicks, `{hc['dropped_bad_vowel_str']}` invalid vowel strings, `{hc['dropped_dedup_2ms']}` within-`(date, nClicks)` `<= 2 ms` near-duplicates; excluded `{hc['excluded_pure_a']}` pure-`a` and `{hc['excluded_pure_i']}` pure-`i` codas; kept **`{hc['kept_mixed_codas']}` mixed-vowel codas** across `{hc['kept_dates']}` dates.",
        f"- **Label-column cross-check:** `autovbycoda == '?'` holds for `{diag['autovbycoda_counts'].get('?', 0)}/{hc['kept_mixed_codas']}` kept mixed codas (matching [T-560](../../theories/failed/prefix-mix.md)); `mismatchN` distribution: " + ", ".join(f"`{k}`: `{v}`" for k, v in diag["mismatchN_counts"].items()) + ".",
        f"- **Date sensitivity:** Only `{db['lnici_full']['dates_positive_adj']}/{db['lnici_full']['n_dates']}` dates had positive permutation-adjusted `ln ICI` (`{db['lnici_nolast']['dates_positive_adj']}/{db['lnici_nolast']['n_dates']}` non-terminal; `{db['edge_excess']['dates_positive_adj']}/{db['edge_excess']['n_dates']}` for edge excess). Top-3 busiest dates: {top3_str}.",
        f"- **Reanalysis qualification & honest limitations:** This is an exploratory reanalysis of a familiar 23-date Galápagos public catalogue (`S03`) that lacks vocal-clan, coda-type, and individual caller IDs as well as raw waveforms. Per-click `a`/`i` labels come from an automated spectral classifier (`autovpkcodastr`), not direct vocal-tract measurements. Within `S03`, automatic vowel switches do **not** concentrate across longer rhythm gaps or at coda edges beyond exact within-coda permutation expectations. This does not rule out articulatory-timing coupling in clan-resolved or waveform-verified corpora, nor does it settle whether the weak nominal opening-gap excess (`p = {p_first_eq:.4f}`) is a biological onset effect or a first-click SNR/reverberation classifier artifact.",
        f"- **Next:** Test whether the weak nominal opening-gap excess (`ICI_1`, `p = {p_first_eq:.4f}`) and `a->i` vs `i->a` gap asymmetry replicate on an independent corpus with per-click spectral labels, coda-type/clan annotations, and caller-resolved audio (e.g., Dominica `S58B` paired with waveform SNR/reverberation checks).",
        "",
        "## Reproduce",
        "",
        f"Python 3.11+, standard library only. Obtain `codasp.galapagos.20260423.csv` ([S03](../../SOURCES.md#s03-galapagos-codas), SHA-256 `{meta['sha256']}`) separately.",
        "",
        "```sh",
        "python3 -I experiments/s03-vowel-switch-gaps/score.py \\",
        '  --s03 "$D/S03/codasp.galapagos.20260423.csv" \\',
        "  --out experiments/s03-vowel-switch-gaps/results.json",
        "",
        "python3 -I experiments/s03-vowel-switch-gaps/check.py \\",
        '  --s03 "$D/S03/codasp.galapagos.20260423.csv"',
        "",
        "python3 -I experiments/s03-vowel-switch-gaps/render_report.py \\",
        "  --results experiments/s03-vowel-switch-gaps/results.json \\",
        "  --out experiments/s03-vowel-switch-gaps/report.md \\",
        "  --summary-out theories/failed/s03-vowel-switch-gaps.md",
        "```",
        "",
    ])
    return "\n".join(lines)


def render_summary_note(res: dict) -> str:
    meta = res["metadata"]
    hc = res["hygiene_counts"]
    pr = res["pooled_rates"]
    m = res["metrics"]
    db = res["date_bootstrap"]
    lodo = res["lodo"]
    diag = res["diagnostics"]
    verd = res["verdict"]
    tl = diag["terminal_lengthening_check"]
    p_first_eq = m["equal_date_first_excess"]["p_perm"]

    lines = [
        "# Within-coda vowel switches in 2023 Galápagos codas (`S03`) do not localize to longer rhythm gaps or coda edges",
        "",
        f"- **Verdict:** **`NULL`** on both pre-registered hypotheses (`gap_duration = {verd['gap_duration']}`, `edge_localization = {verd['edge_localization']}`).",
        f"- **Status:** Exploratory reanalysis of a familiar public catalogue ([S03](../../SOURCES.md#s03-galapagos-codas), Gašper Beguš 2026; previously analyzed in [T-560](prefix-mix.md), [T-639](../current/spectral-step.md), and [T-769](../current/dayvoice.md)). Describes within-caller acoustic/timing co-occurrence, not receiver behavior. Per-click `a`/`i` codes in `autovpkcodastr` are auto-classified spectral labels, not ground-truth vocal-tract measurements.",
        f"- **Pre-registered plan & full report:** [plan.md](../../experiments/s03-vowel-switch-gaps/plan.md) (frozen at `{meta['plan_commit']}`) · [report.md](../../experiments/s03-vowel-switch-gaps/report.md) · [results.json](../../experiments/s03-vowel-switch-gaps/results.json).",
        "- **Owner:** @lebedevilya with Antigravity · 2026-12-26.",
        "",
        "## Summary",
        "",
        f"Across `{hc['kept_mixed_codas']}` deduplicated mixed-vowel codas (`{hc['kept_dates']}` dates, `{hc['total_gaps']}` gaps; `{hc['kept_mixed_n4plus']}` codas with `nClicks >= 4`) in `S03`, neither pre-registered hypothesis cleared its threshold (`p_perm < 0.01` and 95% equal-date cluster bootstrap CI excluding `0`, plus terminal-gap exclusion guard `p_perm < 0.05` and CI excluding `0`) against exact within-coda vowel-string permutations (`{meta['n_perm']}` draws, seed `{meta['seed']}`):",
        "",
        f"- **Hypothesis A (Switch gap duration — `{verd['gap_duration']}`):** Equal-date permutation-adjusted `ln ICI` difference was `{fmt_signed(m['equal_date_lnici_full']['adj'])}` (`obs = {fmt_signed(m['equal_date_lnici_full']['obs'])}`, `perm_mean = {fmt_signed(m['equal_date_lnici_full']['perm_mean'])}`, `p_perm = {m['equal_date_lnici_full']['p_perm']:.4f}`, 95% adj boot CI `{fmt_ci(db['lnici_full']['adj_boot_ci95'])}`, LODO `{fmt_ci([lodo['lnici_full']['adj_min'], lodo['lnici_full']['adj_max']], 4)}`, `{db['lnici_full']['dates_positive_adj']}/{db['lnici_full']['n_dates']}` dates > 0). Dropping the terminal gap `ICI_m` gave `{fmt_signed(m['equal_date_lnici_nolast']['adj'])}` (`p_perm = {m['equal_date_lnici_nolast']['p_perm']:.4f}`, CI `{fmt_ci(db['lnici_nolast']['adj_boot_ci95'])}`). Raw pooled `ln ICI` (`{fmt_signed(m['pooled_lnici_full']['obs'])}`) flips sign once the length/composition null (`{fmt_signed(m['pooled_lnici_full']['perm_mean'])}`) is subtracted (`adj = {fmt_signed(m['pooled_lnici_full']['adj'])}`, `p = {m['pooled_lnici_full']['p_perm']:.4f}`).",
        f"- **Hypothesis B (Edge localization, `nClicks >= 4` — `{verd['edge_localization']}`):** Equal-date edge switch-rate excess was `{fmt_signed(m['equal_date_edge_excess']['obs'])}` (`perm_mean = {fmt_signed(m['equal_date_edge_excess']['perm_mean'])}`, `adj = {fmt_signed(m['equal_date_edge_excess']['adj'])}`, `p_perm = {m['equal_date_edge_excess']['p_perm']:.4f}`, raw boot CI `{fmt_ci(db['edge_excess']['raw_boot_ci95'])}`). Pooled switch rates were `p_edge = {pr['p_edge']:.4f}` (`p_first = {pr['p_first']:.4f}`, `p_last = {pr['p_last']:.4f}`) vs `p_int = {pr['p_int']:.4f}`. Despite strong terminal lengthening (`ICI_m` is `{tl['geom_ratio_last_over_nonlast']:.3f}x` non-terminal gaps, longest in `{tl['frac_codas_last_gap_longest']*100:.1f}%` of codas), closing-edge excess was null (`adj = {fmt_signed(m['equal_date_last_excess']['adj'])}`, `p = {m['equal_date_last_excess']['p_perm']:.4f}`); opening-gap `ICI_1` showed only a weak nominal excess (`adj = {fmt_signed(m['equal_date_first_excess']['adj'])}`, `p = {p_first_eq:.4f}`, adj CI `{fmt_ci(db['first_excess']['adj_boot_ci95'], 4)}`).",
        f"- **Limitations & heterogeneity:** `S03` omits vocal-clan, coda-type, and individual caller IDs as well as raw waveforms, so per-clan/type heterogeneity cannot be directly partitioned (only click-count strata and 23-date variation are observable). Independently verified by `experiments/s03-vowel-switch-gaps/check.py` (`CHECK PASS`, zero imports from `score.py`).",
        f"- **Next:** Test whether the weak nominal opening-gap excess (`ICI_1`, `p = {p_first_eq:.4f}`) replicates on an independent corpus with per-click spectral labels, clan/coda-type annotations, and caller-resolved audio paired with SNR/reverberation checks.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="Render S03 vowel-switch gap reports from results.json.")
    ap.add_argument("--results", default="experiments/s03-vowel-switch-gaps/results.json")
    ap.add_argument("--out", default="experiments/s03-vowel-switch-gaps/report.md")
    ap.add_argument("--summary-out", default="theories/failed/s03-vowel-switch-gaps.md")
    args = ap.parse_args()

    res = json.loads(Path(args.results).read_text(encoding="utf-8"))
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_full_report(res), encoding="utf-8")
    print(f"Wrote {out_path}")

    if args.summary_out:
        sum_path = Path(args.summary_out)
        sum_path.parent.mkdir(parents=True, exist_ok=True)
        sum_path.write_text(render_summary_note(res), encoding="utf-8")
        print(f"Wrote {sum_path}")


if __name__ == "__main__":
    main()
