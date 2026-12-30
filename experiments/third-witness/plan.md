# Can a third recorder expose a shared omission?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Question fixed before the new counts

Pick two lists A and B. When they agree on the same two apparently
consecutive starts, can a third list C place a start strictly between?
Then **erase one shared middle row from both A and B**, selected without
requiring any match to C. Would C expose the known erasure? Keep a
failure to locate the endpoints separate from a miss inside them.
This is a test of registration, with no identified sender, listener,
response, behavioral horizon or prospective forecast.

I predict at least one natural pair of neighboring links with a
third-list start forced inside under the strict rule below, **and**
at least one forced recovery on the positive controls. Missing either
target defeats the forecast, with empty eligible sets reported separately.
One instance would demonstrate an opportunity to challenge both lists.
It would not calibrate a reviewer. Report both tests even if one fails.

[#4224](https://github.com/DenisSergeevitch/whales2human/pull/4224)
looked for extra starts on a second recorder. [#4418](https://github.com/DenisSergeevitch/whales2human/pull/4418)
used assumptions about changes of caller. [#3854](https://github.com/DenisSergeevitch/whales2human/pull/3854)
warns that selecting already-linked middle events can predetermine a
deletion test. Here no C link may select an A–B target, set a clock,
resolve an endpoint or qualify an interior mark.

I know [@lemonleks's pair list](../../tools/coda-pairs.md), including
31 links across three views on just one calendar day, and
[our earlier click check](../lag-triangles/README.md), including
five linked triangles, a possible merge and incompatible printed shifts.
I know of few extra starts on paired views in earlier work. No estimate
of the new endpoint or recovery counts has been run. This reuses known
encounters. No independent replication or untouched date is available.

## Material

Use the external [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagged CSV by Assayag, Gero, Paradise and Diamant, recordings by the
Dominica Sperm Whale Project. Use the pinned version under the terms
described in the source ledger. No rows, identifiers or audio will be
redistributed. Do not treat other exports as extra receivers.

| File | SHA-256, normalize CRLF to LF for project files only |
| --- | --- |
| S19A original CSV | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| tools/coda-pairs.csv | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| tools/encounters.csv | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| tools/known-faults.csv | `54864a47240eaf80df818539d0e5b7bc33b62a68853243b73a6e3b44582fd1fb` |

Use [the register](../../tools/encounter-register.md) at
[the base](https://github.com/DenisSergeevitch/whales2human/tree/2e5a86e73c55a3440f3fdb70a5be36c2e52375ce).
Enumerate all unordered A–B pairs of S19A views per calendar day,
including all rotations of the three views, without treating rotations
or overlapping gaps as independent. Group by registered encounter on
deletion. Exclude the suspect tail in [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
on the uniquely affected view, every role at and after 30,625 s.
Keep other views fixed. Use no dates, identities or roles as predictors.
A missing mark near the surface is particularly unsafe to read as
silence. Shared clicks, echoes, wrong links, repeated rhythms or different
grouping can simulate recovery or failure.

## Fix the target on two lists

1. Sort all rows of each tag by exact TsTo, then input line. Count by
   [#3074](../../tools/coda-pairs.md) line with header 1. Keep boundaries
   at every excluded row. An eligible row has a unique onset on that
   tag, nClicks an integer from 3 to 41 and the first nClicks−1 ICIs
   present and each at least 0.015 s. Use onset plus cumulative sums,
   with no duration or padding. Never skip over an ineligible row.
2. On A and B alone require part=0 and exactly one listed partner per
   row **within that tag pair**, counting all links for uniqueness.
   Require eligible rows and the first-click match below for each
   A–B link. Consecutive links mean consecutive input positions after
   time sorting in **both** views, in the same order. For each window
   require a single REC within each view, positive endpoint span at
   most 10 s on each and endpoint spans differing by at most 0.400 s.
3. Natural questions take two consecutive links. Positive challenges
   take three consecutive links and erase the middle from both lists.
   Both use only the two remaining endpoints to query C. Freeze the
   original A–B choices, including their clock estimation and partner
   selection. This is erasure after pairing. It does not mimic a
   fresh pairing on damaged files. Never pool natural and induced gaps.

## Query the third list without its pair links

A first-click match between any two rows must pair the first clicks.
The other pairs must be strictly increasing in each index with no
reuse. Require at least three pairs and at least 60% of the shorter
row. The span of the matched time differences must be at most 5 ms
as in #3074. Each pair of rows is tested separately. The test only
screens compatibility. Even three passes need not give a common set
of matched clicks.

Consider **every** ordered pair of eligible C endpoints in one
continuous run of the same REC within that tag (no excluded tail
crossed), each matching the corresponding A and B endpoints. Require
a positive C span and at most 0.400 s between shortest and longest
of the three spans. No absolute-time fit or C link is allowed.
Use the C rows strictly inside this pair, whether linked elsewhere
or unlinked, with the same eligibility rule. An interior qualifies
if its distances to **both** endpoints on C exceed 0.400 s. Report
also strict distances above zero with the same endpoint screen.
The 0.400 s value allows a ±0.200 s difference to a fitted clock at
each end, following the scale of #3074. The interior guard separately
assumes a bound of 0.400 s on changes in delay to a common reference
between any two starts here. Neither assumption is established by
fingerprints. No claim about true order without those assumptions.

A missing third view or zero possible endpoint pairs is **unavailable**.
Otherwise report unique versus multiple placements and the minimum
and maximum presence of an interior over placements. Forced means
every placement contains at least one. For controls only, after this
blind decision count separately whether every placement has an
interior that also matches the hidden A and B rows and whose left
and right spans each agree across the three views within 0.400 s
(maximum minus minimum). Use that stricter, matched recovery for
the positive prediction. An unmatched interior can still make a
binary challenge fire.

Count opportunities at each stage, report leave-one-encounter ranges,
and repeat without the first-click requirement (the remaining index
and matching rules unchanged). Check the matching algorithm independently
and include a hidden-middle case omitted on C as a negative control
for leakage. Show why a conditional recovery rate among placed positives
can differ from the probability of getting a useful answer. Relate
the information in silence to the two-sided conditional error assumed
in [#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421).

## Limit of the test

There is no certified natural empty gap. Even a forced extra mark
requires that the true endpoints are among the placements, rows are
genuine distinct starts, clocks and grouping are adequate, and no
reordering defeats adjacency. A returning echo or a split coda can
supply an extra mark. A missing shared middle might never have been
audible on C. Separate instruments do not establish independent
errors. This design cannot validate the independent detection model
in [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005),
the error budgets in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
or any all-history guarantee in #4421.
