# [NEW] Can a feeding buzz forecast a reversal in another whale's stroke count?

Exploratory, 2026-12-21 · @noesskeetit with Codex · frozen before scoring.
At the start of B's minute, I expect a completed feeding buzz cue on A to
improve the probability forecast of B changing the direction of its recent
stroke trend. Regression toward a typical stroke count, a shared prey patch
and changes in dive phase could explain apparent responses.

## What has been seen

These four Norwegian experiments have been studied before. Compare
[vertical reversals after a repeat](../theories/failed/repeated-buzz.md)
(#179), [a two-minute dip and recovery](https://github.com/DenisSergeevitch/whales2human/pull/228),
[following A's stroke change](https://github.com/DenisSergeevitch/whales2human/pull/354)
and [a halving of strokes](https://github.com/DenisSergeevitch/whales2human/pull/367).
Here both directions of B's own prior change count, with no minimum size,
no recovery requirement and no restriction to dives or buzz sequences.
Prior studies and the coverage counts below were available before scoring.
No target values, reversals or forecast scores were examined for this study.

Earlier [WhaleSonic S09](../SOURCES.md#s09-whalesonic) bottom-array pilot,
26–27 November 2023 only, four ten-minute recordings by Rychen et al.
No strict acceleration window had a qualifying regular partner. Cluster B
corroborated 0/75 regular tracks. Two raw cross-date mixtures lost every
eligible cross-source pair, with missing detections on 3/4 steady windows
fixed using the separate inputs. This evidence gap prompted the switch
to wearer tags. Our 23 reserved S09 dates remain unopened.

## Source and clock

Use Wensveen et al. (2025), [S160W](../SOURCES.md#s160w-norway-2019-paired-tags),
[Table 2](https://doi.org/10.1016/j.marpolbul.2025.117742), and the 3S-2019-OPS
field and annotation teams. Fetch the two files in the [manifest](stroke-reversal.sha256)
from [revision 0a36e4c](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904)
into an external S160W directory. Verify SHA-256. Read the R code only
for definitions. The paper is CC BY 4.0, separate archive terms unclear.
No tables or positions redistributed.

Use the four separate-wearer pairs below, prefix sw19_ throughout.
Exclude 248a/b and 250a/b double deployments per [#164](../theories/failed/two-tags.md)
and [S164F](../SOURCES.md#s164f-double-deployments), Kvadsheim, Lam and team.
The [#401 audit](https://github.com/DenisSergeevitch/whales2human/pull/401)
reports sustained proximity evidence only for 241a/b. It documents 5–63 km
separations across other Norwegian pairs during sonar, including separated
244a/245a and 255b/c. Those ranges cannot be assigned to these baseline
minutes. Report 241a/b separately against the mean of the other three.
Forecasts concern measured tag movement. Hearing, signal arrival,
interaction and intent cannot be inferred.

Treat mtab.datetime as UTC interval start in integer tenths of seconds,
60 s per row. Match mtab.ind and the row-aligned fitBool_baseline mask.
Use fluken for detected strokes per minute, depth_first for initial depth
in metres and BUZZ_pres for one or more marked starts (1) or observed
absence (0). Reject missing, nonfinite or nonbinary flags. Never impute.
Use the authors' baseline mask, including separate runs between exposures.

## One eligible B boundary t

Let i be B's minute opening at t. Require three consecutive complete
baseline rows i−2 through i. Denote their stroke counts by s−2, s−1, s0.
Exclude an unchanged prior count. Define Y=1 exactly when
`(s−1 − s−2) × (s0 − s−1) < 0`. A flat next minute is Y=0.
Use only the presence mask of the target for inclusion.

On A choose the latest minute j ending 60 to strictly less than 120 s
before t. X is its binary buzz flag. No substitution for missing cues.
Require uninterrupted baseline and all three fields observed for B as
above and A from j−2 through the first minute starting strictly after t
(j+3 on these clocks). This ensures joint coverage through B's forecast
minute and common rows for both placebos. Only coverage masks from
follow-up enter selection. For each direction retain continuous runs
before filtering out flat B histories.

| Experiment | A → B | Cue end lag (s) | Run lengths before change screen | Eligible | X=1 |
|---|---|---:|---|---:|---:|
| 1 | 241a → 241b | 85 | 341,82,420,135 | 799 | 233 |
| 1 | 241b → 241a | 95 | 341,82,420,135 | 809 | 220 |
| 3 | 244a → 245a | 113.8 | 208,58,29 | 240 | 48 |
| 3 | 245a → 244a | 66.2 | 205,58,28 | 242 | 48 |
| 8 | 255b → 255c | 76.8 | 471 | 382 | 95 |
| 8 | 255c → 255b | 103.2 | 468 | 362 | 158 |
| 9 | 259a → 259b | 84 | 236 | 190 | 76 |
| 9 | 259b → 259a | 96 | 236 | 187 | 83 |

## Locked comparisons

Keep both directions, all runs and the whole overnight deployment in
one block. Hold out each pair once, training from zero on the other
three with equal weight per training minute. No tuning.

* Simple uses training reversal frequency by sign of the previous change.
  Also give Simple + X by joint sign and X, falling back to sign if empty.
* Strong uses B's two counts, signed difference (latest minus earlier),
  absolute difference, sign, latest prior depth and its signed change,
  and both prior buzz flags. A contributes strokes in j−2 and j−1,
  an indicator of any stroke in j−1, depth at j−1 and its signed change
  from j−2, and both pre-cue buzz flags. Include cue end lag in seconds
  as the sub-minute clock covariate. Exclude inferred state and any
  A movement in the cue minute.
* Full adds X alone to Strong. Use logistic regression with training-fold
  population z scores (constant scale becomes one), summed negative log
  likelihood plus 0.5 times the sum of squared slopes (lambda 1), free
  intercept. Fit by BFGS. Independently reconstruct rows and solve by Newton.
  Clip probabilities to [1e−12, 1−1e−12] for natural log loss.

Report counts, conditional reversal rates and mean Brier and log losses
per direction and combined pair. Gain is baseline loss minus Full loss,
separately against Simple and Strong. Average the four pair gains equally
(primary), also pool minutes. Give two-sided paired t intervals across
four gains (df 3), exact one-sided sign tails (minimum 1/16), and delete
each held-out score in turn, averaging the other three. Show the three
largest squared errors by Full among X=1, ties in table then time order.

## Controls and decision

Rotate the whole X sequence within each run above, then apply the fixed
change screen. Use NumPy Generator(PCG64(20261221)), 499 draws, one
independent uniform nonzero right shift per run in table then time order
for each draw. Refit all four folds on each draw. For each baseline
use the linear 95th percentile and upper tail (1 + number of gains at
least observed)/500. Separately replace X with A's flag one minute
later (j+1) and the first minute starting after t (j+3, deliberately
unavailable). Refit identically on the same rows. Compare both gains
to both placebos. Controls assess timing specificity, without ruling
out shared ecology or serial dependence.

* Sufficient coverage requires at least three pairs with ten or more cues
  each, or at least twenty cues in total spanning at least three pairs.
* Supported, exploratory, requires coverage and both equal-pair Brier
  gains ≥0.005, both positive on every deletion, both above their shift
  95th percentiles with tails ≤0.05, and both strictly greater than each
  corresponding placebo gain.
* Refuted, exploratory, if coverage suffices and any of these performance
  conditions fails. This retires the specified forecast. Distinguish a
  95% upper limit ≤0 (no positive gain supported), ≤0.005 (material gain
  bounded) and a wider interval (material benefit still possible).
* Inconclusive if coverage fails or uncertainty prevents a decision
  without a decisive rule failure. Wide intervals alone cannot overturn
  an observed failure of a mandatory test. Four reused pairs cannot
  establish biological replication.
