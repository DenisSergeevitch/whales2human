# Plan: does another whale's coda bring a quiet tag wearer into calling?

Frozen before any outcome (a wearer start after a grid time) was computed
for this question. All recordings below have been analysed by earlier
PRs, including our own tests on the same table, so this test is
**exploratory**. It asks a new question of reused data. It is not a
biological replication.

## Question

A tagged whale (the wearer, the recipient) has **no annotated coda of its
own in the last 30 s** (quiet by annotation, not proven silent). Another
whale's coda (a non-wearer coda) has just finished on the wearer's tag.
**Is the quiet wearer more likely to start an annotated coda in the next
5 s than at comparable quiet moments without such a fresh coda, beyond the
general level of other whales' calling in the last minute?**

Every earlier reply test on this table that we know of (ours and others')
admits only wearers that called within the last 30 s, so it studies the
continuation of an exchange. This test admits only the complement: a
wearer that has not called in the last 30 s. It asks about **recruitment**
of a quiet animal into calling.

- Acoustic distinction: a non-wearer coda that ended at most 3 s ago
  ("fresh cue") versus no non-wearer coda ending in that interval.
- Caller: any non-wearer source on the wearer's tag (`Focal` = 0). No
  caller identity is claimed.
- Recipient: the tag wearer (`Focal` = 1 on the same tag).
- Behaviour: the start of an annotated wearer coda.
- Prediction time t: a point on a 1 s grid (below).
- Horizon: (t, t + 5 s].
- Expected direction: fresh cue → **higher** probability of a wearer
  start. The opposite direction counts as failure, not support.
- Strongest competing explanation: **ambient activity**. When the group is
  busy, other whales call often and a quiet wearer may start calling
  anyway, without any lock to a particular coda. The baseline therefore
  contains counts of non-wearer codas that ended 3–30 s and 30–60 s
  before t. A **placebo cue** of the same 3 s width but older (a non-wearer
  coda ended 10–13 s before t) is scored the same way. If recruitment is
  locked to the coda, the fresh cue must beat the placebo. If only
  activity matters, both should help about equally.
- Second rival: the wearer's own state. Quiet duration (time since its
  last annotated coda ended) is in the baseline. Dates and tags differ in
  calling rates, so scoring is leave-one-date-out and the raw contrast is
  stratified by tag view.
- What the comparison cannot exclude: a shared trigger (for example a
  group surfacing or joining) that makes both whales call within seconds
  for reasons this table cannot see. A positive result would be at most
  "consistent with" recruitment, never proof that the coda caused the
  start. A recorder hearing a coda does not show the wearer heard it.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) Assayag et al. retagged
  table, SHA-256 `17b37605…9856`: `Tag`, `REC`, `TsTo`, `nClicks`,
  `ICI1`–`ICI40`, `Focal`, `codaNUM2018`.
