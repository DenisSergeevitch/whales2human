# Can checking 32 voices protect a return forecast?

27 December 2026 · @astandrik with OpenAI Codex · Exploratory design audit

The [three-second example in #3814](https://github.com/astandrik/whales2human/blob/b291e158efa9f2a76d6a4566e680069e3cda21e7/theories/failed/return-horizon.md)
uses the same [Dominica dates](../../tools/encounter-register.md). Checking
the calls that mattered originally could miss an error that creates new
forecasts. A source assignment made independently on the full stream,
including clips without forecasts, would distinguish these explanations.

**History.** All outcomes have been seen. Before the local study we expected
32 well chosen checks to be enough against two errors. This failed. We
already found a minimum of 50 for the last-mark rule and 51 for both
coverage rules, a counterexample in sw143a clip 1 and a price of 49 at
5% risk, or 80 with two sampling constraints. We also tried insertions.
This first public commit records those decisions before an independent
rebuild. The extra stress with three errors below is new. Nothing is held
out. No changes to the four-group result in #3814.

## Question and failure rule

Keep the original advantage of Activity over Self at least 0.005 in
**each** May day under **each** of two end rules. Use the mean squared
probability error of Self minus that of Activity, pooling covered windows
within a day. An empty day or a gain strictly below the margin fails.
Also report each end rule separately. The two models, 0.005 margin and
post-score horizon come from the [return plan](https://github.com/astandrik/whales2human/blob/b291e158efa9f2a76d6a4566e680069e3cda21e7/experiments/return-horizon/plan.md).
Challenger explanations include shared activity, uncertain credit and
selection by the recording or annotation boundary.

Let W mean the wearer **label** and C all other labels pooled. Reverse
any zero, one or two original W/C roles across the two days **in total**.
Times stay fixed. Include implausible assignments too, including
overlapping W calls. Rebuild the full stream and outcomes for each
assignment. Keep training fixed. Count sets of edits, never orders or
probability-weighted scenarios. Report what changes when a clip that
had no decisions first contributes. Check the loss of each contributing
clip separately and check dropping 2 March 2015 from training.

## What can a reviewer guarantee?

The assignment is fixed before the draw. Each check reveals one
distinct original role exactly. Always certify on full agreement, stop
without certifying at a discrepancy. Unresolved sound must lead to
abstention in practice. No retries. Minimize, over random lists with a
hard cap on checks, the largest probability of certifying any *failing*
assignment. Probability refers only to the choice of list. The same
bound must cover adaptive questioning on the all-agreement path.

1. Recheck the earlier 32-check expectation even with unrestricted selection.
   Find the least cap at zero and at 5% risk. Compute the whole curve up
   to the zero-risk cap for both end rules together, without insertions.
2. Repeat those three comparisons requiring the ten original singleton
   targets under the last-mark rule, equal counts in the four
   day × original role groups, and both constraints. Retain the ten
   targets when specified, not any particular 22 controls. Separately
   evaluate the [triage design](https://github.com/astandrik/whales2human/blob/b291e158efa9f2a76d6a4566e680069e3cda21e7/experiments/return-horizon/listen.py)
   as if used to certify. Fill each group to eight by uniform sampling
   without replacement from the rest of that group, independently.
3. For each failing singleton or pair require the list to hit it with
   probability at least one minus the risk. Bound costs by disjoint
   blocks or weighted failures. Exhibit matching lists and verify every
   miss probability with integer or rational arithmetic. Report an
   interval if the two witnesses disagree. Check small artificial cases
   and damage a certificate to ensure the checker rejects it.
4. **Outside the two-error contract.** Try to defeat *every* minimum
   zero-risk list with a third error. Seek three unqueried changes in
   three distinct clips of one day outside all vertices of a tight
   packing. For each end rule sum the worst single-edit changes in
   threshold margin per clip, taking the three smallest. If unsuccessful,
   try the displayed cover alone and state the narrower scope. Failure to
   find such a triple does not make a list safe against three edits.

## Reconstruct the observations

Use these [35 files](inputs.sha256), one view per training day from
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) and the
17 paired workbooks and recordings in the [May comparison](../../SOURCES.md#s04-may-recordings).
All are spent. The [recording rules](../README.md#which-recordings-count)
and [data exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062)
provide no new sample for this audit.

| Use | Calendar dates | S19A tag or S04 clip suffixes |
|---|---|---|
| Train | 16, 24, 29 April 2014 | sw106a, sw114b, sw119a |
| Train | 2, 19, 26, 31 March and 1, 7, 10 April 2015 | sw061b, sw078a, sw085a, sw090a, sw091b, sw097a, sw100b |
| Train | 12, 24 April and 13 May 2016 | sw103a, sw115b, sw134a |
| Score | 20 May 2018 | sw140a 2, 3, 15, 16 and sw140b 11, 12, 13, 14, 25 |
| Score | 23 May 2018 | sw143a 1–7 and 9 |

Group by tag and REC in training, by file in May. No stitching.
Both May days use the same pooled fit. They may share an encounter.
The [fault list](../../tools/known-faults.md) matters. Use the tag
list regardless of the date field. Do not use sw133b, sheets without
roles, overlapping launch views sw140b 19, 21, 26 or uncertain
sw140b 27 and sw143a 8 for scoring. Retain repeated individuals across
training dates, including ID 5151 on sw078a and sw085a. Keep shared
clicks except for the screen below. Gaps near the surface, echoes,
clipping, duplicate credits and unlisted starts remain possible. Use
no individual ID across files, no motion data or cross-recorder clock,
drift, attachment, travel time or hearing inference.

Follow the [roster](https://github.com/astandrik/whales2human/blob/b291e158efa9f2a76d6a4566e680069e3cda21e7/experiments/return-horizon/roster.py).
Focal 1 means W, 0 means C. S19A uses TsTo and cumulative ICI1 through
ICI min(nClicks−1,40). For S04 use numeric seconds after the first
four fields on sheet one, requiring the listed count. Keep only known
roles, at least three clicks and strictly positive gaps. Sort by start
then file row. Use decimal seconds in units of 10⁻¹⁸ s (shortest
round-trip decimal of worksheet doubles). This is arithmetic precision.

- For W at s take d = s + 1 second. Require C in [s−15,s−0.010]
  and none at distance strictly below 0.010 from s. W must be the
  latest W by d, with later file row winning a tie.
- For C starting in (s,d], use only prefixes through d. Flag a copy if
  at least two W clicks each match some C click within 2 ms inclusive,
  or both visible prefixes have equal length at least three and each
  corresponding gap differs by at most 2 ms. If all arrivals are copies
  and there is at least one, abstain.
- Issue at the latest of d, W click three and the first non-copy arrival's
  third click if present, plus 0.200 s. Call this u. Skip if u ≥ d+15,
  any start falls in (d,u], or the latest C by u lacks three visible
  clicks. Supplied roles and coda membership are assumptions at u.
- Predict any W start in (u,u+3], including after intervening C. Train
  only when the last listed start reaches u+3. In May independently
  require that last-start rule or the file end (FLAC frames / 60,000)
  to reach u+3. Neither convention proves absence. Recompute the
  last listed start after edits. Only use follow-up for scoring.

## Frozen fits

Use the [logistic fits](https://github.com/astandrik/whales2human/blob/b291e158efa9f2a76d6a4566e680069e3cda21e7/experiments/return-horizon/forecast.py)
at three seconds. Self uses latest W age, last interval between W
starts (zero if missing), its missing indicator, W count in [u−15,u],
latest W visible click count, time since its last visible click,
first-to-third span and (second gap minus first) / (sum of the two gaps).
Activity adds last interval between C starts, its missing indicator and
C count in [u−15,u]. Lags use the entire prefix of this file. Transform
time features in seconds by log(1+x), standardize using training mean
and population deviation, zero out deviation ≤ 10⁻¹⁰, clip at ±4.
Minimize summed log loss plus five times squared slopes. Unpenalized
intercept. Start at zero, take Newton steps until the pre-step maximum
absolute gradient is below 10⁻¹⁰, at most 100 steps. One class uses
(positives+0.5)/(rows+1). Round probabilities to 10⁻⁸, nearest even.
Use integer sums of loss differences minus 0.005 per covered window.

## Separate missing-start stress

Use [five more files](extra.sha256) and [pinned readers](readers.sha256)
only for this extension. Replay [#2015](../early-arrival/pool.py)
and [#1647](../missed-codas/find.py), keeping their published screening,
weights, ordering and second judge. These also read the two withheld
S04 pairs and [S01](../../SOURCES.md#s01-dominica-dialogues) for
candidate recovery. S01 overlaps training and supplies no new test.
Within the 17 files keep first the nine `y` candidates, then all
sixteen. Each candidate independently stays absent or contributes one
W or C at the detected click times (nearest 10⁻¹⁸ s from 60 kHz
samples). For the nine also allow a uniform shift of the whole coda
by −20, 0 or +20 ms. Use these three shifts for all sixteen as the
last stress. Sort inserted ties after originals in candidate order.
These alternatives are hypothetical. No probability is assigned to
a classification or shift.

Require the verdict to hold for every allowed insertion, checking
only original roles. Minimize the total threshold margin per file,
then sum within day and end rule. Require nonempty follow-up under
every allowed assignment. The unrestricted 5% costs at both ends
were 102, 104 and 158 locally. Reproduce each side of the cutoff
for each stress and end convention. No joint statement about
retraining or other missing calls.

## What could this study detect?

It can refute a proposed review budget under stated finite errors.
It cannot detect absence of a listener effect. There are zero unused
encounters. No power, prevalence or progress claim. Require an
independent arithmetic check, a second reconstruction of the decisive
examples and a clean run before reporting costs. Planned commands
from the repository root, with new output directories outside it,
are `python3 -ISB experiments/role-audit/check.py` and
`python3 -IB experiments/role-audit/replay.py --data "$DATA" --out "$OUT"`
with `--insertions` for the last stress.

### 27 December · after the first three-error challenge

The prespecified check found a failing triple outside the disjoint
two-error blocks on 20 May. Before counting further triples, extend the
lower bound as follows. For each day and coverage end separately, keep
the cheapest remaining singleton change in margin in each clip. Take the
three smallest, breaking ties by clip name and sheet order. If they
overturn the day, remove these three vertices and repeat. Otherwise stop.
Use the longer of the two lists for each day (last mark on ties), and
combine the two days. Recheck each selected triple on the full edited
stream. Each disjoint triple adds one to the necessary zero-risk budget
and 0.95 to the expected-cost lower bound at 5%. Report a lower bound
only. Do not treat a stacking of hypothetical edits as observed errors.

### 27 December · after the exact-answer result

A [two-shift inspection example](https://www.alphaxiv.org/abs/2612.two-shift-robot-audit-sampling)
prompted a separate sensitivity to review errors. The formula is already
known. For each fixed failing assignment and list hitting it, suppose
the probability that all discrepancies escape the reviewer is at most
ε, including correlated misses. A missed list can always pass. Thus the
worst risk can reach ε + (1−ε)r, by a single blind spot affecting the
whole review. This is a stronger error model than independently missing
each error. Compute the maximum ε still guaranteeing 5% at budgets
49, 50 and 51 for unrestricted lists and for lists retaining all ten
goals. This is a design constraint. No human recognition rate or
independent-noise assumption enters the primary result.

### 28 December · checks in response to review

The [independent review](https://github.com/DenisSergeevitch/whales2human/pull/4097#pullrequestreview-6523966488)
reproduced the main counts. It also pointed out that some edited
assignments may be physically implausible. The original all-edit
calculation stays fixed. Before computing a restricted budget, repeat
the [#3814 screen](https://github.com/DenisSergeevitch/whales2human/blob/7094c031f87a70376bababf639adbb199b6b7bd9/experiments/return-horizon/may.py#L201-L217)
on the same 399 labels. Extend it to two edits by applying **both**
before testing each newly assigned W against the other W series in
its clip. Exclude the assignment if their starts are at most one second
apart or their first-to-last click intervals strictly overlap. Ignore
pre-existing W pairs. Keep the two ends, fixed training, no added
starts and exact answers. Count remaining failures, minimal singles
and pairs, and the free zero-risk minimum if a matching lower and upper
bound can be established. A change shows sensitivity to this filter.
Either outcome leaves the true physical constraints unknown.

Also check which of the original ten single changes #3814 already
targeted, how many came from clip 1, and the contributions of clip 7
and 2 March to the two denominators. These checks follow the review
and use previously inspected data. Nothing is held out.
