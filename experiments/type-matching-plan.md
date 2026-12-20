# Plan: does B copy the coda type it has just heard from A?

Frozen before computing any outcome. Owner @hege17, analysis by Claude
(Anthropic, Opus 5.5) working autonomously from the README prompt.

**Status: exploratory on the development dates.** The seven development tags
were used by earlier work for other endpoints, including the type-switch test
[T-135](../theories/failed/type-switch.md), which put "A's coda already matches
B's previous coda" into its baseline but never tested copying itself. Before
writing this plan I had looked only at the [S19A](../SOURCES.md#s19a-retagged-deployment)
column names, row counts per tag and date, role-label counts and the overall
frequency of the 23 expert type labels (`1+1+3` is 55% of all rows). I had not
looked at any sequence, any pair of neighbouring types or any match rate.

## Related open work

[#252](https://github.com/DenisSergeevitch/whales2human/pull/252) (@yesetsissenov,
open) asks whether the caller's coda *click-count class* predicts the reply's
class on S01, against the recipient's previous class, and reports a retired
rule (gain −0.00488, 2/7 dates). I found it after freezing the design above and
before scoring. This test differs in ways that could change the answer:
expert rhythm labels (`guy_coda_type`, so `1+1+3` and `5R1` are different types
although both have five clicks); a shared-state baseline built from the recent
mix of *all* roles' types; decoys that replace only the cue while keeping every
baseline feature, so recipient-history strata are preserved (the issue raised
in review of #252); an older-cue control; and a transfer date outside S01.
Agreement would be an independent re-check with a different type definition,
not a replication on new encounters.

## Question and the two explanations

Role A ends a coda of type `t`. Within seconds another role B starts a coda.
Is B's coda of type `t` more often than B's own habits and the shared bout
repertoire predict?

- **Copying (tested).** B's choice depends on the specific coda it has just
  heard. The latest A coda carries information beyond the recent mix of types.
- **Shared state (strongest rival).** Both animals draw from the same slowly
  drifting repertoire (bout, context, clan, vocal "style"). Then the latest A
  coda is just one sample of that state. Its information about `X_B` is already
  in B's previous coda and in the recent mix of all roles' types, which
  *includes* the latest A coda.

The two predict different results for three comparisons on the same cases:

| Comparison | Copying predicts | Shared state predicts |
| --- | --- | --- |
| Latest A type added to own-history + recent-mix baseline | gain > 0 | gain ≈ 0 |
| Latest A coda vs A's previous coda (`P_A`) as the cue | latest > previous | similar (latest at most slightly fresher) |
| Latest A coda vs a decoy A coda from the same recording, ≥ 60 s away | latest > decoys | latest ≈ decoys after the baseline |

A future placebo (A's first coda starting at or after `X_B`) is reported only
as a secondary check, because A may be answering B ([T-135](../theories/failed/type-switch.md#what-the-future-placebo-can-and-cannot-show)).

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table (Assayag, Gero,
  Paradise, Diamant 2026; Dominica Sperm Whale Project recordings),
  SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Fields used: `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1…`, `Whale` (local role),
  `guy_coda_type` (expert rhythm type). No row is redistributed.
- Recording segments are `REC`. Roles are local to a `REC`. They are annotation
  labels, not identified animals, and a role may pool whales.
- **Development:** one tag per date, the seven launch tags used in
  `experiments/overlap.py` and T-135: 106a (2014-04-16), 114b (2014-04-24),
  119b (2014-04-29), 061b (2015-03-02), 078a (2015-03-19), 085a (2015-03-26),
  090b (2015-03-31).
- **Transfer, scored once with the frozen model:** sw103a, 12 April 2016, a date
  absent from S01. Others have used sw103a for other endpoints, never for type
  copying, and I have not looked at it.
- **Spent S01 dates** (2015-04-01 onward, F04): sensitivity only, never used for
  a decision. Tags 091a/b, 097a, 100a/b, 115b, 133a/b, 134a; one tag per date,
  the one with most rows.
- [S05](../SOURCES.md#s05-birth-encounter) would be a second transfer, but its
  Google Drive host is not reachable from this workspace. Recorded as a gap.

## Type

- **Primary:** `guy_coda_type`, the expert rhythm label (23 labels).
- **Secondary:** click count `n` (T-135's primary type), to check that the
  result is not a property of the expert labelling.

## Who qualifies and when to abstain

For every coda `X_B` on a scored tag, in this order (the first failing rule is
recorded, so counts reconcile to all rows):

1. `X_B` has 3–12 clicks, every gap 0.02–1.5 s, and a type label.
2. `P_B`, B's previous coda in the same `REC`, exists, is eligible and started
   at most 30 s before `X_B`.
3. `C_A` is the latest-*ending* coda of any other role that ends at least
   0.5 s before `X_B` starts. It must start after `P_B` starts, end at most 10 s
   before `X_B` starts and be eligible.
4. No coda of any role starts in the 0.5 s before `X_B` (the cue may not be
   the latest thing B could hear).
5. Possible duplicate view: `C_A` has the same click count as `X_B` or `P_B`,
   every gap within 3 ms and starts within 1 s. Abstain.
6. `P_A`, A's previous coda in the `REC`, exists, ended before `C_A` started,
   started at most 30 s earlier and is eligible (needed for the older-cue
   control; requiring it keeps all comparisons on the same cases).
7. Disputed wearer credit: a role-1 coda that has an equal-length role-1 coda
   with every gap within 2 ms on another tag of the same day (T02/T-135 screen,
   applied to all S19A tags). Abstain if `P_B`, `C_A`, `P_A` or `X_B` is flagged.

## Models and score

Conditional logit over the type labels seen in the training dates plus an
"other" class. For candidate type `k`:

- **Baseline:** `u_k = a·log p_k + b·[k = type(P_B)] + c·log m_k + d·log s_k`
  - `p_k`: training-date frequency of `k` (add 0.5).
  - `m_k`: share of `k` among *all roles'* eligible codas that ended in the
    120 s before `X_B` minus 0.5 s, including `C_A` (add 0.5 pseudo-count per
    class, normalised).
  - `s_k`: the same over B's own codas only.
- **Cue model:** baseline `+ g·[k = type(C_A)]`.
- Fit by maximum likelihood (small L2 penalty 0.01 on all weights) on training
  dates only. Leave one development date out. Score held-out log loss in bits
  per opportunity. **Gain** = baseline loss − cue loss. Average within each date,
  then equally across dates.

## Controls (same cases, same baseline, cue indicator replaced)

1. **Older cue:** `[k = type(P_A)]`.
2. **Decoy rotation:** for each case draw one coda of any non-B role from the same
   `REC` whose start is at least 60 s from `X_B`'s start and that is eligible.
   200 draws, fixed seed 20261220. Cases with no possible decoy are dropped from
   this comparison only (the real gain is recomputed on the same reduced cases)
   and their number is reported.
3. **Future placebo (secondary):** A's first coda starting at or after `X_B`'s
   start, within 30 s, eligible.

## Decision rule on development (all exploratory)

- **Refuted** if the date-mean gain is ≤ 0.
- **Candidate copying effect** only if all hold:
  1. date-mean gain ≥ +0.01 bits;
  2. positive gain on at least 3 of the dates with ≥ 20 cases;
  3. the real gain exceeds at least 95% of the 200 decoy gains on the
     decoy-eligible cases;
  4. the real gain exceeds the older-cue gain on the same cases.
- Otherwise **inconclusive**, compatible with shared state.
- Uncertainty: sign-flip test over dates and a bootstrap over dates (2,000
  resamples) for the date-mean gain; also report the result without 2015-03-02,
  which will dominate the case count.

## Transfer

Refit the frozen specification on all seven development dates. Score sw103a
once: gain, decoy rank and older-cue comparison. Transfer supports copying only
if gain > 0 and conditions 3 and 4 hold. One date is one encounter; it cannot
by itself replicate anything.

## Descriptive outputs

Raw match rate `type(X_B) = type(C_A)` against the baseline model's expected
match probability; match rate by reply latency (`X_B` start − `C_A` end, ≤ 2 s,
2–5 s, 5–10 s); the 2×2 of match vs `type(P_B) = type(C_A)`; and a table of
cases where the cue model's change in probability was largest in each
direction, with row locators (header is row 1).

## Independent check

A second, separately written script recounts the opportunities and the raw
match counts directly from the CSV rows without the model code.

## What this cannot show

That B heard A (0.5 s margin and partial annotation), that roles are distinct
animals, or that matching has a meaning. A positive result would show
predictability beyond the stated baseline, not causation.