- [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, SHA-256
  `53dd44fb…6b45`: only the `Date` column, joined by `codaNUM2018`. A tag's
  date is the most common S01 date of its joined codas (never the S19A
  `Date` column and never a date from memory).
- Tags without a `Focal` value (sw133b) cannot name a wearer; their grid
  points are excluded with that reason.

Development dates (primary): 2014-04-16, 2014-04-24, 2014-04-29,
2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31, all tag views on them.
Later dates (2015-04-01 onward and 2016) are already spent. They are
scored once as a labelled secondary and cannot rescue a development
failure.

Data already examined: our earlier tests on the same table saw wearer
reply outcomes after non-wearer codas, all with a wearer coda in the last
30 s, so none of their cases can enter this test. Before freezing this
plan we counted **cue prevalence only** (no wearer outcomes) for quiet
windows of 20, 30 and 45 s. With 30 s the development dates have roughly
9,000 quiet grid points on 2015-03-02, a few hundred on 2015-03-31 and
fewer than 160 on each other date; about 1,150 points carry a fresh cue.
2015-03-02 will dominate. The 30 s quiet window was chosen because it is
the exact complement of the 30 s activity rule in our earlier tests, not
from these counts, and the minimum-data rule was set knowing them.

## Timing rules

- Coda start: `TsTo` (seconds on that tag's clock).
- Coda end: start + sum of its `nClicks` − 1 stored gaps. The end is
  **known** only if `nClicks` ≤ 41 and every needed gap is stored and
  positive. Otherwise the end is unknown; missing gaps are never filled
  with 0.
- A stream is one tag and one `REC`. History and outcome use only the
  stream of the grid point; nothing crosses a `REC` boundary because
  annotation coverage between files is unknown.

## Grid, eligibility and exclusions (all marks must be available at t)

For each stream with at least two rows: first = earliest start, last =
latest start. Candidate units are t = first + 30 + k for k = 0, 1, 2, …
while t < last. Each candidate is counted once, as retained or under the
first reason that applies:

1. `no focal label`: the tag has no `Focal` values.
2. `coda end unknown`: some row in the stream with start in (t − 90, t]
   has an unknown end.
3. `wearer calling or recent`: some wearer row has start ≤ t and end
   > t − 30 (this includes a wearer coda that started and is still
   running, which counts as already calling).
4. `duplicate in history`: some cross-view duplicate row (below) has start
   ≤ t and end ≥ t − 60, or is the latest finished wearer row that defines
   the quiet duration.
5. `duplicate in target`: some duplicate row starts in (t, t + 5].
6. `outcome unknown`: see below.

Checks 1–4 use only rows that have started by t, and only their ends when
those ends are ≤ t (a row that has started but not finished counts as
running). Check 5 is the maintainer-required target block and is reported
separately. Duplicate flags are row properties computed once on the whole
table and rejected regardless of window boundaries.

### Cross-view duplicates

On each date, every wearer row (`Focal` = 1) on one tag is compared with
every row on every other tag of the same date. Equal click count and
every stored inter-click gap within 2 ms flags **both** rows. We report
how many grid points the two duplicate rules remove.

## Features (rows in the stream whose end is known and ≤ t)

- `log10(q)`, q = t − end of the latest finished wearer row; if the stream
  has no earlier wearer row, q = t − first and an indicator `no wearer
  yet` = 1 (else 0).
- `n3_30`: non-wearer rows with end in (t − 30, t − 3].
- `n30_60`: non-wearer rows with end in (t − 60, t − 30].
- Baseline = these four.
- Cue model = baseline + `fresh` (1 if a non-wearer row ended in
  (t − 3, t], else 0).
- Placebo model = baseline + `old` (1 if a non-wearer row ended in
  (t − 13, t − 10], else 0).

## Outcome and coverage

- Y = 1: a wearer row starts in (t, t + 5].
- Y = 0: no wearer start there **and** some annotated row (any role) in
  the same stream starts after t + 5 (annotation continued past the
  horizon). This means "no annotated wearer start while annotation
  continued", not silence.
- Otherwise unknown: excluded from the primary score and bounded in two
  sensitivity refits (all unknown = 1; all unknown = 0).

## Model and score

- Logistic regression with ridge penalty. Features standardized with the
  training mean and population SD (SD 0 → 1). Objective
  Σ log-loss + (λ/2)·Σ w², λ = 1, intercept not penalized. Newton
  iterations until every step is below 1e-10.
- Leave one development date out over dates with retained points. Score
  for a test date: mean Brier over its retained grid points. Primary
  score G = mean over test dates of Brier(baseline) − Brier(cue), each date
  weighted equally. Placebo score Gp the same with the placebo model.
- Raw contrast: Mantel–Haenszel risk difference of Y (fresh − not fresh),
  stratified by **tag view** (one wearer on one date), with a
  date-cluster bootstrap 95% interval (2000 draws, seed 20261220). The
  date-stratified difference is also printed.
- Null: within each stream, rotate the `fresh` values circularly over that
  stream's retained points (ordered by t) by a uniform random offset in
  1 … n − 1 (streams with one point unchanged), keep all other features
  and outcomes, refit everything, 1000 times (seed 20261220).
  p = (1 + number of null G ≥ observed) / 1001.
- Dominant date: drop the development date with most retained points
  from **training and testing**, refit leave-one-date-out on the rest,
  report G and the sign of the fresh coefficient in every fold.
- Event-time description (not a score): for every annotated wearer start
  that follows ≥ 30 s without a wearer coda in its stream (same history
  rules), report the time since the latest finished non-wearer coda,
  stratified by date. Grid statements are checked against these events.
- Grid points overlap in time and are not independent trials. Dates are
  the unit of uncertainty.

## Verdict

Minimum data: at least 3 development dates each with ≥ 20 retained
points, ≥ 5 distinct non-wearer codas providing a retained fresh point
and ≥ 1 retained point with Y = 1. Otherwise **evidence gap**.

**Supported** only if all hold, in the predicted (positive) direction:
G > 0; per-date gain > 0 on a majority of scored dates; fresh coefficient
> 0 in every fold; tag-stratified MH risk difference > 0; rotation
p ≤ 0.05; dominant-date refit G > 0 with a positive fresh coefficient in
every fold; and G > Gp (fresh beats the older placebo).

**Fails** if G ≤ 0 or the tag-stratified MH risk difference ≤ 0 (this
includes an association in the opposite direction). Anything else is
**inconclusive**. A synthetic data set in which fresh cues lower the start
rate must not be classified as supported, and one in which they raise it
must be; both run in the self-test, together with tests that a row ending
after t cannot enter any feature or eligibility check and that a
duplicate-flagged row blocks a grid point.

## Independent check

A second implementation written from this plan alone, without importing
the scorer, using a different code path (pure standard library, its own
CSV parsing, interval logic and Newton solver) but the same model,
penalty scaling, loss and features. Every grid disposition must agree and
every per-date Brier score must agree to below 1e-6.

## Prior work checked

- [#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
  (T-104), [#124](https://github.com/DenisSergeevitch/whales2human/pull/124)
  (T-124) and [#138](https://github.com/DenisSergeevitch/whales2human/pull/138)
  (T-138): starts by one voice just after another's coda, compared with
  chance, over all states of the starting whale (turn-taking timing).
  None restricts to a recipient that has been quiet, none uses an
  ambient-activity baseline with an older-coda placebo, and none is a
  forecast of a quiet wearer's start. #404 audits missing wearer marks
  behind #124. Our test does not reuse their windows.
- [#258](https://github.com/DenisSergeevitch/whales2human/pull/258)
  (T-258): whether the *caller's* first coda after a silence draws a
  reply. Here the silence belongs to the *recipient*, and the cue is any
  fresh coda.
- [#255](https://github.com/DenisSergeevitch/whales2human/pull/255),
  [#267](https://github.com/DenisSergeevitch/whales2human/pull/267):
  whether continued calling silences others (the opposite outcome).
- [#386](https://github.com/DenisSergeevitch/whales2human/pull/386),
  [#388](https://github.com/DenisSergeevitch/whales2human/pull/388),
  [#403](https://github.com/DenisSergeevitch/whales2human/pull/403),
  [#380](https://github.com/DenisSergeevitch/whales2human/pull/380),
  [#189](https://github.com/DenisSergeevitch/whales2human/pull/189) and our
  unsubmitted results (voice identity, caller size, matched reply,
  identity coda, chorus overlap): all require a wearer coda in the last
  30 s and vary a property of the cue coda. This test admits none of
  those cases and asks whether a coda recruits a non-participant.
- Our unsubmitted chorus test (overlap between two other whales draws the
  wearer in) is the closest of our own. It conditioned on a recently
  active wearer and on overlap; this one conditions on a quiet wearer and
  contrasts fresh against older codas. The concrete scientific
  difference: initiation of calling versus joining an ongoing exchange.
