# Plan: does another whale's coda in between predict that the tag wearer switches its coda vowel?

Frozen before the scorer was written and before any outcome (the vowel of
a target coda compared with the previous one) was tabulated against any
feature. The test is **exploratory**: every recording has been used by
earlier PRs for other questions (see "Data already examined").

## Question

Beguš and colleagues describe two spectral coda "vowels", *a* and *i*, in
Dominica sperm whale codas, assigned per coda by a human annotator
([Beguš et al. 2026, S58B](../SOURCES.md#s58b-spectral-labels)). The tag
wearer's codas carry these labels. Two explanations of vowel choice make
different predictions about what happens after another whale calls:

- **Exchange:** the vowel is part of the exchange. Hearing another
  whale's coda makes the wearer more likely to change its vowel on its
  next coda.
- **Own state:** the vowel follows the wearer's own state (articulation,
  posture, depth, coda type). It persists or drifts with elapsed time
  and the wearer's own coda sequence, whatever other whales do.

**When at least one annotated coda by another voice finishes between two
consecutive codas of the tag wearer, is the wearer's second coda more
often labelled with a different vowel than its first, beyond the
wearer's own vowel history, the elapsed gap, its previous coda type and
whether its previous coda was overlapped?**

- Acoustic distinction (cue): `heard` = 1 if at least one non-wearer coda
  (`Focal` = 0) on the wearer's own tag has a known last click in
  `(e_prev, t0]`, where `e_prev` is the last click of the wearer's
  previous coda and `t0` is the first click of the target. Otherwise 0.
  `heard = 0` is labelled "no annotated other-voice coda finished in the
  gap", never "silent" or "alone".
- Caller: the other annotated voices on the wearer's tag. Role numbers
  are local to the deployment. No identity is claimed.
- Recipient and behaviour: the tag wearer (`Focal` = 1) and the vowel of
  its next coda.
- Prediction time: `t0` = the target coda's first click (`TsTo`). All
  features and all eligibility checks use only marks at or before `t0`,
  except the outcome label itself and the duplicate flag (a property of
  the row, rejected regardless of time). A coda counts as finished only
  if its last click is known and ≤ `t0`.
- Horizon: the target coda itself (the next wearer coda).
- Outcome: `y = 1` if the target's human vowel (`handv`) differs from the
  previous wearer coda's human vowel, else 0. Both must be `a` or `i`.
- Unit: one target wearer coda (a "case"). Cases are not animals; many
  come from one wearer and one bout. Group: recording date, taken from
  the S01 `DominicaCodas.csv` `Date` column joined on `codaNUM2018`
  (most common date among the tag's joined rows). All tags of one date
  share a fold.
- **Expected direction: `heard` = 1 → more vowel switches** (positive
  coefficient). A negative association counts against the hypothesis,
  never as support.

## Strongest competing explanation

**Elapsed time and bout structure (own state).** A longer gap between two
wearer codas gives other voices more chances to finish a coda and also
gives the wearer more time to change posture, depth or coda type. Both
would raise switching without any response to the other voice. The base
model therefore contains `ln` of the gap, the wearer's previous vowel,
its recent vowel share, whether it switched on its previous coda, its
previous coda type and whether its previous coda was overlapped by
another voice. A second comparison is a **within-tag rotation null**: the
cue sequence of each tag (cases ordered by `t0`) is circularly shifted,
which keeps its bout-scale autocorrelation and its tag-level mean but
breaks the link to the target.

A second rival is **spectral contamination**: clicks of another voice
overlapping the target could change its label. The planned sensitivity
analysis below removes targets overlapped by any non-wearer coda (a
quality filter that uses marks after `t0`, so it is not a forecast).

What the design cannot exclude: depth and posture are not modelled
(no sensor data); annotation effort may differ between gaps with and
without marked other voices; non-wearer vowels are not labelled in S58B,
so matching cannot be tested. Nothing here would show that the wearer
heard the other voice or chose its vowel for it.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise
  and Diamant (2026), retagged DSWP table, SHA-256 `17b37605…9856`:
  `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Duration`, `Focal`,
  `guy_coda_type`, `codaNUM2018`.
- [S58B](../SOURCES.md#s58b-spectral-labels), Beguš, Dąbkowski, Sprouse,
  Gruber and Gero (2026): `codamd.csv` (`codanum`, `focal`, `Duration`,
  `handv`) and, for one sensitivity analysis only, `codasp.csv`
  (`codanum`, `focal`, `autovbycoda`). A label is used only if the S58B row
  has `focal` = `True` and its `Duration` is within 1 ms of the S19A
  row's `Duration`; otherwise the coda is "unlabelled".
- [S01](../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024),
  `DominicaCodas.csv`: only `Date`, joined on `codaNUM2018`.
- Hashes in `experiments/vowel-switch.sha256`; the scorer refuses other
  bytes. No sensor data are used.

## Data already examined

All S19A tags were used by earlier PRs and our own runs. S58B vowels were
used by T-58 (#58), T-56 (#56), our T-168 (#168) and T-244 (#244). For
this plan we looked at: the S58B label totals (focal only: 745 *a*, 397
*i*, 233 unlabelled; no non-wearer row is labelled), the named whales in
S58B, and how many S58B rows join each S19A tag. We computed no switch
rate and no outcome-by-feature table.

## Eligibility (every wearer row counted once, first failing reason)

Candidates are all S19A rows with `Focal` = 1. History means rows on the
same tag that started in `[t0 − 120 s, t0)`. **Assumption, stated
explicitly:** no coda lasts 120 s or more, so a row that started before
`t0 − 120` has ended before `t0`. The scorer asserts that every row with a
known end lasts under 60 s. Every look-back in this plan is 120 s or
less.

1. `target unlabelled`: the target has no usable S58B `handv` of `a` or
   `i` (outcome missing).
2. `duplicate in target`: the target row is cross-view duplicate-flagged.
3. `wearer already calling`: a wearer row in the history has a last
   click after `t0` or an unknown end.
4. `no previous own coda`: no wearer row in the history (all history
   wearer rows now have known ends ≤ `t0`), or the latest-ending one ended
   before `t0 − 60 s`. The latest-ending wearer row is "the previous coda".
5. `previous unlabelled`: the previous coda has no usable `handv` of `a`
   or `i`.
6. `other voice running`: a non-wearer row in the history has a known
   last click after `t0`.
7. `feature unknown`: a non-wearer row in the history has an unknown end
   (over 40 clicks, so only 40 gaps stored, or a non-positive stored gap).
   Missing gaps are never filled with 0.
8. `duplicate in history`: any row in the history is duplicate-flagged,
   whatever its position in the window.
9. `retained`.

The scorer prints the reconciled total (retained plus every exclusion
equals the candidates) by tag, and how many cases the duplicate rule
removes (cases retained when the flags are ignored but excluded with
them).

**Cross-view duplicates.** A wearer row is flagged together with any row
on another tag of the same date with the same click count and every
stored gap within 2 ms (compared as exact fractions of the stored
decimal strings). Both sides are flagged.

## Features (history rows only, finished codas only)

- `prev_i`: 1 if the previous coda's vowel is *i*.
- `own_i`: share of *i* among labelled wearer codas in the history
  (includes the previous coda).
- `prev_sw`: 1 if the previous coda's vowel differs from the vowel of the
  labelled wearer coda that ended just before it within the history;
  0 if they agree or there is none.
- `log_gap`: `ln(t0 − e_prev)` in seconds (gap > 0 is guaranteed by step
  3; if it is 0 the case is "wearer already calling").
- `prev_113`: 1 if the previous coda's `guy_coda_type` is `1+1+3`.
- `prev_ovl`: 1 if any non-wearer row in the history overlaps the
  previous coda in time (its first click < `e_prev` and its last click >
  the previous coda's first click).
- `heard` (the cue), defined above.

## Models and score

Logistic regression with an L2 (ridge) penalty fitted on training dates
only. Each non-intercept feature is standardised with the training
fold's mean and population SD (a feature with SD 0 in training is set to
0 in that fold). The objective is

`sum_i [−y_i ln p_i − (1 − y_i) ln(1 − p_i)] + (1/2)·Σ_j β_j²`

(λ = 1, intercept unpenalised), solved by Newton's method until the
largest coefficient change is below 1e-10.

- `M0`: intercept + `prev_i`, `own_i`, `prev_sw`, `log_gap`, `prev_113`,
  `prev_ovl`.
- `M1`: M0 + `heard`.

Score: leave-one-date-out log loss in nats per case. `gain` = mean
held-out log loss of M0 minus that of M1 (positive favours the cue).

## Verdict gates (all must pass for "supported")

- **G1 direction:** the standardised `heard` coefficient is > 0 in the
  all-date fit of M1 and in every leave-one-date-out fold.
- **G2 held-out skill:** `gain > 0`, and per-date gain > 0 on at least
  half of the dates with at least 10 retained cases having `heard = 1`.
- **G3 rotation null:** one-sided p ≤ 0.05 for `S = Σ_i (y_i − p0_i)·h_i`,
  where `p0` are the all-date M0 fitted probabilities and `h` is `heard`
  standardised over all cases. Each shuffle rotates each tag's `h`
  sequence (cases ordered by `t0`) by an independent uniform offset
  (offset 0 allowed). 10,000 shuffles, `p = (1 + #{S* ≥ S}) / (1 +
  shuffles)`. With zero shuffles p is unknown and G3 fails.
- **G4 dominant tag:** drop the date of the tag with the most retained
  `heard = 1` cases from training **and** testing, refit
  leave-one-date-out on the rest: `gain > 0` and the all-remaining fit's
  `heard` coefficient > 0.

**Refuted** if the power check passes (at least 80%) and any of: the
all-date coefficient ≤ 0, `gain ≤ 0`, or `p > 0.05`. Otherwise, if not
supported, **inconclusive**.

Power and direction checks (synthetic, run by the scorer): keep the real
features, replace `y` by draws from `Bernoulli(sigmoid(logit p0_i +
ln(2)·(heard_i − mean heard)))` (odds × 2 when another voice finished).
Over 20 seeded replicates, report the share passing G1–G4 (500 rotations
each). Repeat with `−ln(2)`: this reverse effect must never be
"supported". Self-tests check that a coda ending after `t0` cannot enter
any feature, that a wearer coda still running at `t0` excludes the case,
that an unknown-end row in the history abstains, that a flagged row
anywhere in the history excludes the case, that duplicate flags mark
both sides, that a row with 41 clicks has no end, that the selection
path counts every candidate once, and that the gates reject a planted
reverse effect and an unknown p.

## Planned sensitivity analyses (reported, not gates)

1. **Clean targets:** drop retained cases whose target overlaps in time a
   non-wearer coda (first click < target's last click and last click >
   `t0`; targets with unknown end are dropped). Same models, gain and
   coefficient.
2. **Automated label:** the outcome and the vowel features use
   `autovbycoda` (`a` or `i`; `?` counts as unlabelled) instead of
   `handv`. Eligibility is recomputed with that label.

## Reporting

Counts by tag and date (candidates, each exclusion, retained, cases with
`heard = 1`), the share of `heard = 1` cases from the dominant tag, the
switch rate by `heard` stratified by date and tag, per-date gains, the
gates and the power checks. A second script, written separately from
this plan with its own parser, selection loop and solver for the
**same** penalised objective and standardisation, must reproduce every
retained case, its features and outcome, the coefficients and every
gain to within 1e-6.

## Prior work checked

- [#56](https://github.com/DenisSergeevitch/whales2human/pull/56) (T-56,
  the other voice's first gap and the next coda's spectral label, on
  sw119a): same outcome family (the wearer's next vowel), but its cue is
  the length of the other voice's first inter-click gap within
  exchanges. Here the cue is whether any other-voice coda finished in
  the wearer's gap at all, the outcome is a switch relative to the
  wearer's own previous vowel, and all labelled tags are used.
- [#58](https://github.com/DenisSergeevitch/whales2human/pull/58) (T-58):
  the wearer's vowel as a cue for who starts next. Opposite role of the
  vowel (cue, not outcome).
- [#168](https://github.com/DenisSergeevitch/whales2human/pull/168)
  (our T-168): vowel matching between two tagged whales (the other
  tagged whale's vowel as cue). That asks whether vowels are copied.
  This asks whether hearing any other voice changes the wearer's vowel,
  without knowing the caller's vowel; the caller set (any annotated
  voice on the wearer's tag) and the outcome (switch vs own previous)
  differ.
- [#244](https://github.com/DenisSergeevitch/whales2human/pull/244)
  (T-244) and [#345](https://github.com/DenisSergeevitch/whales2human/pull/345):
  vowel as a cue for movement, and vowel against depth. Different cue or
  no recipient.
- [#268](https://github.com/DenisSergeevitch/whales2human/pull/268) and
  [#135](https://github.com/DenisSergeevitch/whales2human/pull/135):
  switching coda *type* after the caller switches. Rhythm type, not
  vowel, and the cue is the caller's own switch.
- Our own local results (reply timing, type copying, run length, vowel
  matching, overlap tempo, audience size and identity coda, movement,
  dives): none uses an intervening other-voice coda as a cue for the
  wearer's vowel. This is not a mirror or re-threshold of T-168: T-168
  could not test copying because the paired tags had almost no
  qualifying exchanges, and its question needs the caller's vowel. The
  question here (does another voice's call disrupt vowel persistence?)
  separates the exchange and own-state explanations without that label.
