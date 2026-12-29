# Does repairing missing starts change the units being tested?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## The question before scoring

The ten-second rule can turn one unobserved start into two apparent
episodes. When a repair connects them the reference distribution changes
for *every* role in both pieces. How many omissions can erase excess
changes if boundaries are recomputed from the repaired list? Does the
usual separation of missing events, wrong labels and spurious rows
still give a useful guarantee?

Our [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and [#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142)
used a fixed partition. We know the first pure omission failures with
unlimited slot capacity there are 211 and 120, full and reduced, with
mixed thresholds 135 at 28 bad rows and 77 at 16 bad rows. We have
seen [#4224](https://github.com/DenisSergeevitch/whales2human/pull/4224)
and the conditional timing question in
[#4234](https://github.com/DenisSergeevitch/whales2human/pull/4234).
A constraint from a second list is a different question from allowing
an adversary to put a missing event anywhere a clock permits.
[#4227](https://github.com/DenisSergeevitch/whales2human/pull/4227)
requires the original partition. [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
discuss population roles and the importance of selection independent
of their sequence. Here we test a finite list, with no such independence
and no claim of identifying actual emitters. No new scores below have
been computed yet.

**Primary prediction.** Rebuilding the units will lower the number of
omissions needed for the first nonpositive score by at least 10% on
both lists, i.e. to at most 189 and 108 respectively. If either fails,
the joint prediction fails. Test whether a single join suffices for
this reduction. A competing explanation is that sufficiently dissimilar
pieces are too far apart in time for joining them to pay. Count the
joins and mandatory inserted starts in an optimum and compare with
ignoring the costs of filling a gap longer than 20 seconds.

## Inputs, exclusions and score

Rebuild the fixed roster of [the original protocol](https://github.com/weals-theater/whales2human/blob/aa7e4b163b1d850ea28f8ae9bb1b325647287355/experiments/mixed-switches/plan.md)
from [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant. Use original
CSV SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Take the first S19A tag in views for each [register](../../tools/encounters.csv)
date, prefix sw to the supplied suffix. One recording view per physical
date including alternate spellings. Sort by decimal TsTo. Drop every
row at a tied start and every row without binary Focal. These exclusions,
date and REC changes are permanent breaks. Keep singletons. A gap
strictly over ten seconds in each remaining run makes an initial break.
Require 14 dates, 221 initial blocks, 2,888 rows and 1,278 changes.
Repeat after removing the date with most retained rows, register order
for ties. Stop and diagnose a discrepancy with the fixed-partition
pure omission thresholds above. Reused data only, no held-out
observations, no raw rows, edited sequences or identifiers exported.

For chronological corrected roles within each resulting block, let s
count adjacent changes and a,b be the two role counts. Sum
`s − 2ab/(a+b)` over nonempty blocks. The subtracted number is the
mean after shuffling the corrected counts *within that new block*.
Report the minimum sum versus an upper budget of missing starts.
A nonpositive sum includes equality. All decisions use integers or
rounding enclosures with proven error. If a sign is undecided obtain
an exact rational comparison or report an unresolved threshold.

## Allowed repairs

Within a run with no permanent break, add arbitrarily labelled starts
at arbitrary distinct times, respecting original order and ten-second
adjacency **after** insertions. Permit extension at either end of a
run in its own local time coordinate. There is no minimum spacing,
upper bound on gaps, or requirement that events be audible. No events
are inserted across a permanent break. The model permits a block made
only of hidden starts. Correcting a clock, recovering which sound
generated a row, moving listed starts or joining files are outside it.
Known [clock breaks and shared marks](../../tools/known-faults.csv)
limit interpretation even if no permitted repair overturns the sign.

* With no label errors, optimize exactly. For a gap of duration D the
  least cost of connecting the endpoints is ceil(D/10)−1. A feasible
  join must pay this many starts inside that gap. Do not assign them to
  the merged counts without also testing which extra changes are
  required to achieve those counts. For consecutive original pieces
  derive the sharp local score for each total number of additions.
  Investigate whether one can confine attention to blocks containing
  listed starts, even though wholly new blocks are allowed.
* Partition each run into consecutive groups and allocate insertions
  across groups and runs by dynamic programming. Report the first
  failure and the preceding score, an attaining allocation in aggregate,
  the result with at most one join on the whole panel and the result
  under the artificial rule charging just one start for every joined
  gap. Also report what changes if at most one insertion per *joined
  gap* is allowed, leaving all other positions unlimited. This forbids
  joins across gaps over twenty seconds. Check whether forced labels
  inside mandatory bridges change any first failure versus a relaxation
  that charges their counts but lets them have arbitrary roles at no
  extra cost in changes.
* In the secondary joint test allow up to 28 (reduced 16) listed rows
  to be either flipped or deleted as false reports at one unit each.
  Recompute breaks after all edits. Test whether undoing one deletion
  at its listed time while retaining its original label can cost more
  than two score units even if it heals a split. Bound the largest
  decrease per flipped role, including the reference change. Derive a
  guaranteed number of misses from these bounds. Seek actual failures
  with the same row budget by reducing the score on the joined lists,
  and compare with the fixed-partition failures. Separate rigorous
  protection from feasible counterexamples. A gap between them does
  not give a new exact mixed threshold. Additional optimization will
  have its own dated note if pursued.
* Verify by enumerating corrected binary strings and gap allocations
  for small artificial rosters, including unequal endpoints, same
  endpoints with several compulsory additions, constant runs, exact
  multiples of ten seconds and an example where a deletion splits a
  block. Check an independent implementation or exact rational replay
  of the attaining solutions. Report any mismatch.

A downward shift in either threshold indicates sensitivity to defining
the units from observed gaps. It cannot establish how many starts are
missing. Independent calibrated time coverage and assignment would be
needed to test actual corrections. There is no inference of intent,
response, real-time prediction or population prevalence.
