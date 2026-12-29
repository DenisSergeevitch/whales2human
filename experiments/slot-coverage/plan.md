# Can a second recorder force two missing starts in one gap?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory audit on used recordings, before the new counts.** The cheap
checks in [#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142)
depend on how many true starts can lie between two listed starts.
[#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) found
large gaps between tables, including whole absent bouts, on these same
Dominica recordings. We ask whether extra starts are forced **inside the
fixed blocks** of #4142 even after giving the competing explanation every
permitted reassignment of the second list. A new reconstruction can test
that claim without providing new encounters.

## Before scoring

The 14 dates, 221 blocks and 2,888 rows of
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and #4142 are known. In a narrower paired exercise for
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
we already saw 364 adjacent primary pairs with both endpoints shared,
only one with a second-list row between. We also know the published
[link totals](../../tools/coda-pairs.md) and that another annotation
of both recordings need not supply an independent missing call.
Here the two shared endpoints may enclose any number of rows on either
side. New questions concern competing assignments across adjacent
slots, unknown time positions, and how much of the original panel
those bounds can cover. No model will be fitted.

My primary forecast is that the **minimum** number of omissions beyond
one per slot, summed over the qualified primary intervals below, will be
at least three. This would challenge even the two-extra allowance in
#4142 conditional on genuine distinct auxiliary events and the clock
model. Fewer than three defeats that forecast on these tables. Report
separately whether one extra is forced, and whether even the **maximum**
among these witnesses allows three. With no qualified observations report
an empty test. A failed search is never a certificate of completeness.

There is no identified sender, listener, behavioral outcome, horizon
or prospective prediction. A start means an annotated first arrival.
We do not know that the same animal heard it, that a signal was direct,
or that different marks came from different animals. A second recorder
can have extra or split annotations, echoes, bad links or correlated
misses. Our calculation is conditional on a stated observation model.
No inference about the prevalence of omissions or about turn-taking.
See the [joint-start guide](../../theories/current/joining-summary.md),
[#4094](https://github.com/DenisSergeevitch/whales2human/pull/4094)
and the [request for synchronized observations](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Exact inputs and split

Use the following SHA-256 values. Hash the two external CSVs as supplied
and the three project files after converting CRLF to LF. Header line 1.
Keep the external tables outside the project. Original collection by
the Dominica Sperm Whale Project. Credit the retagged table to Assayag,
Gero, Paradise and Diamant, and S01 to Sharma and colleagues with
Project CETI. These versions share recordings. Reuse under the terms
in the source ledger. No raw records or individual event links in outputs.

| Input | SHA-256 |
| --- | --- |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged CSV | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [S01](../../SOURCES.md#s01-dominica-dialogues) sperm-whale-dialogues.csv | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) tools/coda-pairs.csv | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| tools/encounters.csv | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| tools/known-faults.csv | `bf51fcded58fedd8fbe03d40b0628480685e44817da5c7deda8a7e6edbc75270` |

Use [the register](../../tools/encounter-register.md) at [the base
commit](https://github.com/DenisSergeevitch/whales2human/tree/8a6462053c893fe3c08c12a0df9985b96a492feb). All calendar groups listing S19A enter the single reused
panel, with all their views, including aliases. No reserved split or
independence claim. Never use raw Date strings as separate units.
See [#4220](https://github.com/DenisSergeevitch/whales2human/pull/4220)
and [#2793](https://github.com/DenisSergeevitch/whales2human/pull/2793).
Report the range after dropping one register encounter group at a time,
keeping all views together. Group successive calendar days without a
gap into the same unit for an additional deletion check. Do not assign
a date-level p-value.

## Primary sample and auxiliary view

1. On each date take A as the first S19A view in register order.
   Resolve register suffixes to unique Tag values. Sort each view by
   exact decimal TsTo, then input line. Count links within a date only. As in #4142, remove every tied
   onset and every row without numeric Focal 0 or 1. Break at removals,
   a change of REC or a gap strictly above 10 s. Retain singletons.
   Require the above totals and 1,278 within-block role changes.
   Focal is used solely to reconstruct the fixed sample. A contested
   assignment does not establish a speaker. A role missing in B does
   not disqualify an onset. No Whale, IPI, location or movement data.
2. On each date use just one other S19A tag B, selected by the largest
   number of S19A links to A in #3074 before screening, ties by lexical
   tag order. Include days without a link or other view in denominators.
   No links or no other view means no bracket. Use all records on B,
   including those with no assigned role. Never sum two B views
   across the same A slots.
3. For an anchor require a #3074 S19A link with part=0 and exactly one
   link incident at each endpoint within that tag pair, counting all
   parts. The A row must be retained. Require valid clicks at both
   ends. Valid means a unique onset on that tag, integer nClicks from
   3 through 41, all first nClicks−1 numbered ICIs present and at least
   .015 s. Use TsTo and successive sums for click times. Do not rely on
   the type or assume a complete ending. For the two time breaks in
   [known faults](../../tools/known-faults.md), use the recording suffixes
   and skip thresholds in the s06-skipped-seconds entry. Do not use
   anchors or witness marks at or after their respective time break.
   Keep the original denominator. No movement-clock correction.
4. Sort candidate anchors by A index within a date. Drop any anchor
   participating in an inversion of B order with another anchor on
   that date. Consider each consecutive pair of surviving anchors.
   Require both A endpoints in the same fixed block, every B row from
   the earlier to the later endpoint in one B REC, and for spacings
   dA,dB require |dA−dB| ≤ 0.4 + 0.000020 dB seconds. No 10 s cap on
   total bracket length. Nonidentical REC strings define different recordings
   for this screen. Do not join around a failed bracket.
   Count eligible original slots, including brackets with no interior
   B row, against all 2,667 internal and all 3,109 original slots.
   Both ends of every block remain outside this check.
5. For comparison separately apply the same clock test to consecutive
   anchors spanning different A blocks, allowing changes of REC in B.
   Count interior B marks and A rows descriptively, without using them
   as constraints on any primary slot. Report starts before the first
   and after the last surviving anchor separately. This control is
   intended to distinguish holes in coverage from internal omissions.

## Clock and allocation

Use every valid interior B row at time t. Each anchor (a,b) permits the
following closed interval on the A clock, in seconds:

    a + (t−b) ± [0.400 + 0.000020 |t−b|].

Intersect both intervals. Empty intersections are clock contradictions.
Abstain on points of zero width and on intervals not strictly contained
between the A anchors. Count all exclusions. This envelope uses the
difference between two path allowances of ±.2 s and the 20 ppm drift
allowance in #3074, as in our earlier paired analysis. The clock
assumption applies to the first mark including picking error. The
bounds are scenarios, not measurements of an offset. Do not use the
same clock agreement as evidence of source identity.

Treat each retained B event as distinct and genuine, with an unknown
A time anywhere in its interval. The fixed A rows are genuine distinct
starts for this comparison. Give every interior A row capacity one
for explaining a B event already present, and every open internal
A gap capacity K for unlisted starts. An edge to a row exists if its
time belongs to the closed interval. An edge to a gap requires positive
intersection length. Separate B events may reorder on the A clock.
No joint drift path beyond these bounds is imposed. No absence of a
#3074 match is taken as proof of a missed start. Interior links are
not forced. No post-selection of a preferred alignment.

For K=0 and 1 subtract the largest matching size from the witness
count N in each bracket. Prove what these deficits say about the
minimum number of new starts and the minimum excess above one per
gap. Compute the largest possible excess when all witnesses may be
unlisted, via the smallest set of open gaps touching all intervals.
Check attainability and any conditions under which it can fail. Each
excess is the sum over gaps of max(0, number inserted−1).

Bound how many rejected B records suffice to remove the forced excess,
and how many additional unseen starts could first bring the possible
excess to three. State the latter both within tested slots and when
untested slots may be occupied. Report separately the effect of one
wrong witness. These are counts of explanations, without estimated
detection probabilities. The true total has no finite upper bound
if both lists may miss arbitrarily many starts.

## Checks fixed before scoring

* Repeat with the path term 0.800 s instead of 0.400 in the spacing
  screen and both clock intervals. Also give an order-only comparison
  on the original qualified brackets. Assume all valid interior B rows
  belong strictly inside the same A bracket and allow any point there.
  This changes the admissible witnesses. It is not a calibrated model.
* Recompute the primary bounds using only B witnesses whose closed
  click span is disjoint from every other B row on that tag, and again
  requiring in addition a unique same-tag S01 onset within ±.002 s
  with the same valid click count and all corresponding ICI differences
  at most .002 s. Reconstruct comparison spans up to the first missing
  or nonpositive ICI, through at most the reported count. Use the first
  six REC characters as the S01 tag and at most 29 clicks. Require
  unique onsets and reciprocal uniqueness by onset window in the full
  tables. Omit the S01 view with a documented multi-hour clock fault from
  this corroboration. Do not transfer a correction from a different
  instrument. Repeat the S01 rule with B times all shifted by +30 and −30 s
  separately as accidental-match controls. S01 agreement can reject
  some annotation disagreements. It cannot certify independence.
* For every primary selection count the maximum result lost on
  deleting one entire eligible bracket. Repeat the main calculation
  as a separate diagnostic with A and B interchanged, applying the
  same A block rules to that auxiliary view and no new partner choice.
  Do not pool it into the fixed #4142 list.
* Verify matching with a second implementation using ordered resource
  positions, and use direct enumeration on short constructed lists.
  Include a competing-assignment example and a world with invisible
  extra starts that leaves both lists unchanged. Check every
  denominator and print only aggregates.

All findings are conditional, exploratory and based on existing
observations. Nothing here authorizes playback or contact.
