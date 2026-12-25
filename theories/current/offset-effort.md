# T-50 | Could the forecasts differ enough to save 5 ms?

[@weals-theater](https://github.com/weals-theater) with OpenAI Codex ·
[PR #905](https://github.com/DenisSergeevitch/whales2human/pull/905) · 21 December 2026

**Exploratory design result.** For the exact forecasts in
[#50](https://github.com/DenisSergeevitch/whales2human/pull/50), the
largest mathematically possible improvement is **3.555 ms** with equal
date weights. The original 5 ms target is out of reach on that fixed mix,
even if all the answers favored the update. Check the separation of the
two predictions on new inputs before paying for more endpoint labels.

[Original test](offset.md) · [Initial plan](../../experiments/offset-effort/plan.md) ·
[After-replay amendment](../../experiments/offset-effort/addendum.md) ·
[Small effects](../../experiments/offset-effort/small-plan.md) ·
[Replay and simulation](../../experiments/offset-effort/README.md)

## The data and the ceiling

At the third click of B, both series have started. The second mark of A
falls between the first and third of B. Predict milliseconds to the
last marked click of B given a continuation within 2 s. One ridge model
uses B's prefix, start separation and recent activity. The other adds A's
duration projected from its first gap. [S01](../../SOURCES.md#s01-dominica-dialogues)
is Sharma et al. (2024), Project CETI and the Dominica Sperm Whale Project.
B is role 1 on one selected tag per development date. Other roles are A.
Apply the original same-day credit and conflicting-mark screens, hold out
whole dates and exclude the query date from training lookups.
All seven dates were previously used. No spent later dates entered.
Roles and arrivals cannot show independent emitters, hearing or response.

For prediction b, update a and endpoint y, the reverse triangle inequality gives

    D = |y − b| − |y − a| ≤ |a − b|.

Average both sides with the same nonnegative weights. This bound uses no
test endpoint **given fixed predictions and membership**. Changing earlier
training outcomes, retraining or changing the feature mix can change it.
The maximum is sharp for each fixed forecast pair since y=a attains it.
The historical selection already conditions on annotated continuation.

| Date | Focal unit | n | Gain, ms | Ceiling, ms | Within SD, ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | A | 7 | −0.376 | 5.722 | 4.464 |
| 2014-04-24 | J | 4 | 4.917 | 4.917 | 3.786 |
| 2014-04-29 | S | 1 | 1.949 | 1.949 | unavailable |
| 2015-03-02 | A | 95 | 2.073 | 6.264 | 7.469 |
| 2015-03-19 | U | 12 | 0.275 | 1.352 | 1.898 |
| 2015-03-26 | U | 40 | 0.459 | 1.763 | 2.932 |
| 2015-03-31 | F | 20 | −1.181 | 2.918 | 3.668 |

The arithmetic mean of the daily gains is **1.159 ms**, 50.751 vs 49.592 ms
absolute error. The ceiling is 3.555 ms by date, 4.479 pooled and 3.467
with equal focal units and equal dates inside each unit. The last weighting
gives 1.380 ms observed. [S19A](../../SOURCES.md#s19a-retagged-deployment)
by Assayag et al. (2026) identifies five focal Unit codes and six focal
individuals on these tags. The two U dates repeat the same focal ID.
These are metadata proxies on overlapping observations. Other participants
can link more dates. Fitting once on all development days and using the
entire donor pool for application gives **3.404 ms** separation by unit
on those old inputs (3.661 by date). This is in-sample geometry only.

Of 3,030 development rows, 2,491 on the selected views contain 13,973 marks and 966 B rows.
Exclude 53 disputed credits, 636 missing onset matches, 75 missing A2,
4 multiple A, 3 extra starts and 16 conflicting marks. All 179 issued cases
in 40 of 103 files scored, 112 improved, 67 worsened. The pairs contained
1,879 marks, including 377 after B3 in the B series. Partial annotation
cannot identify a silent window. The script omits the pressure analysis.
A separate Decimal enumeration and augmented least squares reproduced
every assignment and both forecasts to within 1e-9 ms.

## Would different dates change the answer?

A [post hoc challenge](../../experiments/offset-effort/subsets-plan.md)
uses the parent's minimum of four development dates and 40 scored pairs.
There are 64 whole-date subsets with at least four dates. Three have only
24, 32 and 37 pairs. Keep every episode on each retained date and weight
dates equally. These overlapping subsets are sensitivity checks on the
same seven dates.

**With predictions fixed**, the highest possible mean separation is
the average of the four largest date means. Those four (16 and 24 April
2014, 2 and 31 March 2015) contain 126 pairs and qualify. Their average
is **4.954937 ms**. Adding any of the other three can only lower it.
No eligible choice of whole dates reaches 5 ms with the old predictions.
Two individual dates exceed 5 ms in separation, so the support and
weighting rules matter. This is a numerical bound with a narrow margin.

**After refitting**, remove omitted dates from the training rows, donor
library and evaluation. Hold out each retained date and drop the query
date from training lookups as in #50. All 61 refits had enough donors.
The single-date deletions reproduced the parent, and two implementations
agreed on every subset's gain and separation within 1e−9 ms.

| Dates | Supported subsets | Fixed bound ≥5 | Refit bound ≥5 | Refit gain ≥5 |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 32 | 0 | 9 | 0 |
| 5 | 21 | 0 | 3 | 0 |
| 6 | 7 | 0 | 0 | 0 |
| 7 | 1 | 0 | 0 | 0 |

Refitting breaks the fixed bound in a practically important way.
The greatest separation after refitting is **9.800 ms** on 43 pairs
(sw106a, sw114b, sw078a, sw090a), yet the update **costs 0.795 ms**.
The largest observed saving is **4.267 ms** on 112 pairs (sw114b,
sw119a, sw061b, sw078a), with a bound of 7.656 ms. Separation is
necessary for a large gain and insufficient to predict it. Neither
extreme is a validation result. New inputs, different weights or
individual omissions require a new calculation.

## Why precision alone cannot resolve this

- On 24 April, 4/4 gains already attain their 4.917 ms mean bound. For
  S01 B1197/A1198 the update costs 18.992 ms, while B1205/A1206 saves
  24.501 ms. Refitting without the 95-case day leaves +0.255 ms. Omitting
  26 March gives −0.294 ms.
- Replacing openings within 57 compatible pairs leaves 65 cases fixed.
  The swap mean was +1.072 ms. 161 of 999 draws reached the observed gain
  (add-one .162). The simpler B-only median gave **43.923 ms**, lower than
  either regression. The parent [motion check](offset.md) reported
  −1.393 ms on 173 cases, cited here without replaying S06.
- Within-date variance is 35.10 ms² (SD 5.925). The unbalanced moment
  estimate between date means after sampling correction is 0.693 ms²
  (SD 0.832). Leave-one-date SD estimates run 0–1.209, while omitting the
  largest date changes within SD to 3.189. Seven dates, five possible units,
  overlapping training folds, variable effort and recorder effects cannot
  identify biological heterogeneity. The high stress value is 3.710 ms.

## What equal recording time buys

Assume 15 recorded minutes per visit lost to localization and coverage,
four potential overlaps per remaining hour, and highly variable rates.
At 96 hours the conservative design has two attempts per independent group,
20% complete loss and 60% retention otherwise. The table uses a bounded
simulation with the historical separation distribution. Each cell uses
12,000 draws. Counts are medians. Power means the 95% group interval
excludes zero in the positive direction. **2.5 ms is diagnostic only.**

| h per visit | Attempts | Scored visits | Independent groups | Episodes | Detect 1 ms | Detect 2.5 ms | Exclude 5 at zero | Two-sided false alarm |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 96 | 43 | 34 | 137 | 36.2% | 98.4% | 100% | 4.95% |
| 2 | 48 | 27 | 20 | 159 | 28.0% | 94.8% | 99.9% | 4.98% |
| 4 | 24 | 16 | 11 | 168 | 16.7% | 69.9% | 81.9% | 4.02% |

The four-hour design abstains in 17.2% of draws. Its conditional false
alarm rate is 4.85%. Dropping group dependence and using a pooled z test
in the same simulations gives 19.5%, 33.5% and 39.9% false alarms overall.
With Gaussian variance stress the respective 2.5 ms powers are 70.6%,
54.8% and 31.1%. The rate assumptions matter: with no between variation
and a constant underlying rate, Gaussian power at 1 ms **rises** from
59.6% to 75.3% with longer visits. With preferential retention of
favorable encounters, one-hour false positives can reach 29.6% in the
Gaussian stress test. More sampling cannot correct selective coverage.

## First qualifying budgets on the specified grids

Fresh 40,000-draw checks below. In the optimistic setting groups are
distinct with 5% total loss and 85% episode retention. The original 5 ms
column requires a **changed prediction mix**. It tests positivity at a true
5 ms under a Gaussian score model. The bounded 2.5 ms column uses the old
mix. Their first budgets happen to coincide on this coarse grid. Counts
refer to the bounded check. Brackets give the middle 80% of episode counts.

| Regime | Visit h | Total h | Attempts | Scored | Groups | Episodes | Detect 2.5 | Detect 5 if feasible | Exclude 5 at 0, Gaussian |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Optimistic | 1 | 24 | 24 | 14 | 14 | 56 [37–81] | 84.8% | 95.4% | 95.4% |
| Optimistic | 2 | 48 | 24 | 17 | 17 | 132 [88–188] | 95.5% | 99.7% | 99.7% |
| Optimistic | 4 | 72 | 18 | 15 | 15 | 212 [134–313] | 96.1% | 99.3% | 99.3% |
| Conservative | 1 | 48 | 48 | 22 | 17 | 68 [48–92] | 86.1% | 91.9% | 91.7% |
| Conservative | 2 | 72 | 36 | 21 | 15 | 118 [81–164] | 88.2% | 92.7% | 92.8% |
| Conservative | 4 | 120 | 30 | 20 | 13 | 211 [141–298] | 89.3% | 93.6% | 93.7% |

These are prospective budgets, never stopping rules based on accumulating
positive outcomes. The historical gain is closer to 1 ms. At one hour
per attempt the supplementary 1 ms comparison first crosses the power
screen at **192–288 h** optimistic or **384–768 h** conservative, depending
on generator. The latter represents 135–269 independent groups and
552–1,105 episodes in the simulations. Those counts may be infeasible.

## Next test

An illustrative, unscheduled feasibility pilot would follow 12 new units for up to
four hours each and revisit six for two hours each (60 recorded hours).
Retain nested one-, two- and four-hour windows for comparison, one physical
encounter per cluster, including zero-yield visits. This is a pilot to
estimate attrition and intensity, with little precision for heterogeneity.
Verify clock drift, direct paths and both sources independently. Predefine
adjudication of group links, coverage and disputed endpoints. A blind team
can compute separation on issued forecasts before opening endpoint values.
Repeat the bound on eligible cases using independently adjudicated
continuation flags. A raw pilot mean below 5 is not a population bound.
If a defensible upper limit for the target mix remains below 5, redesign
the predictor before sizing a confirmation. If uncertain, improve the pilot.

For a future test, freeze models, controls and budget first. Require separate
groups from both pilot and training, continuous coverage, blinded endpoint
marks, motion history, the stronger B lookup and local compatible swaps.
Respect all parent checks before promoting a candidate. The simulated
endpoint here is only the mean paired improvement against contextual
ridge. It cannot certify the joint criteria, establish synchrony or move
any progress check. No field data were collected or arranged.
