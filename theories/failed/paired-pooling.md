# T-3539 · Does averaging two calls improve the movement forecast?

26 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-pooling-plan.md) · [Replay](../../experiments/README.md#averaging-two-calls)

**No forecast passed.** The largest apparent improvement came from
averaging the log durations of two five-click calls. That reduced
four-second depth prediction error from 231.13 to 180.25 mm. Using
the current call alone gave 178.80 mm. Even moving the averaged
timing to the next call on the same tag gave 174.46 mm.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
three seconds lead: forecast 4178 saves 20.01% (175.12 to 140.08 mm),
and this one saves 19.39%. The current call alone (139.54 mm) and the
next call (136.43 mm) still do better. Seven forecasts pass everything
except the joint rotations, and none of them beats both single calls on
every date. In the table of preselected comparisons the average of 6529
gains 1.08 mm and is retired as before.

## A steady cue or a change?

If two calls reflect the same underlying cue with some noise, averaging
their timing should beat either reading alone. I tested this against
[signed change](https://github.com/DenisSergeevitch/whales2human/pull/3525),
[rate of change](https://github.com/DenisSergeevitch/whales2human/pull/3530)
and [absolute change](https://github.com/DenisSergeevitch/whales2human/pull/3533)
on the same 68 comparisons. For each call use the last eligible call
from the same apparent caller A to possible listener B, ending within
a minute before the current one on both tags. Transform the gaps on
each call before taking the average.

One second after the current annotation ends on B, rounded down to
tenths, extend B's recent vertical speed. Correct this using timing
averaged over two calls and multiplied by movement magnitude. The sign depends on
the state below. Fit on two dates to predict the third. Rank by relative
reduction in mean absolute error, weighting dates equally and calls
equally within date. Each batch crosses ten timing averages with ten activity
magnitudes, four travel measures and five horizons.

Positive signs are out of 3, 41 and 24 for March 19, March 31 and
April 1, 2015. Remaining signs were negative. Local cycle 58 predicts
three-second net depth change from the mean log duration
and the magnitude of A's speed change. Positive gains mean less error.

| Batch and positive state | Positive by date | Best ID | Best gain | Inconclusive | Gain at 58 (mm) |
|---|---|---:|---:|---:|---:|
| [1 · B descending](../../experiments/paired-pooling-results/batch-01.csv) | 0, 23, 24 | 1399 | 15.44% | 6 | 8.73 |
| [2 · A descending](../../experiments/paired-pooling-results/batch-02.csv) | 2, 26, 24 | 2654 | 15.11% | 2 | -29.91 |
| [3 · B speed changed downward](../../experiments/paired-pooling-results/batch-03.csv) | 1, 15, 16 | 4179 | 22.02% | 3 | 24.70 |
| [4 · A speed changed downward](../../experiments/paired-pooling-results/batch-04.csv) | 1, 22, 18 | 6654 | 13.66% | 3 | -38.01 |
| [5 · A had higher downward speed](../../experiments/paired-pooling-results/batch-05.csv) | 2, 20, 8 | 8730 | 20.48% | 11 | -4.54 |
| [6 · A had higher earlier downward speed](../../experiments/paired-pooling-results/batch-06.csv) | 1, 16, 4 | 11315 | 17.53% | 5 | -17.40 |
| [7 · A previously deeper](../../experiments/paired-pooling-results/batch-07.csv) | 3, 17, 0 | 13399 | 15.80% | 4 | -0.76 |
| [8 · Same direction](../../experiments/paired-pooling-results/batch-08.csv) | 1, 34, 24 | 15394 | 13.30% | 2 | 11.06 |
| [9 · Same sign of speed change](../../experiments/paired-pooling-results/batch-09.csv) | 1, 20, 16 | 16654 | 11.11% | 1 | 11.97 |
| [10 · B heading toward A’s earlier depth](../../experiments/paired-pooling-results/batch-10.csv) | 0, 11, 0 | 19711 | 16.13% | 0 | -18.12 |

Of 20,000 correlated forecasts, 3,700 beat continuing speed, 801 beat
speed and both single calls, and 570 also beat the three change rivals.
Only 40 beat both single calls on each date. Of those, 38 also beat
speed overall. Retire 17,963 and leave 37 inconclusive. All 2,000 in
batch 10 lack a positive training state when March 31 is held out.
They remain in the rotation comparisons as planned.

## Where averaging failed

**4179 · Largest proportional gain over speed, 22.02%.** Correct the
four-second net depth forecast using average log duration, the absolute
difference between the whales' speed changes and the direction of B's
speed change. This beat both single calls on zero of three dates.
Overall the average cost 1.45 mm compared with the current call and
saved 1.97 mm compared with the earlier call.

* Gains over recent speed by date were 49.20, 17.54 and 85.91 mm.
  Omitting each test date gave 51.73, 67.56 and 33.37 mm. Equal
  call weighting gave 43.07 mm. There were 41 wins and 27 losses.
  Saved 366.08 mm on 090a line 2081 → 090b line 2366 but cost
  248.13 mm on 090b line 2445 → 090a line 2157.
* Giving the current call twice the weight saved 51.41 mm over speed.
  Giving the previous call twice the weight saved 50.35 mm. The earlier
  outcome window lost 15.77 mm. The one-call shift gained 56.68 mm,
  consistent with a persistent shared context.
* In 758 of 999 within-tag rotations, the best of 20,000 matched or
  exceeded the observed improvement. The median rotated maximum was
  25.17%. Adjusted fraction .759 overall and .231 within batch 3.
  Rotations can disrupt dive phase.

**8730 · Largest gain still inconclusive.** Average log ratio of final
to third gap reduced five-second ascent error by 20.48% and beat the
better single call by 15.77 mm. It lost 4.64 mm against speed on
April 1. Omitting March 19 left a loss of 1.97 mm.

**11315 · Best of nine passing everything except the joint rotations.**
Alternating gap emphasis reduced five-second total travel error from
286.34 to 236.14 mm, just 0.18 mm better than the current call. The
joint fraction was .981. Of the nine, only 8920 beat both single calls
on every date. Its 5.20% improvement in five-second net depth was
surpassed by every rotated maximum.

## Preselected comparisons from #3533

Gains in mm over speed, with equal weight per date. Margin compares
the average with the better single call. Negative values mean more
error. Refitted controls reproduced all three previous panels of
20,000 gains to within 1e-10 m.

| ID | Average | Absolute change | Margin | Dates beating both | Verdict |
|---|---:|---:|---:|---:|---|
| 3735 | +12.01 | +50.40 | −7.02 | 0 | Retire |
| 6529 | −0.73 | +19.96 | −0.18 | 0 | Retire |
| 19349 | +0.58 | +20.13 | +2.70 | 2 | Insufficient |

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
2, 28 and 20 comparisons. Gains for 4179 were +90.75, −12.87 and
+77.47 mm. This check
cannot create independent encounters or change the planned verdicts.

The [Dryad inventory](../../experiments/paired-pooling-archive.md)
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
Compare the average against each call alone within every encounter.
