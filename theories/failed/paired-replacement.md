# T-3565 · Does a change in timing matter more when the original pattern is small?

26 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-replacement-plan.md) · [Replay](../../experiments/README.md#proportional-timing-change)

**No forecast passed.** The largest apparent improvement came from
predicting five seconds of upward travel. It lost on both larger
dates. After reassigning timing within each tag, the best forecast
typically improved about as much as the observed winner.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
this forecast gains .33 mm on March 31, so it loses on one of the two
larger dates only (−6.39 mm on April 1). 16 forecasts, no longer 26,
pass everything except the joint rotations, and the best of them is
15534 with 21.81%, before 15735 with 19.98%. No forecast passes, as
before.

## A proportional change or just its direction?

[#3525](https://github.com/DenisSergeevitch/whales2human/pull/3525)
used signed timing changes. [#3559](https://github.com/DenisSergeevitch/whales2human/pull/3559)
used what the newer call added. Here divide the signed change in a
timing measurement by the sum of the two absolute measurements.
An increase from 1 to 2 scores 1/3, while 4 to 5 scores 1/9. Both
changes score +1 under the direction-only comparison.

Use two five-click calls from the same apparent caller A to possible
listener B. The latest eligible previous call must end within one
minute before the current one on both tags. Every feature changed
on all 68 comparisons (3, 41 and 24 by date). The table counts cases
where the proportional change reached its limit of +1 or −1 because
the measurements switched sign or exactly one was zero.

| Timing measurement | March 19 | March 31 | April 1 |
|---|---:|---:|---:|
| Log duration in seconds | 0 | 2 | 0 |
| Second vs first gap | 2 | 11 | 3 |
| Third vs second | 0 | 0 | 0 |
| Fourth vs third | 1 | 10 | 5 |
| Middle vs outer gaps | 1 | 9 | 6 |
| Late vs early gaps | 0 | 0 | 0 |
| Alternating gaps | 2 | 10 | 3 |
| Spread, roughness and mirror asymmetry (each) | 0 | 0 | 0 |

Log duration uses one second as a reference. For a log ratio, zero
means equality. Even tiny differences around equality can receive
the largest possible weight. The plan tests this by adding 0.05 to
the denominator and by switching to the square root of the sum of squares.

One second after the current annotation ends on B, rounded down to
tenths, extend B's recent vertical speed. Correct this using the proportional change
multiplied by movement magnitude. The sign depends on
the state below. Fit on two dates to predict the third. Rank by relative
reduction in mean absolute error, weighting dates equally and calls
equally within date. Each batch crosses ten timing measures with ten activity
magnitudes, four travel measures and five horizons.

Positive signs are out of 3, 41 and 24 for March 19, March 31 and
April 1, 2015. Remaining signs were negative. Local cycle 58 predicts
three-second net depth change from the proportional change in log duration
and the magnitude of A's speed change. Positive gains mean less error.

| Batch and positive state | Positive by date | Best ID | Best gain | Inconclusive | Gain at 58 (mm) |
|---|---|---:|---:|---:|---:|
| [1 · B descending](../../experiments/paired-replacement-results/batch-01.csv) | 0, 23, 24 | 1369 | 13.91% | 15 | -73.51 |
| [2 · A descending](../../experiments/paired-replacement-results/batch-02.csv) | 2, 26, 24 | 3578 | 19.36% | 12 | -6.25 |
| [3 · B speed changed downward](../../experiments/paired-replacement-results/batch-03.csv) | 1, 15, 16 | 5534 | 21.18% | 4 | -22.69 |
| [4 · A speed changed downward](../../experiments/paired-replacement-results/batch-04.csv) | 1, 22, 18 | 7326 | 22.72% | 11 | -1.20 |
| [5 · A had higher downward speed](../../experiments/paired-replacement-results/batch-05.csv) | 2, 20, 8 | 8555 | 13.97% | 2 | -39.12 |
| [6 · A had higher earlier downward speed](../../experiments/paired-replacement-results/batch-06.csv) | 1, 16, 4 | 11373 | 22.66% | 11 | -27.17 |
| [7 · A previously deeper](../../experiments/paired-replacement-results/batch-07.csv) | 3, 17, 0 | 13379 | 17.78% | 9 | -74.07 |
| [8 · Same direction](../../experiments/paired-replacement-results/batch-08.csv) | 1, 34, 24 | 15773 | 25.00% | 4 | -0.57 |
| [9 · Same sign of speed change](../../experiments/paired-replacement-results/batch-09.csv) | 1, 20, 16 | 16330 | 27.20% | 17 | -56.19 |
| [10 · B heading toward A’s earlier depth](../../experiments/paired-replacement-results/batch-10.csv) | 0, 11, 0 | 18254 | 19.04% | 0 | -68.24 |

Of 20,000 correlated forecasts, 4,905 beat continuing speed.
Of these, 2,867 beat both raw change and direction and 2,528 also
beat both single calls. Retire 17,915 and leave 85 inconclusive.
All 2,000 in batch 10 lacked a positive movement state in training
when March 31 was held out. They remain in the joint comparisons.

## Where the apparent gains failed

**16330 · Largest relative gain, 27.20%.** Combine proportional change
in log(second gap / first gap) with the magnitude of the difference
in recent speeds and whether A and B changed speed in the same direction.
Five-second ascent error fell from 88.65 to 64.54 mm. Raw change
scored 79.80 mm, direction alone 73.72 and change per second 65.60.

* Gains by date were +80.36, −1.57 and −6.45 mm. Omitting each
  test date without refitting gave −4.01, +36.95 and +39.40 mm.
  Weighting calls equally gave only +0.32 mm. The 16 changes at
  the limit gained 8.99 mm per call, while the other 52 lost 2.34 mm.
* Twelve wins, 22 ties and 34 losses. Saved 176.83 mm on 078c line
  1475 → 078a line 1334 but cost 97.51 mm on 090b line 2447 → 090a
  line 2159. Moving the listener window half a second later reduced
  the gain to 0.99 mm. Adding 0.05 to the divisor yielded 20.22 mm.
  The alternate divisor gained 19.14 mm. The earlier outcome gained
  8.28 mm and a one-call shift scored 91.27 mm error.
* In 506 of 999 within-tag rotations, at least one rule matched or
  exceeded 27.20%. Median rotated maximum 27.27%. Adjusted fraction
  .507 overall and .134 within batch 9. Rotations can disrupt dive phase.

**15735 · Best of 26 passing everything except joint rotations.**
Proportional change in gap roughness with relative speed magnitude
and earlier depth order reduced five-second total travel error from
286.34 to 228.98 mm. Raw change scored 232.40 mm. Gains over speed
were 129.64, 33.87 and 8.57 mm. The joint fraction was .962, far
above the frozen .05 threshold. Earlier depth order is asynchronous
and cannot establish distance between the whales.

## Preselected comparisons from #3559

Both retired. Gains in mm over speed weight dates equally. Margin
compares proportional change with the better single call. The
introduced component reproduced all 20,000 previous gains within
1e-10 m.

| ID | Proportional | Introduced | Margin | Dates beating both single calls |
|---|---:|---:|---:|---:|
| 8650 | −1.36 | +26.05 | −22.43 | 0 |
| 14719 | +12.13 | +35.22 | −11.70 | 1 |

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
2, 28 and 20 comparisons. Gains for 16330 were +152.34, −8.41 and
−2.88 mm. This check
cannot create independent encounters or change the planned verdicts.

The [Zenodo inventory](../../experiments/paired-replacement-archive.md)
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
Compare proportional changes with raw changes and direction alone.
