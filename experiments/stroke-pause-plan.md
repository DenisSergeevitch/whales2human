# Plan: does another whale's coda delay the listener's next tail stroke?

Frozen before any outcome (a stroke after a prediction moment) was
computed. All recordings below have been analysed by earlier PRs for
other questions, so this test is **exploratory**: a new outcome on reused
data, not a biological replication.

## Question

A tagged whale (the wearer, the listener) is swimming at depth with a
steady fluke-stroke rhythm. A coda from another whale (a non-wearer) ends
on the wearer's own tag. **Is the wearer's next stroke more often delayed
by more than half a stroke cycle beyond what its own ongoing rhythm
predicts, than at moments with no annotated coda, given its depth, depth
rate, posture, rhythm and recent annotated calling?**

- Acoustic distinction: a coda by a non-wearer (`Focal` = 0) has just
  ended at the wearer's tag, versus no annotated coda ended in the last
  10 s and none in progress.
- Caller: the non-wearer source of the cue coda on that tag.
- Recipient: the tag wearer (the animal carrying the S06 sensors).
- Behaviour: the timing of the wearer's next fluke stroke, read as the
  next upward zero crossing of band-passed body pitch.
- Prediction time t0: the end of the cue coda, `TsTo + sum(ICI1..ICI(n-1))`
  on the tag clock. For controls, a fixed 10 s grid on the same clock.
- Horizon: from t0 to F + 0.5 P (at most 1.5 P ≤ 15 s), where F is the
  rhythm forecast of the next stroke and P the recent stroke period.
- Expected direction: a coda raises the probability of a delayed stroke
  (a brief pause in locomotion while listening). Fewer delays after codas
  than at control moments counts as failure, not support.
- Why this is not a variant of earlier tests: #171 and #106 counted
  strokes over 30 s after calls, mostly in near-surface listeners; our
  sudden-movement test (#286) asked about an abrupt
  acceleration spike (a startle) within 2 s. A brief stroke pause can
  leave a 30 s stroke count unchanged and produces no jerk spike. It is a
  suppression of an ongoing motor rhythm, measured against the listener's
  own rhythm, in actively swimming listeners at depth. The scientific
  question is whether the listener's locomotion registers the coda at all
  on the scale of one stroke.
- Strongest competing explanation: dive phase. Codas cluster in parts of
  a dive (for example early descent) where whales also switch from
  stroking to gliding. The baseline therefore contains depth, depth rate,
  mean pitch, stroke period, regularity, amplitude and phase at t0, and
  scoring is leave-one-date-out. Second rival: shared social activity
  (many codas, more manoeuvring). The baseline contains the number of
  annotated codas (any role) that ended in the last 30 s. A pre-coda
  placebo (below) checks whether delays were already elevated before the
  coda started.
- What the comparison cannot exclude: unannotated codas at control
  moments (controls are "no annotated coda", not silence), sounds other
  than codas (echolocation by others) that co-occur with codas, and clock
  misalignment between sound and sensor time. A misalignment of a few
  seconds would blur a real effect toward zero.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) Assayag et al. retagged
  table, SHA-256 `17b37605…9856`: `Tag`, `REC`, `TsTo`, `nClicks`,
  `ICI1`–`ICI40`, `Focal`, `codaNUM2018`. TsTo is read as tag-file
  seconds (sample zero is time zero), as in earlier sensor studies; for
  `sw133a` the S19A clock is the one that matched the sensors in the
  earlier clock check.
