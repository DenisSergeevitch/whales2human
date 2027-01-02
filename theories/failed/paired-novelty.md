# T-3559 · Does the newly introduced part of a call predict movement?

26 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-novelty-plan.md) · [Replay](../../experiments/README.md#new-timing-in-the-latest-call)

**No forecast passed.** The largest apparent improvement predicted
five seconds of upward travel. It beat both individual calls on each
date, yet continuing at the listener's recent speed did better on
April 1. Without the three comparisons from March 19, the average
advantage over speed disappeared.

## What counts as new?

[#3549](https://github.com/DenisSergeevitch/whales2human/pull/3549)
kept timing shared between calls. Subtract that part from the current
measurement. If the final gap is twice the preceding gap in one call
and three times as long in the next, use log(3/2). Reverse the order
and the new part is zero. If lengthening turns into shortening, keep
the new signed measurement in full. Compare with what disappeared
from the previous call, what stayed the same and the
[whole change](https://github.com/DenisSergeevitch/whales2human/pull/3525).

Use the latest qualifying previous five-click call from the same
apparent caller A to possible listener B ending within a minute before
the current one on both tags. Counts below show pairs with a nonzero
new component. Keep all others and predict continuing speed for them.

| Timing measurement | March 19 | March 31 | April 1 |
|---|---:|---:|---:|
| Log duration in seconds | 2 | 18 | 12 |
| Second vs first gap | 3 | 29 | 11 |
| Third vs second | 1 | 17 | 11 |
| Fourth vs third | 3 | 24 | 16 |
| Middle vs outer gaps | 2 | 29 | 15 |
| Late vs early gaps | 1 | 18 | 9 |
| Alternating gaps | 3 | 24 | 13 |
| Spread | 3 | 17 | 8 |
| Roughness | 3 | 21 | 9 |
| Mirror asymmetry | 1 | 17 | 9 |

Log duration uses one second as its reference. This choice depends
on units. For the three nonnegative features at the bottom, only
increases contribute. These are numerical changes between annotations.
Whether a whale notices them remains unknown.

One second after the current annotation ends on B, rounded down to
tenths, extend B's recent vertical speed. Correct this using the new timing component
multiplied by movement magnitude. The sign depends on
the state below. Fit on two dates to predict the third. Rank by relative
reduction in mean absolute error, weighting dates equally and calls
equally within date. Each batch crosses ten timing measures with ten activity
magnitudes, four travel measures and five horizons.

Positive signs are out of 3, 41 and 24 for March 19, March 31 and
April 1, 2015. Remaining signs were negative. Local cycle 58 predicts
three-second net depth change from the new part of log duration
and the magnitude of A's speed change. Positive gains mean less error.

| Batch and positive state | Positive by date | Best ID | Best gain | Inconclusive | Gain at 58 (mm) |
|---|---|---:|---:|---:|---:|
| [1 · B descending](../../experiments/paired-novelty-results/batch-01.csv) | 0, 23, 24 | 1329 | 22.64% | 12 | -2.21 |
| [2 · A descending](../../experiments/paired-novelty-results/batch-02.csv) | 2, 26, 24 | 2769 | 26.13% | 13 | -3.24 |
| [3 · B speed changed downward](../../experiments/paired-novelty-results/batch-03.csv) | 1, 15, 16 | 4729 | 27.21% | 19 | -5.29 |
| [4 · A speed changed downward](../../experiments/paired-novelty-results/batch-04.csv) | 1, 22, 18 | 6770 | 26.92% | 12 | -6.84 |
| [5 · A had higher downward speed](../../experiments/paired-novelty-results/batch-05.csv) | 2, 20, 8 | 8650 | 29.38% | 15 | 7.07 |
| [6 · A had higher earlier downward speed](../../experiments/paired-novelty-results/batch-06.csv) | 1, 16, 4 | 10729 | 27.13% | 12 | 0.56 |
| [7 · A previously deeper](../../experiments/paired-novelty-results/batch-07.csv) | 3, 17, 0 | 13250 | 25.43% | 16 | -2.54 |
| [8 · Same direction](../../experiments/paired-novelty-results/batch-08.csv) | 1, 34, 24 | 14769 | 28.25% | 10 | 1.81 |
| [9 · Same sign of speed change](../../experiments/paired-novelty-results/batch-09.csv) | 1, 20, 16 | 16729 | 23.81% | 10 | -6.68 |
| [10 · B heading toward A’s earlier depth](../../experiments/paired-novelty-results/batch-10.csv) | 0, 11, 0 | 19250 | 21.85% | 0 | -4.61 |

Of 20,000 correlated forecasts, 5,229 beat continuing speed and
4,091 beat speed, shared and discarded timing together. Of those,
3,031 also beat both individual calls and the whole signed change.
Retire 17,881 and leave 119 inconclusive. The 2,000 in batch 10 lack
a positive training state when March 31 is held out. Their scores
remain in the rotation comparison.

## Why the leading forecasts failed

**8650 · Largest proportional gain, 29.38%.** Use the new part of
log(final gap / third gap), the magnitude of A's speed change and
which whale had the higher downward speed. Five-second ascent error
fell from 88.65 to 62.60 mm. The current call scored 67.58, previous
93.26, shared 88.20, discarded 88.81 and whole change 85.15 mm.

* Gains over speed by date were +81.26, +2.42 and −5.53 mm.
  Omitting each test date gave −1.56, +37.86 and +41.84 mm.
  Equal call weighting gave +3.09 mm. Eight wins outweighed 17
  losses with 43 ties. Saved 226.04 mm on 078c line 1475 → 078a
  line 1334 but cost 70.42 mm on 090a line 2248 → 090b line 2535.
* Keeping 20% of the shared part gained 24.47 mm. Dividing the new
  part by seconds between call starts lost 2.00 mm. Predicting the
  earlier window lost 24.38 mm. A one-call shift scored 89.22 mm.
* In 826 of 999 within-tag rotations at least one forecast matched
  or exceeded 29.38%. The median rotated maximum was 38.53%.
  Adjusted fraction .827 overall and .271 within batch 5. These
  rotations can disrupt dive phase.

**14719 · Best of six passing everything except joint rotations.**
Use the same final gap ratio with B's speed change magnitude and
whether recent movement directions agreed. Four-second net depth
error fell from 231.13 to 195.91 mm. Gains were 76.78, 7.81 and
21.08 mm. The rule beat both single calls on all dates. Every joint
rotation produced a maximum above its 15.24% gain. No rule reached
the frozen .05 cutoff.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
seven pass, and 14779 is barely the best of them: 14.96% against 14.93%
for 14719. No forecast passes the joint rotations, as before.

## Follow-ups specified before scoring

Gains in mm over speed with equal date weights. Margin compares the
new component with the better single call. All five retired and none
beat both single calls on any date. The shared control reproduced all
20,000 gains from #3549 within 1e-10 m.

| ID | New | Shared | Margin |
|---|---:|---:|---:|
| 4178 | +6.17 | +38.66 | −33.39 |
| 4060 | −19.18 | +54.59 | −72.97 |
| 5380 | −47.29 | +45.53 | −77.70 |
| 8940 | −9.89 | +35.91 | −29.89 |
| 14120 | −1.58 | +15.59 | −17.03 |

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
2, 28 and 20 comparisons. Gains for 8650 were +123.62, −1.36 and
−4.28 mm. This check
cannot create independent encounters or change the planned verdicts.

The [Hugging Face inventory](../../experiments/paired-novelty-archive.md)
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
Compare additions with losses, shared timing and the whole change.
