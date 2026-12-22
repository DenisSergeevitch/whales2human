# Plan: does another whale follow the tag wearer's calling pace?

Frozen before any outcome was computed. Written 2026-12-20.

## Question

When the tag wearer has just been repeating its codas at a faster (or
slower) pace, is another voice's **next coda-to-coda period**
correspondingly shorter (or longer)? Does this hold beyond what that voice's
own previous period and the shared level of activity already predict?

Here the recipient is a non-wearer voice and the caller is the wearer. The
wearer's codas are recorded on its own tag. They are the best-attributed cue
in the dialogue table.

Two explanations predict different outcomes.

- **Pace following.** The other voice adjusts its calling period toward the
  wearer's latest period. Adding the wearer's latest period to the forecast
  lowers held-out error, and its coefficient is positive.
- **Own clock plus shared activity.** The other voice keeps its own period.
  Any similarity is already carried by its previous period and by how many
  codas recently finished. Adding the wearer's period does not lower
  held-out error.

## Units and data

- **S01** dialogues (Sharma et al. 2024, `sperm-whale-dialogues.csv`,
  SHA-256 checked against `experiments/inputs.sha256`). Development dates
  only, one tag each, as in `overlap.py`: 106a, 114b, 119b, 061b, 078a,
  085a, 090b. Rows on the other tags of those dates (106b, 114a, 119a,
  078b, 078c, 090a) are read **only** to flag cross-view duplicates. All
  other tags and the six later dates are not used, because the later dates
  are spent (F04).
- Coverage unit: one `REC`. Nothing crosses its boundaries.
- Reporting and split unit: recording date (7 dates).
- No S05 transfer. The birth encounter has no tag wearer, so the question
  "does another voice follow the wearer" cannot be posed there.
  The run therefore has **no independent confirmation set**. At best, a pass
  makes this a candidate for new recordings.

For each coda: role `r` (`Whale`, local label), start `s = TsTo`, end
`e = s + sum(ICI1..ICI_{nClicks-1})`.

## Caller, recipient, prediction time

- Caller **W**: role 1 (presumed wearer) in the same `REC`.
- Recipient **B**: each role ≥ 2 in that `REC`, taken separately.
- Event: each B coda `b_k` with a previous B coda `b_{k−1}` in the same REC.
- **Prediction time τ = e(b_k)**. Every feature uses only codas with
  end ≤ τ.

## Cross-view duplicates (before eligibility)

For each development date, compare every role-1 coda on the development tag
with every role-1 coda on the other tags of that date. A pair is a
duplicate view when the click counts are equal and every gap differs by at
most 2 ms. Flag the row on **both** sides. A case is blocked (`dup_block`)
if any coda it uses is flagged. That covers `b_{k−1}`, `b_k`, `b_{k+1}`, the
two cue codas `w_{j−1}` and `w_j`, and any coda counted in the activity
window. The script reports the flagged rows per tag and the cases removed.
As a sensitivity check, it also flags a match against **any** role on the
other tag.

## Eligibility (each event retained or excluded with exactly one reason, in this order)

1. `first`: no earlier B coda in the REC.
2. `prev_range`: `P = s(b_k) − s(b_{k−1})` outside 0.5–30 s.
3. `no_next`: no later B coda in the REC (outcome unknown, abstain).
4. `next_early`: next B start before τ.
5. `next_far`: `T = s(b_{k+1}) − s(b_k)` over 30 s (abstain; **not** coded
   as silence).
6. `no_cue`: W has no coda with end in (τ − 10 s, τ], or fewer than two W
   codas finished by τ.
7. `cue_range`: `Q = s(w_j) − s(w_{j−1})` for W's two latest finished codas
   outside 0.5–30 s.
8. `dup_block`: the case touches a flagged duplicate row.

Missing annotation is never coded as a value. Codas that serve only as
context are counted. The script prints a reconciled total over all rows
and over all B codas.

## Forecast

- Outcome `y = ln T`.
- Baseline: `ln P`; `ln(1 + n)`, where `n` is the number of codas by roles
  other than B that end in (τ − 10 s, τ]; and `ln` duration of `b_k`.
