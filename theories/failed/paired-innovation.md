# T-3525 · Does a change between calls predict movement better than either call alone?

26 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-innovation-plan.md) · [Replay](../../experiments/README.md#changes-between-calls)

**No rule passed.** The largest apparent reduction in error was
25.60% for five seconds of upward travel. All of the benefit came
from the date with three calls. On the two larger dates, continuing
at the listener's recent speed worked better.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
forecast 2729, four seconds of upward travel, leads with 23.74%, and
16530 has 22.89%. 2729 gains on two dates (+62.72 and +.22 mm) and loses
on April 1 (−5.70 mm). March 19, the date with three calls, still
carries the benefit. No rule passes, as before.

## What changed?

[#3520](https://github.com/DenisSergeevitch/whales2human/pull/3520)
tested one five-click call. [T-2954](../current/paired-previous.md)
used an earlier ending to predict reversal. Here we ask whether the
difference between calls matters. For each matched call, look back
for the latest comparable call with the same apparent caller and
recipient, ending within a minute on both tags. Subtract the earlier
timing measurement from the current one. Compare that contrast with
each measurement by itself on identical cases.

One second after the current annotation ends on B, rounded down to
tenths, extend B's recent vertical speed. Correct the projection with
timing change times prior movement magnitude. Each batch specifies
when the correction changes sign. Fit on two dates to predict the third.
Rank by proportional reduction in absolute error, weighting dates equally
and calls equally within date.

Each linked batch includes ten timing changes × ten activity measures
× four vertical travel measures × five horizons. The positive counts
are for March 19, March 31 and April 1, 2015 out of 3, 41 and 24 calls.
Remaining signs were negative. The final column follows local cycle 58,
three-second net depth change using change in log duration and A's
absolute speed change. Negative savings mean added error.

| Batch and positive state | Positive counts | Best global ID | Best gain | Inconclusive | Cycle 58 (mm saved) |
| --- | --- | ---: | ---: | ---: | ---: |
| [1 · B descending](../../experiments/paired-innovation-results/batch-01.csv) | 0, 23, 24 | 1711 | 11.66% | 8 | 0.66 |
| [2 · A descending](../../experiments/paired-innovation-results/batch-02.csv) | 2, 26, 24 | 2729 | 23.86% | 45 | 1.25 |
| [3 · B speed changed downward](../../experiments/paired-innovation-results/batch-03.csv) | 1, 15, 16 | 5734 | 19.67% | 26 | -3.05 |
| [4 · A speed changed downward](../../experiments/paired-innovation-results/batch-04.csv) | 1, 22, 18 | 6386 | 18.32% | 25 | -0.26 |
| [5 · A had higher downward speed](../../experiments/paired-innovation-results/batch-05.csv) | 2, 20, 8 | 8729 | 19.40% | 31 | 8.95 |
| [6 · A had higher earlier downward speed](../../experiments/paired-innovation-results/batch-06.csv) | 1, 16, 4 | 10530 | 19.85% | 14 | -5.01 |
| [7 · A previously deeper](../../experiments/paired-innovation-results/batch-07.csv) | 3, 17, 0 | 13511 | 12.43% | 16 | -0.55 |
| [8 · Same direction](../../experiments/paired-innovation-results/batch-08.csv) | 1, 34, 24 | 14729 | 21.11% | 32 | 0.69 |
| [9 · Same sign of speed change](../../experiments/paired-innovation-results/batch-09.csv) | 1, 20, 16 | 16530 | 25.60% | 29 | -1.21 |
| [10 · B heading toward A’s earlier depth](../../experiments/paired-innovation-results/batch-10.csv) | 0, 11, 0 | 18795 | 12.47% | 0 | -1.67 |

**Batch 10 had insufficient support throughout.** When March 31 was
held out, neither training date had a positive sign. Its scores are
descriptive and included in the maximum as planned. Across all batches,
5,028 beat speed alone, 4,167 beat speed and both single-call alternatives,
751 gained at least 5% and 1,345 improved on all dates. Retire 17,774,
leave 226 inconclusive and mark 2,000 insufficient. These are correlated
forecasts on the same encounters.

## Three checks against the apparent gains

**16530 · Best percentage.** The change in log(third gap / second gap)
times the absolute difference in recent speeds predicted upward travel.
The sign depended on whether the two speed changes agreed in direction.
Error fell from 88.65 to 65.96 mm. Using just the current or previous
call scored 88.92 and 91.18 mm respectively.

* Gains by date were +77.43, −5.23 and −4.10 mm. Omitting each test date
  without refitting gave −4.67, +36.66 and +36.10 mm. Equal weighting
  of calls cost 1.19 mm. There were 11 wins, 19 ties and 38 losses.
* Saved 227.84 mm on 078c line 1475 → 078a line 1334 but cost
  112.91 mm on 090a line 2187 → 090b line 2474. Moving A's history
  half a second earlier cost 17.86 mm. The earlier B window containing
  the call lost 7.16 mm and a one-call shift lost 12.37 mm.
* In 877 of 999 shared within-tag rotations at least one of the 20,000
  matched the observed gain. Adjusted fraction .878, versus .246 within
  batch 9. The median rotated maximum was 36.65%. This comparison
  accounts for selection here. Rotations may disrupt dive phase.

**15735 · Best of 37 passing everything except the joint rotation test.**
Change in gap roughness with the relative speed magnitude and earlier
depth order reduced five-second total travel error from 286.34 to
232.40 mm. Gains by date were 130.19, 26.47 and 5.16 mm. The joint
fraction was .999. The asynchronous depth contrast cannot establish
actual distance between whales.

**4058 · Follow-up to #3520.** The duration change rule lost on all
three dates. Its error of 180.49 mm exceeded continuing speed (177.43),
using the current duration (151.63) and using the earlier duration
(153.66). This comparison uses the smaller cohort throughout.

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
2, 28 and 20 comparisons. Gains for 16530 were +135.39, −4.28 and
−4.53 mm. For 4058 they were −0.08, −8.22 and −1.16 mm. This check
cannot create independent encounters or change the planned verdicts.

The [Azores inventory](../../experiments/paired-innovation-archive.md)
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
Compare the contrast against each call alone within each new encounter.
