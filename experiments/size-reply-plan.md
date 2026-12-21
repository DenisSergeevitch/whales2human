# Plan: does a coda from a larger whale bring a faster reply from the tag wearer?

Frozen before any outcome (a wearer start after a cue) was computed for
this cue. All recordings below have been analysed by earlier PRs,
including our own voice-identity test on the same table, so this test is
**exploratory**. It is a new cue on reused data, not a biological
replication.

## Question

A tagged whale (the wearer, the recipient) has called recently. A coda
from another whale (a non-wearer) then arrives at the wearer's tag. **When
that caller is larger than the wearer, is the wearer more likely to start
its own coda within 3 s of the coda's end than when the caller is
smaller, beyond the timing of the exchange, the wearer's own recent
calling and the wearer's own size?**

- Acoustic distinction: the within-click pulse interval (IPI). It is set
  by the two-way travel time inside the spermaceti organ and grows with
  head and body length (Gordon 1991, ledger entry added with the result).
  The caller's IPI is compared with the wearer's IPI on the same tag and
  recording. A larger IPI is read as a larger animal. We never use names,
  `Whale` or local role numbers to decide size.
- Caller: the non-wearer source of the cue coda (`Focal` = 0 on that tag).
- Recipient: the tag wearer (`Focal` = 1 on the same tag).
- Behaviour: the start of an annotated wearer coda.
- Prediction time t0: the end of the cue coda, `TsTo + sum(ICI)`.
- Horizon: (t0, t0 + 3 s].
- Expected direction: larger caller → higher probability of an annotated
  wearer start. Reason: coda exchanges in Dominican social units are
  thought to be carried mainly by adults, so a caller that is larger than
  the wearer is more likely to be an exchange partner than a juvenile or
  calf. The opposite direction counts as failure, not support.
- Strongest competing explanation: the wearer's own size and age. A small
  wearer (juvenile) hears mostly larger callers and may reply at its own
  rate. The baseline therefore includes the wearer's IPI, and the raw
  contrast is stratified by tag view (one wearer on one date). Second
  rival: exchange timing (dense back-and-forth). The baseline contains the
  cue's delay after the wearer's last coda, time since that coda, and
  counts of finished codas by both sides in the last 30 s. Third rival:
  dates differ in reply rate and in who is present. Scoring is
  leave-one-date-out.
- What the comparison cannot exclude: caller identity. If one large
  individual dominates the larger-caller cases, the cue measures that
  individual, not size. We report how many distinct caller IPI values
  (0.1 ms bins) fall in each class per tag. IPI read at another animal's
  tag may also be distorted by off-axis recording.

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

Data already examined: our voice-identity test on the same table
(same/different voice relative to the coda the wearer answered) saw
reply outcomes for 184 development cases. That cue is not the size
relation used here. No size-relation outcome has been computed.

## Size measurement

- Coda IPI: median of finite positive `IPI` values, excluding 65535; at
  least three values required, otherwise the coda has no IPI.
- Wearer IPI at t0: median of the coda IPIs of the latest (up to) five
  wearer codas in the same tag and REC that have **finished** by t0 and
  have an IPI. At least one is required.
- Δ = IPI(cue) − wearer IPI. Larger caller: Δ > +0.10 ms. Smaller caller:
  Δ < −0.10 ms. |Δ| ≤ 0.10 ms: abstain `voice close to wearer` (possible
  misattributed wearer coda or echo). The 0.10 ms band is the one used by
  #77/T-176 and our earlier voice test; it is not tuned here.

## Case construction (all marks must be available at t0)

For each non-wearer coda C on a tag (candidate unit), with t0 = end of C:

1. W = the latest wearer coda on the same tag and REC with end ≤ t0.
   None, or t0 − W.end > 30 s → abstain `no recent wearer coda`.