- [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, SHA-256
  `53dd44fb…6b45`: only the `Date` column, joined by `codaNUM2018`. A tag's
  date is the most common S01 date of its joined codas.
- [S06](../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 `prh` files:
  `p` (depth, m), `pitch` (rad) and `fs` (10 Hz; 12.5 Hz for the `prh13`
  files), hashes pinned in the repository manifests.
- Excluded tags with reasons: `sw133b` (no `Focal` value, no wearer),
  `sw103a` (sensor file not in our input set), `sw114a` (no non-wearer
  coda).

Development dates (primary): 2014-04-16, 2014-04-24, 2014-04-29,
2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31. Later dates (2015-04-01
onward, 2016) are already spent. They are scored once as a labelled
secondary and cannot rescue a development failure.

Data already examined (no outcomes): Welch spectra of band-passed pitch
on four tags (stroke peak about 0.13–0.19 Hz below 100 m, wave motion
about 0.7–0.8 Hz near the surface), wearer depth at non-wearer coda
starts per tag, and per-tag counts of coda ends meeting a preliminary
version of the rhythm criteria below (all features at or before t0).
About 300 development and 140 later coda ends met it before spacing,
duplicate and wearer-calling screens; `sw061b` (2015-03-02) supplies
about half of the development cases.

## Stroke signal (causal)

- Pitch with non-finite samples set to 0 is filtered with a causal
  second-order Butterworth band-pass, 0.10–0.35 Hz (`scipy.signal.butter`
  then `lfilter`, forward only, from the first sample of the file). The
  filtered value at sample i uses samples ≤ i only.
- A stroke mark is an upward zero crossing: sample i with y[i−1] < 0 ≤
  y[i]; its time is i / fs.
- At a moment t, k = floor(t · fs) computed exactly (fractions of the
  stored decimal strings), never rounded. Every feature uses samples ≤ k.

## Eligibility at t (only information available at t)

1. Sensor: k ≥ 30 fs and all of p and pitch finite in samples
   (k − 30 fs, k]; otherwise `sensor gap`.
2. Depth p[k] ≥ 20 m; otherwise `shallow`.
3. History marks: stroke marks with time in (t − 30, t]. At least four
   (three intervals); otherwise `no rhythm`.
4. P = median interval, CV = population SD / mean of the intervals.
   Require 3 ≤ P ≤ 10 s and CV ≤ 0.25; otherwise `irregular rhythm`.
5. Amplitude: RMS of y over samples (k − 30 fs, k] ≥ 1° (in radians);
   otherwise `weak rhythm`.
6. Last mark c ≥ t − 1.5 P; otherwise `rhythm already interrupted`
   (the analogue of "already calling").
7. No wearer coda in progress at t (started at or before t and not
   finished by t), and for cues no wearer coda started in [cue start, t0];
   otherwise `wearer calling`.
8. Any coda (any role) with more than 40 clicks that started in
   (t − 30, t]: its end is unknown, abstain `coda end unknown`. A cue
   with more than 40 clicks abstains with the same reason.
9. Cross-view duplicates (below): a flagged row that ended in (t − 30, t]
   or is in progress at t, or is the cue itself → `duplicate in history`.
   A flagged row starting in (t, t + 15] → `duplicate in target`
   (maintainer rule; the only check that looks past t, reported
   separately).

Cues additionally: a non-wearer coda end; retained only if no earlier
retained cue on the tag ended within the previous 10 s (greedy in time
order, past only), otherwise `spacing`. Controls additionally: grid time
t = 10 j s on the tag clock, no annotated coda (any role) in progress at
t and none ended in (t − 10, t]; otherwise `coda nearby`. Controls are
labelled "no annotated coda", never "silent". Every candidate cue and
every grid moment is counted as retained or excluded with its first
failing reason, with a reconciled total per tag.

### Cross-view duplicates

On each date, every wearer row (`Focal` = 1) on one tag is compared with
every row on every other tag of the same date. Equal click count and
every inter-click gap within 2 ms (exact decimal arithmetic) flags both
rows. Flagged rows never enter a case. We report how many cue and control
cases this removes.

## Outcome

- F = c + m P with the smallest integer m ≥ 1 such that F > t.
- Y = 1 (delayed stroke) if no stroke mark at a sample index > k with
  time ≤ F + 0.5 P; Y = 0 otherwise (including early strokes).
- The outcome must have finite samples through F + 0.5 P; otherwise
  `sensor gap in outcome` (reported). No other outcome is unknown, since
  the sensor record is continuous.
- Secondary (descriptive): R = (first mark after k − F) / P, capped at
  [−0.5, 2]; no mark within F + 2P → 2.

## Model and score

- Baseline features: p[k]; depth rate (p[k] − p[k − 10 fs]) / 10; mean
  pitch over (k − 10 fs, k] (degrees); log P; CV; amplitude (degrees);
  phase (t − c) / P; number of annotated codas (any role, excluding the
  cue) ending in (t − 30, t].
- Cue model: baseline plus cue indicator (1 cue, 0 control).
- Logistic regression with ridge penalty: features standardized with the
  training mean and population SD; objective Σ log-loss + (λ/2)·Σ w²,
  λ = 1, intercept not penalized; Newton iterations to max |Δw| < 1e-10.
- Leave one development date out (dates with ≥ 1 cue scored). Score =
  mean over test dates of Brier(baseline) − Brier(cue model) on all
  held-out rows, each date weighted equally. Also printed: the held-out
  cue rows' mean of Y − p(baseline) per date (excess delays).
- Raw contrast: Mantel–Haenszel risk difference (cue − control) of Y,
  stratified by tag, with a date-cluster bootstrap 95% interval (2000
  draws, seed 20261221). Date-stratified rates are also printed.
- Null: permute the cue indicator among the rows of each tag, refit the
  leave-one-date-out score, 1000 times (seed 20261221); p = share with
  gain ≥ observed.
- Dominant date: drop the date with the most cues from training and
  testing, refit, report gain and the sign of the cue coefficient in
  every fold.
- Secondary, not part of the verdict: (a) the pre-coda placebo: the same
  eligibility and outcome at t_p = cue start − 1.5 P − 0.1 s (P measured
  at t_p), so its outcome window closes before the coda starts; report
  the paired delay rate at t0 versus t_p; (b) the later dates scored with
  a model trained on all development dates; (c) controls restricted to
  each REC's annotated span (first start to last end of that REC's rows;
  this uses later marks and is a coverage sensitivity only); (d) share of
  cases with a wearer coda starting before F + 0.5 P.

## Verdict

Minimum data: at least 3 development dates each with ≥ 5 retained cues.
Otherwise **evidence gap**.

**Supported** only if all hold, in the predicted direction: mean gain > 0;
gain > 0 on a majority of scored dates; cue coefficient > 0 in every
fold; tag-stratified MH risk difference > 0; permutation p ≤ 0.05;
dominant-date refit gain > 0 with a positive cue coefficient in every
fold.

**Fails** if mean gain ≤ 0 or the tag-stratified MH risk difference ≤ 0
(including an association in the opposite direction). Anything else is
**inconclusive**. A synthetic data set in which cues lower the delay rate
must not be classified as supported, and one in which cues raise it must
be.

## Self-tests

- Overwriting every sensor sample after k (depth and pitch) and adding a
  fake coda after t must leave every feature and every eligibility
  decision unchanged, for cues and controls (selection path included).
- A duplicate-flagged cue is rejected regardless of window boundaries.
- Floor indexing: t = (k + 0.999)/fs maps to k, never k + 1.
- Synthetic forward and reverse case tables give supported and not
  supported respectively.

## Independent check

A second implementation written from this plan, without importing the
scorer: its own CSV parsing, its own direct difference-equation filter
loop (same Butterworth coefficients), its own crossing search, its own
Newton solver in plain Python, same model, penalty scaling, loss and
features. Every case label must agree and every score must agree to
below 1e-6.

## Prior work checked

- #171 and #106 (stroking after other whales' calls): outcome is the
  number of strokes over 30 s, mainly in near-surface listeners. Here the
  outcome is the timing of the very next stroke relative to the listener's
  own ongoing rhythm, in listeners already stroking at ≥ 20 m.
- #76 (fluke onset in resting listeners) and #170 (stroke restart after a
  buzz, Norway): onset from rest, not interruption of a running rhythm.
- #96 (pitch power at 0.2–0.4 Hz after a fast opening) and #41
  (steadiness of vertical speed): cue is opening tempo and the outcome is
  a band-power or variability summary, not the next stroke time.
- #354, #367, #228, #194, #148, #414: stroke outcomes after feeding
  buzzes on Norwegian and Gulf tags, not codas.
- #286 (our own sudden-movement test, local run 1926): an abrupt
  acceleration spike within 2 s, not a stroke pause; a pause need not
  create a jerk.
- Our other unsubmitted results (1522–2328) use reply timing, coda type,
  pace, vowel, size, depth change and distance outcomes; none uses
  stroke timing.
