# Plan: does the tag wearer move its next click away from another whale's projected click?

Frozen before the scorer was written and before any outcome (the timing
of a wearer click compared with its own forecast) was tabulated against
any feature. The test is **exploratory**: every recording has been used
by earlier PRs for other questions (see "Data already examined"). It is
also an **independent check of #22** with a different method and more
dates (see "Prior work checked").

## Question

When two sperm whales produce codas at the same time, their clicks can
collide. A click is a short train of pulses lasting roughly 10 to 25 ms.
Two explanations make different predictions about where the tag wearer
puts its next click while another whale's coda is running:

- **Avoidance (a response to the other whale):** the wearer hears the
  other whale's last clicks and shifts its next click *away* from where
  the other whale's next click is due. If the other click is due slightly
  later, the wearer clicks a little earlier. If it is due slightly
  earlier, the wearer clicks a little later.
- **Own rhythm:** the wearer's next click follows its own coda rhythm.
  Any change during overlap, such as a general slowdown, does not depend
  on which side the other whale's click falls.

The two explanations differ in the **sign** of the shift, not in its
size. A general slowdown during overlap moves clicks later on both sides.
Avoidance moves them in opposite directions on the two sides.

**At each click of a wearer coda, does the side on which another voice's
next click is projected to fall predict the direction in which the
wearer's next click departs from its own rhythm forecast, beyond the
wearer's own rhythm and beyond any unsigned effect of a near collision?**

- Caller: any annotated non-wearer voice (`Focal` = 0) on the wearer's
  own tag. Role numbers are local. No identity is claimed.
- Recipient: the tag wearer (`Focal` = 1). On the wearer's own tag the
  arrival time of another whale's click is, to within a few
  milliseconds, the time at which it reaches the wearer's head. This is
  the reason for using only the wearer's own tag.
- Behaviour: the time of the wearer's next click within the same coda.
- Prediction time: `t0 = c_k`, the time of wearer click `k` on its tag
  (`TsTo` plus the stored gaps). All features and all eligibility checks
  use only clicks at or before `t0`, except (a) the existence of the
  target click `k + 1`, which is the outcome, and (b) the duplicate and
  echo flags, which are properties of whole rows and are rejected
  regardless of time.
