# Can pooling callers reverse excess changes with every binary label correct?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

An exploratory plan before computing the identity bounds. The known
[role-interval study](https://github.com/DenisSergeevitch/whales2human/pull/4275)
conditions the shuffle of two labels on occupancy. Here we keep
every observed bit, start, interval and block. We ask about a
**different target**, the ordinary fixed-count excess for the
underlying individual streams if one binary class pools voices.
The same records were used in
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and [#4398](https://github.com/DenisSergeevitch/whales2human/pull/4398).
[#4299](https://github.com/DenisSergeevitch/whales2human/pull/4299)
checks whether two dictionaries can agree after one-to-one
renaming on shared calls. A one-to-one change of names preserves
both counts and switches. A merger need not.

## A reason to ask

Consider an artificial binary order 100100. Credit all ones to A.
Both AXXAYY and AXYAXY have two calls each by A, X and Y. Both fix
the first zero as X and the last as Y. With starts at 0 through
5 seconds, a 2.5 s call starting at 2 s and every other duration
0.5 s, neither arrangement overlaps a voice with itself. There
must be at least two other voices in this example. The binary
excess is +1/3, the individual excesses −1 and +1.

This example motivated the plan. We know the binary comparison
after the recent [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389)
cut, and that some intervals of zeros overlap. We have not
computed how much splitting a pooled role can change the score
on these records. Independent attribution **within** the pooled
class would distinguish the reconstructions. No known listener,
cue, change of behavior or response time is proposed. This audit
concerns a measurement needed before interpreting a turn.

## What counts as a possible assignment?

Use the screened blocks below. All Focal ones in a piece are one
speaker. Each zero belongs to some other speaker. Any number of
pieces may reuse a speaker, but all constraints and counts are
local to a piece. We assert no persistent name or identity across
a break. A stream cannot contain two intervals that overlap.
An interval runs from the first to the last click. Equality of an
end and a later start is allowed. Check nonadjacent pairs too.

Let w be the maximum number of zero intervals active together in
a piece, using half-open intervals. At least w other streams are
necessary. In the **primary** model allow at most max(2,w) others
in that piece. This permits two even when only one is required,
and makes no piece impossible just because more are concurrent.
It is not a two-companion cap across all observations.

For a piece of length n with identity counts aᵢ, let S count
adjacent changes and U = n − Σaᵢ²/n. U is the exact mean over
all permutations at these counts. Sum D = S−U over pieces.
The physical nonoverlap rule constrains the reconstruction,
not the reference distribution. The result is a contrast with
a simple shuffle. Ordinary timing can affect that contrast, as
in the [chance guide](../../theories/current/chance-summary.md).
No random ordering in nature is assumed.

Measure dispersion H by counting zeros outside the most frequent
other identity in each piece and summing. If there are no zeros
the local cost is zero. Ties for the maximum give the same cost.
This need not count errors in any recorded bit.

## Prediction and stopping rule

Find the first feasible H and the **smallest H allowing D ≤ 0**.
At that second threshold, choose assignments minimizing D. Retain
the vector of other-speaker counts in every piece, including the
same identities up to permutation, and maximize D at those counts.
If several minimizing vectors exist, choose the one permitting
the largest such maximum over the panel.

**Prediction.** On the screened panel and after removing the
largest original date, the binary D is positive. The smallest H
permitting nonpositive D strictly exceeds the minimum required
merely to achieve nonoverlap. At that threshold the same per-piece
counts permit **both a strictly negative D and a strictly positive
D**. Require every clause on both panels. A missing threshold,
equality instead of either strict inequality, or any other failed
clause defeats the prediction. Failure of the selected counts to
show two signs leaves other count vectors open. Insufficient
input or a failed arithmetic check requires resolution before a
numerical verdict.

## Pinned inputs and selection

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant,
external CSV SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Project tables at this revision have SHA-256 below after normalizing
CRLF to LF. Source terms unclear. No raw rows, names, tag identifiers,
annotations by individual or reconstructed orders are distributed.

| Table | SHA-256 |
| --- | --- |
| [Register](../../tools/encounters.csv) | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| [Links](../../tools/coda-pairs.csv) | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| [Faults](../../tools/known-faults.csv) | `c3da4f79ec00c3c7a4d67dbc02cc7f1e74b727e817de44e3d68b1fb64b58d1b0` |

1. Take the first S19A tag in register order on each of all 14
   reused date groups. Resolve unique suffixes. All simultaneous
   views, shared excerpts and reannotations stay with that group.
   No training, reserved dates or independent replication.
   Sort by decimal TsTo, then CSV line, header 1. Break at each
   recording change, gap greater than ten seconds or omitted row.
   Exclude all tied starts on each tag and rows without numeric
   Focal 0 or 1. Require 2,888 listed starts. Fix the largest date
   by this size, earliest for a tie.
2. As in [#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275),
   require integer nClicks from 3 to 41 and the first nClicks−1
   gaps present, each at least 15 ms. Add these to TsTo for the
   click times. Within each original block flag both valid marks
   if any clicks across them differ by ≤1 ms or if starts differ
   by ≤1 s with equal click count and all corresponding gaps within
   2 ms. Also flag both endpoints of every S19A link with nonzero
   part or Focal 1 on both views, and exclude rows at or after the
   skipped-seconds breaks listed in the fault table. Remove this
   union with the invalid entries and split at each removal.
   Require 2,393 rows. Require no two ones in a piece to overlap,
   or report the incompatibility and stop.
3. Apply [@egbred's late-assignment cut](https://github.com/egbred/whales2human/blob/c31810c3b0220c3c21eae66557e46fc43b7c6f24/experiments/tag-off/late-codas.md).
   Find the unique tag in the source with 50 ones, 25 of those
   and 34 zeros at or after 30,625 s. Exclude its ones from that
   instant inclusive and split there. Retain singletons. Require
   2,368 starts with 935 changes in the binary classification.
   This audit leaves occupancy across separate pieces open.
   The largest-date omission also drops two disputed endings.

## Competing explanations and sensitivity

On both panels report these comparisons.

* Allow only w other voices, then allow max(3,w). Compare the
  primary budget with the same cap per piece but no occupancy
  restrictions on zeros. Also give a genuine two-companion cap
  on the common subset with w ≤ 2, reporting exclusions.
* Remove the number ceiling entirely. Compute the sharp minimum
  over all assignments and the least H permitting erasure. Compare
  the minimum without occupancy. As a control, retain every
  distinct identity count within the chosen primary minimum and
  verify the second assignment directly. Break contributions
  down by date rank and leave out each single date in turn.
* For a partial identity check use [@lemonleks's links](../../tools/coda-pairs.md)
  to the second S19A view in register order on each date that has
  one. Ignore additional views. Use a link only when part is zero,
  the selected zero has exactly one such partner on the second
  view, the partner is binary, has a unique start, passes the
  click validity rule in step 2 and is before any skipped-seconds
  break or affected late cutoff. If its Focal is one, assign
  the first-view zero to the second tag wearer B. If zero, exclude
  B. This is hypothetical, conditional on correct matching and
  both binary credits. B need not be active in the piece if there
  is no positive constraint. If B is active, count it inside the
  cap. Keep B's count fixed separately in the paired-sign test.
* Count conflicts with this extra information under the primary
  cap. Do not silently release any constraint. Compare the minimum
  and first costs on exactly the feasible pieces with and without
  the extra labels. Also report the minimum on just those feasible
  pieces with any forced B. Repeat using only links flagged
  usual_rule 1. Treat the identity sensitivity as unresolved when
  fewer than three groups retain a forced B on the relevant panel.
  The two views are never two observations of a turn.

We do not use names or local speaker numbers. Those numbers can
restart, labels may depend on loudness, gap coverage fails near
the surface and one other view lacks binary labels throughout.
Receive times need not be emission times across sources. Echoes,
missing starts and disputed call boundaries may defeat the physical
interpretation. No unrecorded events, clock changes or corrections
to Focal are included. A separate actual speaker cannot be inferred
from simultaneous intervals alone without direct paths and reliable
segmentation.

Use exact scores, verify reconstructions and enumerate short
examples with and without overlap and partial labels. Check the
main threshold by a second algorithm and compare the unrestricted
minimum with a separate derivation. Report any changed rule or
counterexample. No significance search or unblinded test split.
