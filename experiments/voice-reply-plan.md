# Plan: does the voice the wearer just answered bring a faster reply?

Frozen before any outcome (wearer start after a cue) was computed. All
recordings below have been analysed by earlier PRs, so this test is
**exploratory**. It is a new cue and outcome pairing on reused data, not a
biological replication.

## Question

A tagged whale (the wearer, the recipient) has just answered another
whale's coda. A different-sounding or same-sounding coda by a non-wearer
then arrives at the wearer's tag. **When that coda comes from the same
voice the wearer last answered, is the wearer more likely to start its own
coda within 3 s of the coda's end than when it comes from a different
voice, beyond the timing of the exchange and the wearer's own recent
calling?**

- Acoustic distinction: the within-click pulse interval (IPI), a property
  of the sound that differs between animals of different head size. Voice
  relation is measured only from the IPIs of the two codas, never from
  names or local role numbers (T-158 showed that the `Name` field carries
  the wearer's name on other animals' rows and that local numbers can
  split one caller).
- Caller: the non-wearer source of the cue coda (`Focal` = 0 on that tag).
- Recipient: the tag wearer (`Focal` = 1 on the same tag).
- Behaviour: the start of an annotated wearer coda.
- Prediction time t0: the end of the cue coda, `TsTo + sum(ICI)`.
- Horizon: (t0, t0 + 3 s].
- Expected direction: same voice → higher probability of an annotated
  wearer start (a voice-specific exchange).
- Strongest competing explanation: exchange timing. A partner who answers
  quickly produces both "same voice" cues and fast replies because the two
  animals are simply in a dense back-and-forth. The baseline therefore
  contains the latency of the cue after the wearer's last coda, time since
  that coda, and counts of finished codas by both sides in the last 30 s.
  A second rival: different dates have different reply rates and voice
  mixes. Scoring is leave-one-date-out and the raw contrast is
  date-stratified.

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
Later dates (2015-04-01 onward and 2016) are already spent; they are scored
once as a labelled secondary and cannot rescue a development failure.

## Voice measurement

- Coda IPI: median of finite positive `IPI` values, excluding 65535; at
  least three values required, otherwise the coda has no voice.
- Same voice: |ΔIPI| ≤ 0.05 ms. Different voice: |ΔIPI| > 0.10 ms. Between
  these bands: abstain (ambiguous). Bands from #77/T-176, not tuned here.

## Case construction (all marks must be available at t0)

For each non-wearer coda C on a tag (candidate unit), with t0 = end of C:

1. W = the latest wearer coda on the same tag and REC with end ≤ t0.
   None, or t0 − W.end > 30 s → abstain `no recent wearer coda`.
2. C must start at or after W.end; otherwise `cue overlaps wearer coda`.
3. A wearer coda starting in [C.start, t0] → `wearer already calling`.
4. A = the latest non-wearer coda with end ≤ W.start and
   W.start − A.end ≤ 10 s (the coda the wearer answered). None →
   `no answered voice`.
5. C, A or W without a voice → `no IPI`. |IPI(C) − IPI(W)| ≤ 0.10 ms or
   |IPI(A) − IPI(W)| ≤ 0.10 ms → `voice close to wearer` (possible
   misattribution or echo).
6. 0.05 < |IPI(C) − IPI(A)| ≤ 0.10 → `ambiguous voice`.
7. Cross-view duplicates (see below): any flagged row overlapping
   [min(A.start, t0 − 30), t0] → `duplicate in history`; a flagged row
   starting in (t0, t0 + 3] → `duplicate in target`. Both are counted.

Checks 1–6 use only codas that have finished by t0 (or have started by t0
for the "already calling" check). No later mark affects eligibility except
the maintainer-required target duplicate block, which is reported
separately.

### Cross-view duplicates

On each date, every wearer row (`Focal` = 1) on one tag is compared with
every row on every other tag of the same date. Equal click count and every
inter-click gap within 2 ms flags **both** rows. Flagged rows are never
part of a case.

## Outcome and coverage

- Y = 1: a wearer coda starts in (t0, t0 + 3].
- Y = 0: no wearer start in the window **and** an annotated coda by any
  role on the same tag and REC starts after t0 + 3 (annotation continued
  past the horizon).
- Otherwise unknown. Unknowns are dropped from the primary score and
  bounded in two sensitivity runs (all unknown = 1; all unknown = 0). An
  absent annotation is never coded as silence; Y = 0 means "no annotated
  wearer start while annotation continued".

## Model and score

- Baseline features: log10(t0 − W.end), log10(max(C.start − W.end, 0.001)),
  number of wearer codas and of non-wearer codas with end in
  [t0 − 30, t0] (C counted among non-wearer), log10(C click count).
- Cue model: baseline plus same-voice indicator (1 same, 0 different).
- Logistic regression with ridge penalty: features standardized with
  training mean and population SD; objective
  Σ log-loss + (λ/2)·Σ w², λ = 1, intercept not penalized; Newton
  iterations to |Δ| < 1e-10.
- Leave one development date out. Score = mean over test dates of
  Brier(baseline) − Brier(cue), each date weighted equally.
- Raw contrast: Mantel–Haenszel risk difference (same − different)
  stratified by date, with a date-cluster bootstrap 95% interval (2000
  draws, seed 20261220).
- Null: shuffle the same/different labels within REC, refit everything,
  1000 times (seed 20261220); p = share of shuffles with gain ≥ observed.
- Dominant date: drop the date with most cases from training and testing,
  refit, report gain and coefficient signs.

## Verdict

Minimum data: at least 3 development dates each with ≥ 5 same-voice and
≥ 5 different-voice cases. Otherwise **evidence gap**.

**Supported** only if all hold, in the predicted direction:
mean gain > 0; gain > 0 on a majority of scored dates; same-voice
coefficient > 0 in every fold; MH risk difference > 0; shuffle p ≤ 0.05;
dominant-date refit gain > 0 with positive coefficients.

**Fails** if mean gain ≤ 0 or MH risk difference ≤ 0 (including an
association in the opposite direction). Anything else is
**inconclusive**. A synthetic reverse-direction data set (same voice
lowers the reply rate) must not be classified as supported, and a
synthetic forward-direction set must be.

## Independent check

A second implementation written from this plan alone, without reading the
scorer, using a different code path (pure standard library, its own CSV
parsing, its own Newton solver) but the same model, penalty scaling, loss
and features. Every case label must agree and every score must agree to
below 1e-6.

## Prior work checked

- #158 (T-158, merged): forecasts B's first reply gap from past replies to
  the same versus another caller using local voice numbers; no tag had two
  distinct senders under its rules. Here the voice relation comes from
  IPI, the outcome is whether the wearer starts at all within 3 s, and the
  recipient is always the tag wearer.
- #176 (T-176) and #71 (T-71): IPI audits of role labels; no recipient
  forecast.
- #19, #26, #359, #376: timing of the wearer's next start after another
  voice; none uses who the voice is.
- #364, #366: opening contour and dialect as cues for the next reply or
  next caller; neither uses individual voice.
- Our unsubmitted local results: auto-20261220-1522 (coda-type match →
  the other whale calling again), 1714 (identity coda type → sooner
  reply), 1754 and 1804 (calling pace). Those cues are coda types or
  tempo. This plan's cue is the individual voice, a different scientific
  question: does a listener's reply depend on *who* calls rather than
  *what pattern* is called.
