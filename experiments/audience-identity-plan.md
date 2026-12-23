# Plan: does a larger calling audience predict that the tag wearer's next coda is its clan's identity coda?

Frozen before the scorer was written and before any outcome (any coda
type of a target coda) was tabulated against any feature for this
question. The test is **exploratory**: every recording has been used by
earlier PRs for other questions (see "Data already examined").

## Question

In the Eastern Caribbean clan EC1, the 1+1+3 coda is the clan's identity
coda: it is the type that marks clan membership most clearly
([Gero, Whitehead and Rendell 2016, S24G](../SOURCES.md#s24g-identity-cues)).
If identity codas serve to announce "who I am" to listeners, a tagged
whale should use them more when more other whales are calling around it.

**When more distinct other voices have just finished a coda, is the tag
wearer's next coda more often a 1+1+3, beyond the wearer's own recent
coda types, the amount of other-voice calling and how often those other
voices themselves used 1+1+3?**

- Acoustic distinction (cue): `voices` = the number of distinct
  non-wearer `Whale` labels among non-wearer codas on the wearer's own tag
  whose **last click** lies in `[t0 − 60 s, t0]`, capped at 3. These are
  annotated voices only. `voices = 0` is labelled "no annotated
  other-voice coda ended in the 60 s", never "alone" or "silent".
- Caller: the other voices on the wearer's tag. Role numbers are local to
  the deployment and no individual identity is claimed for them.
- Recipient and behaviour: the tag wearer (`Focal` = 1). Its next coda,
  the one that starts at t0.
- Prediction time: t0 = the target coda's first click (`TsTo`). All
  features and all eligibility checks use only marks at or before t0. A
  coda counts as "finished" only if its last click is known and ≤ t0.
  The only exception is the duplicate flag, a property of the row itself
  that is rejected regardless of time.
- Horizon: the target coda itself.
- Outcome: `y = 1` if the target's `guy_coda_type` is `1+1+3`, else 0.
- Unit: one wearer coda (a "case"). Cases are not animals, and many cases
  come from one wearer and one bout. Group: recording date, from the S01
  `Date` column joined on `codaNUM2018` (most common date among the tag's
  joined rows). All tags of one date share a fold.
- **Expected direction: more voices → more 1+1+3** (positive
  coefficient). A negative association counts against the hypothesis,
  never as support.

## Strongest competing explanation

**Shared bout context and copying.** Codas come in runs of one type, and
busy exchanges may be dominated by 1+1+3 from everyone. If more voices
simply means more calling, and other whales' 1+1+3 is copied, then voice
count would track identity-coda use without any audience effect. The
base model therefore already contains the wearer's own recent types, the
amount of other-voice calling and the share of 1+1+3 among the other
voices' codas. The cue must add held-out skill beyond them. A second
comparison is a **within-tag rotation null**: the cue sequence of each
tag (ordered by t0) is circularly shifted, which preserves its bout-scale
autocorrelation and its tag-level mean but breaks the link to the target.

What the design cannot exclude: annotation effort. Segments where
annotators separated more voices may differ in other ways (recording
quality, closer whales). Unannotated codas would make `voices` an
undercount. Nothing here would show that the wearer heard the other
voices or chose its coda for them.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise
  and Diamant (2026), retagged DSWP table, SHA-256 `17b37605…9856`:
  `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `Whale`,
  `guy_coda_type`, `codaNUM2018`.
- [S01](../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024),
  `DominicaCodas.csv` (Gero, Whitehead and Rendell's Dominica catalogue):
  only `Date` and `Clan`, joined on `codaNUM2018`.
- [S24G](../SOURCES.md#s24g-identity-cues): the premise that 1+1+3 is the
  EC1 identity coda. No data from the paper.
- Hashes in `experiments/audience-identity.sha256`; the scorer refuses
  other bytes. No sensor data are used.

## Data already examined

All S19A tags were used by earlier PRs and our own local runs (reply
latency, calling pace, coda type copying, type switching, recruitment,
overlap tempo, movement). For this plan a feasibility probe computed, per
tag, the S01 clan and date of the joined rows and the distribution of
`voices` (0/1/2/3+) at every wearer coda, without any duplicate or
history screen. It computed no outcome-by-feature table. Overall wearer
coda type counts (821 of 1,423 `Whale` = 1 rows are 1+1+3) were seen while
choosing the question. sw103a is EC2 in S01; every other labelled tag is
EC1. `voices ≥ 2` occurs mostly on sw061b, sw078a, sw085a, sw090a/b and
sw100b.

## Eligibility (every wearer row counted once, first failing reason)

Candidates are all `Focal` = 1 rows. `sw133b` has no `Focal` labels.

1. `not EC1 tag`: the tag's S01 clan (most common among joined rows) is
   not EC1. The identity-coda premise is clan-specific.
2. `duplicate in target`: the target row is cross-view duplicate-flagged.
3. `wearer already calling`: another wearer row started before t0 and its
   last click is after t0 or unknown.
4. `no recent own coda`: no wearer row has a known last click in
   `[t0 − 60, t0]`.
5. `feature unknown`: a row (wearer or not) on the tag started in
   `[t0 − 120, t0)` with an unknown end (over 40 clicks, so only 40 gaps
   stored, or a non-positive stored gap) and its last known click is
   before t0. Its finishing time, and so the window counts, cannot be
   settled. Missing gaps are never filled with 0.
6. `duplicate in history`: any row on the tag that started in
   `[t0 − 120, t0)` is duplicate-flagged, whatever its position in the
   window.
7. `retained`.

A row that started before `t0 − 120` cannot end inside the window: 40
gaps would need over 1.5 s each. The scorer asserts that no stored row
lasts more than 60 s.

The scorer prints the reconciled total (retained plus every exclusion
equals the candidates) by tag, and how many cases the duplicate rule
removes (cases retained when the flags are ignored but excluded with
them).

**Cross-view duplicates.** A wearer row is flagged together with any row
on another tag of the same date with the same click count and every
stored gap within 2 ms (exact fractions of the stored decimal strings).
Both sides are flagged and rejected regardless of window boundaries.

## Features (window `[t0 − 60, t0]`, finished codas only)

- `own_prev`: 1 if the wearer's most recently finished coda (latest
  known last click ≤ t0) is 1+1+3.
- `own_frac`: share of 1+1+3 among the wearer's codas finished in the
  window.
- `oth_log`: ln(1 + number of non-wearer codas finished in the window).
- `oth_frac`: share of 1+1+3 among those codas (0 if there are none).
- `voices` (the cue): distinct non-wearer `Whale` labels among those
  codas, capped at 3.

## Models and score

Logistic regression with an L2 (ridge) penalty, fitted on training dates
only. Each non-intercept feature is standardised with the training fold's
mean and population SD (a feature with SD 0 in training is set to 0).
The objective is

`sum_i [−y_i ln p_i − (1 − y_i) ln(1 − p_i)] + (1/2)·Σ_j β_j²`

(λ = 1, intercept unpenalised), solved by Newton's method to a maximum
coefficient change below 1e-10.

- `M0`: intercept + `own_prev`, `own_frac`, `oth_log`, `oth_frac`.
- `M1`: M0 + `voices`.

Score: leave-one-date-out log loss in nats per case. `gain` = mean
held-out log loss of M0 minus that of M1 (positive favours the cue).

## Verdict gates (all must pass for "supported")

- **G1 direction:** the standardised `voices` coefficient is > 0 in the
  all-date fit of M1 and in every leave-one-date-out fold.
- **G2 held-out skill:** `gain > 0`, and per-date gain > 0 on at least
  half of the dates with at least 10 retained cases having `voices ≥ 2`.
- **G3 rotation null:** one-sided p ≤ 0.05 for the score statistic
  `S = Σ_i (y_i − p0_i)·v_i`, where `p0` are the all-date M0 fitted
  probabilities and `v` is `voices` standardised over all cases. Each
  shuffle rotates each tag's `v` sequence (cases ordered by t0) by an
  independent uniform offset (offset 0 allowed). 10,000 shuffles,
  `p = (1 + #{S* ≥ S}) / (1 + shuffles)`. With zero shuffles p is unknown
  and G3 fails.
- **G4 dominant tag:** drop the date of the tag with the most retained
  `voices ≥ 2` cases from training **and** testing, refit
  leave-one-date-out on the rest: `gain > 0` and the all-remaining fit's
  `voices` coefficient > 0.

**Refuted** if the power check passes (at least 80%) and any of: the
all-date coefficient ≤ 0, `gain ≤ 0`, or `p > 0.05`. Otherwise, if not
supported, **inconclusive**.

Power and direction checks (synthetic, run by the scorer): keep the real
features, replace `y` by draws from `Bernoulli(sigmoid(logit p0_i +
ln(1.5)·(voices_i − mean voices)))` (odds × 1.5 per extra voice). Over 20
seeded replicates, report the share passing G1–G4 (500 rotations each).
Repeat with `−ln(1.5)`: this reverse effect must never be "supported".
Self-tests check that a coda ending after t0 cannot enter any feature,
that a coda still running at t0 excludes the case, that an unknown-end
row in the history abstains, that a flagged row anywhere in the history
excludes the case, that duplicate flags mark both sides, that a row with
41 clicks has no end, and that the gates reject a planted reverse effect
and an unknown p.

## Reporting

Counts by tag and date (candidates, each exclusion, retained, cases with
`voices ≥ 2`), the share of those from the dominant tag, the 1+1+3 rate by
`voices` level stratified by date, per-date gains, the gates and the
power checks. A second script, written separately from this plan with its
own parser, selection loop and solver for the **same** penalised
objective, must reproduce every retained case, its features and outcome,
the coefficients and every gain to within 1e-6.

## Prior work checked

- [#189](https://github.com/DenisSergeevitch/whales2human/pull/189)
  (T-189, identity coda as a cue for when the other whale calls next):
  uses 1+1+3 as the **cue** and reply timing as the outcome. Here the
  identity coda is the **outcome** and the cue is the number of calling
  voices.
- [#252](https://github.com/DenisSergeevitch/whales2human/pull/252),
  [#317](https://github.com/DenisSergeevitch/whales2human/pull/317),
  [#257](https://github.com/DenisSergeevitch/whales2human/pull/257) and
  [#268](https://github.com/DenisSergeevitch/whales2human/pull/268):
  copying or switching coda type after the caller's type. Their cue is
  the caller's type; here the other voices' type share is a rival
  covariate in the base model, and the cue is how many voices called.
- [#366](https://github.com/DenisSergeevitch/whales2human/pull/366) and
  [#358](https://github.com/DenisSergeevitch/whales2human/pull/358)
  (dialect cues and who calls next, depth change): different outcomes.
- The voice-quorum test in the snapshot (at least two distinct voices
  before a dive, T01, Bousquet et al. idea): same kind of cue, but the
  outcome is diving, not coda choice.
- [#255](https://github.com/DenisSergeevitch/whales2human/pull/255) and
  [#267](https://github.com/DenisSergeevitch/whales2human/pull/267):
  calling activity against whether others call; not coda type.
- Our own local results: type switching (auto-20261220-1544), turn
  matching (t04), run length, vowel matching, identity coda and reply
  timing (auto-20261220-1714), recruitment, overlap tempo. None uses the
  number of distinct calling voices as the cue or identity-coda use as
  the outcome. This is not a mirror or re-threshold of any of them: the
  cue (audience size) and outcome (clan-marker use) are both new to our
  runs.
