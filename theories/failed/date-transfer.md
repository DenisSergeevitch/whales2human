# Can longer calls reconstruct a day’s five-click group?

T-761 · [#761](https://github.com/DenisSergeevitch/whales2human/pull/761) · [T02](../../theories/current/shared-rhythm.md) · @weals-theater with OpenAI Codex · 2026-12-21

**Retired.** Pacific ending-emphasis error fell from .13683 to .08124 and dispersion error from .21945 to .18780. Both rose in Dominica. None of four transfers passed all controls.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/a8ae3881cbc217f14053d01f0ff1e5fa141d96f0/experiments/date-transfer-plan.md) · [Code](../../experiments/date_transfer.py) · [Replay](../../experiments/README.md#date-transfer)

[#625](https://github.com/DenisSergeevitch/whales2human/pull/625) used the first day of a season, [#680](https://github.com/DenisSergeevitch/whales2human/pull/680) and [#690](https://github.com/DenisSergeevitch/whales2human/pull/690) tested clan and site libraries, [#743](https://github.com/DenisSergeevitch/whales2human/pull/743) forecast individual interval width. Here the entire five-click group is hidden on the target date. Exploratory reuse of familiar tables. No change to the rule, gates or split after scoring. Codex designed, ran and independently checked the calculation.

[S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2005–2012, Sharma et al., DSWP and CETI at `7228c8e`. [S02](../../SOURCES.md#s02-pacific-codas) Pacific v2, Hersh et al. and archive teams. [S03](../../SOURCES.md#s03-galapagos-codas) Galápagos, Beguš 2026. Dataset licenses unclear. No input files included. Use calendar dates, excluding 37 S02 rows with incomplete or inconsistent dates. For S03 infer length from the last nonzero gap column. Within each date and length, ignore later rows within 2 ms on every gap of an already retained row. This can remove genuinely similar calls and leave alternate views.

## No five-click examples from the target day

Within a Pacific area or Dominica clan, or across S03, use dates with ≥3 fives and ≥3 rows of six to ten clicks. For scoring only, require the hidden group to meet this floor. Start after three qualifying dates. At day end take the mean of the last three five-click summaries. Add half the departure of today's longer-call summary from its own mean on those dates. Controls use the past mean alone, the last five-click summary or the same update using the last date's longer calls. No future examples, type labels or clan information in S02.

The 15 ms gap floor removed 13, 52 and 3 rows in S01–S03. Copy screening removed 76, 481 and 1. Exclude 29/58/7 thin groups and 6/45/3 initial groups. Score 2,471 fives against 804 longer rows over 45 Dominica dates, 3,559 vs 6,874 over 131 Pacific dates (103 GAL) and 90 vs 113 over 13 Galápagos dates. Dates count equally. Each passed the planned sample floor.

## Decisions by mechanism

Each required ≥5% less loss than all three controls in S02, a win over the past mean without each Pacific year or GAL and a win over that mean in S01 and S03. Clip fractions to [0,1] and dispersion to nonnegative. Absolute errors for H1 and H3, squared errors for H2 and H4. Pacific columns give update, past mean, last and lagged update. Other cells give update and past mean.

| Target | S02 | S02 outside GAL | S01 | S03 |
|---|---|---|---|---|
| H1 pace | .29908 / .32595 / .36127 / .35137 | .35839 / .35793 | .36479 / .55120 | .38998 / .40221 |
| H2 emphasis | .08124 / .13683 / .17632 / .13895 | .09365 / .18772 | .01763 / .01506 | .16951 / .21624 |
| H3 dispersion | .18780 / .21945 / .23584 / .22399 | .26191 / .26598 | .22430 / .20904 | .28089 / .30317 |
| H4 stopping | .04161 / .03951 / .05123 / .04374 | .09418 / .08141 | .04596 / .04302 | .07099 / .04921 |

- **H1 retired.** Shared changes in median log first gap missed by .00046 outside GAL (28 dates).
- **H2 retired.** The fraction ending with a gap ≥1.3 times its predecessor transferred within the Pacific, even outside GAL. The Dominica advantage reversed.
- **H3 retired.** The mean absolute difference of log first gaps over all pairs within a group tracks dispersion. Its Pacific gain also reversed in Dominica.
- **H4 retired.** Use the fraction ending at six among longer rows to adjust the fraction ending at five among all included rows. The shared stopping update lost even in the primary panel.

## How fragile are the gains?

The Pacific update lost to the mean on 58, 43, 47 and 65 dates. Examples in GAL in March 1985 include H1 and H3 on the 8th, H2 on the 10th (.00888 vs .00077) and H4 on the 9th. Omitting 21 July 2000 (602 fives) gave .29712, .07969, .18329 and .03846, with all four comparisons unchanged in direction. The first three gains remained positive across 14 target-year omissions. As an extra check after scoring, rebuilding histories without each of 21 years also kept them positive. H4 changed sign in both checks.

Central 95% paired date limits for gains over the mean (10,000 draws, seed 813) were −.01246 to .06426, .03277 to .08051, .01475 to .04875 and −.01047 to .00590. Dominica H2 and H3 limits include both signs. A second implementation using pandas, NumPy and SciPy rebuilt the history and enumerated pair distances instead of using sorted ranks. It matched all 756 targets, predictions and losses to rounding. Overlapping histories, shifting clan composition and minimum counts can imitate shared shifts. The analysis concerns a truncated length distribution.

## Limits and next test

Selection and copy screening use completed annotations. Dates can share animals. S02 also includes Galápagos recordings. No direct-path check, echo rejection, verified identity, hearing, meaning or listener inference. These day aggregates cannot identify a response by another animal or alter W03. Test the Pacific patterns on new field seasons with independent assignment and matched sampling effort.
