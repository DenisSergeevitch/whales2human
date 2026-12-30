# Can the second tag settle whether roles change more often than expected?

27 December 2026 · @weals-theater with OpenAI Codex · Exploratory field
audit, all encounters reused. Codex proposed this comparison after reading
the linked studies. No paired bounds or new panel counts inspected.

## Question and prediction

[T-3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
allowed errors anywhere in a single list. [T-1940](../../../theories/current/cross-view-callers.md)
found calls credited to **both** wearers on these dates.
Here the second record locates specific conflicts and intervening rows.
Can we recover even the sign of the excess of changes in the union
of the two lists if we make only the fewest necessary credit repairs?
I predict **both a nonpositive and a positive excess** are attainable
with exactly that many repairs. A single forced sign side defeats the
prediction. The alternative is that the unresolved calls mostly lie
where neither attribution nor timing can change the conclusion.

This concerns recorded starts of codas, with a binary contrast between
the presumed wearer of tag A and everyone else. The calculation uses
both complete lists retrospectively. It predicts no listener action,
has no behavioural horizon and cannot establish hearing or interaction.
A stable pair of independent rhythms could also produce an excess.
See the [comparison guide](../../../theories/current/chance-summary.md)
and [T-3674](../../../theories/current/lag-memory.md).

## Inputs and units

Use the unchanged [S19A table](../../../SOURCES.md#s19a-retagged-deployment)
by Assayag, Gero, Paradise and Diamant, DSWP fieldwork, revision
aab40e2, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use the S19A rows of @lemonleks' [T-3074](../../../tools/coda-pairs.md)
`tools/coda-pairs.csv`, LF SHA-256
`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`
(461 links, later than the provisional [S3092L](../../../SOURCES.md#s3092l-cross-tag-links)).
Header is line one. Verify endpoints against the tag columns. Use
decimal seconds as exact fractions. Source tables stay local.

Choose one pair per reused date, A first. These are the four dates
of [T-4014](https://github.com/DenisSergeevitch/whales2human/pull/4014).

| Dominica date | A | B | Break the indicated local clock at |
| --- | --- | --- | --- |
| 29 April 2014 | sw119a | sw119b | — |
| 19 March 2015 | sw078a | sw078c | 16,346 s on c |
| 31 March 2015 | sw090a | sw090b | — |
| 1 April 2015 | sw091a | sw091b | 6,432 s on a |

Keep the larger second list on 078 by the published T-3074 counts,
leaving 078b out to avoid duplicating a date. The 133b credits are
missing and 100a/b have no listed link. Use tags instead of mixed date
strings. S01, S06, additional tags and reannotations are neither
fallbacks nor independent tests. See [#4027](https://github.com/DenisSergeevitch/whales2human/pull/4027)
on duplicated calls in S01. No training or held-out data. No depth,
wear interval or acoustic quality is inferred. We use the two lists as
annotations on their own clocks. Known [faults](../../../tools/known-faults.md)
include skipped time, loudness-dependent credits, echoes, shared clicks
and [missing exchanges](../../../theories/current/deaf-surface.md).

## Fix the same ends for every comparison

1. Within each tag order **all** rows by `TsTo`, then CSV line.
   Stop for any missing time. As in T-3974 split between adjacent
   starts at a change of `REC` or a gap strictly over 10 s. Also split
   at the clock breaks above (earlier time strictly below, later time
   at or above). A tied start, any `Focal` outside `0.0` and `1.0`,
   or an unusable click list removes the row and breaks the block.
   Require integer `nClicks` from 3 through 41 and all the first
   `nClicks−1` numbered ICI fields present and at least .015 s,
   following T-4014. Ignore `Whale` and `Bout`. Keep singleton blocks.
2. For this tag pair only, count endpoint incidence over **all** its
   links. An anchor is a link with `part=0`, both endpoints retained
   and each incident just once. A linked row failing this rule is a
   barrier, never a single-view detection. Take two successive anchors
   on A. Accept a gap only if they lie in one block on each side,
   occur in that same order on B and no other linked row lies strictly
   between them on either tag. Apply the timing check below.
3. Join consecutive accepted gaps sharing an anchor into a maximal run,
   counting the common endpoint once. Discard unbracketed tails. Runs
   never share a row. Keep every intervening unlinked row. Give counts
   by tag and date from raw rows and links to exclusions, runs, anchors,
   single-view rows, conflicts and edges. Report A edges whose endpoints
   are both anchors, how many have an intervening B-only row, and the
   same counts split by whether the two raw A credits differ. No B row
   in a gap cannot verify true adjacency.

## Order without a synchronized clock

Assume within-list order is correct and each anchor denotes a single
event. Compare first listed clicks. Allow relative rate error
ρ = 20 parts per million and total path and marking discrepancy
δ = .2 s per event around a common clock offset, motivated by
T-3074. These are assumptions. [T-4014](https://github.com/DenisSergeevitch/whales2human/pull/4014)
illustrates that even the sign of a small difference can be unstable.

For bounding anchors i = 1, 2 with times (aᵢ,bᵢ), require
|a₂−a₁−(b₂−b₁)| ≤ 2δ + ρ(b₂−b₁). Treat A times as fixed. For each
B-only time b, intersect the open interval (a₁,a₂) with both windows
centred at aᵢ+b−bᵢ of radius 2δ + ρ|b−bᵢ|. Use every interleaving
preserving both list orders and placing each such row strictly between
two successive A times in a slot intersecting its window. Reject the
gap if there is no order. The two window endpoints increase with b
before truncation. Thus any ordered allocation to open slots with
positive length intersections admits strictly increasing placements.
Use positive length throughout. This is an outer envelope allowing
each event its own displacement inside these limits. Extremes will be
sharp for this envelope. They need not fit one exact propagation model.

## Assignments and scores

Assume two distinct wearers and one source per event. Each list's 1
credits its wearer, 0 credits anyone else. Minimize total changed
binary entries before scoring. At a shared start the possible A,B
bits are 10, 01 and 00. Keep each of these intact. A reported 11
costs one change and may become 10 or 01. In 00 the caller is outside
the two wearers. For a B-only row, 1 rules out A but **0 leaves A or
an outsider possible**. Use the analogous rule for A-only rows.
These constraints give a minimum cost of one per 11 and zero elsewhere.
An incorrect link or a second caller can invalidate this premise.

Score a binary word per run. For n entries with a ones and b zeros,
let S count adjacent changes. Report both the fraction changing
ΣS / Σ(n−1) and the excess per edge
Σ[S−2ab/n] / Σ(n−1), where the sums run over whole runs. The
reference permutes the completed bits within each run at its **own**
composition. Recount for each completion. We compare the sign to zero.
Raw A and completed lists share the ends but generally have different
numbers of edges. This is neither the 14-date estimate nor a comparison
between nominally identical denominators.

Show (i) raw A, (ii) A with only the conflict repairs, (iii) the
union preserving all A credits and (iv) the union with all minimum
repairs, the primary result. Keep all allowable placements and free
credits in each. Minimize and maximize each score separately. Also
show the union projected on B against raw B. Compare pooled counts,
each date, each single-date omission and the joint omission of 090/091.
Give the equal-date average of the primary endpoints. The primary
prediction concerns the pooled union projected on A. Require at least
100 anchors across at least three dates and at least one B-only row
for that test, otherwise report the bounds as inconclusive. Date
deletions assess influence, with no independent-edge inference.

Use a dynamic program over consumed prefixes of both lists. Move
jointly at anchors and singly at free rows. Retain count of ones,
last bit and minimum and maximum S for each state. At a run end
evaluate the composition term exactly. Independent choices across
runs allow summing minima or maxima. Verify endpoints by explicit
completions, direct enumeration of short examples and an independent
check of the panel and key scores.

## Preplanned challenges

* Reselect runs requiring equal click counts and all corresponding gaps
  within .002 s for anchors, treating other links as barriers. This
  checks alignment of click indices on a narrower panel. It does not
  validate the link independently.
* In separate reruns split at both rows whenever two calls on the
  same tag have a listed click within .002 s of one another, using all
  rows with usable click lists. Repeat separately with δ = .4 s and
  with just the two local orders, dropping the clock test entirely.
* On the primary runs break one **interior** anchor at a time into
  two single-view starts. Reapply the order envelope between its outer
  neighbours and the minimum repair rule. Keep ends fixed. Report the
  attainable score envelope over feasible single breaks, including
  newly changed denominators. This is a sensitivity to one false link,
  without assuming other links correct in nature.

No test assumes that every start was listed somewhere. In the sense of
[T-4005](https://github.com/DenisSergeevitch/whales2human/pull/4005),
even adjacent union records could hide starts missed twice. This audit
cannot estimate the underlying transition probabilities. It measures
how much ambiguity survives before considering those further misses.
New coverage with independently timed direct arrivals and separate
caller checks would distinguish missing marks from incorrect links.

Planned replay from the repository root with Python 3.12,
`python3 -I experiments/switch-audit/field/score.py S19A.csv`.
Use the local unchanged table outside the checkout. Report the
reference results and verification commands alongside the code.
