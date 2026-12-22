# T-885 · Can a repeated interval forecast a repeated change?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory, failed

[PR #885](https://github.com/DenisSergeevitch/whales2human/pull/885)
· [Plan](../../experiments/scale-overlap-plan.md)
· [Date correction](../../experiments/scale-overlap-coverage.md)
· [Replay](../../experiments/README.md#repeating-changes-at-click-six)

**Retire both the added forecast and its specificity.** Similar first
and fourth intervals helped a basic linear fit predict how closely
the next change would match the first. Simply borrowing fifth intervals
from similar openings in the other archive worked better in both
directions. In Dominica the cue helped even more against artificial
endings than real ones.

## What is visible at click five?

Condition on six or more clicks. Let a through e denote natural logs
of the first five gaps in seconds. The added predictor is −|a−d|.
Predict −||a−b|−|d−e||, which reaches zero when two changes have the
same size, even if their directions differ. Only e is still hidden.
This shared arithmetic can favor the cue without predicting a specific
ending. The task says nothing about whether click six occurs or about
a listener's next move.

The [screen](https://github.com/weals-theater/whales2human/blob/97639483678c911d4da0b50276bd02feb87e31c3/experiments/cue-tests/README.md)
selected this question from 50. Both archives were already seen.
For each direction learn everything on the other archive, including
standardization. Fit ridge with penalty 10 and a free intercept on
a through d and log elapsed time to click five. Add all three absolute
adjacent changes to strengthen both fits. Within each model family
compare predictions without and with the cue.

For each opening take the 25 closest training examples on d and log
elapsed time by squared standardized distance. Resolve ties by file
order. Substitute each example's e into the test case, keeping a, b
and d. Use the median of those 25 targets as a forecast. Also score
both strong models against the 25 artificial targets separately and
average their losses. Donors are training cases, so this diagnostic
does not give a randomized null distribution.

## Cases and correction

- [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues).
  Of 8,719 rows, 7,320 short, three invalid and five isolated on their
  date leave 1,391 calls on 71 days.
- [Hersh et al. S02 V2](../../SOURCES.md#s02-pacific-codas).
  Of 24,237 rows, 14,579 short, eight dated only to year and seven
  isolated leave 9,643 calls on 220 days.

Both first readers missed hyphenated day-month-year dates in S01.
The original analysis used 1,148 calls on 63 days. We recorded
the omission after seeing scores and before rerunning both directions.
Restoring 245 rows before other checks adds 243 net cases. The
earlier strong cue errors were .122960 and .151717 versus matched
.099056 and .145148. The corrected analysis below replaces those
figures. The basic model gains in the original screen were .009663
and .062728. No separate table license was clear. Use the credited
sources under their original terms. No raw records are included.

## Date-weighted absolute error

Average cases within day, then weight days equally. Lower is better.

| Test | Basic | + cue | Strong | + cue | Matched median | Strong on substitutes | + cue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica | .160854 | .148427 | .134551 | .133542 | .101020 | .175136 | .171188 |
| Pacific | .213885 | .186646 | .152587 | .158789 | .143207 | .141592 | .163773 |

Positive means the strong cue forecast wins. Specificity subtracts
the gain on substitutes from the gain over the strong baseline.
Parentheses give 95% percentile intervals from 10,000 date resamples
with forecasts fixed. The last column spans all single date omissions.

| Test | Against | Gain (interval) | Wins | Omission range |
| --- | --- | ---: | ---: | ---: |
| Dominica | Strong | .001009 (−.005289, .006927) | 46/71 | .000175 to .002108 |
| Dominica | Median | −.032522 (−.051501, −.016424) | 20/71 | −.034470 to −.026955 |
| Dominica | Specificity | −.002939 (−.009966, .002810) | 40/71 | −.003748 to −.000732 |
| Pacific | Strong | −.006202 (−.011424, −.001276) | 78/220 | −.006826 to −.004870 |
| Pacific | Median | −.015582 (−.023800, −.007327) | 76/220 | −.017035 to −.013885 |
| Pacific | Specificity | .015978 (.012063, .020183) | 165/220 | .015281 to .016580 |

On 19 March 2015, S01 CSV line 6301, the strong cue error was
8.059123 against 1.050859 for the median. A post hoc check dropped
17 and 46 rows with any gap under 10 ms and repeated fitting and
matching. Median errors remained lower, .097409 vs .113289 and
.136984 vs .149740. Specificity became negative on both archives.
The floor tests sensitivity to extreme times. It has no biological
interpretation here.

A separate implementation used the smaller of two signed distances,
augmented least squares and explicit file-line tie breaks. All
11,034 selections and 275,850 ordered donor slots matched in the
main test. The largest individual forecast difference was below
6 × 10⁻¹³. Both scripts were written with Codex. Agreement checks
implementation only. Repeated whales, already screened observations
and unadjusted selection preclude independent confirmation.
A next test would predict the hidden gap itself on unused encounters,
requiring a gain over the matched forecast before interpreting it.
