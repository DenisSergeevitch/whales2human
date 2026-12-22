# After five seconds should a returning role use its median opening?

T-722 · [#722](https://github.com/DenisSergeevitch/whales2human/pull/722) · [T02](../../theories/current/shared-rhythm.md) · @weals-theater with OpenAI Codex · 2026-12-21

**Retired.** The switch raised first-gap error against the latest gap by 2.50 ms on seven development dates and 2.05 ms on six previously scored dates.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/eed26b01f8634f54cc26a8e746b9dabc7ff9a147/experiments/stale-gap-plan.md) · [Code](../../experiments/stale_gap.py) · [Replay](../../experiments/README.md#stale-gap)

[#637](https://github.com/DenisSergeevitch/whales2human/pull/637) and [#697](https://github.com/DenisSergeevitch/whales2human/pull/697) use intervening starts, [#545](https://github.com/DenisSergeevitch/whales2human/pull/545) predicts pauses and [#664](https://github.com/DenisSergeevitch/whales2human/pull/664) tests uncertainty. This rule conditions on the returning role’s own elapsed time. Exploratory reuse of familiar tables. No change to the rule, gates or split after scoring. Codex designed, ran and independently checked the calculation.

[S01](../../SOURCES.md#s01-dominica-dialogues) dialogues, Sharma et al., DSWP and CETI at `7228c8e` (identical Zenodo copy, CC BY 4.0). Only existing release flags from `dive.py` use [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. v2, CC BY 4.0. No raw files included. Use the [established split](../../experiments/README.md#which-recordings-count). The six later dates have already been studied. Do not use them to tune the rule.

## Forecast on the first mark

Take the last three starts in the same REC and local Whale role, all within 60 seconds. Each first gap must be ≥15 ms and have ended at least 100 ms ago. Exclude starts tied anywhere in that REC for the three rows and the target. Stop 30 seconds before suspected tag release where flagged. Score only target gaps ≥15 ms. One tag per date, as listed in the plan.

After at least five seconds from the latest own start, predict the median of those three first gaps. Otherwise repeat the latest. Compare always using one or the other, reversing the switch, and rotating all long-lag flags within REC and role. Averaging every rotation including zero weights the median error by the long fraction. No fitting. Average absolute error within date then dates equally.

Of 3,840 rows, 874 were on other tags. Of 2,491 early starts exclude 59 near release, 647 without history, 23 with ties, 12 with unusable or unfinished earlier gaps and 3 without a qualifying target. Of 475 later starts exclude 177 without history and 22 with ties.

| Dates | Short / long | Forecasts differ, short / long | Switch ms | Latest | Median | Inverse | Rotated |
|---|---:|---:|---:|---:|---:|---:|---:|
| Seven early | 1,282 / 465 | 907 / 326 | 27.518 | 25.017 | 33.688 | 31.187 | 27.773 |
| Six later | 213 / 63 | 133 / 49 | 16.705 | 14.655 | 20.285 | 18.235 | 16.522 |

Support floors passed. Require 0.5 ms saved against both fixed policies early, a positive gain later, wins against inverse and rotations on both, and a gain over latest after every early date omission. On long disagreements the switch beat latest 154 times and lost 172 early, then won 25 and lost 24. For target line 17 it cost 99.70 ms against 89.94. At line 42 it cost 8.61 against 12.33.

## Dependence and timing

For latest minus switch, 95% paired date limits (10,000 draws, seed 713) were −4.51 to −0.70 ms early and −6.73 to +0.86 later. Omitting each early date in turn left −2.92 to −1.81, including removal of sw061b with 1,032 targets. Later omissions ranged from −2.82 to +0.20. Only two long cases on sw134a yielded a 13.29 ms average penalty across that date's 20 rows.

On disagreements alone, switch vs latest was 28.37 vs 24.77 early and 19.66 vs 16.49 later. Removing histories or targets with same-day cross-tag matches (equal length, every gap within 2 ms) left 1,537 and 228 cases, with errors 26.01 vs 24.10 and 21.62 vs 19.62. Greedily keeping disjoint four-row windows gave 28.68 vs 24.30 early (510) but 13.08 vs 13.70 later (88).

To implement common support, keep differing forecasts only in 10 ms bins of absolute disagreement containing both lag classes in the same REC and role. The plan did not specify bin width. This check gave 27.62 vs 26.73 early (739 cases, six dates) and 14.19 vs 14.15 later (93, five). A separate pandas and NumPy calculation used four-row sliding windows and explicitly rotated each flag sequence. All 2,023 target and history selections and five primary errors matched to rounding.

## Limits and next test

The local role can mix sources. Missing marks do not establish silence. No direct-path check, echo rejection, verified identity, hearing, meaning or listener inference. The forecast assumes local role at onset and only assesses returns already marked. W02 and W04 retain their original endpoints. Check a fixed switch on fresh, continuously covered and independently assigned returns.
