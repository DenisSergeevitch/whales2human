# Can three recording faults together erase excess changes when no two can?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory plan before the joint optimization. This tests the robustness
of a count, with no training split or unexamined recordings. It cannot
establish a listener response or move the translation bar.

## What this adds

The closest tests on the same 14 reused date groups are
[#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142)
(row faults and omissions in a fixed order, allowing both ends) and
[#4283](https://github.com/DenisSergeevitch/whales2human/pull/4283)
(order and wrong roles, no omissions). A correction can change which
slots remain available for omissions. A calculation that minimizes
changes first and then fills gaps need not minimize the final excess.
We ask for a single feasible explanation with all faults together,
keeping **both ends closed**. To distinguish it in fieldwork we
would need independent event times and speaker assignments plus
coverage for missed starts inside the very same intervals.

Prior information includes the results of
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974),
the two studies above and their recent local recount following
[@egbred's #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389).
After dropping 25 late assignments we already know of thresholds
103 individual wrong roles or 231 unrestricted internal omissions
in the fixed order, and 64 wrong roles with 0.2 s uncertainty.
In #4142, at a different roster and with end slots, 28 bad rows
required 218 omissions at one per slot. The joint thresholds here
have not been computed.

## Decision and scope

Each listed coda at one receiver carries a binary annotation.
For a corrected block of n starts with b ones, S counts adjacent
changes and U = 2b(n−b)/n is the mean when all orders with those
counts are equally likely. Both are zero for an empty block.
Sum S−U across blocks **after** each correction. S−U ≤ 0 is erasure.
The [chance guide](../../theories/current/chance-summary.md) and
[recipient clock comparison](../../theories/failed/recipient-clock.md)
explain why excess over this descriptive reference can arise without
an answer. The labels need not be individual speakers. Pooling
several animals, ordinary timing constraints and correlated
annotation failures are serious alternatives.

For N original eligible starts, test the three allowances below.

* Independent shifts of 0 to D=0.2 s earlier, as in #4283 model A.
* At most E=floor(N/100) listed starts wrongly labeled or spurious,
  one unit for flipping a binary role or deleting a row.
* At most M=floor(N/20) missed starts with **at most one per internal
  slot**. The percentages follow #4142. They and D are scenarios,
  not measured error rates.

**Prediction.** Any two allowances retain a strictly positive
minimum, but taking all three together allows erasure. Require
this on the primary panel and after removing its original largest
date group, with budgets recalculated. A failure of any inequality
defeats the prediction. A missing input, failed roster control,
unresolved arithmetic sign or failed independent check leaves the
numerical decision unresolved pending correction. Report the minima
for all eight subsets even if the prediction fails. No independence
of errors, dates or adjacent pairs is assumed. The decision concerns
a retrospective list. There is no forecast time, identified sender,
listener, response behavior or response horizon.

## Roster

Use the original [S19A](../../SOURCES.md#s19a-retagged-deployment)
CSV from Assayag, Gero, Paradise and Diamant using Dominica Sperm
Whale Project observations. SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use the following project tables at this plan revision, hashed
after normalizing CRLF to LF. Terms for the data are unclear.
No raw items, identities or corrected orders will be distributed.

| Table | SHA-256 |
| --- | --- |
| [Register](../../tools/encounters.csv) | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| [Links](../../tools/coda-pairs.csv) | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| [Faults](../../tools/known-faults.csv) | `c3da4f79ec00c3c7a4d67dbc02cc7f1e74b727e817de44e3d68b1fb64b58d1b0` |

1. Take the first S19A view in register order on each date that
   has one, resolving its unique tag suffix. Group all other views,
   excerpts and annotations with that date and never add them as
   observations. Sort by decimal TsTo seconds, then source line,
   header 1. Break at each excluded mark, change in REC or gap
   strictly greater than ten seconds. Exclude all starts tied on
   that tag and rows without numeric Focal 0 or 1. Keep singletons.
   Require the #3974 control of 2,888 rows in 221 blocks and 1,278
   changes. Select the largest date by rows here before other
   exclusions, earliest date for a tie.
2. In [#4389](https://github.com/egbred/whales2human/blob/c31810c3b0220c3c21eae66557e46fc43b7c6f24/experiments/tag-off/late-codas.md)
   the possible detachment affects the unique source tag with 50
   ones in total and 25 ones plus 34 zeros at or after 30,625 s.
   Exclude its ones from that second inclusive. Break at each
   exclusion, creating no new adjacency across it. Require 2,863
   retained rows. Other sensitivity panels use 30,598 or 30,655 s
   for that same tag, or omit both labels from 30,625 s.
3. For a separate stricter panel first screen the step 1 roster
   as in [#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275).
   Require integer nClicks from 3 to 41 and the first nClicks−1
   gaps present and ≥15 ms. From TsTo add those gaps successively.
   Within each original block flag both valid marks if any two clicks
   across them differ by ≤1 ms or if starts differ by ≤1 s with
   equal click count and all corresponding gaps within 2 ms.
   Also flag both endpoints of any S19A link with nonzero part or
   with Focal 1 on both views, and omit each affected tag from
   its time break in the skipped-seconds entry of the fault table.
   Take the union before removal, split at each removal and require
   2,393 rows. Apply step 2's main cut to this panel.
4. The primary panel retains possible copies, clock breaks and
   ambiguous roles as in #3974, except for step 2. A strong screen
   can select by the result itself. The extra panel changes the
   population. No second clock, pulse interval, loudness, endpoint
   click or movement measure establishes identity here. Gaps,
   including surface gaps, do not imply silence. The omitted
   largest group also checks sensitivity to two disputed endings.

## Allowed repairs

Keep the block membership fixed, including after shifts or edits.
Delete spurious rows. Independently subtract a real delay in [0,D]
from each surviving listed time in a block. Require strictly ordered
corrected starts, so a recorded difference exactly D cannot be
reversed. Time uncertainty does not authorize crossing a block
boundary or reapplying the ten-second rule. Flip any allowed
surviving labels. Put missing binary starts in strict time order
between consecutive surviving starts **in the corrected order**.
A slot is that open interval. With fewer than two survivors there
are no slots. No additions beyond their two ends, across a break,
or in a wholly missing block. No minimum duration or separation
other than strict order is imposed. The bounded delay concerns
listed starts only. A slot in a different order need not match a
slot in the original listing.

For context [#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238)
rebuilds blocks and [#4286](https://github.com/DenisSergeevitch/whales2human/pull/4286)
tests finite space and edges. Their bounds cannot be used here as
independent costs. The two-list identification question in
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
requires linked, correctly ordered detections and assumptions on
the observation process. This experiment supplies none of those.

## Checks and reporting

* For both main panels, find the first omission count permitting
  erasure at 0 and E bad rows, D=0 and 0.2 s, and caps one, three
  and unlimited per slot. Search up to 600 additions, reporting
  a lower bound if necessary. Check both sides of each finite
  threshold and validate attaining corrections directly in memory.
* At E and M, cap one, find the infimum D for erasure up to 1 s.
  A reversal becomes possible only **above** a positive difference
  between listed starts in a block. Use all such candidate differences
  through 1 s. If already possible at D=0, report zero. If still
  impossible at D=1, report the lower bound. Verify the decision at
  the boundary and immediately above it when inside the search.
* At all three planned allowances and cap one, recalculate the
  minimum for each single-date omission on the primary panel,
  adjusting budgets to the remaining N. Also repeat the full
  three-allowance minimum on each alternative step 2 cut and the
  step 3 screen, each with and without the original largest date.
  Report change counts and reference by anonymous date rank.
* Use rational arithmetic or integer bounds certifying the sign
  after rounding. Check short cases by direct enumeration including
  deletions, changed orders, forbidden time ties, constant blocks
  and edge restrictions. Check the main three-allowance decision
  with an independent implementation. Any scoring change gets
  a dated note. The output will report counts and bounds only.
