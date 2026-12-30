# How many role changes are expected when a caller cannot overlap itself?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory plan before computing the constrained counts.** In
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
there were 1,278 changes against 1,015.85 expected on a uniform shuffle.
But that shuffle may give one animal two codas in progress at once.
How much of the excess survives if every shuffled sequence must be
possible under the same restriction on a single caller?

We have already seen the ordinary scores and error thresholds in
[#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142)
and [#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238).
The [guide to joining](../../theories/current/joining-summary.md),
[the guide to comparisons](../../theories/current/chance-summary.md),
@vezmenov's [first free track example](../../theories/current/role-free.md)
and [T-218](../../theories/failed/fixed-roles.md) warn how timing
can shape labels. T-218 exchanged whole patterns between clusters to
measure delayed pairs. [#4233](https://github.com/DenisSergeevitch/whales2human/pull/4233)
kept roles fixed and moved codas to measure a tempo contrast. Here
the marks stay fixed and the role order can change. Every labeling
meeting the count and occupancy rules has equal weight, even ones
with new patterns inside a cluster.

## Prediction and decision

For a block with a ones and b zeros let s count changes between
consecutive starts. Compare the sum S of s with two sums of means,
U for unrestricted uniform labeling (2ab/(a+b) per block) and F for
labeling under the single-caller restriction on ones below.

**Prediction.** On screened blocks with admissible observed labels,
at least half of the excess is removed by this restriction alone,
i.e. 2(F−U) ≥ S−U. Require S > U and at least 100 changes across
at least five dates with changes, both on the panel and after removing
the date with most rows in the original roster (earliest date for a
tie). An inadequate denominator or S ≤ U leaves the reduction
undefined. If defined, missing the inequality on either panel defeats
the prediction. Half is a substantial change in baseline, not a fitted
cutoff. Report the residual sign even if the prediction fails.

This is retrospective, with no identified sender, listener, cue,
behavioral forecast or response horizon. Each mark is a listed coda
at one receiver. A one is Focal 1, a zero pools the remaining binary
labels. As a *scenario*, one stream can produce only one coda at
a time. A common direct path with subsonic motion preserves emission
order within one stream. Across sources, arrivals need not be in
emission order. Echoes, broken or interleaved calls, contested marks,
multiple sources and labeling by loudness could defeat this model.
Time between consecutive calls of one animal may matter well beyond
the last click. This uniform distribution represents a labeling rule,
with no guarantee of exchangeability in nature.

## Frozen roster and checks

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant,
original retagged CSV SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use these project files (SHA-256 after CRLF to LF) from the plan
revision. No other recordings or models. Share code and aggregates
only. Terms for the data are unclear.

| File | SHA-256 |
| --- | --- |
| [Register](../../tools/encounters.csv) | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| [Pairs](../../tools/coda-pairs.csv) | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| [Known faults](../../tools/known-faults.csv) | `c3da4f79ec00c3c7a4d67dbc02cc7f1e74b727e817de44e3d68b1fb64b58d1b0` |

1. Take every register date with S19A and its first S19A view in
   register order, resolving suffix to the unique Tag. All 14 groups,
   including alternate spellings and any reannotations, are already
   used. No training or held-out split. Sort by decimal TsTo, then
   CSV line, header 1. Break at each excluded row. Exclude all tied
   starts on a tag and any row without numeric Focal zero or one.
   Also break at REC changes and gaps strictly over ten seconds.
   Include singletons. Stop if this does not yield 2,888 rows in 221
   blocks with 1,278 changes, as in #3974.
2. As in [#4224](https://github.com/DenisSergeevitch/whales2human/pull/4224)
   use integer nClicks from 3 to 41 and the first nClicks−1 numbered
   gaps, each present and ≥15 ms. Add these to TsTo successively for
   the click times. Discard invalid rows. Before any other screening,
   compare every pair of valid rows in each original block. Flag
   **both** if any clicks differ by ≤1 ms or onsets differ by ≤1 s
   with equal click count and every corresponding gap differing by
   ≤2 ms ([shared clicks and echoes](../../theories/current/second-voice.md),
   [copy screen](../../theories/current/role-free.md)).
3. Also flag both rows of every S19A link in
   [@lemonleks's list](../../tools/coda-pairs.md) credited to Focal 1 on
   both views, and both endpoints of any S19A link with nonzero part.
   Use even the other tags' unscreened labels for this check only.
   Omit rows at or after the listed time breaks in s06-skipped-seconds
   of known faults, using Tag suffixes and TsTo. Drop flagged rows.
   Split at each removal, retaining singletons. A gap does not imply
   silence. Report all losses and a second run with only validity and
   the initial roster rules imposed. The date omissions include
   dropping the date flagged for two missing clicks in known faults.
4. Occupancy runs from first to last annotated click. For i before j,
   a conflict occurs when the end of i is strictly later than the start
   of j, including nonadjacent pairs. In F no two ones can conflict.
   Drop each whole surviving piece whose observed labeling violates
   this rule. Count violations and compute S,U,F on identical support.
   For a separate, stronger scenario forbid conflicts of two zeros as
   well. Recheck all three means on this subset and add the mean
   under both restrictions. No claim that all zero labels refer to
   the same whale.

## Exact comparison and stress tests

Count assignments by dynamic programming, retaining the number of
ones, previous label and which roles are still occupied at each onset.
Within a piece preserve the total number of ones. Pieces are independent
under this reference. Compute exact switch distributions and the
probability of at least the observed total under F. Report how many
pieces allow a different score. Check tiny cases exhaustively, including
an interval containing two shorter ones, touching endpoints, unusable
labels, constant streams and multiple disconnected parts.

For the screened panel repeat after weakening the conflict condition
to end minus next candidate start >20 ms for **all** pairs, allowing
10 ms uncertainty per endpoint as a sensitivity scale. Separately
repeat F with the original strict overlap rule and fix the number of
ones in each successive group of 12 rows within a piece, including the
short final group. Conflicts and changes continue across group edges.
This tests uneven activity over time. Give the corresponding unconstrained
mean with the same local counts. Give date contributions and leave out
each date and each maximal run of successive calendar dates in turn.
These removals check concentration. The exact conditional tail describes
this reference only. The reused recordings cannot establish biological
replication or the absence of shared misses.
