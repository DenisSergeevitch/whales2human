# What must two listeners miss within a linked pulse train?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory, before new scoring.** Two lists may contain different
numbers of clicks, forcing some absent counterparts. Does the timing
force loss on **both** sides of the same link even after allowing
all possible matchings and moving sources and receivers? Do not
use a fixed permissible lag spread, a minimum percentage match,
or a trusted first pulse.

[T-3074](../../tools/coda-pairs.md) by @lemonleks links the trains.
[T-3790](../../theories/current/alternation-cost.md) compared
different first clicks and bounded delay drift on selected
alignments. It already found 46 links incompatible with a 1 ms
delay allowance and 6 ms/s drift under every maximum alignment in
its 5 ms band. Our [#4509](https://github.com/DenisSergeevitch/whales2human/pull/4509)
on the same material needs a change in two blocks at 0.5 ms per arrival, and none at 2.5 ms
under a nearby-source model for one anchor per train. Those results,
the link screens, table layout and checksums are known. I have not
maximized matching of all clicks under the direct moving-source law.

Here test each linked pair separately. Keep every pulse in a
retained row. Count missing **pulse marks** on these two lists
conditional on a single source and correct dating of each arrival.
No new evidence of response for [shared rhythm](../../theories/current/shared-rhythm.md).
The bounds on recorded pulse losses will not calibrate unrecorded
codas for [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
or [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).

## Model and proposed theorem

* One moving point emits distinct direct pulses at unknown times.
  Two moving receivers and the point have speed at most v=4.5 m/s.
  Constant sound speed c=1500 m/s. Independent unknown absolute
  clock origins, common time scale, each recorded arrival within
  σ=0.5 ms. No distance bound or near-tag constraint. No required
  silent intervals, no common clock fit across different trains.
  Treat these as sensitivity settings.
* Use a strictly increasing measured sequence on each side. At
  first every mark is real and recorded once on its side. Allow
  arbitrary misses, including pulses heard by neither side. A mark
  can have at most one counterpart. Maximize K, the number of
  common emissions, among all alignments and physical histories.
  Predict the exact minimum number of missed counterparts with
  at most b arbitrary false marks is max(0,n+m−2K−b). A separate
  count n+m−2K−|n−m| tests what timing adds to unequal list lengths
  when b=0.
* Set a=((c−v)/(c+v))² and κ=(1−a)/(1+a). For a candidate pairing
  let d=y−x and t=(x+y)/2 be the listed lag and midpoint in seconds.
  Conjecture that a strictly ordered matching can be embedded
  precisely when each two of its pairs satisfy
  |Δd| ≤ 2κ Δt + 4σ. Derive the error factor and both directions,
  including the unmatched events. Try to construct actual positions
  on a line, verify path lengths and prove strict order even at
  equality. Account for possible swaps when a gap is shorter than
  2σ. Give the limits with ties, speed variation and unknown scale.
* Use rational arithmetic. Compare two independent matching
  algorithms for every link. Test synthetic equality and short-gap
  examples, and verify maximum-matching trajectories at the
  primary settings. A failure of sufficiency downgrades the bound
  to a necessary screen.

## Inputs and decision

Reused [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant.
Separate terms unclear. No data redistribution. Use the
[tools](https://github.com/DenisSergeevitch/whales2human/tree/2e5a86e73c55a3440f3fdb70a5be36c2e52375ce/tools)
at 2e5a86e73. Check these SHA-256 values (normalize CRLF to LF
for tools only).

| Input | SHA-256 |
| --- | --- |
| S19A | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| tools/coda-pairs.csv | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| tools/encounters.csv | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| tools/known-faults.csv | `54864a47240eaf80df818539d0e5b7bc33b62a68853243b73a6e3b44582fd1fb` |

1. From 461 S19A links retain part=0 without repeated rows within
   the unordered pair of tags. Require on each side 3–41 clicks,
   no tied TsTo on that tag and finite gaps of at least 15 ms.
   Use exact decimal inter-click intervals. Omit the entire
   [#4389 disputed tail](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
   as in #4509. No further alignment or identity filter. Count
   support in encounter groups, pooling rotations as in #4509.
   A sum is over linked pairs, not distinct biological events.
2. Predict **at least three groups** with a positive timing excess
   (both sides missing at least one pulse) at 0.5 ms, and at
   least one such group after excluding both dates with clock
   skips in #3790 (three-view and 70-link groups). Fewer retire
   the prediction. Report the number of affected links, overall
   counts, leave-one-group-out range, equal-sized lists separately
   and the number of arbitrary false marks required per affected
   link to erase the timing excess over the original length gap.
3. Repeat at σ=0, 1, 2.5 and 5 ms, v=0 and 9 m/s separately,
   then with c=1450, v=9, σ=2.5 ms plus a common per-arrival
   uncertainty of 1000 ppm times the longer train duration.
   Repeat the main setting allowing every positive gap below
   15 ms too. Distinguish this wider clock error model from
   estimating an actual drift.
4. No independent field test or holdout. A bad link, merged
   speakers, multipath, duplicated entries or using a later
   click peak can mimic an absent counterpart. The next test
   would independently localize and count the pulses on a third
   instrument.
