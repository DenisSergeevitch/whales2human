# Plan: do other whales' codas at the surface predict how deep the listener dives next?

Frozen before the scorer was written or any model was fitted. This test is
**exploratory**. All recordings have been analysed by earlier PRs for other
questions, and during a feasibility probe (described under "Data already
examined") I printed, for every dive of every tag, its maximum depth beside
the number of annotated codas in the preceding surface interval. No model,
residual or comparison was computed before this plan was committed.

## Question

A tagged sperm whale (the wearer, here the listener) is at or near the
surface between foraging dives. Other whales' codas (`Focal` = 0) are
annotated on its own tag. **When the wearer next descends past 100 m, does
the number of other whales' codas that finished during the current surface
interval predict a deeper dive than its own previous dive, its surface time,
its descent speed and its own calling predict?**

- Acoustic distinction: the count `n_other` of annotated non-wearer codas on
  the wearer's tag whose end (`TsTo + ICI1 + … + ICI(n-1)`) lies in the
  current surface interval and at or before t0. The cue is
  `log(1 + n_other)`. Codas still running at t0 are not counted.
- Caller: any non-wearer voice on that tag (role numbers are local; no
  identity is claimed).
- Recipient: the tag wearer, whose S06 depth sensor gives the outcome.
- Behaviour: the maximum depth of the dive that the wearer is starting.
- Prediction time t0: the first pressure sample at or below 100 m in a
  descent that started from shallower than 10 m (`t0 = i / fs`, `i` an
  integer sample index). Knowing at t0 that the dive reaches 100 m is part
  of the conditioning, not look-ahead.
- Horizon: from t0 to the first later sample shallower than 10 m (dive end).
- Unit: one dive. Group: recording date (taken from the S01 `Date` column of
  each tag's codas). Tags of one date stay in the same fold.
- Expected direction: **deeper**. If codas at the surface coordinate a group
  foraging departure, hearing more of them should go with the listener
  committing to a deeper foraging layer than its own recent routine. An
  association in the opposite direction (shallower dives after more codas)
  counts against the hypothesis, not as support.
- Strongest competing explanation: behavioural state. Long social surface
  periods (rest, socialising, tagging disturbance) carry most annotated
  codas, and the dive after such a period could differ for reasons
  unrelated to hearing anyone (oxygen loading, time of day, prey layer).
  The baseline therefore contains the surface-interval duration and the
  wearer's own coda count in the same interval. A second rival is the
  wearer's routine: whales repeat their foraging depth, so the baseline
  contains the previous dive's maximum depth and duration. Date-level
  differences are handled by leave-one-date-out scoring.
- What the comparison cannot exclude: missing annotation. A surface
  interval with no annotated non-wearer coda is labelled **"no annotated
  non-wearer coda"**, not silence; the annotation may simply not cover it.
  Missing marks dilute the cue; they cannot be read as a negative cue.
  The analysis also cannot show that the wearer heard any coda, or why it
  dived where it did.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise
  and Diamant (2026), retagged DSWP table, SHA-256 `17b37605…9856`:
  `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `codaNUM2018`.
  `TsTo` is read as seconds on the tag-file clock, as in earlier S06 studies.
- [S01](../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024),
  `DominicaCodas.csv`, only the `Date` column joined by `codaNUM2018`. A
  tag's date is the most common joined date of its codas.
- [S06](../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024),
  Mendeley v2, `prh` files: `p` (depth, m) and `fs`.
- Hashes are listed in `experiments/dive-depth.sha256`; the scorer refuses
  other bytes.

## Data already examined

The feasibility probe used a 100 m / 10 m dive rule close to the one below.
It printed, per tag, every dive's start time, maximum depth, surface time
and the counts of non-wearer and wearer codas in the preceding surface
interval. From it I know that annotated codas sit almost entirely in a few
long surface intervals, that `sw061b` has several coda-rich intervals and
that some dives on 2015-03-02 were shallow (under 200 m). I did not fit or
compare anything. The direction (deeper) was set from the coordination
hypothesis above, not from the listing. Because the listing covered every
date, there is no unseen test set in this collection.

## Eligibility (counted with a reason for every candidate dive)

Candidates are all descents past 100 m on tags with a sensor file. In order:

1. `tag without wearer label`: the tag has no `Focal` labels (all its dives).
2. `no sensor file`: no S06 file for the tag.
3. `starts at record start`: the descent began in the first sample with no
   shallower than 10 m sample before t0.
4. `sensor glitch`: a non-finite depth sample, or a change of more than
   10 m between consecutive samples, anywhere from the start of the
   previous dive to the end of this dive; or a maximum deeper than 2,000 m.
5. `dive incomplete`: the record ends before the wearer returns above 10 m.
6. `no previous dive`: no earlier complete dive past 100 m on the tag, or
   the previous dive itself starts at the record start or is incomplete.
7. `coda end unknown`: a row with more than 40 clicks or a non-positive
   stored ICI started inside the surface interval before t0, so its end and
   whether it finished cannot be known. Missing ICIs are never filled.
8. `duplicate in history`: a cross-view duplicate-flagged row (below)
   started or ended inside the surface interval at or before t0.
9. `duplicate in target`: a flagged row lies between t0 and the dive end.
   This is the only selection step that looks past t0; it is required by
   the maintainer's duplicate rule. Its count is reported separately and a
   sensitivity analysis drops it.
10. `retained`.

The reconciled total (retained + every excluded reason = candidates) is
printed by the scorer.

Cross-view duplicates: a wearer (`Focal` = 1) row is flagged together with
any row on another tag of the same date with the same click count and every
stored gap within 2 ms (exact decimal arithmetic). Flagged rows are rejected
regardless of window boundaries.

## Features at t0 (samples at or before index i only)

- `prev_max`: maximum depth of the previous complete dive (m).
- `prev_dur`: its duration from its 100 m crossing to its end (min).
- `surf_min`: minutes from the previous dive's end to t0.
- `descent`: `(p[i] − p[i − 30·fs]) / 30` (m/s), floor indexes.
- `own`: `log(1 + n_wearer)`, wearer codas ended in the surface interval.
- cue: `log(1 + n_other)`.

## Model, score and split

Ridge linear regression of the maximum depth on the standardized features
(training-fold means and standard deviations), unpenalized intercept,
penalty `λ = 1.0` times the sum of squared standardized coefficients,
objective `Σ (y − Xw)² + λ Σ w_j²`, solved in closed form. Baseline = the
five baseline features; full = baseline + cue.

- Primary split: leave one development date out over the seven development
  dates (2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19,
  2015-03-26, 2015-03-31). The later dates are spent and are scored once as
  a labelled secondary transfer (train on all development dates, test on
  later dates).
- Score: pooled held-out mean squared error gain = MSE(baseline) − MSE(full)
  in m²; positive means the cue helped.

## Verdict gates (predicted direction: deeper)

- G1: pooled LODO gain > 0.
- G2: the cue coefficient (standardized) is positive in at least 5 of the 7
  folds, and the mean held-out baseline residual (actual − baseline
  prediction) on dives with `n_other ≥ 1` is positive (deeper than
  expected).
- G3: drop the development date with the most cue dives from **training and
  testing**, refit LODO on the remaining dates: gain > 0.
- G4: gain > 0 on at least half of the test dates that contain a cue dive.

**Supported** if G1–G4 all pass. **Refuted** if G1 fails and the mean
cue-dive baseline residual is ≤ 0 or the cue coefficient is negative in
most folds. Otherwise **inconclusive**. A synthetic test where codas make
dives shallower must not return "supported".

## Uncertainty, rivals and checks (reported; not verdict gates)

- Date-cluster bootstrap (2,000 draws, seed 20261221) of the mean baseline
  residual on cue dives minus non-cue dives.
- Breakdown by date and by tag: cue dives, gain, mean residuals.
- Placebo in time: the count of non-wearer codas annotated in the surface
  interval **after** the dive (which cannot have been heard before it)
  replaces the cue in the same model. A placebo that predicts as well is
  consistent with a state explanation; neither result identifies a cause.
- Coverage sensitivity: restrict to dives whose surface interval contains
  at least one annotated coda of any role (annotated stretches only).
- Sensitivity without the target-window duplicate block.
- Binary cue (`n_other ≥ 1`) instead of the log count.
- Counts of the cross-view duplicate rule: rows flagged and cases removed.

## Self-tests (`--test`)

- A depth sample after t0 cannot change any feature (perturb samples after
  index i and recompute).
- A coda ending after t0, and one still running at t0, do not enter the cue.
- A flagged row anywhere in the surface interval blocks the case even if it
  is not counted in the cue; an unknown-end row blocks it.
- The selection path on a synthetic tag reproduces the expected reasons.
- Synthetic data with a planted deeper effect returns supported; a planted
  shallower effect does not.

## Independent check

A second program written from this plan without importing the scorer
rebuilds the cohort, the features and the same ridge model with the same
objective (own CSV reader, own dive finder, own linear solver) and must
match every case and both MSEs to within 1e-6.

## Prior work checked

- #378 (vezmenov): a slow click and a five-minute depth forecast of a second
  male on Norwegian/Azores-type tags, one 2005 date. Different cue (click
  tempo), different outcome horizon (depth at +5 min, not the next dive's
  maximum) and different collection.
- #331, #326, #239 (buzz depth or deeper endpoints): cues are feeding
  buzzes or depth endpoints within 60–300 s, not codas at the surface and
  not the whole next dive.
- #155, #128, #94, #172, #75 (T01 departures): whether calls precede or
  predict leaving the surface. Here departure is given and the outcome is
  how deep the dive goes.
- #373 (another whale's dive rhythm and the next dive) uses another tagged
  whale's dive timing, not codas.
- Our own local results (auto-20261220-2023: fast opening and the other tag
  staying down; auto-20261221-0017: stroke pause; auto-20261220-2107: rise
  at depth) use seconds-to-minutes movement outcomes after single codas.
  None uses the depth of a whole dive or a surface-interval coda count. This
  is a new outcome, not a mirror, re-threshold or same-cue/same-outcome
  variant.
