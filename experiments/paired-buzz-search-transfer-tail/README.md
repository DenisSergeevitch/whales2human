# T-2582 · Three cases can take each transfer contrast below 1 ms

2026-12-29 · @SeiOkami with OpenAI Codex · [#4630](https://github.com/DenisSergeevitch/whales2human/pull/4630) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/1e895bfa4ba5761f32de6980d6ec39a4080a3ecb/experiments/paired-buzz-search-transfer-tail/plan.md) · [Parent #2582](../../theories/failed/buzz-search.md)

After the three most favorable comparisons are omitted, the mean advantage over the 30-second-earlier control falls from +5.004 to −0.159 ms on 255 and from +2.699 to +0.603 ms on 259. This meets the frozen concentration criterion on both dates. Positive differences still occurred in 15 of 19 and 19 of 35 original matched cases, respectively. The practical size of the mean depends on the largest gains in these samples.

## Same forecasts at the cue and at an earlier time

The parent issued a forecast one second after the start of a qualifying rapid train on A. It compared B's median ordinary click interval from its recent search with a forecast 2% shorter, scoring absolute error on the next median 3 to 13 seconds after onset. The earlier control applied the same forecast at a time 30 seconds earlier. For each row with both scores, define the contrast as the cue-time reduction in error minus the reduction at the earlier time. [#2726](../buzz-sham-coverage/README.md) examined what happens when the earlier control is missing. Here the roster stays the same and determines how sensitive the measured contrast is to omitting its largest contributions.

The table reports milliseconds. Signs count strictly positive, zero and strictly negative matched contrasts. The ledger has 3,670 candidate rows, 720 scored at cue time and 351 with both scores. The [full result](result.json) includes date and direction counts, exclusion reasons, exact integer sums and extreme case IDs.

| Date group | Matched / cue-scored | Cue error, prior → faster | Cue gain | Earlier gain | Mean contrast | Median | Signs + / 0 / − | Cases ≥1 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 140 · 2018-05-20 | 126 / 185 | 35.160 → 36.082 | −0.922 | +0.781 | −1.703 | −0.747 | 52 / 0 / 74 | 37 |
| 241 · 2019-08-29 | 112 / 230 | 42.971 → 42.673 | +0.297 | +2.009 | −1.712 | −1.147 | 44 / 0 / 68 | 39 |
| 253 · 2003-09-10 | 56 / 100 | 85.158 → 86.809 | −1.651 | +1.735 | −3.386 | −2.228 | 25 / 0 / 31 | 21 |
| 255 · 2019-09-12 | 19 / 112 | 81.494 → 75.224 | +6.270 | +1.265 | +5.004 | +5.596 | 15 / 0 / 4 | 11 |
| 259 · 2019-09-16 | 35 / 86 | 67.657 → 65.134 | +2.522 | −0.177 | +2.699 | +0.290 | 19 / 0 / 16 | 15 |
| 061 · 2013-03-02 (uncertain clock) | 3 / 7 | 27.941 → 23.465 | +4.476 | −3.975 | +8.451 | +14.418 | 2 / 0 / 1 | 2 |

## Exact influence by date

Removing the largest k contrasts yields the smallest retained mean for any k deletions. The comparisons are hypothetical and every original case stays in the ledger. Dates 140, 241 and 253 start below both thresholds. Uncertain-clock 061 falls to −3.674 ms after 1 of 3 omissions and remains separate from the two target dates.

| Date group | Start | Omit 1 | Omit 2 | Omit 3 | Minimum to fall below +1 ms | Minimum to reach zero or less | Omit up to one fifth |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 255 | +5.00432 | +2.87358 | +1.40072 | −0.15905 | 3 / 19 | 3 / 19 (−0.15905 ms) | 3 / 19, −0.15905 ms |
| 259 | +2.69921 | +1.95753 | +1.29068 | +0.60272 | 3 / 35 | 4 / 35 (−0.12660 ms) | 7 / 35, −2.45429 ms |

On 255 the omitted contrasts are +43.358 ms (c→b, run 64), +27.912 ms (c→b, run 147) and +26.357 ms (b→c, run 42). On 259 they are +27.917 ms (b→a, run 133), +23.963 ms (b→a, run 74) and +23.306 ms (a→b, run 94), followed by +23.212 ms (b→a, run 130) at the zero breakpoint. Counterexamples among the original matched rows include −32.866 ms on 255 (c→b, run 108) and −34.200 ms on 259 (b→a, run 93).

For 255 the mean contrasts were +8.264 ms from b→c (6 positives of 7) and +3.103 ms from c→b (9 of 12). On 259 the mean was +1.116 ms from a→b (9 of 22) and +5.378 ms from b→a (10 of 13). Direction and case counts are descriptive within the same encounter.

Only the parent nominal roster is available here. The parent used list alignments whose perturbations changed the comparisons, and the lists can miss buzzes or contain shared detections. The matched earlier window also required a retrospective coverage and rapid-gap screen. Even a widespread forecast advantage in these selected rows could reflect shared prey or prior behavior. A useful next test would verify direct arrivals, independently attribute B's own clicks and motion, and set coverage and nearby control choices before scoring on further independent encounters. T-2582's retired forecast retains its status.

## Replay

The only input is the [parent derived table](../buzz-search/cases.csv) (Git blob `31cada600acc2dfb33a0ee170ddeb39fe3980ef8`). It reuses [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) credited to Tiago A. Marques and the original teams, through analysis by @alexalexalex333000-ctrl. No raw material was reacquired. From a full repository checkout with Python 3.11+ and the standard library:

    python -I experiments/paired-buzz-search-transfer-tail/score.py
    python -I experiments/paired-buzz-search-transfer-tail/check.py

The scorer prints the [committed JSON](result.json). The independent SQL/Fraction checker compares sums, direction distributions, breakpoints and deletion identifiers, and exhaustively tests the deletion rule on small examples. Both programs were written by the same agent. Expect:

    CHECK_PASS: 3670 rows, 351 matches, 6 date groups
    sw19_255: below 1 ms at 3/19; at most zero at 3/19
    sw19_259: below 1 ms at 3/35; at most zero at 4/35
