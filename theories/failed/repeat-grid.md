# One later match becomes 446 after millisecond rounding

T-948 · [#948](https://github.com/DenisSergeevitch/whales2human/pull/948)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/6bfc3162d07c5156b2c3c7786920a25b5b1bbe23) · [Replay](../../experiments/README.md#exact-interval-repeats)

**Retire the prediction of reliable transfer.** On 5,587 late
Caribbean calls with usable timings at both resolutions, one call
had a later interval matching an opening interval. After rounding
each gap to the nearest millisecond there were 446. The original
test requires a repeated interval in the opening as the cue. Among
these same late calls there were zero such openings at catalogue
precision and 288 after rounding. These are the same recordings.

## Post hoc correction after review

The [original report](https://github.com/weals-theater/whales2human/blob/010f2decd3129fb7e5bfedb6f78efac364d700df/theories/failed/repeat-grid.md)
gave 447 rounded late matches and 644 on FULL. Both readers treated
every XML digit as significant. The reviewer supplied the corrected
totals, the rotation reversal and examples before our replay.
We now convert workbook intervals to binary64, take the shortest
decimal that round-trips to that value and compare exact fractions.
This convention does not recover the original instrument precision.
The CSV fields and the [original plan](../../experiments/repeat-grid-plan.md)
are unchanged.

On FULL line 12536 the serialized 0.17549999999999999 s becomes
0.1755 s, which rounds half up to .176 s. On line 10675 the analogous
.2915 s rounds to .292 s. Both lose their later match after rounding.
The totals are 446 and 642 respectively for the late subset and FULL.
At native precision the three opening grid counts change on 482 of
8,702 calls in at least one position. The native event labels stay
the same. We reran all 18 transfers and the independent calculation.
The small Dominica advantage over rotation on FULL reverses the
original ordering. The main transfer test still fails.

## Forecast and its rival

[T-942](https://github.com/DenisSergeevitch/whales2human/pull/942)
had only two events in 1,313 Mediterranean calls and none in 385
Galápagos calls for this secondary question. The earlier
[screen](https://github.com/weals-theater/whales2human/tree/07de7f9b797477e44d603941b62193eb040d81a1/experiments/call-probes/intervals)
reported improvement over simple history in both directions.

At click four ask whether any two of the first three gaps A,B,C
are equal. Predict whether any later gap through click eight or
the annotated end matches A, B or C. Condition on reaching five
marks. Use the decimals defined above. The alternative
is that a file's precision or very regular opening permits more
matches by construction. This tests timing labels within one call.

Old history uses log A,B,C and log total, the three sorted shares,
squares of those seven features and signs of A−B, B−C and C−A. Add
counts on exact 10, 1 and 0.1 ms grids in the opening and log of one
plus minimum pair separation in ms. This precision history is the
deciding comparison. Add the equality cue. Also compare training
prevalence and the augmented fit with the cue shifted forward half
the test date's rows in file order, rounding down and wrapping.
Ridge 10 with features scaled in training, free intercept, clipped
probabilities and equal-date mean Brier loss.

## Date and precision checks

Train separately on [S01 DominicaCodas](../../SOURCES.md#s01-dominica-dialogues)
and [S02 Pacific v2](../../SOURCES.md#s02-pacific-codas). Test on
the other and the [S28V FULL catalogue](../../SOURCES.md#s28v-caribbean-repertoires).
Exclude every valid date in either training catalogue from FULL,
including dates of short calls. Report 2019–20 separately as
**late**, a subset of FULL. A valid date accepts both Dominica
delimiters. All evaluated gaps must be positive and complete. Keep
at least two cases per date. The exclusion counts are sequential.

| Native task | Rows | Invalid date/count | Overlap | Short | Gaps | Singletons | Retained |
|---|---:|---:|---:|---:|---:|---:|---:|
| S01 | 8,719 | 0 | 0 | 936 | 5 | 0 | 7,778 |
| S02 | 24,237 | 36 | 0 | 7,546 | 0 | 5 | 16,650 |
| S28V | 18,063 | 0 | 8,596 | 762 | 3 | 0 | 8,702 |

Each row below is one transfer. A cue is an exact repeat among
the first three gaps. An event is a later match. Require at least
30 calls, five dates and eight of each binary value for both cue
and event on both sides. The native late subset fails these gates.

| Train → test | Calls / dates | Cues / events | Slope | Old | Old + cue | Precision | Precision + cue | Constant | Rotate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S01 → S02 | 16650 / 229 | 1172 / 1469 | 0.002680086 | 0.08703628 | 0.08593688 | 0.08037545 | 0.08010907 | 0.08633053 | 0.07995689 |
| S01 → S28V | 8702 / 82 | 66 / 67 | 0.002680086 | 0.00382883 | 0.00374243 | 0.00336730 | 0.00334413 | 0.00389479 | 0.00334643 |
| S01 → late | 5590 / 57 | 0 / 1 | 0.002680086 | 0.00043649 | 0.00042112 | 0.00016502 | 0.00016280 | 0.00047971 | 0.00016280 |
| S02 → S01 | 7778 / 94 | 98 / 151 | -0.001470464 | 0.03737197 | 0.03711806 | 0.03606012 | 0.03610642 | 0.03781302 | 0.03610340 |
| S02 → S28V | 8702 / 82 | 66 / 67 | -0.001470464 | 0.01198735 | 0.01107833 | 0.00424959 | 0.00426633 | 0.01079839 | 0.00426906 |
| S02 → late | 5590 / 57 | 0 / 1 | -0.001470464 | 0.00944048 | 0.00845326 | 0.00121728 | 0.00123434 | 0.00787232 | 0.00123434 |

Training on Pacific, the standardized slope was negative. On S01
the mean gain over precision history was −.00004631, 95% range
−.00006557 to −.00002686. On S28V it was −.00001674, 95% range
−.00002256 to −.00001081 and −.00001843 to −.00001519 after
omitting any one scored date.
On FULL line 1797, 10 May 1993, both cue and outcome were present,
yet the probability fell from .172870 to .169140. On S01 line 5489
both were absent, yet the forecast rose from .541335 to .553144.

Training on Dominica gave a small gain on S28V, .00002317 with
95% range .00000221 to .00006350. The cue beat rotation by
.00000230 with 95% range −.00003956 to +.00004644.
Just two of 82 dates had within-day variation in the cue,
and only four had any event. The largest day held 48 of 66 cues
and the largest event day 50 of 67 events. On FULL line 1496,
7 June 1992, a repeat without a later match raised the probability
from .117673 to .139510. The original S01 to S02 comparison also
lost to rotation. The advantage of the rotated cue there survived
all omissions but its bootstrap interval included zero.

## Only the next gap

Requiring just four positive gaps adds four S01 calls. The cue
coefficient reverses sign for each training source relative to the
native task. No decision depends on a later event's absence in the
late sample.

| Train → test | Calls / dates | Cues / events | Slope | Old | Old + cue | Precision | Precision + cue | Constant | Rotate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S01 → S02 | 16650 / 229 | 1172 / 964 | -0.00128953 | 0.05541148 | 0.05525854 | 0.05270853 | 0.05285868 | 0.05548632 | 0.05289654 |
| S01 → S28V | 8702 / 82 | 66 / 54 | -0.00128953 | 0.00295158 | 0.00293917 | 0.00271173 | 0.00272370 | 0.00296136 | 0.00272416 |
| S01 → late | 5590 / 57 | 0 / 1 | -0.00128953 | 0.00027338 | 0.00027162 | 0.00013022 | 0.00013075 | 0.00026287 | 0.00013075 |
| S02 → S01 | 7782 / 94 | 98 / 98 | 0.007075685 | 0.02277346 | 0.02268455 | 0.02246236 | 0.02237394 | 0.02300096 | 0.02233126 |
| S02 → S28V | 8702 / 82 | 66 / 54 | 0.007075685 | 0.00587829 | 0.00528709 | 0.00295122 | 0.00290466 | 0.00589442 | 0.00289150 |
| S02 → late | 5590 / 57 | 0 / 1 | 0.007075685 | 0.00363558 | 0.00302262 | 0.00050221 | 0.00045437 | 0.00344675 | 0.00045437 |

## Rounding experiment

Round each interval separately to 1 ms, halfway up, then refit all
models. This excludes nine extra S01 calls and three extra S28V
calls with a zero rounded gap. No original match on a retained
row was lost. Numbers below are **new** positives, on common rows.

| Sample | Calls | Additional early repeats | Additional later matches |
|---|---:|---:|---:|
| S01 | 7,769 | 212 | 279 |
| S02 | 16,650 | 395 | 466 |
| S28V | 8,699 | 400 | 575 |
| Late subset | 5,587 | 288 | 445 |

| Train → test | Calls / dates | Cues / events | Slope | Old | Old + cue | Precision | Precision + cue | Constant | Rotate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S01 → S02 | 16650 / 229 | 1567 / 1935 | -0.012489095 | 0.10793033 | 0.10823956 | 0.10801109 | 0.10857284 | 0.10968417 | 0.10905008 |
| S01 → S28V | 8699 / 82 | 466 / 642 | -0.012489095 | 0.06521204 | 0.06515138 | 0.06517492 | 0.06501644 | 0.06631963 | 0.06527271 |
| S01 → late | 5587 / 57 | 288 / 446 | -0.012489095 | 0.07178794 | 0.07167338 | 0.07174808 | 0.07150690 | 0.07314378 | 0.07179801 |
| S02 → S01 | 7769 / 94 | 310 / 430 | -0.008012677 | 0.05879034 | 0.05885937 | 0.05886725 | 0.05887611 | 0.06141756 | 0.05902652 |
| S02 → S28V | 8699 / 82 | 466 / 642 | -0.008012677 | 0.06560404 | 0.06570169 | 0.06599286 | 0.06601512 | 0.06810333 | 0.06626583 |
| S02 → late | 5587 / 57 | 288 / 446 | -0.008012677 | 0.07072765 | 0.07084049 | 0.07108612 | 0.07107239 | 0.07399333 | 0.07132606 |

## Limits and verification

Date intervals resample scored dates 9,999 times with seed 43942,
without refitting. They condition on each training sample and do
not correct for selecting the question. Sparse within-day changes
limit the rotation check. A disjoint calendar does not guarantee
new individuals or collection practices. Rounding is an intervention
on the catalogue. It neither recovers sampling precision nor shows
that any particular match is erroneous. The next useful comparison
would recover exact click locations in samples and score recordings
with a common, documented precision.

A positional CSV and worksheet reader used a separate integer clock,
integer grid membership, outcome reconstruction, independent rotation
and QR regression in original units. The first checker stopped on
an incomplete Pacific date, then explicitly excluded such dates as
planned. All selected rows, cues, targets and six forecasts agreed
over 159,019 case comparisons (largest probability discrepancy below
5 × 10⁻¹²). These comparisons include multiple uses of the same
calls. There is no identified listener or evidence of response.
