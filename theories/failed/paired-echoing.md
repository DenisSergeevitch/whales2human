# T-3530 · Does the same timing change predict more movement when it happens faster?

26 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-echoing-plan.md) · [Replay](../../experiments/README.md#rate-of-timing-change)

**No forecast passed.** For the leading prediction of four seconds
of upward travel, the three calls on March 19 accounted for more than
the entire average improvement. Without that date, continuing at the
listener's recent speed did better. Reassigning timing within tags
usually produced an even stronger apparent winner.

## What does elapsed time add?

[#3525](https://github.com/DenisSergeevitch/whales2human/pull/3525)
subtracted the previous call's timing measurement from the current one.
Here divide that change by seconds between call starts on B, the possible
listener. Intervals ranged from 2.58 to 26.33 s (median 5.17).
Compare with change alone and reciprocal interval alone. Keep the
same apparent caller A and listener B for both five-click calls.
The preceding call must end within a minute before the current one on
both tags. Reversing their roles yielded no comparisons on March 19
in a preliminary annotation screen.

One second after the current annotation ends on B, rounded down to
tenths, extend B's recent vertical speed. Correct this using timing
rate times movement magnitude, with the correction sign depending on
the state below. Fit on two dates to predict the third. Rank by relative
reduction in mean absolute error, weighting dates equally and calls
equally within date. Each batch crosses ten rates with ten activity
magnitudes, four travel measures and five horizons.

Positive signs are out of 3, 41 and 24 for March 19, March 31 and
April 1, 2015. Remaining signs were negative. Local cycle 58 predicts
three-second net depth change from the rate of change in log duration
and the magnitude of A's speed change. Positive gains mean less error.

| Batch and positive state | Positive by date | Best ID | Best gain | Inconclusive | Gain at 58 (mm) |
|---|---|---:|---:|---:|---:|
| [1 · B descending](../../experiments/paired-echoing-results/batch-01.csv) | 0, 23, 24 | 1370 | 14.34% | 14 | -2.06 |
| [2 · A descending](../../experiments/paired-echoing-results/batch-02.csv) | 2, 26, 24 | 3390 | 27.63% | 26 | 0.33 |
| [3 · B speed changed downward](../../experiments/paired-echoing-results/batch-03.csv) | 1, 15, 16 | 4730 | 24.19% | 29 | 1.88 |
| [4 · A speed changed downward](../../experiments/paired-echoing-results/batch-04.csv) | 1, 22, 18 | 6650 | 19.38% | 15 | -0.63 |
| [5 · A had higher downward speed](../../experiments/paired-echoing-results/batch-05.csv) | 2, 20, 8 | 8749 | 27.48% | 24 | 17.12 |
| [6 · A had higher earlier downward speed](../../experiments/paired-echoing-results/batch-06.csv) | 1, 16, 4 | 10330 | 26.85% | 13 | -8.20 |
| [7 · A previously deeper](../../experiments/paired-echoing-results/batch-07.csv) | 3, 17, 0 | 12454 | 11.89% | 15 | -1.46 |
| [8 · Same direction](../../experiments/paired-echoing-results/batch-08.csv) | 1, 34, 24 | 14749 | 29.59% | 25 | -1.84 |
| [9 · Same sign of speed change](../../experiments/paired-echoing-results/batch-09.csv) | 1, 20, 16 | 16330 | 26.00% | 24 | -4.58 |
| [10 · B heading toward A’s earlier depth](../../experiments/paired-echoing-results/batch-10.csv) | 0, 11, 0 | 18574 | 12.02% | 0 | -2.27 |

Of 20,000 correlated forecasts, 5,117 improved on speed, 9,136 beat
change alone and 3,195 beat speed, change and pace together. The
change control reproduced all 20,000 previous gains within 1e-10.
Only 1,016 gained at least 5%. Retire 17,815 and keep 185 inconclusive.
Batch 10 had insufficient support in all 2,000 cases because holding
out March 31 left no positive training sign. Its scores still count
toward the maximum.

## Why the apparent gains failed

**14749 · Largest proportional improvement.** Use the rate of change
in log(final gap / third gap), the absolute difference between the
two earlier vertical speeds and whether recent directions agreed.
Four-second ascent error fell from 80.73 to 56.84 mm. Change alone
scored 69.50 mm and pace alone 88.35 mm.

* Gains by date were +73.88, +0.38 and −2.58 mm. Omitting each test
  date without refitting gave −1.10, +35.65 and +37.13 mm. Weighting
  calls equally gave +2.57 mm. There were 17 wins, 23 ties and 28 losses.
* Saved 203.48 mm on 078c line 1475 → 078a line 1334 but cost 54.68 mm
  on 090a line 2081 → 090b line 2366. Shifting rates by one call cost
  4.21 mm and predicting the earlier window cost 10.97 mm. All twelve
  sensitivity reruns gained 15.05 to 26.87 mm, including 24.00 mm
  measuring intervals between ends.
* In 876 of 999 joint rotations the best of 20,000 matched or exceeded
  29.59%. The median rotated maximum was 32.32%. The adjusted fraction
  was .877 overall and .242 within batch 8. Rotations can disrupt dive phase.

**7659 · Strongest of 28 passing everything except joint rotations.**
The rate of change in gap roughness with A's signed speed change
reduced four-second net depth error from 231.13 to 193.36 mm. Gains
were 90.00, 13.89 and 9.43 mm. Every joint rotation produced a larger
maximum. No result approached the frozen .05 cutoff.

**Three preselected comparisons with #3525.** All retired.

| ID | Travel | Speed error (mm) | Change error | Rate error | Counterexample |
|---|---|---:|---:|---:|---|
| 4058 | Net, 3 s | 177.43 | 180.49 | 175.55 | Pace alone scored 148.85 mm |
| 15735 | Total, 5 s | 286.34 | 232.40 | 267.51 | Change alone saved another 35.11 mm |
| 16530 | Ascent, 5 s | 88.65 | 65.96 | 88.10 | Rate lost on both larger dates |

## Eligibility, dependence and scope

Of 245 unique matches, 107 failed role assignment, four were disputed,
11 had other counts, one failed gap agreement, 21 lacked a recent
reference and 33 fell within the spacing exclusion. No further coverage
loss. Of 68 windows, 53 included another B annotation start. Tightening
recency to 30 seconds changed no cases. Only ten-second spacing changed
membership (30 lost, 10 added, 48 retained).

All 68 reference calls were distinct, but 24 also served as current
calls. **Post hoc overlap check.** Keep the earliest comparison in
each direction and skip any later comparison sharing either matched
call with a kept one. Using saved forecasts without refitting left
2, 28 and 20 comparisons. Gains for 14749 were +102.51, −0.52 and
−3.00 mm. This check
cannot create independent encounters or change the planned verdicts.

The [Project CETI inventory](../../experiments/paired-echoing-archive.md)
yielded no new verified pair. I reused Dominica Sperm Whale Project
records via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
Earlier results were known. All simultaneous views including S01 stay
together by date. Individuals may recur. Even three favorable independent
date signs would give only 1/8 one-sided.

A has wearer credit and B a compatible nonfocal annotation. Whole-record
matching is retrospective. Attachment, identity, drift, echoes and
direct arrivals remain unresolved. Abstain on causal order throughout.
Ongoing exchanges or shared activity could explain timing changes.

All 20,000 planted checks recovered the planned 80% correction before
clipping. Held outcome changes left predictions fixed. Independent
calculation from source files matched the pairings, 1,360,000 case
gains, component comparisons, earlier controls, date averages and
9,990 batch maxima within 1e-10. These checks establish no biological
sensitivity.

Keep the [listener conclusion](../current/listener-summary.md) unchanged.
A decisive test needs unused paired dives with continuous synchronized
sound and depth, verified callers and direct arrivals for both calls.
Compare rates with change and pace separately within each encounter.
