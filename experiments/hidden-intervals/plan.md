# Can missing codas fit in the unoccupied time?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory plan before the packing scores.** In
[#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238)
a sufficiently large number of missing starts can erase excess role
changes on a fixed list even if we rebuild all ten-second breaks.
The first failure used 195 additions, or 115 without the largest
date. Those insertions could be arbitrarily close and could extend
the list at either end. Could missing calls with **positive durations**
actually fit? Does the answer depend on positions outside the
observed spans, the number of callers or shared click marks?

We know the older fixed-partition limits of
[#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142),
the limited second-recorder coverage in
[#4224](https://github.com/DenisSergeevitch/whales2human/pull/4224)
and the changed shuffle reference under a restriction on overlapping
roles in [#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275).
The [guide to joining](../../theories/current/joining-summary.md)
and [shared-click audit](../../theories/current/second-voice.md)
warn that even the recorded spans can be misleading. Here we retain
the original unrestricted shuffle definition. We checked that all
S19A durations are positive and that both the longest listed duration
and longest sum of positive gaps are less than 3.46 s. No packing
scores computed. These dates have all been used.

**Prediction.** Even if every new coda lasts at least 30 ms, overlaps
no listed or inserted coda and fits *inside* the retained spans as
defined below, the 195 and 115 budgets still suffice. Failure of
either budget defeats the prediction. This is a challenge to the
hope that simple timing limits can rescue robustness. The 30 ms
scenario represents three clicks separated by at least 15 ms in
the [paired-table hygiene rule](../../tools/coda-pairs.md).
It does not estimate an animal's production limit. Also test
durations selected on other dates and find the largest feasible
common duration on a stated grid.

## Fixed list and measured occupancy

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant,
original retagged CSV SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
External data terms unclear. Use the project files below at the plan
revision (SHA-256 after CRLF to LF). Share no input records or
corrected event lists.

| File | SHA-256 |
| --- | --- |
| [Register](../../tools/encounters.csv) | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| [Pairs](../../tools/coda-pairs.csv) | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| [Faults](../../tools/known-faults.csv) | `c3da4f79ec00c3c7a4d67dbc02cc7f1e74b727e817de44e3d68b1fb64b58d1b0` |

For each register date with S19A take the first listed S19A view,
matching by unique Tag suffix. Use all 14 calendar groups, including
dates with multiple spellings. Sort within tag by exact TsTo, then
input line, header 1. Exclude every row at a tied start and any
nonbinary Focal. Break permanently at each removal and each date
or REC change. Within a remaining run, split after any gap strictly
over 10 s. Retain singletons. Require 2,888 rows in 221 blocks and
1,278 changes as in #4238. Repeat after excluding the date with
most retained rows, earliest for ties. Never add, borrow or count
a second view or annotation of an event as a new event.

Each listed interval starts at TsTo. Use the larger of Duration
and the sum of positive known gaps among the first nClicks−1
numbered ICIs (at most 40). Missing entries contribute zero to
that sum. Use exact supplied decimals. Treat listed intervals as
obstacles, including every tail still active at a later start.
Overlaps already present remain. Each new coda occupies its full
duration d and must leave at least 2 ms before the next start.
A new start must also leave at least 2 ms after any preceding
occupied interval. This clearance exceeds the 1 ms shared-click
screen. The test only constrains insertions. It cannot certify the
original labels, the true end of any coda or physical detectability.

## Allowed schedules

Always keep listed times and labels. Insert only strictly ordered
new starts, each labeled 0 or 1. Evaluate on the same arrival clock
without distance or clock corrections. Define a normal gap as at
most 10 s between adjacent listed starts in a run. At a longer
gap one may **join** by placing enough additions there that no
resulting gap exceeds 10 s, or **retain** the break. Rebuild the
blocks from all corrected times. No new block consisting only
of unlisted starts.

1. **Inside, primary.** Insert only in normal gaps or in longer
   gaps that are joined, after all preceding listed intervals end
   and before the next listed start. Apply both clearances. Insert
   nothing in long gaps left unjoined. No starts before the first or
   after the last in a permanent run.
2. **Ends.** Add a reserve of 10 s immediately before the first
   start and after the last start of each permanent run. At an
   unjoined gap of length G>10 also allow two reserves of length
   min(10,(G−10)/2), one from the preceding listed start and one
   up to the next listed start. Each reserve must contain each new
   interval in full, including its 2 ms trailing clearance. At a left
   edge of a corrected block work backwards from the listed start.
   At a right edge wait for all occupied tails and clearance. The
   break must remain strictly above 10 s. Outer run reserves are
   hypothetical time in each run's own coordinate. No claim of
   recording coverage beyond the marks.
3. **Additional voice.** Repeat Inside and Ends letting new calls
   overlap all existing zero intervals, since zero can pool many
   voices. Keep 2 ms after every listed *start*, preserve the full
   exclusion for listed ones and still serialize all new intervals.
   New intervals must finish by the next listed start with the same
   clearance. This releases one source of blocking. It still excludes
   overlapping new calls on distinct unobserved channels.
4. **Unlimited reference.** As in #4238, charge at least
   ceil(G/10)−1 starts per joined long gap. Give every internal
   gap and both outer ends of every resulting block unlimited
   capacity, retaining the ban on hidden-only blocks. Verify
   whether this recovers both unrestricted thresholds and gives a
   lower bound for all listed schedules.

For each corrected block count adjacent changes S and subtract
2ab/(a+b), the mean on shuffling its corrected counts a and b. Sum
over blocks. The first failure is the fewest additions for which
the minimum sum is at most zero. Prove the slot capacities and the
minimum extra changes for each allocation. For a gap joining equal
labels, introducing the other label costs at least two changes. At
an outer end this costs one. With opposite endpoints either label
fits without an extra change. Account simultaneously for lower
and upper capacities and the need for whole calls. Search budgets
through 300, reporting a lower bound if still positive. Require
exact sign by rational arithmetic or rigorous error bounds.

## Comparisons and validation

* Compute all five thresholds at d=30 ms, including the preceding
  score and an attaining correction. Repeat for the lower decile
  of screened durations on **other** dates, one value per date
  applied to all its additions. Use the ceil(N/10)-th shortest
  measured duration across all N qualifying rows pooled over the
  remaining dates of that panel, without interpolation. Exclude all
  related views of the target date and, for the reduced panel, the
  largest date as well. This describes short annotated calls and
  need not represent missing ones.
* For Inside and Ends, with and without the additional voice, find
  the greatest integer d in milliseconds from 30 through 2,000 for
  which each original budget (195 or 115) still suffices. If neither
  endpoint brackets the transition, report the corresponding limit.
  Check the neighboring failing grid point wherever available.
* Define the screened sample exactly as in
  [the occupancy plan](https://github.com/weals-theater/whales2human/blob/e9e7b101cb86bdd2567fb74068cd8ffae2a8db0c/experiments/role-intervals/plan.md).
  Require integer nClicks from 3 to 41 and the first nClicks−1
  numbered ICIs all present and each at least 15 ms. From TsTo and
  successive sums, flag both valid rows in any original block with
  two marks within 1 ms inclusive, or onsets within 1 s inclusive
  and equal click counts with corresponding gaps all within 2 ms
  inclusive. Also flag both endpoints of any S19A paired-table
  link with nonzero part or Focal one at both ends. Remove invalid
  and flagged rows and rows at or beyond the listed time breaks
  of s06-skipped-seconds in known faults, using Tag suffixes and
  TsTo. Split permanently at removals. Check for 2,393 rows in 335
  blocks. Repeat Inside and Unlimited on this screened roster for
  both date panels and duration rules. Keep the primary largest-date
  choice throughout.
* Report date contributions and leave out each original calendar
  group in turn in the primary 30 ms case. Verify an optimal
  allocation by constructing actual times and rescoring, without
  exporting individual records. Use a second solver or direct
  enumeration on small samples including exact fits, an occupied
  tail crossing another mark, mandatory bridges, constant labels,
  endpoints and singletons. Give any mismatch or unresolved sign.

The exercise is retrospective. It predicts neither behavior nor
a listener's response. There is no identified sender, receiver,
hearing, real-time horizon or independent biological test.
Unknown coverage, false positives, overlapping calls, common
omissions, reflections and errors of attribution remain possible.
Finding a feasible repair alone gives no estimate of real omissions.
