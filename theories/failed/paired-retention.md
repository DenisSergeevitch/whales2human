# T-3572 · Does an earlier call lose predictive weight as time passes?

26 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-retention-plan.md) · [Replay](../../experiments/README.md#fading-weight-of-the-earlier-call)

**No forecast passed.** The best forecast cut average error by 34.04%
against continuing the listener's recent speed. Giving the earlier
call a fixed weight came within 0.67 mm of that result. The apparent
benefit over speed fell to 0.41 mm when we left out the date with
just three calls.

## How much should the earlier call count?

[#3530](https://github.com/DenisSergeevitch/whales2human/pull/3530)
divided the difference between two timing measurements by the time
between call starts. Here keep the current measurement at full weight.
Subtract half the previous reading after five seconds and a quarter
after ten. Five seconds approximates the known median separation of
5.17 seconds. This is a forecasting choice, with no inference about
how long a whale remembers a call.

Compare with always subtracting half the previous reading and with
the complementary weight, which grows from one half at five seconds
to three quarters at ten. Also check each call alone, their difference
and the [proportional change](https://github.com/DenisSergeevitch/whales2human/pull/3565).

Use two five-click calls from the same apparent caller A to possible
listener B. The latest eligible previous call must end within one
minute before the current one on both tags. All ten weighted timing
contrasts were nonzero in every comparison.

| Call starts apart | March 19 | March 31 | April 1 | Total |
|---|---:|---:|---:|---:|
| At most 5 s | 1 | 15 | 14 | 30 |
| More than 5 s | 2 | 26 | 10 | 38 |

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
| [1 · B descending](../../experiments/paired-retention-results/batch-01.csv) | 0, 23, 24 | 1716 | 13.04% | 6 | 10.03 |
| [2 · A descending](../../experiments/paired-retention-results/batch-02.csv) | 2, 26, 24 | 2770 | 22.33% | 1 | -36.81 |
| [3 · B speed changed downward](../../experiments/paired-retention-results/batch-03.csv) | 1, 15, 16 | 4729 | 23.71% | 8 | 21.23 |
| [4 · A speed changed downward](../../experiments/paired-retention-results/batch-04.csv) | 1, 22, 18 | 6770 | 19.79% | 4 | -48.13 |
| [5 · A had higher downward speed](../../experiments/paired-retention-results/batch-05.csv) | 2, 20, 8 | 8729 | 26.18% | 1 | -10.43 |
| [6 · A had higher earlier downward speed](../../experiments/paired-retention-results/batch-06.csv) | 1, 16, 4 | 10729 | 19.97% | 4 | -24.92 |
| [7 · A previously deeper](../../experiments/paired-retention-results/batch-07.csv) | 3, 17, 0 | 13716 | 14.30% | 0 | 5.74 |
| [8 · Same direction](../../experiments/paired-retention-results/batch-08.csv) | 1, 34, 24 | 14729 | 34.04% | 18 | 10.05 |
| [9 · Same sign of speed change](../../experiments/paired-retention-results/batch-09.csv) | 1, 20, 16 | 17329 | 15.00% | 15 | 12.85 |
| [10 · B heading toward A’s earlier depth](../../experiments/paired-retention-results/batch-10.csv) | 0, 11, 0 | 19511 | 14.21% | 0 | -34.39 |

Of 20,000 correlated forecasts, 3,811 beat continuing speed.
Of those, 2,301 also beat fixed and growing weights and 1,530
additionally beat both single calls and the unweighted difference.
Retire 17,943 and leave 57 inconclusive. All 2,000 in batch 10
lacked a positive training state when March 31 was held out. Their
scores remain in the joint comparison. Even setting the rotation
criterion aside, no rule passed the other requirements.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
two rules do, 11519 and 11719. Each saves 13.42% of the four-second net
depth error, and in every joint rotation some rule did better. No
forecast passes, as before.

## What drove the apparent gain?

**14729 · Four seconds of upward travel.** Use the weighted contrast
in log(final gap / third gap), the magnitude of the difference in
recent vertical speeds and whether both whales moved in the same
vertical direction. Date-balanced mean absolute error in mm follows.

| Continue speed | Current call | Previous call | Fixed | Growing | Fading |
|---:|---:|---:|---:|---:|---:|
| 80.73 | 56.84 | 88.46 | 53.91 | 56.20 | 53.24 |

* Gains over speed by date were +81.64, +1.08 and −0.27 mm. Omitting
  each test date without refitting gave +0.41, +40.68 and +41.36 mm.
  Fading beat both single calls on just one date.
* Weighting calls equally gave +4.16 mm. The 30 short intervals
  gained 4.68 mm per call and the 38 longer ones gained 3.75 mm.
  These compare with continuing speed and cannot isolate the effect
  of decreasing the weight.
* There were 17 wins, 34 ties and 17 losses. Saved 210.69 mm on
  078c line 1475 → 078a line 1334 but cost 41.45 mm on
  090a line 2081 → 090b line 2366.
* Halving the earlier weight every 2.5 or 10 seconds gained 27.71 or
  24.73 mm respectively against 27.48 mm at five seconds. The earlier
  window lost 9.55 mm. A one-call shift scored 86.25 mm error.
* In 349 of 999 within-tag rotations, at least one rule matched or
  exceeded 34.04%. The median rotated maximum was 31.05%. Adjusted
  fraction .350 overall and .087 within batch 8. These rotations can
  disrupt dive phase. No rule reached the frozen .05 cutoff.

## Preselected comparisons from #3565

Both retired. Gains in mm over speed weight dates equally. Margin
compares fading with the better single call. The proportional control
reproduced all 20,000 previous gains within 1e-10 m.

| ID | Fading | Proportional | Margin | Dates beating both single calls |
|---|---:|---:|---:|---:|
| 16330 | +9.15 | +24.11 | +11.44 | 2 |
| 15735 | −41.50 | +57.36 | +5.67 | 2 |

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
2, 28 and 20 comparisons. Gains for 14729 were +115.84, −1.13 and
−0.33 mm. This check
cannot create independent encounters or change the planned verdicts.

The [Tag archive check](../../experiments/paired-retention-archive.md)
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
Compare fading, fixed and growing weights within each encounter.
