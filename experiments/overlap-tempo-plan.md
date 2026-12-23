# Plan: does the tag wearer click more slowly when it starts a coda into another whale's clicking?

Frozen before the scorer was written and before any outcome (any coda
tempo) was computed for this question. The test is **exploratory**: every
recording has been used by earlier PRs for other questions (listed under
"Data already examined").

## Question

The tag wearer (`Focal` = 1 on its own tag, the recipient) starts a coda at
time t0. Sometimes another whale (`Focal` = 0 on that tag, the caller) was
clicking just before: one of its coda clicks is marked within the 0.5 s up
to t0. **Is the wearer's coda then slower (longer mean inter-click
interval) than its own most recent coda with the same number of clicks,
by more than when no other-voice click is marked in that half second?**

- Acoustic distinction (cue): `cue = 1` if a non-wearer row that started
  before t0 has a reconstructed click time `k` with `t0 − 1/2 ≤ k ≤ t0`
  (seconds, exact fractions of the stored decimal strings). Otherwise
  `cue = 0`, labelled **"no annotated other-voice click in the 0.5 s"**.
  This is not silence: unannotated clicks would put cue cases into the
  `cue = 0` group and dilute the contrast; they cannot create it.
- Caller: any non-wearer voice on the wearer's tag. Role numbers are local
  and no identity is claimed.
- Recipient and behaviour: the wearer's own coda that starts at t0; the
  outcome is its tempo.
- Prediction time: t0 = the target coda's first click (`TsTo`). Every
  feature and every eligibility check, except the outcome's own
  definability and the maintainer's duplicate rule, uses only marks at or
  before t0.
- Horizon: the target coda itself (from its first to its last click).
- Outcome: `y = ln(mean ICI of target) − ln(mean ICI of baseline)`, where
  mean ICI = sum of stored gaps / (n − 1) and the baseline is the wearer's
  most recent coda with the same click count whose last click lies in
  `[t0 − 60 s, t0]`.
