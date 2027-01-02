# T-3549 · Does the timing pattern shared by two calls predict the next movement?

26 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-consensus-plan.md) · [Replay](../../experiments/README.md#timing-shared-by-two-calls)

**No forecast passed.** The largest reduction in error over continuing
the possible listener's recent speed was 21.79%. The current call alone
gave a more accurate prediction. Even shifting the timing by one call
improved on using the correctly paired timing.

## How much timing did the two calls share?

[#3539](https://github.com/DenisSergeevitch/whales2human/pull/3539)
averaged two timing measurements. Here retain only the part they
share. For example, if the final gap is twice the preceding gap in
one call and three times as long in the other, keep the log of two.
If one lengthens and the other shortens, make no correction. Compare
with the larger signal, the average, both individual calls and the
[change between calls](https://github.com/DenisSergeevitch/whales2human/pull/3533).

Use two five-click calls with the same apparent caller A and possible
listener B. The latest eligible previous call must end within a minute
before the current one on both tags. The table counts pairs with
nonzero same-sign timing for each date. Disagreements stay in scoring.

| Timing measurement | March 19 | March 31 | April 1 |
|---|---:|---:|---:|
| Log duration in seconds | 3 | 39 | 24 |
| Second vs first gap | 1 | 30 | 21 |
| Third vs second | 3 | 41 | 24 |
| Fourth vs third | 2 | 31 | 19 |
| Middle vs outer gaps | 2 | 32 | 18 |
| Late vs early gaps | 3 | 41 | 24 |
| Alternating gaps | 1 | 31 | 21 |
| Spread | 3 | 41 | 24 |
| Roughness | 3 | 41 | 24 |
| Mirror asymmetry | 3 | 41 | 24 |

For duration, agreement means being on the same side of one second.
This reference depends on units. The last three features are nonnegative
so the test there simply uses the smaller measurement. For duration
only two pairs disagreed. The leading comparison mainly tests which
magnitude to keep.

One second after the current annotation ends on B, rounded down to
tenths, extend B's recent vertical speed. Correct this using timing
shared by both calls and multiplied by movement magnitude. The sign depends on
the state below. Fit on two dates to predict the third. Rank by relative
reduction in mean absolute error, weighting dates equally and calls
equally within date. Each batch crosses ten timing measures with ten activity
magnitudes, four travel measures and five horizons.

Positive signs are out of 3, 41 and 24 for March 19, March 31 and
April 1, 2015. Remaining signs were negative. Local cycle 58 predicts
three-second net depth change from the shared log duration
and the magnitude of A's speed change. Positive gains mean less error.

| Batch and positive state | Positive by date | Best ID | Best gain | Inconclusive | Gain at 58 (mm) |
|---|---|---:|---:|---:|---:|
| [1 · B descending](../../experiments/paired-consensus-results/batch-01.csv) | 0, 23, 24 | 1400 | 11.83% | 3 | 8.76 |
| [2 · A descending](../../experiments/paired-consensus-results/batch-02.csv) | 2, 26, 24 | 2055 | 12.10% | 2 | -30.07 |
| [3 · B speed changed downward](../../experiments/paired-consensus-results/batch-03.csv) | 1, 15, 16 | 4178 | 21.79% | 8 | 23.96 |
| [4 · A speed changed downward](../../experiments/paired-consensus-results/batch-04.csv) | 1, 22, 18 | 6055 | 14.39% | 1 | -37.70 |
| [5 · A had higher downward speed](../../experiments/paired-consensus-results/batch-05.csv) | 2, 20, 8 | 8940 | 12.37% | 3 | -4.36 |
| [6 · A had higher earlier downward speed](../../experiments/paired-consensus-results/batch-06.csv) | 1, 16, 4 | 11395 | 11.41% | 5 | -18.64 |
| [7 · A previously deeper](../../experiments/paired-consensus-results/batch-07.csv) | 3, 17, 0 | 13516 | 13.83% | 1 | -0.16 |
| [8 · Same direction](../../experiments/paired-consensus-results/batch-08.csv) | 1, 34, 24 | 15995 | 12.79% | 4 | 10.93 |
| [9 · Same sign of speed change](../../experiments/paired-consensus-results/batch-09.csv) | 1, 20, 16 | 16154 | 9.26% | 2 | 12.35 |
| [10 · B heading toward A’s earlier depth](../../experiments/paired-consensus-results/batch-10.csv) | 0, 11, 0 | 19711 | 15.75% | 0 | -18.56 |

Of 20,000 correlated forecasts, 3,429 beat continuing speed, 1,108
beat speed and both single calls, and 940 also beat the average and
stronger timing signal. Retire 17,971 and leave 29 inconclusive.
All 2,000 in batch 10 lack a positive training state when March 31
is held out. Their scores remain in the rotation comparisons.

## Where the improvement failed

**4178 · Highest relative gain.** Predict three-second net depth change
using shared log duration, the absolute difference between the two
speed changes and the direction of B's speed change. Error fell from
177.43 to 138.78 mm. Current timing alone scored 137.87 mm, previous
139.26, average 138.54, stronger 138.71 and a one-call shift 134.87.
It beat both single calls on zero dates.

* Gains over speed by date were 37.26, 6.06 and 72.64 mm. Omitting
  each test date without refitting gave 39.35, 54.95 and 21.66 mm.
  Equal call weighting gave 30.94 mm. There were 39 wins, two ties
  and 27 losses. Saved 339.45 mm on 091b line 2720 → 091a line 2629
  but cost 209.82 mm on 090b line 2445 → 090a line 2157.
* The geometric and harmonic means on agreements gained 38.84 and
  38.78 mm against 38.66 mm for the smaller magnitude. Predicting
  the earlier window lost 2.74 mm.
* In 110 of 999 within-tag rotations, at least one forecast matched
  or exceeded the 21.79% gain. Median rotated maximum 19.17%.
  Adjusted fraction .111 overall and .073 within batch 3. Rotations
  can disrupt dive phase. No forecast reached the .05 cutoff.

**4060 · Largest gain still inconclusive.** Shared duration with A's
speed change improved five-second net depth prediction by 18.81% but
lost 1.23 mm on March 31. The shifted forecast scored 231.40 mm
against 235.70 for the actual pairing.

**5380 · Best of three passing everything except joint rotations.**
Alternating gap emphasis reduced five-second net depth error from
290.29 to 244.77 mm. Gains by date were 69.59, 0.25 and 66.75 mm.
It beat the better single call by 15.12 mm overall. The joint fraction
was .992. Neither this rule nor 8940 or 14120 beat both single calls
on every date.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
four pass: 4779, 5380, 8940 and 11519. The best of them is 4779 with
16.66% (38.15 mm), and 5380 has 16.32%. No forecast passes the joint
rotations, as before.

## Preselected forecasts from #3539

Gains in mm over speed with equal date weights. Margin compares the
shared timing with the better single call. All four retired. The average
control reproduced all 20,000 prior gains within 1e-10 m.

| ID | Shared | Average | Margin | Dates beating both |
|---|---:|---:|---:|---:|
| 4179 | +49.93 | +50.88 | −2.40 | 0 |
| 8730 | +6.23 | +18.16 | +3.85 | 1 |
| 8920 | +5.94 | +15.11 | −0.18 | 1 |
| 11315 | +30.55 | +50.20 | −19.47 | 1 |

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
2, 28 and 20 comparisons. Gains for 4178 were +68.60, −14.72 and
+77.57 mm. This check
cannot create independent encounters or change the planned verdicts.

The [Figshare inventory](../../experiments/paired-consensus-archive.md)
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
Compare shared timing against each call and their average in every encounter.
