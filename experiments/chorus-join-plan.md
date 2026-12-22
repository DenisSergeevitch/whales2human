# Plan: does an overlap between two other whales draw the tag wearer in?

Frozen before any outcome (a wearer start after a cue) was computed for
this cue. All recordings below have been analysed by earlier PRs,
including our own tests on the same table, so this test is
**exploratory**. It is a new cue on reused data, not a biological
replication.

## Question

A tagged whale (the wearer, the recipient) has called recently. Two
codas from other whales (non-wearers) then **overlap in time** on the
wearer's tag: the second starts before the first has ended. **When the
later-ending of the two finishes, is the wearer more likely to start its
own coda within 3 s than after a non-wearer coda that overlapped no other
non-wearer coda, beyond the wearer's own recent calling and the density of
other calling?**

- Acoustic distinction: temporal overlap of two non-wearer codas on one
  tag. One whale cannot produce two overlapping click trains, so a true
  overlap requires at least two non-wearer sources calling at once (a
  chorus), unless the second row is an echo or a duplicate annotation of
  the first. Those are screened out (below).
- Caller: the two non-wearer sources. The cue coda C is the later-ending
  member; D is the earlier-ending overlapping coda.
- Recipient: the tag wearer (`Focal` = 1 on the same tag).
- Behaviour: the start of an annotated wearer coda.
- Prediction time t0: the end of C, `TsTo + sum(ICI)`. D has also ended
  by then.
- Horizon: (t0, t0 + 3 s].
- Expected direction: overlapped cue → higher probability of an
  annotated wearer start ("joining a chorus"). The opposite direction
  counts as failure, not support.
- Strongest competing explanation: overall calling density. Overlaps
  happen when many codas are being produced, and a busy scene may raise
  wearer calling whatever the overlap. The baseline therefore includes
  counts of non-wearer codas finished in the last 30 s and in the last
  10 s (excluding C), the wearer's own codas in the last 30 s, and time
  since the wearer's last coda. A descriptive rival class is also
  reported: single cues whose previous non-wearer coda ended at most 2 s
  before C began (close succession without overlap).
- Second rival: dates and tags differ in reply rate. Scoring is
  leave-one-date-out and the raw contrast is stratified by tag view.
- What the comparison cannot exclude: overlaps may come from a different
  social context (for example, whales close together at the surface),
  which this table cannot measure. Any association is at most
  "consistent with" joining.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) Assayag et al. retagged
  table, SHA-256 `17b37605…9856`: `Tag`, `REC`, `TsTo`, `nClicks`,
  `ICI1`–`ICI40`, `IPI1`–`IPI40`, `Focal`, `codaNUM2018`.
