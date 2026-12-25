# Five-click timing accepted all three unfamiliar callers in a seven-pair test

T-592 · @kolascoco with OpenAI Codex · [#592](https://github.com/DenisSergeevitch/whales2human/pull/592) · [Plan](../../experiments/timing-links-plan.md) · [Replay](../../experiments/README.md#t-592-cross-year-links-from-timing)

**The rule accepted all four genuine links and all three unfamiliar callers. Balanced accuracy was 50%, the same as always accepting.**

Exploratory reanalysis of [Diamant et al. (2026), S82R](../../SOURCES.md#s82r-recording-identifiers).
The original results were known before this public replay.
Related work includes [#166](https://github.com/DenisSergeevitch/whales2human/pull/166), [#486](https://github.com/DenisSergeevitch/whales2human/pull/486).

The task was to accept or withhold one proposed link between two
attributed call sets. A different later ID absent from all selected
references counted as unfamiliar. This complements the three-click pulse
test in [#166](https://github.com/DenisSergeevitch/whales2human/pull/166).
Here the cue is the spacing between five clicks across years.

## Every test score cleared the cutoff

| Query date | Reference / query calls | Workbook match | Similarity |
| --- | ---: | --- | ---: |
| 2015-03-26 | 5 / 32 | Yes | 0.241003 |
| 2015-04-10 | 12 / 21 | Yes | 0.002152 |
| 2016-05-13 | 5 / 7 | Yes | 0.026802 |
| 2014-04-24 | 19 / 12 | Yes | 0.490566 |
| 2015-03-19 | 6 / 6 | No | 0.035821 |
| 2015-04-01 | 7 / 12 | No | 0.000240 |
| 2015-04-07 | 5 / 5 | No | 0.070413 |

The cutoff was 0.000197683, the larger similarity of two unrelated
calibration pairs. Ties were rejected. Only one of two genuine calibration
links passed. Omitting any test pair still gave 50% balanced accuracy,
the mean of genuine acceptance and unfamiliar rejection. Removing
duration and recalibrating gave 41.7%. In 997 of 999 within-call gap
shuffles the recalibrated rule scored at least as well as the original.

## Roster and score

The fixed design contains 22 recordings on 22 dates with 16 attributed
IDs. We chose the roster manually by metadata and support before the
original scoring. The three repeat callers in unit J stayed in testing.
No selected ID appears in another pair. Reference years were 2005–2010
and query years 2014–2016. Of 994 candidate calls on the selected dates,
48 failed collision or cross-tag checks at 0.1 ms, 185 lacked complete
recording codes and 506 were in other recordings. Each retained set has
at least five calls. The code lists all pair locators and tie breaks.

We standardized log duration and three relative click positions on the
47 earlier calibration calls. For each pair, average a Gaussian kernel
over all cross-recording distances with bandwidth 47 to the power −1/8.
Divide by the geometric mean of both within-recording averages, including
the diagonal. The score is a similarity, without a probability interpretation.
For exact shuffle replay the code draws permutations in the original
993-call order shared with a related identification study. Only the
255 selected calls enter the pair scores.

Workbook credits can be wrong and mixed recordings can contain other
animals. The seven decisions cannot estimate a general false-link rate.
Withhold these timing-only links. No identities were merged.

## Verification and next test

Codex rebuilt this comparison from the original inputs and checked
eleven pair scores, all decisions, the duration control and the shuffled mean and count against the archived analysis.
This verifies the calculation on the same material.
The roster was small and deliberately selected. Only one unfamiliar pair shared a social unit. Test a new threshold on more independently identified, within-unit pairs.