2. C must start at or after W.end; otherwise `cue overlaps wearer coda`.
3. A wearer coda starting in [C.start, t0] → `wearer already calling`.
4. C without an IPI, or no finished wearer coda with an IPI → `no IPI`.
5. |Δ| ≤ 0.10 ms → `voice close to wearer`.
6. Cross-view duplicates (see below): any flagged row that has started by
   t0 and ends at or after t0 − 30 s → `duplicate in history`; a flagged
   row starting in (t0, t0 + 3] → `duplicate in target`. Both are
   counted separately.

Checks 1–5 use only codas that have finished by t0 (or have started by t0
for the "already calling" check). Duplicate flags are computed on the
whole table once and rejected regardless of window boundaries; only the
maintainer-required target block looks past t0, and it is reported
separately.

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

- Baseline features: log10(t0 − W.end), log10(max(C.start − W.end,
  0.001)), number of wearer codas and of non-wearer codas with end in
  [t0 − 30, t0] (C counted among non-wearer), log10(C click count), and
  the wearer IPI at t0 (ms).
- Cue model: baseline plus larger-caller indicator (1 larger, 0 smaller).
- Logistic regression with ridge penalty: features standardized with
  training mean and population SD; objective
  Σ log-loss + (λ/2)·Σ w², λ = 1, intercept not penalized; Newton
  iterations to |Δ| < 1e-10.
- Leave one development date out. Score = mean over test dates of
  Brier(baseline) − Brier(cue), each date weighted equally.
- Raw contrast: Mantel–Haenszel risk difference (larger − smaller)
  stratified by **tag view** (wearer and date), with a date-cluster
  bootstrap 95% interval (2000 draws, seed 20261220). The date-stratified
  difference is also printed.
- Null: shuffle the larger/smaller labels within tag and REC, refit
  everything, 1000 times (seed 20261220); p = share of shuffles with gain
  ≥ observed.
- Dominant date: drop the date with most cases from training and testing,
  refit, report gain and coefficient signs.

## Verdict

Minimum data: at least 3 development dates each with ≥ 5 larger-caller
and ≥ 5 smaller-caller cases. Otherwise **evidence gap**.

**Supported** only if all hold, in the predicted direction: mean gain > 0;
gain > 0 on a majority of scored dates; larger-caller coefficient > 0 in
every fold; tag-stratified MH risk difference > 0; shuffle p ≤ 0.05;
dominant-date refit gain > 0 with positive coefficients in every fold.

**Fails** if mean gain ≤ 0 or the tag-stratified MH risk difference ≤ 0
(including an association in the opposite direction). Anything else is
**inconclusive**. A synthetic reverse-direction data set (larger callers
lower the reply rate) must not be classified as supported, and a
synthetic forward-direction set must be.

## Independent check

A second implementation written from this plan alone, without reading
the scorer, using a different code path (pure standard library, its own
CSV parsing, its own Newton solver) but the same model, penalty scaling,
loss and features. Every case label must agree and every score must agree
to below 1e-6.

## Prior work checked

- Our voice-identity test (open as #386, T-386, and its counter-test #388
  by another analyst): the cue there is whether the caller is the same
  individual the wearer just answered, a relation between two callers.
  Here the cue is the caller's size relative to the wearer, a property of
  the caller-recipient pair that is defined even when the wearer answered
  nobody. A caller can be the same voice and larger, or a different voice
  and smaller. The scientific question differs: does a recipient's reply
  depend on the caller's size or age class rather than on continuity with
  one partner? The outcome window is kept identical on purpose so the two
  answers are directly comparable.
- #158 (T-158) and #176 (T-176), #71: voice numbers and IPI audits of role
  labels; no size relation and no recipient forecast from it.
- #288, #289, #291, #320, #324, #371: calf and adult clicks or ages in the
  birth encounter and Gulf or Norway tags, with movement or rhythm
  outcomes. None measures the caller's size relative to the recipient
  from IPI, and none uses wearer coda starts.
- #19, #26, #359, #376, #388: timing of the wearer's next start after
  another voice; none uses caller size.
- #366, #364: dialect and opening contour cues for the next caller.
- Our unsubmitted local results (1522 matched reply, 1714 identity coda,
  1754 and 1804 pace, 2159 voice identity): coda-type, tempo or identity
  cues. None uses size.