- [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, SHA-256
  `53dd44fb…6b45`: only the `Date` column, joined by `codaNUM2018`. A tag's
  date is the most common S01 date of its joined codas.
- Tags without a `Focal` value (sw133b) cannot name a wearer and are
  excluded with that reason.

Development dates (primary): 2014-04-16, 2014-04-24, 2014-04-29,
2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31, all tag views on them.
Later dates (2015-04-01 onward and 2016) are already spent. They are
scored once as a labelled secondary and cannot rescue a development
failure.

Data already examined: our earlier tests on the same table saw wearer
reply outcomes after non-wearer codas (voice identity, caller size), but
never split by overlap. Before freezing this plan we counted cue
prevalence only (no outcomes): with a wearer coda in the last 30 s,
roughly 78 development non-wearer codas end an overlap with another
non-wearer coda, 56 of them on 2015-03-02, against roughly 850 single
codas. Later dates have about one. The minimum-data rule below was set
knowing these counts.

## Cue and case construction (all marks must be available at t0)

Coda IPI: median of finite positive `IPI` values, excluding 65535; at
least three values, otherwise none.

For each non-wearer coda C on a tag (candidate unit), with t0 = end of C,
in this order:

1. W = the latest wearer coda on the same tag and REC with end ≤ t0.
   None, or t0 − W.end > 30 s → `no recent wearer coda`.
2. C starts before W.end → `cue overlaps wearer coda`.
3. Another non-wearer coda X with X.start < t0 < X.end (still in
   progress at t0) → `other voice still calling at t0`. Such a C is not
   the later-ending member; its partner may be a case.
4. Overlap partners P = non-wearer codas X ≠ C with X.end ≤ t0 and
   X.end > C.start (they overlap C and have finished).
   - A partner with equal click count and every gap within 2 ms of C is
     a possible echo or duplicate annotation and is dropped from P. If
     that empties P, the case abstains: `overlap may be echo`.
   - A partner whose IPI and C's IPI are both known and differ by at most
     0.10 ms may be one voice annotated twice. If any such partner
     exists, abstain: `overlap with close voice`.
   - Overlapped = 1 if P is non-empty, else 0 (single).
5. Episode start s0 = min(C.start, starts of P). s0 < W.end → `partner
   overlaps wearer coda`.
6. A wearer coda starting in [s0, t0] → `wearer already calling`.
7. Cross-view duplicates (see below): any flagged row that has started by
   t0 and ends at or after t0 − 30 s → `duplicate in history`; a flagged
   row starting in (t0, t0 + 3] → `duplicate in target`.

Every check uses codas that have finished by t0, or (checks 3 and 6)
that had already started by t0. Duplicate flags are computed on the whole
table once and rejected regardless of window boundaries; only the
maintainer-required target block looks past t0, and it is reported
separately. Every candidate is counted as retained or excluded with one
reason and the totals are reconciled.

### Cross-view duplicates

On each date, every wearer row (`Focal` = 1) on one tag is compared with
every row on every other tag of the same date. Equal click count and every
inter-click gap within 2 ms flags **both** rows. Flagged rows are never
part of a case. We report how many cases this removes.

## Outcome and coverage

- Y = 1: a wearer coda starts in (t0, t0 + 3].
- Y = 0: no wearer start in the window **and** an annotated coda by any
  role on the same tag and REC starts after t0 + 3 (annotation continued
  past the horizon). This means "no annotated wearer start while
  annotation continued", not silence.
- Otherwise unknown. Unknowns are dropped from the primary score and
  bounded in two sensitivity runs (all unknown = 1; all unknown = 0).

## Model and score

- Baseline features: log10(t0 − W.end); log10(max(s0 − W.end, 0.001));
  number of wearer codas with end in [t0 − 30, t0]; number of non-wearer
  codas with end in [t0 − 30, t0] (C included); number of non-wearer
  codas other than C with end in [t0 − 10, t0]; log10(C click count).
- Cue model: baseline plus the overlapped indicator.
- Logistic regression with ridge penalty: features standardized with
  training mean and population SD; objective
  Σ log-loss + (λ/2)·Σ w², λ = 1, intercept not penalized; Newton
  iterations to max |step| < 1e-10.
- Leave one development date out over dates with known cases. Score =
  mean over test dates of Brier(baseline) − Brier(cue), each date
  weighted equally.
- Raw contrast: Mantel–Haenszel risk difference (overlapped − single)
  stratified by **tag view** (wearer and date), with a date-cluster
  bootstrap 95% interval (2000 draws, seed 20261220). The date-stratified
  difference is also printed.
- Null: shuffle the overlapped labels within tag and REC, refit
  everything, 1000 times (seed 20261220); p = share of shuffles with gain
  ≥ observed.
- Dominant date: drop the date with most cases from training and testing,
  refit, report gain, coefficient signs and MH difference.
- Descriptive (not scored): overlapped vs close-succession singles
  (previous finished non-wearer coda ended ≤ 2 s before C.start), tag-
  stratified MH; and the count of overlapped cases whose partner IPI was
  unknown.

## Verdict

Minimum data: at least 2 development dates each with ≥ 5 overlapped and
≥ 5 single known cases, and ≥ 20 overlapped known cases in total.
Otherwise **evidence gap**.

**Supported** only if all hold, in the predicted direction: mean gain > 0;
gain > 0 on a majority of scored dates; overlapped coefficient > 0 in
every fold; tag-stratified MH risk difference > 0; shuffle p ≤ 0.05;
dominant-date refit gain > 0 with positive coefficients in every fold.

**Fails** if mean gain ≤ 0 or the tag-stratified MH risk difference ≤ 0
(including an association in the opposite direction). Anything else is
**inconclusive**. A synthetic reverse-direction data set (overlap lowers
the reply rate) must not be classified as supported, and a synthetic
forward-direction set must be.

## Independent check

A second implementation written from this plan alone, without reading
the scorer, using a different code path (pure standard library, its own
CSV parsing, its own Newton solver) but the same model, penalty scaling,
loss and features. Every case label must agree and every score must agree
to below 1e-6.

## Prior work checked

- #104 and #129: rates at which one voice starts during or just after
  another's coda (the 1.77 overlap ratio and the 0.55 post-coda
  shortage). They measure pairwise overlap timing, not whether a third
  animal, the tag wearer, calls after two others overlap.
- #97, #225, #35, #177, #319: what the overlapped voice itself does
  after an overlap (repeat, click count, yielding, duration, click
  timing). None uses a non-wearer overlap as a cue for the wearer.
- #386, #388 and our local 2159 (voice identity) and 2238 (caller size):
  same outcome window, different cue (a property of one caller, not
  whether two others call at once). The outcome window is kept identical
  on purpose so the answers can be compared. Our own local results 1522
  (matched reply), 1714 (identity coda), 1754/1804 (pace) and 1544 (type
  change) use coda-type, tempo or identity cues.
- #4 (F05) and #255/#267: shared-session and "keeps calling silences
  others" tests; activity-level cues, not overlap between two sources.
  No PR in the snapshot tests chorus joining by a third whale.
