# Does the first whale's preceding sequence predict the second whale's next coda on held-out dates?

@kotinder. Reanalysis of [S19A](../SOURCES.md#s19a-retagged-deployment) and the
public notebook for Assayag et al. (2026). I read the article abstract and the
notebook at the pinned repository commit before this plan. The article reports
that the structure of the next coda produced by the second whale is predictable
from up to ten preceding codas of the first whale, including duration, first
and second inter-click interval and the inter-coda delay. The public notebook
evaluates those predictions with shuffled row-level splits.

I inspected the table structure, pair counts and sequence availability, and the
notebook's vector construction and split code. I saw the notebook's printed
scores. I have not computed any association between a predictor and a target.
This is a pre-specified replication and generalization test on already published
data, not a new encounter or an unseen sample.

## Question and prediction time

At the end of one focal whale's coda, does adding that whale's preceding coda
sequence to a model that already knows the recipient's own prior codas and the
current focal coda improve prediction of the recipient's next annotated coda?
The primary target is the reciprocal whale's next **first inter-click interval
(ICI1)**. Time becomes available at the end of the current focal coda. Only
completed codas available by then enter the predictors.

The clear directional prediction is lower held-out error with the preceding
sequence. The strongest rivals are a shared bout/date tempo, the current focal
coda alone, the recipient's own recent rhythm, and the published caller
assignment. The primary comparison must remove the first three; the last is a
limitation of the source table, not something these annotations can settle.

## Material and definition of an exchange

Use the authors' [retagged table](../SOURCES.md#s19a-retagged-deployment)
`dswp-2014-2016-retagged-maor-2025.csv` (SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) in its
original row order. A forward exchange is a focal row (`Focal == 1`) whose
published `pair_category` is `overlap_pair` or `non_overlap_pair`; the paired
non-focal row is its target. I will verify that every pair points to the next
row and that the published `past_codas` lists match the seven-second
same-focal chain reconstructed from the timestamps.

- **Primary sample:** `non_overlap_pair` only, so the recipient's target coda
  starts after the focal coda ends. Both current focal and target non-focal
  codas have at least three clicks, with finite positive duration, ICI1 and
  ICI2. One row is one exchange.
- **Secondary sample:** both forward categories, including overlapping targets.
  Here the prediction time can fall after the recipient started. Report it as a
  sensitivity, not a prospective test.
- **Dates:** take the year from the source `Date` and the day of year from the
  numeric part of `Tag` (`sw061b` is day 61). Check every row against the
  English date strings where present. Keep all views of one date in the same
  split. Dates are the unit for equal weighting and paired inference.
- **Exclusions:** report every missing or non-positive current/target feature,
  an invalid pair index, and every date/tag count. Missing annotation is not
  silence.

## Predictors and models

All values are in seconds or counts as stored in S19A. "Past focal" means the
most recent up to nine earlier focal codas in the published `past_codas` list,
oldest lag last. The public notebook's longest vector uses at most ten focal
predictor codas including the current coda; this is the same limit. The current
focal coda's `CI` is its gap to its *next* focal coda, which may not have
happened at prediction time, so it is excluded. Past codas' `CI` values are
known and are included. I will construct the focal gap from timestamps and
compare it with the published `CI`.

**M0:** training-date mean of the target.

**M1 — own behaviour and current call:**

- current focal coda: duration, number of clicks, ICI1, ICI2;
- gap from the focal whale's previous coda end to this coda's start, and the
  number of focal codas in its published past chain;
- recipient: its most recent up to nine completed codas before the prediction
  time in a seven-second same-whale chain, with duration, ICI1 and ICI2 at each
  lag; count of codas in that chain; its last completed pause between its own
  codas; its previous forward response delay; number of its codas starting in
  the ten seconds before the prediction time;
- focal activity: number of focal codas starting in those ten seconds.

**M2 — add the preceding focal sequence:** the same M1 features plus duration,
ICI1, ICI2 and gap-to-next-focal-coda at lags 1 through 9 of the preceding focal
codas.

**M2-future placebo:** replace those nine past-focal lags with the corresponding
features of the first nine focal codas that start after the target non-focal
coda starts. These are unavailable at prediction time. If the past sequence
helps only as much as the future sequence, the gain is not specific to a
preceding signal.

Missing lag values are filled with the training-date mean. Features are
standardised with the training mean and standard deviation, then fitted by
ridge regression with a fixed penalty of 1.0 and an unpenalised intercept. No
outcome-based feature selection. Columns with no training variation are
dropped. The same pipeline is used for M1, M2 and M2-future on the same rows.

## Splits, score and failure condition

- **Primary split:** leave one recording date out. Fit on all exchanges from
  the other dates and predict the held-out date. Report mean absolute error
  (MAE) for each model, averaged equally over dates; also report mean squared
  error and pooled MAE. The primary statistic is the date-equal paired
  difference in MAE, `M2 - M1`.
- **Uncertainty:** exact two-sided paired sign-flip test over the 14 date-level
  differences, plus a date bootstrap 95% interval for the mean difference. Show
  each date's counts and errors and the range after omitting each date in turn.
- **Fixed date split sensitivity:** fit on the seven development dates and
  evaluate on the other seven dates, as in the launch rules. Report its
  date-equal MAE difference without treating it as an independent holdout.
- **Duplicate-view sensitivity:** keep only the tag with the most primary
  exchanges on each date, then repeat the date-held-out comparison.
- **Shuffled-split diagnostic:** optionally repeat the same model with five
  shuffled row-level folds, matching the public notebook's evaluation style.
  This is a diagnostic, not the primary test.
- **Secondary targets:** duration, ICI2 and the response delay (`CB`) on the
  same primary sample, then the same four targets on all forward pairs. Report
  these as secondary evidence with their nominal uncertainty.

The stronger sequence claim fails if adding the preceding focal codas does not
reduce held-out MAE, if the reduction is not present on at least 9 of 14 dates,
or if its exact two-sided sign-flip test is not below 0.05. It also fails to
show specificity if the future-sequence placebo produces the same gain. A
positive claim would need all three conditions and the same direction in the
fixed date split. Any failure/negative result is the result to report; no
threshold will be chosen after seeing the outcomes.

## Reproducibility and limitations

A single readable script will read only the external S19A CSV, check its hash,
build the exchanges and features, and print the split-level results. Exact
commands and expected counts will be added to the experiment index. A separate
implementation will recompute the exchange counts, the feature matrix and the
ridge predictions by a different path; mismatches will be reported and
reconciled before conclusions. The analysis uses the source's focal and
recipient labels without independent caller separation; it cannot establish
hearing, intent, causation or the meaning of a coda, and annotated silence is
not evidence of silence. Other analyses have used these dates, so this tests
generalization within one public table, not biological replication.

The script will be `experiments/sequence_heldout.py`; inputs stay outside the
repository:

```sh
D="$HOME/whales2human-inputs"
python -I experiments/sequence_heldout.py "$D/Assayag/roles.csv"
```

## What I already examined

The S19A schema and counts, including 3,933 rows, 23 tags, 14 dates, 752
forward pairs (412 non-overlapping), the distribution of available past codas,
the published pair indices, and the public notebook's vector code (including
its shuffled splits and its inclusion of reverse pairs). I also read the
article abstract and the notebook's printed test scores. I did not calculate
the held-out prediction errors or any target-predictor association before this
plan.
