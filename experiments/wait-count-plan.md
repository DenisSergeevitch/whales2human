# Does a caller's click count predict how long the other whale waits?

See the [pre-score corrections](#pre-score-corrections) below.

Original wording (eligibility and marginal waits were already seen): Plan commit is the first commit on
this branch. Exploratory reuse of the Dominica dialogue table.

## Question

Whale A finishes a coda. Whale B, a different local voice in the same
recording, starts the next coda. Does **how many clicks A made** predict
**how long B waits** from A's last click to its own first click, once A's
coda duration and B's own recent waits are accounted for?

Two explanations make different predictions.

- **Count carries information to the listener.** If the number of clicks
  is part of what B uses, a coda with more clicks (at the same duration)
  should shift B's next start later, beyond B's own habits.
- **Only the elapsed time matters.** A longer coda simply ends later; the
  wait measured from its end has nothing to do with the click count.
  [T-80](../theories/failed/recipient-latency.md) already found no gain
  from a fast opening on a recipient's next start, and
  [T-189](../theories/failed/identity-reply.md) found no advantage for a
  1+1+3 identity coda. Here the predictor is the count itself, with the
  coda's duration in the baseline.

## Unit, roles and time

- Source: [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV,
  SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
  Columns `REC`, `Whale`, `TsTo`, `nClicks`, `ICI1`–`ICI28`. The date of a
  tag view comes from the deployment prefix (first six characters of `REC`)
  mapped through [S19A](../SOURCES.md#s19a-retagged-deployment) `Tag`
  and `Date`; the same map is used by earlier work.
- Roles are the annotated local labels `Whale`. Role 1 is the presumed tag
  wearer, higher numbers other local voices. Roles are local to a recording
  and are not individual identities.
- A coda's click times are `TsTo` plus the cumulative stored gaps. Its
  **end** is the last click, `TsTo + sum(ICI1..ICI(n-1))`.
- **A** qualifies if `nClicks >= 3` and all `n-1` stored gaps are positive.
- **B** is the first coda in the same `REC` whose onset is strictly after
  A's end. It must have a different `Whale` label than A. The wait is
  `B.TsTo - A.end`; eligible waits lie in **[0.05 s, 10 s]**.
- **Primary sample excludes** A codas during which any other marked coda
  starts (overlap), so A's end is not a boundary produced by masking. All
  events are reported as a sensitivity sample.
- One row per event. An A coda and its B coda are one event; the same B
  coda can be the answer to only one A because B is the first start after
  A's end. No event is split across dates.

## Prediction time and predictors

The prediction is made at **A's last click**, when the count and duration
are known and B has not started.

Outcome `y = ln(wait)`.

Baseline **M0** (available at that moment):

- `ln(A duration)`;
- `ln` of B's previous eligible wait in the same `REC` (that role's own
  last reply), missing replaced by the date's median;
- `ln` of the mean of B's up to three previous waits in the same `REC`;
- `ln(B's previous coda click count)` in the same `REC`, missing replaced
  by the date's median.

Cue **M1** adds **`nClicks(A)`**, one linear term.

## Score, split and failure condition

- Ordinary least squares, **leave one date (tag view) out**: fit on the
  other dates, predict the held-out date. Each date counts equally in the
  mean squared error.
- **Gain** = (MSE M0 − MSE M1) / MSE M0 over the held-out dates.
- **Rotation control:** shuffle `nClicks(A)` among events within each date
  999 times, refit and score the same way. Report the fraction of
  rotations whose gain is at least the observed gain.
- **Prediction supported** only if the date-equal MSE falls by at least
  **1%**, the rotation tail is **p <= 0.05**, and the cue coefficient is
  positive (more clicks, longer wait) in at least **two thirds** of folds.
- **Prediction fails** if the gain is below 1%, the tail exceeds 0.05, or
  the sign is inconsistent. Any failure retires this forecast on these
  recordings; it does not rule out a listener response to count at other
  prediction times or with verified arrivals.
- Sensitivity: all 1,652 events including overlaps; dropping the largest
  tag view; using `ln(nClicks)` instead of the linear count; adding the
  log of A's opening gap.

## What would change our minds

A positive result would need the cue to survive the within-date rotation
and to hold in most dates, and would still leave a shared activity or an
annotator-driven explanation open. A negative result retires the claim
that a listener's wait after a coda carries the caller's click count
beyond duration and its own history.

## Data already examined

Eligibility counts were computed before the outcome: 1,652 events on 20
tag views, 1,281 without an overlapping marked coda. No relationship
between count and wait has been computed. All recordings have been used
in earlier work, so this is exploratory, not confirmation.

## Pre-score corrections

2026-12-22 · @IvanMihienko with Hermes Agent · [#1327](https://github.com/DenisSergeevitch/whales2human/pull/1327) · [original](https://github.com/IvanMihienko/whales2human/blob/f4f4a47e7f1a35a10bdf2b1b49514be74cc25ad8/experiments/wait-count-plan.md).
These rules supersede conflicts above **before fitting or inspecting any
count–wait relationship**. The first look included marginal wait quantiles,
eligibility by count and tag, example rows and column frequencies in both
files. Neither sample is fresh. [#45](https://github.com/DenisSergeevitch/whales2human/pull/45)
tests count *change*, [#1290](https://github.com/DenisSergeevitch/whales2human/pull/1290)
final-gap slowing. Here the cue is absolute count at given duration.

1. A tag is not a date. Keep the original all-view rows as a **conditional
   timing benchmark**, never as independent calls. Leave out one whole date
   at a time; train pooled OLS with intercept on all other dates, average
   squared log errors within date then equally across dates. Also refit
   with only the first listed view per date (most S01 rows; this selection
   uses recording volume, not scores). Dates and views, in fold order:

   | Date | Tags (omit sw) |
   | --- | --- |
   | 2014-04-16 | 106a 106b |
   | 2014-04-24 | 114b 114a |
   | 2014-04-29 | 119a 119b |
   | 2015-03-02 | 061b |
   | 2015-03-19 | 078a 078b 078c |
   | 2015-03-26 | 085a |
   | 2015-03-31 | 090a 090b |
   | 2015-04-01 | 091b 091a |
   | 2015-04-07 | 097a |
   | 2015-04-10 | 100b 100a |
   | 2016-04-24 | 115b |
   | 2016-05-12 | 133b 133a |
   | 2016-05-13 | 134a |

   Verify against S19A Tag and Date (normalize Hebrew March and May;
   reject conflicting or partial dates). Use all S01 REC excerpts only
   within their own boundaries. S19A reannotations, S06 and S07 are not
   additional evidence. No sw103a. Seven development and six already used
   later dates; no reservation. Units and wearers may recur. Also fit on
   the seven alone and apply unchanged to the later six.
2. The last click is annotated in hindsight. B is selected by a later
   onset. Neither is known at A's last click. This cannot test actual
   hearing, silence or a live response. Order within REC by onset then
   CSV line, using decimal times. Preserve the eligibility preview's
   overlap rule: another start in (A start, A end]. Ties at A start,
   earlier calls still active, and tied next starts are not screened by
   that rule. A sensitivity drops all three and any reused B after the
   first qualifying A. Multiple A can indeed share B. Count them.
3. For each B, use the most recently started B coda ending strictly
   before A started, and same-REC eligible waits ending at a B onset
   strictly before A started, ordered by B time then A line, in the
   respective clean or overlap-inclusive pool. Impute each missing log
   feature by its nonmissing **training** median, not a held-date median.
   The cue and baseline share every row. Count an increased squared error
   as a miss. Report all date scores, every omission with refitting, and
   999 within-date count shuffles (fixed histories, add-one tail, seed
   1327). Also rotate counts within REC and A role in time order with
   random offsets including zero. These are diagnostics, not calibrated
   tests under serial dependence. Retain the original three thresholds;
   fewer than three scoring dates or no estimable cue means inconclusive.
   A single-view reversal would preclude a positive interpretation.

### Fixed-time challenge

As a separate safeguard against looking ahead, preassign local role 1 as
B, never infer an individual. On the first view per date issue at 600 ms
after each other role's start. Count its marked clicks through issue,
requiring at least three. Require B's last start before A in [−10,−1.5] s,
no B click in [−0.5,+0.6] s relative to A, and no competing start from
A onset through issue inclusive. No tests on final count, end, or who
starts next. Forecast log seconds from issue to the first B onset in
(0,10] s, even if other voices intervene. Missing target = unscored,
not silence. Count reused targets; also lock out subsequent issues for
10 s after each accepted issue within REC, **including unscored issues**.

Use the same date scoring. Baseline: log span of A clicks so far,
log time since B's last start, log previous B start interval (training
median if missing), log count in B's most recent marked series through
issue, and number of starts of all roles in the ten seconds before A.
Add only current prefix count. Verify decisions by removing future marks.
Show follow-up by count, the same rotations and deletion checks. This is
a stress test, not a second chance to pass. Retrospective segmentation,
source labels, paths, pre-existing motion and continuous coverage remain
unverified. Recount keys and both errors independently from source.

Planned replay: `python3 -I experiments/wait-count/score.py "$D/S01.csv" "$D/S19A.csv" "$D/decisions.csv"` (Python 3.11+ and NumPy). Use the same
arguments with `check.py` to verify the two main comparisons. Both inputs
must match [inputs.sha256](inputs.sha256); keep details outside Git.

## Review amendment: disputed credits

2026-12-22 · [Maintainer feedback on the draft](https://github.com/DenisSergeevitch/whales2human/pull/1327#pullrequestreview-6460337982).
This amendment follows the original scores (148 issues, 109 scored;
71 scored under lockout). It is **post hoc**, before the screened rerun.
The reviewer supplied possible duplicate counts and an estimate of 92
issues, 71 scored. The fixed-time check was already secondary. Report it
as **descriptive only**, without choosing a minimum date size now.

- Before selecting the frozen first views, compare all S01 role-1 rows
  of at least three clicks on different tags of the same S19A date. Flag
  **both** rows of every equal-count pair with every corresponding gap
  within 2 ms (inclusive, no clock alignment, no best-match selection).
  Keep one- and two-click marks as before; no reliable pattern check there.
- Delete flagged rows on all views before rebuilding history, competing
  starts, features and targets. Keep the original primary tag per day.
  Report `screen` (every issue) and `screen_lock` (10 s issue lockout in
  the same REC, including issues without follow-up). Keep `fixed` and
  `lock` for comparison. Show issues, scored targets and exclusions by
  date, count lost, gained and retargeted issues, and verify both screened
  fits independently. Repeat the date/row weighting diagnostic. The filter
  itself uses whole annotations and can bridge a removed mark. It is not
  available in real time and cannot certify a wearer.
- The 1,281-transition benchmark refers to anonymous labels, not to
  tag wearers. Do not change that question or promote a challenge result.

Disclosure: after committing this amendment, before running the new code,
we read the [follow-up review](https://github.com/DenisSergeevitch/whales2human/pull/1327#pullrequestreview-6460521095)
reporting the screened totals and scores. This is a reproduction on known
outcomes, not a blind test. No observations or settings are reserved for
confirmation.
