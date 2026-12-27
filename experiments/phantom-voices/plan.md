# How many apparent trios can fit two non-interleaving voices?

2026-12-27 · [T02](../../theories/current/shared-rhythm.md) · @dKosarevsky
with Codex. Exploratory census of reused recordings. No training,
holdout, forecast, negative listener response or discovery claim.

[#3290](../../theories/current/four-sources.md) and
[#3335](../../theories/current/path-count.md) found two possible
groups or paths in two selected March 31 windows or conversations.
[#3366](../../theories/current/single-tag-edits.md) allowed individual
marks to move between sources. [#3323](../../experiments/third-coda/three-way-results.md)
found simultaneous spans in selected March 2 cases and
[#446](../../theories/current/audience-identity.md) looked at
selected nonwearer histories. Our [#3862](https://github.com/DenisSergeevitch/whales2human/pull/3862)
saw four third entries already active on a matched recorder.
We know those outcomes, [#3264](../../theories/current/before-third.md)
and [#3461](../../theories/current/direct-worlds.md). Here ask
across **all** blocks with three or more local numbers whether
a single reassignment of whole numbers to two streams works.
If only a series-by-series reassignment works, splitting one animal
among numbers is insufficient under that model. A genuine third
animal alternating without overlaps could pass both checks.

## Scope

Read the original [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagged CSV (SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856)
and separately [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues
(1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2)
as pinned in [inputs](../inputs.sha256). As in #3862 use every
Tag,REC,Bout block (S01 exact REC and first six characters tag).
Whale is local to that block. No continuation of numbers even on
the same tag, see [#2595](../../theories/current/one-name.md).
S01 is a second reading of overlapping material, never pooled.

Use [register](../../tools/encounters.csv) tag days 106/114/119 in
2014 (Apr 16/24/29), 061/078/085/090/091/097/100 in 2015 (Mar
2/19/26/31 and Apr 1/7/10), 103/115/133/134 in 2016 (Apr 12/24
and May 12/13), 103 absent in S01. Report by date, leaving
one date out and omitting 061b. Dates and blocks need not be
independent. No comparison across different recorder clock zeros.
A recorder's coverage is its supplied rows, with no silence claim.
Use integer 0.1 microseconds, round decimal seconds half even on
TsTo and each ICI before accumulating all positive ICI1–40
(S01 through 28). CSV line counts header as one. Report count
mismatches. Never infer identity from Focal, loudness or IPI.

## Individual recorder test

Freeze the primary denominator using all raw blocks with >=3
distinct numbers, including single-use ones. Repeat on the subset
with at least three numbers having two or more rows each. Give
the same tests on exactly two-number blocks as a diagnostic.
A series is one intact row. Assume its first through last marked
click occupies one source with no interleaving. Two spans conflict
on the same recorder in the same block if min(end) > max(start).
Touching endpoints do not conflict. A single mark makes no edge.
If all clicks are direct arrivals, subsonic movement preserves
emission order from a given source. Splitting one coda, echoes,
shared clicks, missed endpoints or allowing interleaving can break
the interpretation. This is a feasibility test of annotated spans,
not an acoustic reconstruction or an estimate of animal abundance.

Measure two nested possibilities on identical rows.

1. Whole numbers. Assign every number to one of at most two
   streams for the whole block. Several numbers can share a stream.
   Join every overlapping pair by an inequality, even if they have
   the same number. Require two-colourability, including no self-loop.
2. Free series. Retain every inequality but permit a number to
   use both streams on different rows. Give the minimum count of
   numbers that must be allowed to split, enumerating subsets of
   nonsingleton numbers in increasing size (within each block).
   Separately count any one-stream fits, which need no overlap.

Report whole, free-only and impossible cases. For the last group
show the largest triple overlap margin, the maximum across triples
of minimum last minus maximum first, and line witnesses. On each
individual view verify feasibility by interval depth. Also compute
the minimum number of entire rows whose deletion makes free two
possible by scanning starts in time then line order. Whenever
three positive spans are active, drop the one ending last (larger
line on ties). This leaves the earliest available slots for all
future starts. No deleted row is claimed to be an error.

One positive triple contradicts two serial voices on that block.
A loop or odd cycle only on the number graph contradicts a pure
whole-number merge but leaves row reassignment open. Report exact
counts, no population threshold. If no whole merge survives on any
repeated-number block, set aside simple overlabelling for these
recordings. Otherwise preserve those possibilities without saying
a third animal was absent.

## Challenge the boundaries

Keep raw membership and numbers fixed. Test independently:
(a) remove marks within 1 ms inclusive of any other row's mark
on the same tag anywhere, as in #3335. On S19A also remove both
rows in [#2524's echo pairs](../../theories/current/second-voice.md)
at zero-based data indices 899–902, 3783–3786 and 3798–3799.
(b) Remove first and last click of every raw row, leaving only
interior clicks. (c) Apply (a) then (b) to the remaining clicks.
Rows with <2 retained clicks impose no overlaps. Count blocks
still supported by >=3 numbers with at least one positive-length
span each. Report contradictions surviving (c) and how many dates
carry them. These weaken the constraints. A newly feasible block
after pruning is not proof of two animals. Separate S19A sensitivity
omit tags 061b, 078c, 091a, 133b and all tags on 119,090,091 for
[known faults](../../tools/known-faults.md) including skipped clocks,
pooled numbers, missing Focal and disputed credits. S01 133a's
shifted clock zero cannot change local overlaps.

## Compare views

Use [#3074](../../tools/coda-pairs.md) S19A matches
(tools/coda-pairs.csv SHA-256 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b).
Keep non-part links with at least four aligned clicks. Group
blocks by connected components of these links, including smaller
partner blocks. Keep families containing a raw >=3-number block.
Count linked families and singletons separately. No assumption
that unlinked blocks are different encounters. Repeat including
all non-part links. On raw spans require the two endpoints of a
link to have the same stream. Numbers stay block-local. Compare
whole vs free feasibility, and with equality edges removed on
the same family membership. Report each linked family's blocks
by first line, including the #3862 cases at 2095,2176,2182,2185.
No match is an independent synchronization check.

As an additional challenge on the >=4 panel add lag inequalities
based on [#3335's screen and bound](../path-count/plan.md).
For each link compare clicks by time since their own first mark
within 1 ms inclusive, unique in each direction. Discard pairs
touching shared marks from (a), without the echo exclusion.
Require at least three clean pairs on a link for lag evidence.
Orient tags lexicographically. For two matched clicks from links
of the same tag pair in the same two blocks write u=(a+b)/2 and
v=b−a for the recorder times. If |Δv| > 2 ms + 0.006 |Δu| require
distinct streams. Check within a link too, reporting any violation
as internal inconsistency. Repeat with 4 ms instead of 2 ms.
This allows 0.5 or 1 ms per mark on top of a 6 ms/s lag rate
including drift. The limits are assumptions, not measurements.
Test the extra inequalities jointly with the original overlap
edges, without moving span endpoints. A pass satisfies only these
necessary checks, no joint physical paths, attachment, source
counts, hearing or behavior are inferred. Check key decisions by a
second implementation. Decisive evidence would require independent
caller tracks and direct arrivals through the same full bouts.

## 2026-12-27 · After the primary run

35 of 49 raw S19A blocks allowed whole numbers, one required
a split and 13 failed the free test. Four still failed after
both screens. Among seven linked families five went from whole
to split. Check how fragile those conclusions are, keeping the
original numbers visible. These are descriptive checks.

1. In each linked family with a free fit, how many links have
   to be ignored for a whole-number solution? Enumerate binary
   assignments to block-specific labels satisfying the raw within-
   block overlap constraints. Minimize the number of >=4 matches
   violated. Separately keep *all* these matches and minimize
   exceptions to each label's preferred stream. Each receiver
   row disagreeing with its preferred label costs one. Enumerate
   all label preferences, then for each connected component of
   rows use the cheaper of the two colour flips. No lag edges
   in either cost. Repeat link deletion with only >=4 links
   passing #3074's usual_rule (equal counts, gaps within 2 ms),
   keeping family membership. Also test those original >=4 links
   with overlaps after screen (a) and (c), preserving every row
   and link, even when a span vanishes.
2. Count feasible whole-number maps up to global reversal per
   S19A multi-number block. For the one raw split-only block
   list the different label pairs that force separation and
   the cost in rows. For each of the four largest-margin
   witnesses surviving both screens, check #3074 support of its
   rows and count the minimum further click deletions destroying
   that *specific* common intersection starting from screen (a)
   before endpoint trimming. Removing an entire span costs
   length minus one. Otherwise enumerate suffix and prefix drops
   on two different rows until they no longer overlap. The result
   concerns three fixed rows only. Count distinct labels too.
3. One two-number control showed a triple. [#446](../../theories/current/audience-identity.md)
   previously reported the stray ICI40 on line 3608. Separately
   ignore that field, drop the four count-mismatched spans, and
   use TsTo+Duration as end on every row (same tick rounding).
   Recount the individual raw classifications on the original
   denominators. List changes. Trace any mismatch in the earlier
   result, without using it to choose favorable rows.

## 2026-12-27 · Can another stream resolve a disagreement?

Five linked families together needed at least 31 of 149 matches
removed or 32 receiver-row exceptions for two streams. This
could mean a third stream is needed, or the linked whole
numbers could be inconsistent for **any** stream count.
For each of those five families collapse the label equalities
implied by matches. Look for an overlap within one resulting
class. Report a shortest chain of match links from one endpoint
label of an overlap to its other label, minimizing number of
links over all conflicts. If no such overlap exists, test 3
colours exactly before allowing unrestricted labels. Repeat
on the usual_rule subset, on all >=4 links with spans after
both screens, and on the intersection. No lag edges. If even
the unrestricted model fails, compute the fewest link deletions
it needs by enumerating every partition of local labels within
each single block that respects its overlap edges. Across blocks
classes can share names. Equivalently branch on each link of
one conflicting equality chain, deleting one at a time until
consistent, counting repeated links between labels as a bundle
(cost = number of individual links). The count is conditional
on the retained overlaps and labels. It does not identify which
records, if any, are wrong.
