# T-772 · Where do systematic recordings and selected first clicks share evidence?

**487 of 585 first-click times recur in seven same-name pairs. Only 66 matches agree on all three estimates. Deletion changed profile distance by .00501 ms over control.**

@weals-theater with OpenAI Codex · 2026-12-21 · Exploratory measurement audit. Codex designed, ran and cross-checked the calculations. Keep the dependence check. Audit time origins and processing against original recordings.

Related work · [#120](https://github.com/DenisSergeevitch/whales2human/pull/120) · [#126](https://github.com/DenisSergeevitch/whales2human/pull/126) · [#632](https://github.com/DenisSergeevitch/whales2human/pull/632)

[Plan](../../experiments/ipiclock-plan.md) · [Follow-up design](https://github.com/weals-theater/whales2human/blob/d8c1b99c0dad40772b140b90be1ecbcfb765e63c/experiments/ipiclock-plan.md) · [Replay](../../experiments/README.md#ipiclock)

[S120](../../SOURCES.md#s120-dominica-pulse-intervals) · Mevorach et al. (2025), Project CETI and DSWP. Gero and Mevorach collected the observations. The authors used the CETI detector and manual detection where necessary. Separate workbook terms unclear. No data distributed. The four original gates are unchanged. Added checks retain the primary outcomes. Reusing these observations cannot resolve callers, echoes, independence across days or hearing. No evidence of meaning or a recipient response.

### What counts as shared?

We compare stored numbers, with no offset fit. TOA is the arrival time in a file, IPI the spacing of pulses within a click. A common time key is evidence of dependence. It cannot prove that two rows contain identical audio or share a processing history. #120 screened names and #126 linked another archive. Here the unit is a cross-protocol pair inside S120. #773 excludes repeated names for a separate sampling comparison.

Among the 465 sheet/year/protocol/date/name groups there are 457 literal names. Seven recur across protocols on the same sheet and date. One other name spans two dates. Use only unique finite times within a group, including numeric text. No tied time in the seven pairs. Average files within each date, then weight dates equally. Require three dates and positive advantages after removing each date. Use 1.5–4.5 ms inclusive for phase distributions only.

| Sheet and date, ordered by name | First / systematic | Exact / within 1 ms | Identical phase / identical triples | IQR of matched / other systematic IPIs, ms |
| --- | ---: | ---: | ---: | ---: |
| F&U 2015-03-26 a | 32 / 384 | 32 / 32 | 32 / 17 | .220 / .730 |
| F&U 2015-03-26 b | 98 / 943 | 96 / 96 | 96 / 15 | .170 / .300 |
| F&U 2015-03-31 | 113 / 730 | 113 / 113 | 37 / 2 | .270 / .690 |
| F&U 2016-05-16 | 28 / 1093 | 0 / 0 | — | — |
| F&U 2023-02-27 | 122 / 480 | 103 / 103 | 28 / 7 | .345 / .940 |
| J 2016-05-13 a | 161 / 609 | 143 / 143 | 110 / 25 | .270 / .370 |
| J 2016-05-13 b | 31 / 603 | 0 / 23 | — | — |

### Four decisions

- **H1 passes for common keys.** 487/585 pooled. The five-date mean was 65.56%, above 50% and over 40 points ahead of the strongest shift per file. Every shift of ±1, ±2 or ±5 s gave zero. Omit-one-date means 56.95–81.95%. Requiring unambiguous matches within 1 ms both ways gave 510/585 and 72.98% by date, zero ambiguous. In 37 other-name comparisons on the same sheet and day there were 0 exact and 5 near matches in 3,367 opportunities. These reuse rows.
- **H2 fails.** All 487 matches have three measurements. Phase alone agrees in 303, phase plus cepstrum and autocorrelation in 66. Among the five files with ≥5 matches on four dates, triple identity averaged 15.11% vs 0.24% after cycling complete systematic vectors forward by one. The gain ranged from 8.36 to 19.23 points across date omissions. Required 90% identity and a 50-point gain. Do not copy the estimates across protocols.
- **H3 passes.** In those same five files at least ten in-range values remained per side. Mean systematic phase interquartile range was .27000 ms on exact hits vs .62875 on other clicks. The reduction was .35875 vs .01902 ms averaging all nonzero cyclic shifts of the mask in time order. The gates were .10 reduction and .05 gain. Omission gains .28027–.37334 ms. In the first J file 166 of 608 rotations did at least as well. A selected time window, recurring source or propagation path could compress the spread.
- **H4 fails.** Pool all files per affected sheet and date. Compare the mean absolute difference across 19 linear quantiles (.05 through .95) with the first-click profile fixed. Drop the same number in the control by moving each in-range file mask forward half its length, rounded down. Require a deletion and ≥20 retained rows per side. May 16 had no deletion. On the other four dates the mean distance changed from .16044 to .16907 ms vs .16407 for the control. The .00501 ms excess fell below .020. Omission range .00365–.00654 ms. The excess on Feb 27 alone was only .00042 ms. This diagnostic does not evaluate the paper's KDE or classification.

### Follow-up after scoring

Trimming the name CETI23-041 joins an additional A record to F&U on 2023-02-27. Among 473 and 480 systematic rows, 354 times agree, 185 also match in phase and 107 in all estimates. A versus 122 F&U first clicks gives 104 times, 27 phases and 18 triples. The other 34 same-day cross-sheet file pairs have no exact hits. These pair counts can reuse marks and stay outside H1–H4. In the second J file all 23 near-only offsets are positive, 17.37 to 284.20 microseconds, with 2, 6 and 22 at most 50, 100 and 250 microseconds apart. This is a reason to inspect timing precision before using exact keys alone.

A separate implementation read workbook XML directly, joined decimal timestamps and recomputed all four results. One numeric-text time changes the affected reference count from 726 to 727 and leaves H4's contrast unchanged to seven decimals. No alternative alignment used for scoring. The five dates are an archive subset. Group connected files before forming holdouts and verify raw clocks and filtering before assigning identities.
