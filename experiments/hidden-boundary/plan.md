# Do omissions change which calls should be shuffled together?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory audit of the 14 reused S19A dates, with no training or
holdout. In [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and [#4398](https://github.com/DenisSergeevitch/whales2human/pull/4398)
we evaluated the number of role changes against a shuffle inside
blocks. Correcting the roles or inserting a missed start changed
the composition and length but left the partition fixed. Yet a
single missing call in a long gap might also split a block. The
distinguishing observation would be evidence of a missed start
spanning a gap **over ten seconds** in an uninterrupted recording.
Here we ask what such starts could do, without presuming that the
recording covered that gap. [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and [#4506](https://github.com/DenisSergeevitch/whales2human/pull/4506)
consider learning the registration process. We use no fitted
probabilities. The [comparison guide](../../theories/current/chance-summary.md)
explains why role shuffling does not establish a reply.

## Roster

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm
  Whale Project recordings, reannotation via Assayag, Gero, Paradise
  and Diamant. Use the table from aab40e2 at SHA-256
  17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
  Separate redistribution terms unclear. Link only.
  [Encounter register](../../tools/encounters.csv) SHA-256 after
  CRLF to LF conversion
  16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21.
  Use the first S19A suffix in views for each date. Resolve by unique
  suffix of Tag. Group other views, S01 and related movement traces
  with the same date and do not score them. Ignore mixed Date strings.
* Use the recorded order by exact decimal TsTo on each chosen tag.
  Any change in REC, tied TsTo (all rows at that time), or nonbinary
  or missing Focal is a hard break. Discard invalid and tied rows.
  Keep singleton blocks. Require 2,888 retained rows in 221 blocks
  with 1,278 adjacent changes before the corrected cut, splitting
  on elapsed time strictly greater than ten seconds. Identify the
  unique selected tag with 50 positive credits, including 25 positive
  and 34 negative from 30,625 s. Exclude the entire tail starting
  at that time as a hard break per [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
  Require 2,829 retained starts, or 1,563 without the largest date.
  If these known checks fail, resolve before any inference.
* No correction to labels or recorded times. Focal 1 means credited
  to the wearer, 0 pools others. No assumption about which calls
  belonged to an animal, were real, reached a recipient or could
  influence behavior. No prediction horizon or progress change.

## Three comparisons

For a block of n starts with a ones, let H be its observed number
of adjacent changes minus 2a(n−a)/n, the expected number under
uniform random permutation within the block. Sum H over all blocks.
For each insertion choose a binary role, a strictly interior start
on the same REC and any spacing subject to the rule below. Reapply
the ten-second cut after insertion. No additions outside consecutive
eligible recorded rows and none across hard breaks. No clock or
duration model. We have seen the earlier fixed-block and joint-error
results, not the effect of changing the partition.

1. **Fixed.** At most one insertion per gap of at most 10 s.
   No additions in longer gaps. Blocks stay fixed.
2. **Rejoin.** As in fixed, plus at most one insertion in a gap
   g with 10 < g ≤ 20 s if the two new spacings are both at most
   10 s. Exactly 20 allows only its midpoint. Do not add partial
   bridges. This tests the value of rejoining the blocks even
   when new starts that only extend one side are ruled out.
3. **Bridge only.** Only the new options in (2). No insertions
   within an existing block. Compute also the best single bridge
   and what part of the gain comes from the changed shuffle mean.

At each integer cost up to floor(N/5), where N is the original
eligible count after screening, minimize the corrected sum with
at most that many insertions. Report the smallest cost attaining
H ≤ 0 or absence of erasure through the cap. Include the values
at floor(N/20) and floor(N/10). Use the same absolute costs when
comparing rules on one roster, re-evaluating the reference with
the newly merged blocks, not the number of recorded changes alone.

**Prediction.** Rejoining reduces the minimum erasure cost by at
least 10% relative to fixed, on the full corrected panel and after
dropping the largest date. The choice of margin is exploratory.
One missed requirement defeats the prediction. Withhold a percentage
when a fixed threshold is unavailable or zero. A bridge links
blocks with different role shares. Their cross-term might exceed
the extra change or changes at their boundary. Two profitable
bridges need not be beneficial together. Seek an exact algorithm
that allows any number of consecutive joins and challenge a
one-step greedy alternative on artificial cases.

## Checks and scope

* Verify the extremal values by an independent algorithm for
  individual joined segments, brute force on short synthetic
  panels (including exactly 10 and 20 s) and a directly rescored
  attaining reconstruction at each side of the crossing for
  the primary two scenarios. Check signs by exact arithmetic or
  certified intervals. Report any mismatch before interpretation.
* Give date contributions, counts of new opportunities, removal
  of the dominant date, the range dropping any one date, and a
  separate analysis excluding the two clock-break dates (2015
  days 78 and 91, see [known faults](../../tools/known-faults.md)).
  Report the effect of requiring at least 1 s separation either
  side of an insertion, keeping original rows. This is a spacing
  stress test, not a duration or coverage model.
* Missing annotation at the surface, clock discontinuities, a
  false mark, propagation delays, duplicate arrivals, nonuniform
  source errors or two pooled voices can each change the meaning
  of the statistic. Independent renewal rhythms may generate
  excess even if the reconstruction is exact. The aim is to
  quantify a possible error in defining the comparison itself,
  not to estimate how often real calls went unrecorded.
