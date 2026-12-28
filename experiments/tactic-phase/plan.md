# Does the preceding hunting buzz add information within a local dive phase?

@eugeneasib with OpenAI Codex · exploratory retrospective prediction.
[T-3802](https://github.com/DenisSergeevitch/whales2human/pull/3802)
found 894 agreements in 1,652 typed adjacent pairs against 851.54 at
fixed dive composition. Short patches weakened that result.
[T-2660](https://github.com/DenisSergeevitch/whales2human/pull/2660)
suggests a special role for the last buzz. [Depth and search duration](https://github.com/DenisSergeevitch/whales2human/pull/3632)
motivate a depth control, on different data. Does a previous A/B label
improve held-out prediction of the next label over local movement,
timing and intensity? The rival is that both labels follow the same
phase. Published counts, related results, schemas and classifier rules
are known. No new gain or phase control scored. No known-fault entry
for S590Z when checked.

## Data and scope

Use only published [S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes)
summaries by Zaffina et al., Dominica Sperm Whale Project and Project
CETI, [release v1.0.0](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e).

- `results/dswp/buzz_events_labelled.csv` SHA-256
  `390cceb2dd5bf21c4d41544200f6036419ca21ff27c7c35ec318c9fbd7cbcc74`.
  The [classifier](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/docs/dswp_pipeline.md)
  fits ramp-up and speed jointly across the release, including later
  rows and held-out dives. Test the released categories conditionally.
  Their stability in real time is unverified.
- Check headers only in `data/ceti2024/buzz_features.csv` SHA-256
  `1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27`.
  This table lacks the released A/B field and matching start/end clocks.
  The [validation code](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/src/validation/ceti2024.py)
  labels rank extremes instead. Document shared and incompatible fields.
  No replacement labels or transfer score.

Require 3,686 rows, 34 deployments, 20 individual IDs and 243 dives
keyed by deployment and dive, each with one individual and unique
numeric buzz starts. Sort by buzz_start_s. Retain 1,198 untyped positions
as gaps. Never bridge them. Reproduce AA, AB, BA, BB = 535, 375, 383, 359
and the published expectation rounded to two decimals by weighting each
dive's probability of agreement on two draws without replacement by its
typed adjacent edge count. Stop on mismatch.

## Forecast and controls

Given that the next listed buzz starts at time s and both consecutive
events are classified, predict B at that next position. Baseline features
are log(1+x) of the following nonnegative quantities (clamp negatives to
zero, report such gaps) in seconds or counts as applicable.

- Number of earlier listed buzzes in the dive, time since the first start,
  current start minus previous end, and previous start minus its predecessor's
  end (missing for the second position).
- Number of earlier starts in [s−120,s), previous buzz duration, n_clicks
  and median_click_rate_hz.

Also use the previous buzz's avg_depth_m and pre_buzz_vertical_velocity_m_s
and the target's pre_buzz_vertical_velocity_m_s, all untransformed.
No target duration, future pause, dive maximum, end flag or label-derived
motion. Augment only with previous B. For each feature impute missing or
nonfinite values to its training mean, add a binary missing indicator,
standardize values by population SD of finite training entries and leave
binary fields unscaled. Set empty or constant standardized columns to
zero. Fit both logistic models minimizing summed negative log likelihood
plus half the sum of squared slopes, intercept unpenalized, gradient
maximum <1e−6. Leave all dives of one individual out at once, no identity
predictor. Average baseline minus augmented natural log loss within
individual then equally across supported individuals.

Within each dive make consecutive six-position blocks from its first row,
including gaps. Keep untyped positions and first and last dive labels
fixed. Within each block permute other typed labels only among matching
vertical_direction_before categories (missing its own category). Report
the exact expected agreement count under these local allocations using
without-replacement probabilities within a cell and marginal products
between cells. Count movable cells and positions. Rebuild both predictors
and responses from shuffled labels, preserving rows and masks, and refit
all folds on each of 199 draws. NumPy PCG64 seed 187, sorted string dive
keys, cells in first-position order, shuffle mixed cells only. Require
each draw to preserve all cell counts and each dive's ambiguous positions.

## Decision

Predict positive equal-individual gain, positive after deleting each
individual from the held-out scores, and positive for a strict majority
of individuals. Also require (1 + number of shuffled gains at least as
large)/200 ≤0.05. Fail on any miss. Abstain if fewer than ten individuals
support scores or fewer than two contain movable cells. Report a separate
refit excluding final targets and a check replacing the extra feature with
zero (must match baseline to 1e−9). These controls cannot identify prey,
memory, success, communication or an independent replication. All dates
are reused or unknown and no identity crosswalk is sought.
