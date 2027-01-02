# How many mistakes erase an excess of role changes?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory measurement study. I know the data, previous results and the
elementary idea that inserting rows cannot remove an existing change.
No scores for the new edit thresholds yet. Codex proposed the comparison
and will implement and challenge it. No claim about a response or stage.

## A question about order

An alternating path with gaps can reward a second delay history
([#3674](../../theories/current/lag-memory.md)). Even granting the labels,
strict alternation is hard to restore
([#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)).
Yet on those same 14 dates @abarsegov
[found](https://github.com/DenisSergeevitch/whales2human/pull/3803#issuecomment-8115791195)
1,278 changes against 1,015.85 expected shuffling roles inside blocks.
The discrepancy disappears with a comparison preserving the rhythms
of both streams. This is a property of the ordered table. Even robust
excess would not demonstrate interaction. See the
[chance guide](../../theories/current/chance-summary.md) and
[#3813](https://github.com/DenisSergeevitch/whales2human/pull/3813)
on recovering counts with random audits.

Could we certify the *sign* of the excess without even knowing what the
missed calls were? How much safer would better source labels make it?
Unlike a count of repeats under strict alternation, each repair changes
the reference itself. We will compute the fewest events required to
reach zero or below, allowing an adversary to put them anywhere in the
panel. A bounded independent inventory of missing starts and doubtful
credits could then settle whether the sign survives.

## Spent sample

Use only the [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV at
aab40e2 by Assayag, Gero, Paradise and Diamant, fieldwork by DSWP,
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Link only. Use [#3803's selection](https://github.com/weals-theater/whales2human/blob/f4b8d93745f79c6fa53591446c32d1cffb64c91e/experiments/missing-roles/plan.md).
For each [date](../../tools/encounters.csv) take one tag, sw followed by
106a, 114a, 119a (2014), 061b, 078a, 085a, 090a, 091a, 097a, 100a
(2015), 103a, 115b, 133a, 134a (2016). Use these keys, not the mixed
Date strings. Keep other tags, S01, S06 and reannotations with each
date, do not score them. No fitting or held-out data. No cross-tag clocks.

Sort all rows per tag by decimal TsTo. Split at change of REC or gap
strictly over ten seconds. Drop all tied starts and anything outside
Focal 0.0 / 1.0, breaking the chain at each such row. Keep singletons.
Use no other fields or filters. Audit all exclusions. Stop and resolve
any discrepancy from 2,888 labels, 221 blocks and 1,278 changes.
These are retrospective labels, wearer credit vs all others.
No physical caller, listener, causal order, action or forecast horizon.
[Known faults](../../tools/known-faults.csv) include near doubles, shared
clicks, probable echoes, loudness effects, missing surface marks, local
role numbers and clock gaps. Keep the published order as the object
under test. No absence, direct path or coverage assumption.

## Score and predictions

For each block with counts a and b let S be the number of changes in
adjacent labels. Score S minus 2ab/(a+b), zero on an empty block.
Sum across blocks, retaining the same boundaries after editing. Compare
with the pooled shuffle using total counts, N total labels and E within-
block edges, expected changes 2ab E / [N(N−1)] when N ≥ 2. Recount
@abarsegov's two expectations before interpreting the new comparison.
Only the within-block score is the primary target.

One error costs one. No edits between blocks. For each regime find the
smallest budget admitting a nonpositive sum, including zero if already
nonpositive. Give minima just below and at the threshold, and check
attainment by rescoring a witness. All edited counts enter the mean.

1. **Missing only.** Insert any number of either label strictly between
   consecutive original positions, even in the same gap. No duration
   constraints or additions to singletons. No limit per block.
2. **Wrong only.** Flip any listed binary labels including endpoints.
3. **Mixed.** Spend one common budget on flips and insertions. Flip
   listed positions first. No advantage to flipping an insertion.
4. **Spurious only.** Remove listed positions at will, joining newly
   adjacent positions, allowing empty blocks. This is a separate stress
   for echoes. No combinations with other edits.

Prediction: the excess survives floor(N/20) missing marks but fails
within that many wrong labels, overall and after every date deletion.
Five percent is the error scenario in #3803, not measured recall. A
single violation retires this joint prediction. Also report if mixtures
cost strictly less than either alone. Give scores and thresholds by date
and after dropping each date. Repeat the two primary regimes omitting
all dates linked by modal wearer, one component at a time. Link dates
sharing modal nonblank Name on Focal 1.0 rows of any of the 22 tags
listed in [the manifest](../heard-call.sha256), breaking ties by first
input occurrence, taking transitive closure. These are deterministic
limits, no independent-edge probabilities.

Challenge the primary comparison by (i) allowing before edits any
disjoint adjacent swaps of original starts in the same block up to
20 ms apart for free, (ii) splitting at two and at thirty seconds
instead, and (iii) a negative control of two independent regular trains
with identical period 2 s, ten events each and phases 0 and 0.5 s in one
block. Report missing-only and wrong-only thresholds separately for each.
The control should have robust excess despite no reaction. Never use
these outcomes to rescue the prediction.

Minimize separately per block and cost using finite states for counts,
last role and changes, then allocate cost across blocks by convolution.
For missing marks test a shortcut using the most balanced attainable
composition without unnecessary extra switches. Use exact comparisons
or certify rounding. Cross-check against brute force on all binary words
through length six and budgets through three. Independently rebuild
the main sample, threshold and a witness. Report failures. Replay with
`python3 -I experiments/switch-margin/score.py S19A.csv`.
