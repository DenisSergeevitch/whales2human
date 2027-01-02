#!/usr/bin/env python3
"""Write theories/failed/s03-vowel-switch-gaps.md from results.json."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

def s3(val: float) -> str:
    return f"{val:+.3f}"


def rng(lo: float, hi: float) -> str:
    return f"{lo:+.3f} to {hi:+.3f}"


def render(res: dict) -> str:
    meta = res["metadata"]
    hc = res["hygiene_counts"]
    pr = res["pooled_rates"]
    m = res["metrics"]
    db = res["date_bootstrap"]
    lodo = res["lodo"]
    diag = res["diagnostics"]
    verd = res["verdict"]
    per_date = res["per_date"]
    added = res["added_after_scoring"]
    one = added["edge_excess_by_odd_clicks"]["one_odd_click"]
    two = added["edge_excess_by_odd_clicks"]["two_or_more"]
    need = added["adj_needed_for_p01"]
    tl = diag["terminal_lengthening_check"]
    tf = diag["transitions_full"]
    tnl = diag["transitions_nolast"]
    st = diag["length_strata"]
    gap = m["equal_date_lnici_full"]
    guard = m["equal_date_lnici_nolast"]
    edge = m["equal_date_edge_excess"]
    first = m["equal_date_first_excess"]
    last = m["equal_date_last_excess"]

    def main_row(name: str, key: str) -> str:
        x, b, l = m[f"equal_date_{key}"], db[key], lodo[key]
        return (
            f"| {name} | {s3(x['obs'])} | {s3(x['perm_mean'])} | {s3(x['adj'])} | {x['p_perm']:.3f} | "
            f"{rng(*b['raw_boot_ci95'])} | {rng(*b['adj_boot_ci95'])} | {rng(l['adj_min'], l['adj_max'])} | "
            f"{b['dates_positive_adj']} of {b['n_dates']} |"
        )

    def pooled_row(name: str, key: str) -> str:
        x = m[f"pooled_{key}"]
        return f"| {name} | {s3(x['obs'])} | {s3(x['perm_mean'])} | {s3(x['adj'])} | {x['p_perm']:.3f} |"

    lines = [
        "# T-3548 · Vowel switches inside codas were not shown to fall in longer gaps or at coda edges",
        "",
        "Follow-up to [T-692](../current/hinge.md) · [#3548](https://github.com/DenisSergeevitch/whales2human/pull/3548) · @lebedevilya with Antigravity, corrected with an AI agent · 26 December 2026, corrected 27 December 2026",
        "",
        f"[Plan](../../experiments/s03-vowel-switch-gaps/plan.md), frozen in `{meta['plan_commit']}` before scoring · [results.json](../../experiments/s03-vowel-switch-gaps/results.json) · [Replay](#replay) · Source: Gašper Beguš, [S03](../../SOURCES.md#s03-galapagos-codas)",
        "",
        f"**Planned verdict: `{verd['gap_duration']}` for longer gaps (test A) and `{verd['edge_localization']}` for coda edges (test B).** `NULL` means that the planned bar was missed. It does not show that there is no such pattern.",
        "",
        "In S03, a program gave each click of a coda the letter `a` or `i` from its spectrum. A switch is a change of letter from one click to the next. We asked if switches fall in longer gaps, or in the first and last gap of a coda. This is exploratory work on a file that was already used many times, for example in [T-560](prefix-mix.md), [T-639](../current/spectral-step.md), [T-769](../current/dayvoice.md) and the [three studies below](#earlier-work-on-the-same-file). It compares clicks within a coda. It says nothing about listeners.",
        "",
        "## Planned results",
        "",
        f"We used {hc['kept_mixed_codas']} codas with both letters, from {hc['kept_dates']} dates, with {hc['total_gaps']} gaps. The edge test used the {hc['kept_mixed_n4plus']} codas with four or more clicks. For the comparison, we shuffled the letters inside each coda at random, {meta['n_perm']} times. The gaps and the number of each letter stay the same. Each date has equal weight. Intervals come from drawing the dates again {meta['n_boot']} times.",
        "",
        "Gap rows are in log units (ln). Edge rows are the share of switches at the edge minus the share in inner gaps.",
        "",
        "| Measure | Observed | Shuffled mean | Difference | p | 95% interval, observed | 95% interval, difference | Difference without any one date | Dates above 0 |",
        "| --- | ---: | ---: | ---: | ---: | --- | --- | --- | ---: |",
        main_row("**Gap length, switch minus no switch (test A)**", "lnici_full"),
        main_row("Same, last gap left out (guard of test A)", "lnici_nolast"),
        main_row("Gap length, coda mean removed", "centered_full"),
        main_row("Same, last gap left out, 4+ clicks", "centered_nolast"),
        main_row("**Both edges (test B)**", "edge_excess"),
        main_row("First gap only", "first_excess"),
        main_row("Last gap only", "last_excess"),
        "",
        "| All codas pooled, no date weights | Observed | Shuffled mean | Difference | p |",
        "| --- | ---: | ---: | ---: | ---: |",
        pooled_row("Gap length", "lnici_full"),
        pooled_row("Gap length, last gap left out", "lnici_nolast"),
        pooled_row("Gap length, coda mean removed", "centered_full"),
        pooled_row("Both edges", "edge_excess"),
        "",
        f"- **Test A.** It needed p < .01, and p < .05 without the last gap. It got p = {gap['p_perm']:.3f} and {guard['p_perm']:.3f}. The lean is toward shorter gaps, not longer ones.",
        f"- **Test B.** It needed p < .01 for both edges together, and got p = {edge['p_perm']:.3f}. This alone makes the verdict `{verd['edge_localization']}`.",
        f"- **First gap.** Its own planned bar was p < .05 and an interval without 0. It passes: p = {first['p_perm']:.3f}, observed {rng(*db['first_excess']['raw_boot_ci95'])}. But shuffled codas already give about {s3(first['perm_mean'])}, not 0. The interval of the difference is {rng(*db['first_excess']['adj_boot_ci95'])} and includes 0. So this is a weak lead.",
        f"- **Last gap.** It is long here, as in the Pacific and Mediterranean calls of [T-1762](../current/rhythm-universals.md): {tl['geom_ratio_last_over_nonlast']:.3f} times the other gaps, pooled over codas of different lengths, and the longest gap in {tl['frac_codas_last_gap_longest']*100:.1f}% of codas. Added after scoring: compared inside each coda, it is {added['last_gap_ratio_paired_within_coda']:.2f} times the others. We did not find more switches there (difference {s3(last['adj'])}, p = {last['p_perm']:.3f}).",
        f"- **Pooled switch shares, 4+ clicks.** Both edges {pr['p_edge']:.4f}, first gap {pr['p_first']:.4f}, last gap {pr['p_last']:.4f}, inner gaps {pr['p_int']:.4f}. Short codas have more edge gaps and more switches, so shuffled codas also give an edge excess above 0.",
        "",
        "## One odd click or more (added after scoring)",
        "",
        "This split was made in review, after the result was known. An odd click is a click with the rarer letter of its coda. We split the codas of test B by the number of odd clicks and used the same shuffles.",
        "",
        "| Odd clicks | Codas | Dates | Observed edge excess | Shuffled mean | Difference | p |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name, x in (("One", one), ("Two or more", two)):
        lines.append(
            f"| {name} | {x['n_codas']} | {x['n_dates']} | {s3(x['obs'])} | {s3(x['perm_mean'])} | {s3(x['adj'])} | {x['p_perm']:.3f} |"
        )
    lines.extend([
        "",
        f"The result of test B is an average of two groups that point in opposite directions. With one odd click, switches are more often at the edges. With two or more, the lean is the other way, but chance can explain it (p = {two['p_perm']:.3f}).",
        "",
        "This is no independent confirmation of T-2489. It is the same file, and T-2489 had already found lone odd clicks more often at the ends.",
        "",
        "## Earlier work on the same file",
        "",
        "The plan missed these three studies.",
        "",
        "- [T-692](../current/hinge.md) took the first four clicks when they held exactly one switch. The longest gap found the switch in 20 of 60 cases, the shortest in 23 of 60. By chance it is one in three. That test was inconclusive. It does not contradict our lean toward shorter gaps, on the same recordings.",
        "- Its follow-up, [#2393](../../experiments/reciprocal-spectral-gaps/README.md), compared `a->i` with `i->a` gaps. The difference fell from +0.204 to +0.011 after the usual gap at each place in the coda was removed. So the gap between `a->i` and `i->a` in our table below is not a lead.",
        "- [T-2489](../../experiments/galapagos-edge-labels/README.md) took codas with one odd click. A coda became all one letter after removing an end click in 33.3% of cases, and after removing an inner click in 12.8%.",
        "",
        "## What this can miss",
        "",
        f"To reach p < .01, the difference had to be larger than about {need['equal_date_edge_excess']:.2f} for the edges and {need['equal_date_lnici_full']:.2f} in ln gap (added after scoring). A true effect of that size would be missed about half of the time, and a smaller one more often. This covers the p < .01 bar only, not the other conditions of the plan.",
        "",
        "Not tested: two whales calling at once, echoes, and a program that reads the letters differently when clicks are close together or at the start of a coda. S03 has no caller names, clans, coda types or sound files, so we cannot separate these from the way a whale makes the coda.",
        "",
        "## Corrections of 27 December 2026",
        "",
        "The frozen plan stays as it was. It needs these notes.",
        "",
        "- It missed T-692, #2393 and T-2489.",
        "- It says \"within-caller\". S03 does not name callers. The right words are \"within-coda\".",
        f"- It says \"exact permutations\". They are {meta['n_perm']} random shuffles.",
        "",
        "The first version of this page, its separate report (now part of this page) and its log row had these errors.",
        "",
        "- The title said that switches \"do not localize\" to longer gaps or coda edges. The tests cannot show that.",
        "- It said that the first gap missed its planned bar of p < .01. The bar was p < .05, and the first gap passed it.",
        f"- The log gave 1.540 for the last gap. The value in results.json was and is {tl['geom_ratio_last_over_nonlast']:.3f}.",
        "- It proposed the `a->i` against `i->a` difference as a next test. #2393 had already tested it.",
        "- The check program did not compare the diagnostics, the pooled shares or the table of dates. Now it does.",
        "",
        "## Next",
        "",
        "On new recordings, test whether the first gap holds more switches than the inner gaps, with codas of one odd click counted apart. The letters must be given without knowing the gaps, the click borders marked independently, and the callers known.",
        "",
        "## Other tables",
        "",
        "### Direction of the switch",
        "",
        "| Step | Gaps | Mean ln gap (geometric mean) | Gaps, last left out | Mean ln gap (geometric mean) |",
        "| --- | ---: | ---: | ---: | ---: |",
    ])
    for tk in ("a->a", "i->i", "a->i", "i->a"):
        f_row = tf[tk]
        nl_row = tnl[tk]
        lines.append(
            f"| `{tk}` | `{f_row['n_gaps']}` | `{f_row['mean_ln_ici']:+.4f}` (`{f_row['geom_mean_ici_s']:.4f} s`) | "
            f"`{nl_row['n_gaps']}` | `{nl_row['mean_ln_ici']:+.4f}` (`{nl_row['geom_mean_ici_s']:.4f} s`) |"
        )

    lines.extend([
        "",
        "### Number of clicks",
        "",
        "All values are pooled and observed, without the shuffled mean removed.",
        "",
        "| Clicks | Codas | Dates | Switch / other gaps | ln gap | ln gap, last left out | Both edges | First gap | Last gap |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for sk, label in (("n3", "3"), ("n4_5", "4 to 5"), ("n6plus", "6 or more")):
        sr = st[sk]
        ee = f"`{sr['pooled_edge_excess']:+.4f}`" if sr["pooled_edge_excess"] is not None else "n/a"
        fe = f"`{sr['pooled_first_excess']:+.4f}`" if sr["pooled_first_excess"] is not None else "n/a"
        le = f"`{sr['pooled_last_excess']:+.4f}`" if sr["pooled_last_excess"] is not None else "n/a"
        lines.append(
            f"| {label} | `{sr['n_codas']}` | `{sr['n_dates']}` | `{sr['n_switch_gaps']} / {sr['n_nonswitch_gaps']}` | "
            f"`{sr['pooled_lnici_full']:+.4f}` | `{sr['pooled_lnici_nolast']:+.4f}` | {ee} | {fe} | {le} |"
        )

    lines.extend([
        "",
        "### Each date",
        "",
        "The ln gap columns have the shuffled mean removed. The edge columns are as observed.",
        "",
        "| Date | Codas (4+ clicks) | Gaps | ln gap | ln gap, last left out | Both edges | First gap | Last gap |",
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
        "### Rows left out",
        "",
        f"Of {hc['total_rows']} rows, we dropped {hc['dropped_bad_date']} with a bad date, {hc['dropped_bad_ici']} with a gap outside {meta['min_ici_s']} to {meta['max_ici_s']} s or not readable, {hc['dropped_lt3_clicks']} with fewer than three clicks, {hc['dropped_bad_vowel_str']} with a bad letter string and {hc['dropped_dedup_2ms']} near copies (same date and click count, all gaps within 2 ms). We left out {hc['excluded_pure_a']} codas with only `a` and {hc['excluded_pure_i']} with only `i`, which have no switch. All {diag['autovbycoda_counts'].get('?', 0)} of the {hc['kept_mixed_codas']} kept codas have the whole-coda label `?`, as in [T-560](prefix-mix.md). The column `mismatchN` is " + ", ".join(f"{k} in {v}" for k, v in sorted(diag["mismatchN_counts"].items(), key=lambda kv: int(kv[0]))) + " codas.",
        "",
        "## Replay",
        "",
        f"Python 3.11+, standard library only. Get `{meta['input_filename']}` from [S03](../../SOURCES.md#s03-galapagos-codas) (SHA-256 `{meta['sha256']}`) and put it in `$D/S03`. No step is manual.",
        "",
        "```sh",
        'python3 -I experiments/s03-vowel-switch-gaps/score.py --s03 "$D/S03/codasp.galapagos.20260423.csv" --out experiments/s03-vowel-switch-gaps/results.json',
        'python3 -I experiments/s03-vowel-switch-gaps/check.py --s03 "$D/S03/codasp.galapagos.20260423.csv"',
        "python3 -I experiments/s03-vowel-switch-gaps/render_report.py",
        "```",
        "",
        f"Expect `CHECK PASS (codas={hc['kept_mixed_codas']}, dates={hc['kept_dates']}, gap_duration={verd['gap_duration']}, edge_localization={verd['edge_localization']})`. The check program shares no code with the scorer, but uses the same rules and the same random seed.",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", default="experiments/s03-vowel-switch-gaps/results.json")
    ap.add_argument("--out", default="theories/failed/s03-vowel-switch-gaps.md")
    args = ap.parse_args()
    res = json.loads(Path(args.results).read_text(encoding="utf-8"))
    Path(args.out).write_text(render(res), encoding="utf-8")


if __name__ == "__main__":
    main()
