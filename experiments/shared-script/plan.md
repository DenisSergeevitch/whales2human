# Can omissions and a change of role names explain two annotated orders?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

An exploratory consistency test on reused Dominica tables. Codex
designed it after reading these closely related comparisons.

* [T-217](../../theories/failed/next-role-agreement.md) agreed on
  repeat versus change on 180/186 next marks in S01. It did not
  require a single correspondence of labels throughout each block.
* [T-1940](../../theories/current/cross-view-callers.md) lists
  conflicting wearer credits. [T-3005](../../theories/current/paired-recipient-map.md)
  and [T-3194](../../theories/current/paired-ordered-prefix.md)
  ask about forecasts across two records.
* [T-3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
  studies excess changes in a recorded sequence.
  [T-4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
  gives a population model and exact gap audits. Here we test
  **compatibility of linked labels under all renamings**, using
  no binary wearer credit, estimated number of true switches,
  population dynamics or assumptions of independent detection.

The links, their published counts, faults, input headers, completeness
and register flags are known. Prior experiments include the same
dates. I have yet to compute cross-tabulations, order or deletion
scores for this question. There is no model fitting or new encounter.

## Input and analysis units

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm
Whale Project observations via Assayag, Gero, Paradise and Diamant,
revision aab40e2, original CSV bytes SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use @lemonleks's [T-3074](../../tools/coda-pairs.md)
[register](../../tools/coda-pairs.csv), LF-normalized SHA-256
`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.

Verify all 461 S19A links by line number (header 1), tags and
calendar dates. Read dates in day, month, year order with slash
or hyphen. Map מרץ and מאי to 03 and 05 before parsing
([calendar note](../one-day-two-names/README.md)).
Use TsTo and Duration in seconds as exact decimals. Use trimmed
REC, Bout, Tag and Whale strings. Exclude links marked part=1
(a split record), links touching missing fields or nonpositive
durations, and any remaining endpoint reused within a tag pair
(exclude all its incident links in that pair). Require distinct
tags. Retain the flagged double-click rows for the main test.

Take each unordered pair of tags separately. Form a block per
calendar date, tag pair, recording on each tag and bout on each
tag. The lexically earlier tag is called A. Links are the units.
A row heard on three tags may enter multiple pairs. Add counts
over blocks within a date but give **one vote per date**. Give a
second result keeping only the tag pair with most eligible links
each date (lexical first at a tie). Report support losses and the
effect of dropping the largest date by links, earliest at ties.
No coupling across blocks, including overlapping blocks. This
deliberately gives renaming a fresh chance on each intersection.

## What must remain consistent

A link claims the two entries denote one event. It can be released,
meaning its entries may instead be two unmatched observations.
Unmatched events have unrestricted omissions on the other view.
They do not count as evidence for or against any other link.
Keep their original labels available. No insertions can change
the labels or reverse a required order of two retained links.

For a proposed common order require i before j whenever i ends
**strictly before** j starts on either tag. Overlapping or touching
intervals impose no direction on that tag. An order must extend
both partial orders simultaneously. Test total start order too
as a sensitivity (ties impose no precedence), and weaken the main
condition by requiring more than 0.4 s from end to start before
imposing a direction. The latter is a stress test of possible
propagation and annotation offsets. Neither establishes emission
order. Use no clock comparison between two different devices.

For shared events, consider these distinct assumptions.

1. **Order alone.** No restriction on local labels. Let D₀ be
   the minimum number of links released to keep a common order.
2. **Renaming.** Each retained A label corresponds to one B label
   on shared events and vice versa. A new counterpart is allowed
   outside the observed labels for an unpaired local class. No
   merging two A labels into one B label or splitting one A label
   between two B labels. Literal equality of names across tags
   is never required. Compute D₁ for renaming plus order and
   separately for renaming alone.
3. **Pooling.** First allow one side to merge labels (a function
   from A to B) and then reverse sides. Finally let both label
   sets be deterministic reports of a finer class. Every observed
   label in the block must still have at least one underlying class,
   even when all its links are released. For each of the two budgets
   M and M+1, where M is the larger original label count in the block,
   compute the minimum releases with order. Also report the minimum
   number of latent classes explaining all original labels with no
   order restriction.

For k distinct retained label pairs using a and b labels of the
original A and B totals u and v, I expect the required number of
fine classes to be k + max(u−a, v−b). Each pair needs its own
class. The labels left over on opposite sides can share classes,
and any remainder can use a counterpart unobserved by the other
view. Thus pooling with enough classes should impose no extra
constraint. Prove or correct this. Pooling is a measurement model.
It does not estimate the number of animals. Arbitrary label errors
that vary by event are outside the renaming and fixed-pooling models.

## Decision and checks

Predict **D₁ > D₀ on at least three dates**. This compares the
minimum repairs over all chronological subsets. A conflict on
one handpicked alignment is insufficient. Require at least four
dates with ten or more eligible links and at least three dates
with a block of at least two links and two distinct labels on at
least one side. Below support call the test inconclusive. Otherwise
retire the prediction if fewer than three dates have a strict
difference. Three dates requires a discrepancy beyond a single
exceptional day and its removal. Report the full date breakdown
by ordinal, equal-date and pooled fractions and every date omission.
The registered links form a finite census. No sampling p-value.

Check the optimum by two independent methods, one exact finite
search, the other integer programming with a feasible subset checked
directly. Compare order by graph traversal and by looking for a
pair of events ordered oppositely. Prove any reduction used.
Include exhaustive small examples, a role pooling case and
compatible records with arbitrary extra omissions. Give a witness
count for contradictions involving well-separated links on both tags,
ordered the same way, where one side repeats a label and the other
changes. Show how often disjoint witnesses alone certify a conflict.
Use no identity or raw rows in public output.

Report separately the alternative order rules, one tag pair per
date, removal of every double-click flag, restriction to links
found by the usual matching rule, and exclusion of all tag pairs
touching names ending 061b, 091a or 078c together for
[known faults](../../tools/known-faults.md). Rebuild all blocks
and label budgets on each sensitivity. Keep chronological ties.
Missing annotations cannot certify silence. An uncertain link,
voice pooling, retiming, clock gaps and actual labelling mistakes
may each explain a conflict. The next test would need separately
sourced, time-calibrated recordings with independent annotation.
See [shared rhythm](../../theories/current/shared-rhythm.md) and
the [comparison guide](../../theories/current/chance-summary.md).
