# Plan: does the wearer follow another whale's calling pace?

Frozen before any outcome was computed. Written 2026-12-20.

## Question

When another local role is calling codas at a faster (or slower) pace,
is the tag wearer's **next coda-to-coda period** correspondingly shorter
(or longer), beyond what the wearer's own previous period and the shared
level of activity already predict?

Two explanations predict different outcomes.

- **Pace following.** The wearer adjusts its calling period toward the
  period it has just heard from another whale. Adding the other role's
  latest period to the forecast lowers error and its coefficient is
  positive.
- **Own clock plus shared activity.** The wearer keeps its own period. Any
  similarity between the two paces is already carried by the wearer's
  previous period and by how many other codas were recently finished.
  Adding the other role's period does not lower error on held-out dates.

## Units and data

- **S01** dialogues (Sharma et al. 2024, `sperm-whale-dialogues.csv`,
  SHA-256 checked against `experiments/inputs.sha256`). Development:
  the seven development dates, one tag each, as in `overlap.py`:
  106a, 114b, 119b, 061b, 078a, 085a, 090b. Rows on other tags are
  counted and not used. The six later dates are **not** used (spent).
- **S05** Haifa annotations (Aluma et al., 2023 birth encounter,
  separate team and year), scored once as a transfer after the model is
  frozen on all seven development dates. One encounter; the 17
  `Recording` values are the reporting units.
- Coverage unit: one S01 `REC` or one S05 `Recording`. Nothing crosses
  its boundaries.

For each coda: role `r` (S01 `Whale`, S05 `SegmentWhale`, local labels
only), start `s` (`TsTo` / `TfS`), end `e = s + sum of its ICIs`
(trailing zero ICIs dropped; S01 uses the first `nClicks − 1` ICIs).

## Caller, recipient, prediction time

- Recipient **B**: S01 role 1 (presumed wearer). S05: every label in
  turn (no wearer exists).
- Caller **A**: the other role whose latest coda *finished* (end ≤ τ)
  most recently. Ties broken by later start then lower label.
- Event: each B coda `b_k` with a previous B coda `b_{k−1}` in the same
  coverage unit.
- **Prediction time τ = e(b_k)**, the end of B's current coda. Every
  feature uses only codas with end ≤ τ.

## Eligibility (each B coda is retained or excluded with exactly one reason, checked in this order)

1. `first`: no earlier B coda in the unit.
2. `prev_range`: previous period `P = s(b_k) − s(b_{k−1})` outside 0.5–30 s.
3. `no_next`: no later B coda in the unit (outcome unknown, abstain).
4. `next_early`: next B start before τ (B overlaps itself).
5. `next_far`: next period `T = s(b_{k+1}) − s(b_k)` over 30 s (abstain; not coded as silence).
6. `no_caller`: no other role has a coda finished by τ whose end lies in
   (τ − 10 s, τ], or that role has fewer than two codas finished by τ.
7. `cue_range`: the caller's latest period `Q = s(a_j) − s(a_{j−1})`
   (its two latest codas finished by τ) outside 0.5–30 s.

Missing annotation is never coded as a value. An event without an
annotated next B coda is unknown and abstains. Non-B codas are counted
as "context only". The script prints a reconciled total.

## Forecast

- Outcome `y = ln T`.
- Baseline features: `ln P`; `ln(1 + n)` where `n` is the number of
  other-role codas ending in (τ − 10 s, τ]; `ln` duration of `b_k`.
- Update adds `z = ln Q`.
- Ridge linear regression, intercept unpenalised, λ = 1 on features
  standardised with training-fold means and SDs only.
- Split: leave one development date out. Score = mean squared error of
  `y` on the held-out date. Gain = MSE(baseline) − MSE(update). Average
  the seven date gains equally.

## Decision rule

Support requires all of:

- (a) date-averaged gain > 0 **and** above the 95th percentile of 1,000
  within-unit shuffles of `z` (permute `z` among eligible events of the
  same REC, refit every fold);
- (b) gain > 0 on at least 5 of 7 dates;
- (c) `z` coefficient > 0 in at least 5 of 7 folds;
- (d) dropping the date with the most scored events from **training and
  testing** and refitting leave-one-out on the other six still gives a
  date-averaged gain > 0.

**Fail** if (a) or (b) fails. **Inconclusive** if (a) and (b) pass but
(c) or (d) fails, or if development passes and the S05 transfer gain
(recording-averaged, recordings with ≥ 10 events) is ≤ 0.

## Controls and checks (all reported)

- **Future-cue placebo.** Replace `z` by the log period of the caller
  role's first two codas *starting after τ* (unheard at τ; both within
  the unit, period 0.5–30 s). Same scoring on the events where it
  exists, beside the real cue on those same events. If the placebo does
  as well, any association is consistent with shared pace rather than
  following; it cannot identify a cause either way.
- **Power check.** Add synthetic following of 25 % of the gap between
  the caller's and B's log periods, `y' = y + 0.25 (z − ln P)`, and
  rescore once. The design should detect this.
- **Descriptive** median `T/P` by date when `Q < P` versus `Q ≥ P`.
- **Independent check.** A separately written implementation from this
  plan text reproduces counts, exclusions and per-date MSEs.

## Strongest rival and what this cannot exclude

Shared state (a burst of activity, a dive phase) changes both whales'
pace together. The activity count and B's previous period address it
only partly; the placebo shows how much a non-heard cue carries. Local
roles may pool several animals; the caller's period may mix voices.
Role 1 is presumed, not verified, to be the wearer. A recorder hearing
a coda does not show the wearer heard it. No claim about identity,
intent or causation follows from a timing association.

## Data already examined

The S01 development dates and S05 have been used by many earlier PRs
for other timing questions (#178, #189, #108, #104, #138). This test is
therefore **exploratory** on S01; S05 is a different encounter but has
also been used before for other questions. Before freezing this plan I
looked only at structure: row counts per tag, `REC` names, role labels
and S05 recording spans. No B periods, caller periods or their relation
were computed.

## Prior work checked

- **#178** (phase response): cue is *where* in B's cycle the caller's
  coda lands; outcome `ln(T/P)`. Here the cue is the caller's own
  coda-to-coda **period**, a different quantity, scored as a held-out
  forecast.
- **#69** (equal delays, May): forecasts B's start from the delay between
  voices, not from the caller's period.
- **#9, #34, #65**: tempo *within* a coda (opening span, rubato, median
  click interval). Here the pace is between codas.
- **#108** (recent entry, early return), **#189** (identity coda,
  latency), **#104 / #124 / #138** (reply gaps): latency after one cue,
  not period matching.
- **#161** and local 1620 (run length), local 1522 / #131 (calling
  again): different outcomes; those also coded absence, which this plan
  avoids by abstaining.
- **#6, #5**: repeating the wearer's own pace within codas; here B's own
  previous period is the baseline.