- Update adds `z = ln Q`.
- Ridge linear regression with an unpenalised intercept and λ = 1, on
  features standardised with training-fold means and SDs only.
- Leave one development date out. Score = MSE of `y` on the held-out date.
  Gain = MSE(baseline) − MSE(update). The seven date gains are averaged
  equally.

## Decision rule

Support for the candidate requires all of the following:

- (a) date-averaged gain > 0 **and** above the 95th percentile of 1,000
  within-REC shuffles of `z` (permute `z` among eligible events of the same
  REC and refit every fold);
- (b) gain > 0 on at least 5 of 7 dates;
- (c) `z` coefficient > 0 in at least 5 of 7 folds;
- (d) drop the date with the most scored events from **training and
  testing**, refit leave-one-out on the other six, and the date-averaged
  gain is still > 0.

**Fail** if (a) or (b) fails. **Inconclusive** if (a) and (b) pass but (c)
or (d) fails. If all four pass, the verdict is still only an **exploratory
candidate**, because there is no independent transfer set.

## Controls and checks (all reported)

- **Future-cue placebo.** Replace `z` with the log period of W's first two
  codas *starting after τ*. They are unheard at τ, both lie in the REC and
  their period is 0.5–30 s. Score the placebo beside the real cue on the
  same events. If the placebo does as well, the association is consistent
  with shared pace rather than following. It cannot identify a cause in
  either direction.
- **Third-voice rival.** On events where another non-wearer role C ≠ B also
  has two finished codas, with the latest ending in (τ − 10 s, τ] and a
  period of 0.5–30 s, compare adding the wearer's `z` with adding C's
  period instead, on the same events. This shows whether any gain is
  specific to the wearer or applies to any recent voice.
- **Power check.** Add synthetic following of 25% of the gap,
  `y' = y + 0.25 (z − ln P)`, and rescore once. The design should detect
  this.
- **Forward direction, descriptive.** Run the same code with role 1 as
  recipient and the most recently finished other role as caller. This
  allows a side-by-side direction comparison on the same recordings. It
  plays no part in the verdict.
- **Descriptive** median `T/P` by date when `Q < P` and when `Q ≥ P`.
- **Independent check.** A separately written implementation, working from
  this plan text, reproduces the counts, exclusions and per-date MSEs.

## Strongest rival and what this cannot exclude

The strongest rival is shared state. A burst of activity or a dive phase
can change every voice's pace together. The activity count and B's previous
period address this only partly. The placebo shows how much an unheard cue
carries, and the third-voice rival shows whether the wearer is special.

Non-wearer roles are local annotator labels. One role may pool several
animals, or one animal may get two labels. Role 1 is presumed, not
verified, to be the wearer. The tag records both voices, but that does not
show the recipient heard the wearer. No claim about identity, intent or
causation follows from a timing association.

## Data already examined

Many earlier PRs used the S01 development dates for other timing
questions, including #178, #189, #108, #104, #138 and #69. An earlier local
run of ours (auto-20261220-1754) used them for the opposite direction: the
wearer as recipient and another voice's period as cue. That run reported a
failed forecast. This test is therefore **exploratory**. Before freezing
this plan I looked only at structure: rows per tag and role, REC counts and
the S19A focal-by-role cross-tab. I computed no non-wearer period or cue
relation.

## Prior work checked

- **auto-20261220-1754** (local, not submitted): same pace quantity, with
  the **wearer as recipient**. Here the recipient is each non-wearer voice
  and the cue is the best-attributed voice. The recipient set, events and
  outcome differ. This is a new direction, not a reproduction.
- **#178** (phase response): the cue is *where* in B's cycle the caller's
  coda lands, not the caller's own period.
- **#69** (equal delays, May): forecasts the start from the delay between
  voices, not from the period.
- **#9, #34, #65**: tempo *within* a coda. **#177 / #34**: rubato,
  meaning coda duration.
- **#161** (run length) and **#131 / auto-20261220-1522** (calling again
  after a matched reply): different outcomes.
- **#108, #189, #45, #104, #124, #138**: latency after a single cue, not
  period matching.
- **#5, #6**: the wearer's own pace as a baseline for opening gaps within
  codas.

None tests whether a non-wearer voice's coda-to-coda period follows the
wearer's period.