- Unit: one wearer coda (a "case"). Cases are not animals: several cases
  come from one wearer and one bout. Group: recording date, taken from
  the S01 `Date` column joined on `codaNUM2018` (most common date of the
  tag's joined rows). All tags of one date share a fold.
- **Expected direction: slower (y larger when cue = 1).** If a wearer
  adjusts timing when its clicks would mix with another whale's, starting
  into an ongoing train should stretch its gaps (the "repair" idea that
  [#328](https://github.com/DenisSergeevitch/whales2human/pull/328) tested
  on a single next gap). A faster coda after the cue counts **against**
  the hypothesis, never as support.

## Strongest competing explanation

Shared context. Other voices click most during dense exchanges, and the
whole exchange may drift in tempo for reasons that have nothing to do with
the half second before t0 (bout stage, arousal, which coda types are in
use). Three parts of the design address it:

1. The outcome is relative to the wearer's own same-count coda that ended
   at most 60 s earlier, so type mix and the wearer's recent tempo are
   held fixed.
2. A placebo moment: `plac = 1` if a non-wearer row that started before
   `t0 − 3` has a click in `[t0 − 7/2, t0 − 3]`. It is computed only from
   marks at or before `t0 − 3` (its own past) and shares the bout context
   but not the immediate overlap. The cue must add forecast skill beyond
   the placebo.
3. Leave-one-date-out scoring, so date-level tempo differences cannot
   inflate the score.

What the comparison cannot exclude: annotation errors that are specific to
overlap (a click of the other whale marked inside the wearer's coda, or a
wearer click lost under it) change the stored gaps exactly when the cue is
present. The scorer reports how often the target's click count differs
from the baseline's (it never does by construction) and how many cue
cases have another voice's click inside the target coda, but it cannot
check the audio. Even a supported result would not show that the wearer
heard the other whale or changed tempo because of it.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise
  and Diamant (2026), retagged DSWP table, SHA-256 `17b37605…9856`:
  `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `codaNUM2018`.
- [S01](../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024),
  `DominicaCodas.csv`: only `Date`, joined on `codaNUM2018`.
- Hashes in `experiments/overlap-tempo.sha256`; the scorer refuses other
  bytes. No sensor data are used.

## Data already examined

All S19A tags were used by earlier PRs (for example #71, #104, #124, #328's
S01 counterparts, and our own local runs on reply latency, calling pace,
recruitment and dive depth). For this plan a feasibility probe counted,
per tag, wearer codas with a same-count wearer coda ending in the previous
60 s and how many of them had an other-voice click in the 0.5 s window or
in the placebo window: 326 cue and 832 non-cue candidates before the
duplicate and history screens, 138 of the cue candidates on sw061b. The
probe computed no tempo, gap ratio or comparison. The direction was set
from the repair idea above.

## Eligibility (every wearer row counted once, first failing reason)

Candidates are all `Focal` = 1 rows. `sw133b` has no `Focal` labels and
contributes no candidates (its rows still enter cue windows of no other
tag, because cues are read only from the wearer's own tag).

1. `target end unknown`: more than 40 clicks (only 40 gaps stored) or a
   non-positive stored gap. Missing gaps are never filled.
2. `too few clicks`: fewer than 3 clicks.
3. `duplicate in target`: the target row is cross-view duplicate-flagged.
4. `wearer already calling`: another wearer row started before t0 and its
   last click is after t0 or unknown.
5. `no recent own baseline`: no wearer row with the same click count, all
   gaps positive, at most 40 clicks and last click in `[t0 − 60, t0]`.
6. `cue unknown`: a non-wearer row that started in `[t0 − 60, t0)` has an
   unknown end (over 40 clicks or a non-positive gap) and none of its
   known clicks already settles the cue or the placebo window.
7. `duplicate in history`: a flagged row is the baseline, started in
   `[baseline start, t0)`, or has a click in `[t0 − 7/2, t0]`.
8. `retained`.

The scorer prints the reconciled total (retained plus every exclusion
equals the candidates) by tag, and how many cases the duplicate rule
removes (steps 3 and 7 among rows that would otherwise be retained).

Cross-view duplicates: a wearer row is flagged together with any row on
another tag of the same date with the same click count and every stored
gap within 2 ms (exact arithmetic). Both sides are flagged and rejected
regardless of window boundaries.

## Models and score

Ordinary least squares, fitted on training dates only:

- `M0`: `y = a` (the wearer repeats its own recent tempo up to a mean drift)
- `M1`: `y = a + b·cue`
- `Mp`: `y = a + g·plac`
- `M2`: `y = a + g·plac + b·cue`

Score: leave-one-date-out squared error of `y`. `gain(X over Y)` =
pooled held-out mean squared error of Y minus that of X (positive is
better for X). A date with no cue case in training cannot happen because
every fold keeps at least 14 other dates; if a training fold has no cue
case, the fold's `b` is undefined and gate G1 fails.

## Verdict gates (all must pass for "supported")

- **G1 direction:** `b > 0` in the all-date fit of M1 and in every
  leave-one-date-out fold.
- **G2 held-out skill:** `gain(M1 over M0) > 0`, and per-date gain > 0 on
  at least half of the dates with at least 3 retained cue cases.
- **G3 null:** one-sided permutation p ≤ 0.05 for
  `Δ = mean y(cue) − mean y(no cue)`, shuffling `cue` within tag,
  10,000 shuffles, `p = (1 + #{Δ* ≥ Δ}) / (1 + shuffles)`. With zero
  shuffles p is unknown and G3 fails.
- **G4 beyond the placebo:** `gain(M2 over Mp) > 0` and `b > 0` in the
  all-date fit of M2.
- **G5 dominant tag:** drop the date of the tag with the most retained cue
  cases from training **and** testing, refit leave-one-date-out on the
  rest; `gain(M1 over M0) > 0` and `b > 0` in the all-remaining fit.

**Refuted** if the power check below passes (at least 80%) and any of:
`b ≤ 0` in the all-date fit, `gain(M1 over M0) ≤ 0`, or `p > 0.05`.
Otherwise, if not supported, **inconclusive**.

Power and direction checks (synthetic, run by the scorer): replace `y`
by a within-tag shuffle of the real `y` (destroying any real association)
and add `+ln 1.05` to cue cases (a 5% slowdown). Over 20 seeded
replicates, report the share passing G1–G3 and G5 (500 shuffles each).
Repeat with `−ln 1.05` (a 5% speed-up): this reverse effect must never be
"supported". Self-tests also check that a click after t0 cannot enter the
cue, that a row starting at t0 is not a cue, that a coda still running at
t0 excludes the case, that a flagged row in the history excludes it
regardless of its position, and that a row with 41 clicks has no end.

## Reporting

Counts by tag and date (candidates, each exclusion, retained, cue cases),
the share of cue cases from the dominant tag, `Δ` in percent with a
date-cluster bootstrap interval (2,000 resamples), per-date gains, the
placebo comparison, the gates and the power checks. A second script,
written separately with its own parser and closed-form group means
(the same OLS, which with one indicator reduces to group means), must
reproduce the retained cases, `Δ`, `b` and every gain to within 1e-9.

## Prior work checked

- [#328](https://github.com/DenisSergeevitch/whales2human/pull/328)
  (adding 5 ms to the next gap at an overlap, S01 role labels, five
  dates): closest idea. This test differs in data view and unit: S19A tag
  wearers (the source of the target is the tag carrier, not a dialogue
  role), the cue is the state at the wearer's first click (marks before
  t0 only), and the outcome is the whole coda's tempo against the
  wearer's own recent same-count coda, with a placebo moment. The 2014–15
  tags overlap S01 recordings, so this is not independent data.
- [#42](https://github.com/DenisSergeevitch/whales2human/pull/42) (another
  voice and early coda endings) and
  [#177](https://github.com/DenisSergeevitch/whales2human/pull/177)
  (duration matching under overlap): different outcomes (ending, matching
  the caller's duration), not a directional tempo change.
- [#319](https://github.com/DenisSergeevitch/whales2human/pull/319)
  (interior click collisions) and
  [#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
  (excess of overlapping starts): where clicks fall, not how fast the
  recipient's coda runs.
- [#254](https://github.com/DenisSergeevitch/whales2human/pull/254),
  [#263](https://github.com/DenisSergeevitch/whales2human/pull/263),
  [#264](https://github.com/DenisSergeevitch/whales2human/pull/264),
  [#34](https://github.com/DenisSergeevitch/whales2human/pull/34) and
  [#269](https://github.com/DenisSergeevitch/whales2human/pull/269):
  the caller's tempo or regularity against reply timing or tempo
  matching. Here the cue is only whether another voice was clicking, not
  its tempo.
- Our own local results (reply latency after a matched, answered or
  larger caller; calling pace in both directions; recruitment; dive
  depth; movement after codas): none uses within-coda tempo as the
  outcome or overlap at onset as the cue.