- Horizon: the next wearer click, `c_{k+1}`.
- Unit: one opportunity = one wearer click `k` with `1 ≤ k ≤ n − 2`
  (0-based click index; the coda has a click before `k` and a click after
  it). Opportunities are clicks, not animals. Many come from one coda,
  one wearer and one bout. Group for scoring: recording date, taken from
  the S01 `DominicaCodas.csv` `Date` column joined on `codaNUM2018` (the
  most common date among the tag's joined rows). All tags of one date
  share a fold. Cluster for the null test: the wearer coda.
- **Expected direction: avoidance, a positive coefficient on `x`**
  (defined below). A negative coefficient (the wearer moving toward the
  other click) counts against the hypothesis, never as support.

## Definitions

- Wearer click times: `c_0 = TsTo`, `c_j = c_{j−1} + ICI_j`, from the
  stored decimal strings as exact fractions.
- Wearer forecast: `F_w = c_k + (c_k − c_{k−1})` (repeat the last gap).
- Outcome: `e = c_{k+1} − F_w`. The scored outcome is
  `y = clip(1000·e, −40, +40)` in milliseconds. Clipping limits the
  large departures at rhythm changes inside a coda (for example the
  long-to-short change in 1+1+3), which carry no information about a
  few-millisecond shift.
- Other voice candidates at `t0`: non-wearer rows on the tag that
  started in `[t0 − 10 s, t0]` and have at least two clicks at or before
  `t0`. For such a row let `o_j` be its last click `≤ t0` and `o_{j−1}`
  the click before. Its projected next click is
  `F_o = o_j + (o_j − o_{j−1})`. The row qualifies only if `F_o > t0`
  (the projected click has not yet been due). Whether the row actually
  continues is not used: neither the wearer nor the forecast can know it
  at `t0`.
- If several rows qualify, use the one with the smallest `|F_o − F_w|`
  (ties: the lower CSV line).
- `Δ = F_o − F_w`. Collision window `W = 25 ms` (exactly 1/40 s),
  chosen from the click duration, not from data.
- `near = max(0, 1 − |Δ| / W)` (0 to 1; computed exactly, converted to
  float at the end).
- Cue: `x = −sign(Δ) · near`. `x > 0` means avoidance would move the
  wearer's click later. `x < 0` means earlier. `x = 0` if `Δ = 0`, if
  `|Δ| ≥ W` or if no row qualifies.
- `other = 1` if at least one row qualifies, else 0. `other = 0` means
  "no annotated other-voice projection", never silence.

## Strongest competing explanations

1. **Own rhythm and general slowdown.** The wearer's gaps change with
   position in the coda, and any overlap might slow or speed the whole
   coda. The base model contains the wearer's last gap, its last change of
   gap, its position, `other` and the unsigned `near`. A slowdown or
   speed-up near collisions therefore enters the base model, and only a
   *signed* shift can improve on it.
2. **Annotation masking.** Faint clicks of another whale that coincide
   with the wearer's loud clicks may be missed. This removes some past
   other-voice clicks (fewer near collisions) but does not depend on the
   wearer's next click. A planned sensitivity analysis removes outcomes
   that fall within 5 ms of an annotated other-voice click.
3. **Echoes and duplicate views.** A surface echo of the wearer's coda
   annotated as another voice would follow the wearer at a fixed lag. A
   non-wearer row with the same click count as a wearer row on the same
   tag, every stored gap within 2 ms and a start within 1 s is flagged as
   echo-like. Any opportunity with a flagged row in its history is
   excluded.
4. **Coupling from the other side.** If the other whale adjusts to the
   wearer, that changes the other whale's future clicks, which never enter
   the features.

What the design cannot exclude: annotation effort, other unannotated
voices (the absence of a marked click is not silence), and posture or
depth, which are not modelled. Nothing here would show that the wearer
heard the other whale or intended anything.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise
  and Diamant (2026), retagged DSWP table, SHA-256 `17b37605…9856`:
  `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `codaNUM2018`.
- [S01](../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024),
  `DominicaCodas.csv`: only `Date`, joined on `codaNUM2018`.
- Hashes in `experiments/click-avoid.sha256`. The scorer refuses other
  bytes. No sensor data and no other sources are used.

## Data already examined

All S19A tags were used by earlier PRs and our own runs (timing, types,
vowels, overlap and tempo). For this plan we ran one feasibility count
with a rougher rule (`Whale` = 1, no duplicate or echo screen): 1,248
wearer clicks had another voice's projected click due after `t0`, 160 of
them within 25 ms, spread over 20 tags and 524 wearer codas, with sw061b
largest (538 and 64). We also counted rows with no `Focal` label (157,
all on sw133b), rows with more than 40 clicks (1), rows with a
non-positive stored gap (14) and the longest known coda (3.45 s). We
computed no outcome and no forecast error.

## Eligibility (every candidate counted once, first failing reason)

Candidates: for every `Focal` = 1 row with `n ≥ 3` clicks, the clicks
`k = 1 … n − 2`. Rows with `n < 3` contribute no candidates (counted
separately). History: rows on the same tag that started in
`[t0 − 10 s, t0]`, the target row included. **Stated assumption:** no
coda lasts 10 s or more. The scorer asserts that every row with a known
end lasts under 10 s.

1. `wearer clicks unknown`: the wearer row has more than 40 clicks or a
   non-positive stored gap. Missing gaps are never filled with 0.
2. `duplicate in target`: the wearer row is cross-view duplicate-flagged.
3. `duplicate in history`: any other history row is duplicate-flagged.
4. `echo in history`: any history row is echo-flagged.
5. `second wearer row running`: another wearer row in the history has an
   unknown end or a last click at or after `t0`.
6. `other clicks unknown`: a non-wearer history row has unknown clicks
   (over 40 clicks or a non-positive gap) and its last stored click is
   before `t0`, so its clicks up to `t0` are not all known.
7. `retained`.

**Cross-view duplicates.** A wearer row is flagged together with any row
on another tag of the same date with the same click count and every
stored gap within 2 ms (exact fractions). Both sides are flagged. The
scorer prints how many opportunities the duplicate rule removes (retained
without the flags, excluded with them), and how many of those have
`near > 0`.

The scorer prints the reconciled total (retained plus every exclusion
equals the candidates) by tag.

## Features and models

- `lg`: `ln(c_k − c_{k−1})` (seconds).
- `dr`: `ln((c_k − c_{k−1}) / (c_{k−1} − c_{k−2}))` if `k ≥ 2`, else 0.
- `first`: 1 if `k = 1`, else 0.
- `lk`: `ln k`.
- `other`, `near`, and the cue `x` as defined above.

`M0`: intercept + `lg`, `dr`, `first`, `lk`, `other`, `near`.
`M1`: `M0` + `x`.

Ridge linear regression fitted on training dates only. Each
non-intercept feature is standardised with the training fold's mean and
population SD (a feature with SD 0 in training is set to 0 in that fold).
The objective is `Σ_i (y_i − ŷ_i)² + Σ_j β_j²` (λ = 1, intercept not
penalised), solved exactly from the normal equations.

Score: leave-one-date-out mean squared error in ms² per opportunity.
`gain` = MSE(M0) − MSE(M1) (positive favours the cue).

## Verdict gates (all must pass for "supported")

- **G1 direction:** the standardised `x` coefficient is > 0 in the
  all-date fit of M1 and in every leave-one-date-out fold.
- **G2 held-out skill:** `gain > 0`, and per-date gain > 0 on at least
  half of the dates with at least 10 retained opportunities having
  `near > 0`.
- **G3 null:** one-sided p ≤ 0.05 for `S = Σ_i r_i · x_i`, where `r` are
  the residuals of the all-date M0 fit. Each null draw multiplies the
  `x` values of each wearer coda by an independent random sign (all
  opportunities of one coda share the sign). Under the own-rhythm
  explanation the side of the other click carries no information, so the
  sign is exchangeable. 10,000 draws, `p = (1 + #{S* ≥ S}) / (1 + draws)`.
  With zero draws p is unknown and G3 fails.
- **G4 dominant tag:** drop the date of the tag with the most retained
  `near > 0` opportunities from training **and** testing, then refit
  leave-one-date-out: `gain > 0` and the all-remaining fit's `x`
  coefficient > 0.

**Refuted** if the power check reaches at least 80% and any of these
holds: the all-date coefficient ≤ 0, `gain ≤ 0`, or `p > 0.05`.
Otherwise, if not supported, **inconclusive**.

**Power and direction checks** (synthetic, run by the scorer): keep the
real features and set `y* = clip(ŷ0_i + 5·x_i + r_π(i), −40, 40)`, where
`ŷ0` and `r` come from the all-date M0 fit and `π` permutes residuals
within date. This plants an avoidance shift of up to 5 ms. Over 20
seeded replicates (500 sign draws each), report the share passing
G1–G4. Repeat with `−5·x_i`: this reverse effect (attraction) must never
be "supported".

**Self-tests** check that an other-voice click after `t0` cannot enter
any feature while one exactly at `t0` can; that a projection already due
at `t0` does not qualify; that the nearest projection is chosen; that the
sign convention gives `x > 0` when the other click is projected earlier;
that a row with 41 clicks or a zero gap has unknown clicks; that a
flagged row anywhere in the history excludes the opportunity; that
duplicate flags mark both sides; that the echo flag works; that the
selection path counts every candidate once; and that the gates reject a
planted reverse effect and an unknown p.

## Planned sensitivity analyses (reported, not gates)

1. **Window:** `W = 15 ms` and `W = 40 ms`.
2. **Steady rhythm:** only `k ≥ 2` with `|dr| ≤ ln 1.2`.
3. **Masking-prone outcomes removed:** drop opportunities where
   `c_{k+1}` lies within 5 ms of any annotated non-wearer click on the
   tag (uses marks after `t0`, so it is a quality filter, not a
   forecast).

## Reporting

Counts by tag and date (candidates, each exclusion, retained, retained
with `near > 0`), the number of wearer codas, the share of `near > 0`
opportunities from the dominant tag, the mean clipped `y` on each side
(`x > 0`, `x < 0`) stratified by date and by tag, per-date gains, the
gates and the power checks. A second script, written separately from
this plan with its own parser, selection loop and solver for the **same**
objective, standardisation and features, must reproduce every retained
opportunity, its features and outcome, the coefficients and every gain
to within 1e-6.

## Prior work checked

- [#22](https://github.com/DenisSergeevitch/whales2human/pull/22) (T-22,
  "Predicting 5 ms more space between clicks increased error"): the
  closest test. It moved the forecast of the second voice a fixed 5 ms
  away from the other voice when the two projections were 2–25 ms apart,
  on the seven S01 development dates and the birth encounter. This plan
  differs in four ways. (1) Data: S19A on every date with wearer
  codas, including the dates outside the S01 development set; recordings
  overlap S01, so this is not biological replication. (2) Recipient: only
  the identified tag wearer on its own tag, where the arrival time of the
  other click approximates its time at the wearer. (3) Estimand: a learned
  signed shift with the unsigned collision effect in the base model, so a
  general slowdown cannot count as avoidance. (4) Null: a coda-level sign
  flip, plus a power check that says how large a shift could be missed.
- [#245](https://github.com/DenisSergeevitch/whales2human/pull/245)
  (projected click collision postponing the next series): the outcome is
  the start of the next coda, not the next click within a running coda.
- [#105](https://github.com/DenisSergeevitch/whales2human/pull/105)
  (entries between projected clicks): coda entry, not click placement
  within a coda.
- [#188](https://github.com/DenisSergeevitch/whales2human/pull/188),
  [#205](https://github.com/DenisSergeevitch/whales2human/pull/205) and
  [#447](https://github.com/DenisSergeevitch/whales2human/pull/447):
  moving a forecast away from projected collisions of echolocation pulses
  (Guadeloupe sonar, Hawaiian array). Different signal (sonar clicks, not
  codas), different population and no identified recipient.
- [#435](https://github.com/DenisSergeevitch/whales2human/pull/435) (our
  T-435, no 5% slowdown when the wearer starts into another whale's
  clicks): an unsigned tempo outcome over the whole coda at its onset.
  This plan is not a re-threshold or mirror of it. It asks whether click
  *placement* follows the *side* of a projected collision, which a tempo
  test cannot see because shifts on the two sides cancel. Any unsigned
  effect of the kind T-435 tested sits in the base model here.
- Our other local results (reply timing, type copying, run length,
  vowels, audience size, movement, dives): none uses within-coda click
  placement as an outcome.
