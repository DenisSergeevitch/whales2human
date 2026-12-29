# T-3597 · Do intervening calls reduce the predictive contribution of earlier timing?

27 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-intervening-plan.md) · [Replay](../../experiments/README.md#intervening-calls-and-movement)

**No forecast passed.** The largest apparent improvement came from
predicting four seconds of upward travel. The rule gained 7.64 mm
per call when there were no intervening annotations. It lost 4.61 mm
per call when there was at least one. Both comparisons use the possible
listener's recent speed as the baseline.

## Count the calls or measure elapsed time?

[#3572](https://github.com/DenisSergeevitch/whales2human/pull/3572)
halved the earlier timing measurement's weight every five seconds.
Here halve it for each intervening start on B's tag. With no other
starts, subtract the whole earlier measurement from the current one.
With two, subtract a quarter. Compare against elapsed time, the count
weight alone and a fixed half weight. If a busy exchange and a long
pause have different effects, counting starts may help.

Use two five-click calls from the same apparent caller A to possible
listener B. The latest eligible previous call must end within a minute
before the current one on both tags. Count all B annotations beginning
at or after the previous end and before the current start, irrespective
of role or click count. The annotation screen below preceded scoring.
All ten weighted timing contrasts were nonzero on all 68 comparisons.

| Date in 2015 | None | One | Two | Three | Four | Five |
|---|---:|---:|---:|---:|---:|---:|
| March 19 | 1 | 1 | 0 | 1 | 0 | 0 |
| March 31 | 25 | 7 | 2 | 5 | 0 | 2 |
| April 1 | 6 | 12 | 2 | 2 | 2 | 0 |

The tags can differ in what is marked. On March 19, counting on A
gave zero, four and twelve intervening starts across the three cases.
An annotation count cannot establish how many calls B heard.

One second after the current annotation ends on B, rounded down to
tenths, extend B's recent vertical speed. Correct this using the weighted contrast
multiplied by movement magnitude. The sign depends on
the state below. Fit on two dates to predict the third. Rank by relative
reduction in mean absolute error, weighting dates equally and calls
equally within date. Each batch crosses ten timing measures with ten activity
magnitudes, four travel measures and five horizons.

Positive signs are out of 3, 41 and 24 for March 19, March 31 and
April 1, 2015. Remaining signs were negative. Local cycle 58 predicts
three-second net depth change from the weighted contrast in log duration
and the magnitude of A's speed change. Positive gains mean less error.

| Batch and positive state | Positive by date | Best ID | Best gain | Inconclusive | Gain at 58 (mm) |
|---|---|---:|---:|---:|---:|
| [1 · B descending](../../experiments/paired-interruption-results/batch-01.csv) | 0, 23, 24 | 120 | 10.56% | 6 | -29.16 |
| [2 · A descending](../../experiments/paired-interruption-results/batch-02.csv) | 2, 26, 24 | 2729 | 29.42% | 19 | -80.62 |
| [3 · B speed changed downward](../../experiments/paired-interruption-results/batch-03.csv) | 1, 15, 16 | 5330 | 20.14% | 1 | -19.56 |
| [4 · A speed changed downward](../../experiments/paired-interruption-results/batch-04.csv) | 1, 22, 18 | 6976 | 14.85% | 5 | -106.66 |
| [5 · A had higher downward speed](../../experiments/paired-interruption-results/batch-05.csv) | 2, 20, 8 | 8729 | 28.45% | 2 | -53.83 |
| [6 · A had higher earlier downward speed](../../experiments/paired-interruption-results/batch-06.csv) | 1, 16, 4 | 10254 | 17.48% | 8 | -59.37 |
| [7 · A previously deeper](../../experiments/paired-interruption-results/batch-07.csv) | 3, 17, 0 | 13536 | 11.66% | 1 | -24.71 |
| [8 · Same direction](../../experiments/paired-interruption-results/batch-08.csv) | 1, 34, 24 | 14729 | 27.18% | 39 | -26.57 |
| [9 · Same sign of speed change](../../experiments/paired-interruption-results/batch-09.csv) | 1, 20, 16 | 17350 | 16.15% | 9 | -20.35 |
| [10 · B heading toward A’s earlier depth](../../experiments/paired-interruption-results/batch-10.csv) | 0, 11, 0 | 18114 | 12.72% | 0 | -76.85 |

Of 20,000 correlated forecasts, 3,765 beat continuing speed.
Of those, 2,166 beat both elapsed time and using the count weight alone.
Of those, 1,568 also beat both single calls and the whole timing
difference. Retire 17,910 and leave 90 inconclusive. All 2,000 in
batch 10 lacked a positive training state when March 31 was held out.
Their scores remain in the joint comparison.

## What defeated the leading forecasts?

**2729 · Largest proportional gain, 29.42%.** Predict four-second
ascent using the contrast in log(final gap / third gap), the magnitude
of the difference between recent speeds and A's direction of motion.
Date-balanced mean absolute errors in mm follow.

| Continue speed | Current call | Previous call | Elapsed time | Count weight alone | Count-weighted contrast |
|---:|---:|---:|---:|---:|---:|
| 80.73 | 64.82 | 93.84 | 67.16 | 102.81 | 56.98 |

* The rule beat both individual calls on all three dates. Gains over
  speed were +78.05, +0.46 and −7.27 mm. Omitting each test date
  without refitting gave −3.40, +35.39 and +39.25 mm.
* Giving each call equal weight yielded +1.16 mm across 32 pairs with
  no intervening start and 36 with intervening starts. The groups have
  different date compositions. This split cannot isolate an effect of
  hearing another whale.
* There were 16 wins, 14 ties and 38 losses. Saved 208.30 mm on
  078c line 1475 → 078a line 1334 but cost 104.54 mm on
  090a line 2082 → 090b line 2367. Keeping 25% or 75% of the weight
  per start gained 22.85 or 22.29 mm against 23.75 mm for 50%.
  Switching timing and counts to A gained 24.89 mm. Predicting
  the earlier window lost 14.16 mm. A one-call shift scored 82.08 mm.
* In 633 of 999 within-tag rotations at least one rule matched or
  exceeded 29.42%. The median rotated maximum was 34.20%. Adjusted
  fraction .634 overall and .147 within batch 2. Rotations can disrupt
  dive phase. No rule reached the frozen .05 cutoff.

**14659 · Best of four passing everything except joint rotations.**
The same timing measure with A's speed change magnitude and whether
movement directions agreed reduced four-second net depth error from
231.13 to 197.49 mm. Elapsed time alone as the weighting rule scored
206.10 mm. Gains over speed were 81.20, 6.33 and 13.42 mm. All 999
rotated maxima surpassed its 14.56% improvement.

## Preselected comparisons from #3572

All three retired. Gains over speed in mm use equal date weights.
Margin compares count weighting with the better single call. The
elapsed-time control reproduced all 20,000 prior gains within 1e-10 m.

| ID | Count weighting | Time weighting | Margin | Dates beating both single calls |
|---|---:|---:|---:|---:|
| 14729 | +21.94 | +27.48 | −1.95 | 0 |
| 16330 | +11.38 | +9.15 | +13.67 | 2 |
| 15735 | +19.84 | −41.50 | +67.01 | 2 |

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
2, 28 and 20 comparisons. Gains for 2729 were +117.70, −3.74 and
−7.36 mm. This check
cannot create independent encounters or change the planned verdicts.

The [Gulf of Mexico search](../../experiments/paired-interruption-archive.md)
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
Compare different counts at similar elapsed times within each encounter.
