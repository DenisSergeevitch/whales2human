# T-105 · Does the next voice start between projected clicks?

**Inconclusive. The apparent benefit did not travel.** On five scorable
development dates, a clock based on the opening gap gained 0.034 bits per
return. A fake clock with a 20% shorter period did better (+0.090).
With the model fixed, the actual clock **lost on all four other dates**.
Both samples missed their planned size requirements. Keep this timing
question open for better data. Do not use this rule to predict a whale.

[@pereponkin · #105](https://github.com/DenisSergeevitch/whales2human/pull/105) ·
[First plan](https://github.com/pereponkin/whales2human/blob/241e5f5485d49d7f659b8a46e63628fa3bf122d5/experiments/entry-phase-plan.md) ·
[Transfer decision](https://github.com/pereponkin/whales2human/blob/675d19ad1d4e3a4f112e325a9d555ca20bc68222/experiments/entry-phase-plan.md) ·
[Reproduce and list every miss](../../experiments/README.md#entry-phase)

## Listen to two clicks, predict a start

Imagine two clicks 150 ms apart. If a newcomer avoids those beats,
an entry 225 ms after click two should be more likely than one at 300 ms,
all else equal. This extends [T02](shared-rhythm.md) and
[W03](../../discoveries/paired-starts.md). [#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
asks about whole-call overlap. [#91](https://github.com/DenisSergeevitch/whales2human/pull/91),
[#88](https://github.com/DenisSergeevitch/whales2human/pull/88) and
[T-11](../failed/overlap.md) look inside calls already underway.
Here we score the time of a new entry before hearing its first click.

At the second arrival of A (local non-1 role), forecast the first recorded
start of B (role 1), conditional on its arrival 100 to under 900 ms later.
Require a completed recent B call and no competing onset during A's opening.
A 900 ms lockout prevents reusing the same target. Nothing about the time
of A's third click or the end of A enters either model.

The baseline estimates eight 100 ms bin probabilities from B's recency,
local activity and A's broad tempo. Each bin has constant density. Multiply
that density by `1 − 0.25 cos(2πd/P)` for delay d and first gap P, then
renormalize over the whole window. This favors the midpoint by 5:3 over
a projected beat at equal baseline density. **Gain** is the log base two
of updated density divided by baseline density at the observed time.
Average within dates, then equally across dates. Zero means no improvement.
Counts of better predictions are comparisons of densities, not accuracy.

## A small lead on familiar recordings

[Sharma et al. 2024](https://doi.org/10.1038/s41467-024-47221-8),
Project CETI and Dominica Sperm Whale Project [S01](../../SOURCES.md#s01-dominica-dialogues).
As in [#73](https://github.com/DenisSergeevitch/whales2human/pull/73),
use one deployment on each of seven development dates. Leave a whole date
out of fitting. No later spent dates. The table shows bits relative to
the same baseline. The last column moves the favored phase onto the beat.

| Date | Better / N | Actual gap | 0.8P | 1.2P | Reversed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 and 04-24 | 0 / 0 | — | — | — | — |
| 2014-04-29 | 1 / 2 | −.114 | .156 | −.067 | .026 |
| 2015-03-02 | 18 / 28 | .046 | −.091 | −.113 | −.095 |
| 2015-03-19 | 3 / 3 | .149 | .235 | .031 | −.194 |
| 2015-03-26 | 4 / 6 | −.040 | −.105 | .098 | .015 |
| 2015-03-31 | 1 / 1 | .130 | .257 | −.345 | −.143 |
| Equal dates | 27 / 40 | .034 | .090 | −.079 | −.078 |

Only 40 of 60 required cases. Deleting one date and refitting gave
+.010 to +.067 (+.031 without 2 March). No near-copy exclusions. Where
A's third arrival was within 10% of P of its projection, 14/21 improved
(+.086 bits). That subset uses future information. The planned in-sample
mixture diagnostic favored full strength. We kept it unchanged.

On rows 129→130 (header = 1), B arrived 262.48 ms after A's second click,
almost halfway between the first two projected beats of 174.22 ms each
(+.350 bits). On 3448→3449 B arrived after 263.14 ms, close to the
254.86 ms beat (−.484 bits). Neither had an accurate projected third click.

## Four other dates went the other way

Train once on all 40 S01 cases. No settings selected on these returns.
Use [Assayag et al. (S19A)](../../SOURCES.md#s19a-retagged-deployment) sw103a only,
[Gubnitsky et al.](../../SOURCES.md#s04-may-recordings) sw140b and sw143a, and
[Aluma et al.](../../SOURCES.md#s05-birth-encounter) Haifa annotations.
One recorder per May day. All 17 July segments represent one encounter.

**Scope of the July check.** The [overlap-order audit](endings.md#second-check-withdrawn-birth-encounter-labels-are-not-callers)
reconstructs all 5,731 S05 labels from timing alone when gaps are rounded
to 1 ns (5,730 at released precision). Those 25 returns test annotation
timing and cannot establish a second caller. Keeping the original table
below, the planned deletion of July leaves 10 returns on three dates
and a mean gain of −0.199096 bits. The sample remains too small.

| Date | Better / N | Actual gap | 0.8P | 1.2P | Reversed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2016-04-12 | 0 / 1 | −.249 | .084 | .221 | .238 |
| 2018-05-20 | 4 / 7 | −.034 | .028 | −.010 | −.040 |
| 2018-05-23 | 0 / 2 | −.315 | −.284 | .031 | .256 |
| 2023-07-08 | 13 / 25 | −.067 | .040 | −.079 | .022 |
| Equal dates | 17 / 35 | −.166 | −.033 | .041 | .119 |

Only two dates had at least five cases (three required) and 35 is below
60. The planned verdict is **inconclusive**. The reversed clock is a
control, not a discovery. One date contributes just one observation.
Dropping a date gave −.210 to −.117 bits. Removing the largest recording
within each date left no cases on 12 April or 23 May, three on 20 May
(+.051), and 14 in July (−.086). These are influence ranges, not confidence
intervals. Dropping two possible cross-role copies gave −.159. Restricting
to 18 accurate third clicks still lost .113 bits.

One miss with an accurate third click is sw103a001_4338, rows 3127→3128.
With a period of 270.68 ms, the entry came at 492.52 ms, closer to the
second projected beat than the halfway point. Its density fell from
0.001806 to 0.001519 per ms. The two near-copy exclusions concern
CETI23-278 rows 639→640 and CETI23-279 rows 1164→1165. The screen
checks the prior B too. It cannot settle which role made a click.

## Coverage and checks

Counts below follow execution order. Exclude out-of-range gaps, competing
onsets, missing or unfinished prior B and lockouts before issuing a forecast.
Afterward exclude missing follow-up or a start under 100 ms. No target ties.

| Sample | A starts | Gap | Competing | No prior | Unfinished | Locked | Issued | Missing | Early | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 | 1525 | 952 | 55 | 207 | 85 | 14 | 212 | 163 | 9 | 40 |
| April 2016 | 87 | 30 | 7 | 28 | 12 | 0 | 10 | 8 | 1 | 1 |
| May 20 | 79 | 33 | 3 | 1 | 12 | 1 | 29 | 22 | 0 | 7 |
| May 23 | 43 | 32 | 0 | 1 | 1 | 0 | 9 | 7 | 0 | 2 |
| July 2023 | 1761 | 451 | 203 | 0 | 945 | 24 | 138 | 113 | 0 | 25 |

S01 used 111 distinct rows with 635 marked clicks across 16 REC groups.
Transfer used 100 rows with 501 clicks across 11 groups. These groups
need not be independent. The transfer plan's shorthand “40/181” was a
denominator transcription error. The original counts give 40/212
(40 scored + 163 missing + 9 early). No eligibility or score changed.

Of 23 verified S04 sheets, exclude sw140b numbers 7, 8, 28, 30, 31, 33,
36 and 38 for nonbinary labels, plus sw140b 27 and sw143a 8 following
[T-11](../failed/overlap.md). Drop three S05 rows with non-increasing marks.
The case output identifies all source rows, delays, scores and screen flags.

Local labels precede the forecast but do not independently identify
animals ([#21](https://github.com/DenisSergeevitch/whales2human/pull/21)).
No echo or direct-path verification, no movement measures and no correction
for propagation to B. Missed simultaneous clicks could manufacture an
apparent preference for gaps. Missing marks cannot imply silence. A fresh
test needs multiple synchronized receivers, independently located callers,
a blinded check for missed overlaps and enough contrasts within each date.

**Recount.** Codex separately scanned from B starts using integer
nanoseconds and integrated the density numerically with Simpson's rule
at 0.1 ms spacing. All 75 row triples and both screen flags agreed.
Exact equality of decimal and rounded timestamps was too strict. At
nanosecond precision the two methods gave +0.034225 and −0.166185 bits.
This checks arithmetic on the same data.
