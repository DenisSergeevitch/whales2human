# T-3533 · Does a timing change in either direction predict the same movement?

26 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-strength-plan.md) · [Replay](../../experiments/README.md#size-of-timing-change)

**No forecast passed.** The best forecast with adequate support
appeared to cut error by 24.72%. It lost on the two dates with the
most calls. Counting each call equally, error increased both when the
timing measure rose and when it fell. One date with three calls
explains why averaging by date gives such a different answer.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
this forecast saves 26.71% and still loses on the two dates with the
most calls. Counted by call, its error rises by 1.96 mm where the
measure fell and falls by .50 mm where it rose. Over all calls it rises
by .55 mm. It then has the highest score of all, before 19349 with
24.97%. No forecast passes, as before.

## Test the prediction in both directions

[#3525](https://github.com/DenisSergeevitch/whales2human/pull/3525)
used signed timing changes. [#3530](https://github.com/DenisSergeevitch/whales2human/pull/3530)
divided those changes by seconds between call starts. Both predict
opposite adjustments for increases and decreases. Here take the absolute
change, so that doubling and halving a gap ratio predict the same
adjustment at fixed movement history. Refit both signed rivals.
Use the same apparent caller A and possible recipient B for two
five-click calls. The preceding call must end within a minute before
the current one on both tags.

One second after the current annotation ends on B, rounded down to
tenths, extend B's recent vertical speed. Correct this using timing
change magnitude times movement magnitude, with the correction sign depending on
the state below. Fit on two dates to predict the third. Rank by relative
reduction in mean absolute error, weighting dates equally and calls
equally within date. Each batch crosses ten absolute changes with ten activity
magnitudes, four travel measures and five horizons.

Positive signs are out of 3, 41 and 24 for March 19, March 31 and
April 1, 2015. Remaining signs were negative. Local cycle 58 predicts
three-second net depth change from the absolute change in log duration
and the magnitude of A's speed change. Positive gains mean less error.

| Batch and positive state | Positive by date | Best ID | Best gain | Inconclusive | Gain at 58 (mm) |
|---|---|---:|---:|---:|---:|
| [1 · B descending](../../experiments/paired-strength-results/batch-01.csv) | 0, 23, 24 | 1329 | 20.16% | 0 | -9.11 |
| [2 · A descending](../../experiments/paired-strength-results/batch-02.csv) | 2, 26, 24 | 2254 | 19.94% | 17 | -5.21 |
| [3 · B speed changed downward](../../experiments/paired-strength-results/batch-03.csv) | 1, 15, 16 | 5778 | 20.61% | 13 | -2.48 |
| [4 · A speed changed downward](../../experiments/paired-strength-results/batch-04.csv) | 1, 22, 18 | 6529 | 24.72% | 8 | -2.36 |
| [5 · A had higher downward speed](../../experiments/paired-strength-results/batch-05.csv) | 2, 20, 8 | 9455 | 13.63% | 3 | -4.90 |
| [6 · A had higher earlier downward speed](../../experiments/paired-strength-results/batch-06.csv) | 1, 16, 4 | 10734 | 12.39% | 8 | -1.51 |
| [7 · A previously deeper](../../experiments/paired-strength-results/batch-07.csv) | 3, 17, 0 | 12729 | 19.77% | 17 | -6.54 |
| [8 · Same direction](../../experiments/paired-strength-results/batch-08.csv) | 1, 34, 24 | 14260 | 14.04% | 32 | -2.77 |
| [9 · Same sign of speed change](../../experiments/paired-strength-results/batch-09.csv) | 1, 20, 16 | 17213 | 13.22% | 5 | -4.60 |
| [10 · B heading toward A’s earlier depth](../../experiments/paired-strength-results/batch-10.csv) | 0, 11, 0 | 19349 | 24.94% | 0 | -1.45 |

Of 20,000 correlated forecasts, 5,477 beat continuing speed and
4,386 beat speed and both signed alternatives. Only 1,833 gained
in both timing directions when calls were weighted equally. Retire
17,897, leave 103 inconclusive and classify 2,000 as insufficient.

## What defeated the leading forecasts?

**19349 · Highest score, insufficient support.** The apparent 24.94%
gain for four-second ascent uses the change in alternating gap emphasis.
When March 31 is held out, neither training date has a positive movement
state in batch 10. All its scores remain in the rotation comparisons.

**6529 · Best supported comparison.** Combine the absolute change in
log(third gap / second gap) with the magnitude of the difference in
recent vertical speeds. Use A's direction of speed change to set the
sign. Four-second ascent error fell from 80.73 to 60.77 mm. Signed
change and rate gave 107.34 and 135.10 mm.

* Date gains were +69.43, −5.02 and −4.54 mm. Omitting each test date
  without refitting gave −4.78, +32.44 and +32.21 mm. Equal call
  weighting gave −1.56 mm, split into −1.71 for 29 decreases and
  −1.46 for 39 increases. There were 11 wins, 19 ties and 38 losses.
* Saved 193.34 mm on 078c line 1475 → 078a line 1334 but cost 109.05 mm
  on 090a line 2187 → 090b line 2474. Moving A's history half a second
  earlier cost 11.28 mm. Shifting timing by one call still saved
  18.14 mm. The earlier outcome window lost 13.50 mm.
* In 801 of 999 within-tag rotations the best of 20,000 matched or
  exceeded 24.72%. The median rotated maximum was 31.47%. Adjusted
  fraction .802 overall and .582 within batch 4. Rotations may
  disrupt dive phase.

**3735 · Best of 27 passing everything except the joint rotation test.**
Change in gap roughness with relative speed magnitude and A's direction
of motion reduced five-second total travel error from 286.34 to 235.93 mm.
Date gains were 129.53, 16.60 and 5.07 mm. Across calls, decreasing
roughness gained 34.23 mm while increasing roughness lost 0.21 mm.
Only ten of the 27 gained in both directions. All 999 joint rotations
produced a maximum above this forecast's 17.60% gain.

## Five preselected follow-ups

All five absolute-change versions retired. Gains over continuing speed
in mm use equal date weights. Both signed controls reproduced every
corresponding score in #3525 and #3530 within 1e-10 m.

| ID | Absolute change | Signed change | Signed rate |
|---|---:|---:|---:|
| 4058 | −2.48 | −3.05 | +1.88 |
| 7659 | −26.18 | +24.27 | +37.78 |
| 14749 | −7.43 | +11.23 | +23.89 |
| 15735 | −51.27 | +53.94 | +18.83 |
| 16530 | −28.05 | +22.70 | +0.55 |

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
2, 28 and 20 comparisons. Gains for 6529 were +114.88, −3.47 and
−5.09 mm. This check
cannot create independent encounters or change the planned verdicts.

The [NPLab inventory](../../experiments/paired-strength-archive.md)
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
Compare both signs of timing change separately within each encounter.
