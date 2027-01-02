# Which order changes could travel time alone erase?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory plan before the new delay scores.** At one recorder
two starts can arrive in either order even if the emission order
is fixed. How large must a correction be to erase the excess of
changes in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)?
Does it take a quite different correction if one source must move
continuously, rather than allowing a different source on every call?

We know the free shuffle scores and the threshold of 104 individual
role errors at fixed times. [#3540](https://github.com/DenisSergeevitch/whales2human/pull/3540)
held switch totals fixed to test tempo under uncertain order.
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
studied incomplete lists under assumptions on detection. Here totals
can change, and the question is how much uncertainty in *order* is
compatible with the sign, jointly with errors of assignment.
[#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238)
shows why changing boundaries could matter. In
[#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275)
we have also seen how using intervals changes a shuffle reference
(47.12% reduction on its screened sample). Here we return to the
ordinary comparison and vary the order itself. No delay outcomes in
this plan have been calculated. All dates already used.

**Prediction.** Even giving *every* listed start its own unknown
delay in [0,0.2] seconds, all corrected orders will retain positive
excess at fixed labels and blocks, both for the whole roster and
after removing its largest date. Equality or a reversal in either
panel defeats the prediction. The 0.2 s scale comes from the
[paired-table alignment allowance](../../tools/coda-pairs.md).
We use it as a stress scale. A difference in travel times to two
tags cannot bound absolute range.

## Inputs and preparation

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant,
original retagged CSV SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use the following project tables at this revision, hashing CRLF as LF.
No raw rows or identified event lists in outputs. External terms unclear.

| File | SHA-256 |
| --- | --- |
| [Register](../../tools/encounters.csv) | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| [Pairs](../../tools/coda-pairs.csv) | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| [Faults](../../tools/known-faults.csv) | `c3da4f79ec00c3c7a4d67dbc02cc7f1e74b727e817de44e3d68b1fb64b58d1b0` |

For each register date take its first S19A view, identifying Tag by
unique suffix. Retain all 14 date groups including dates with several
spellings. Keep other tags and reannotations with their dates, using
no other view to add events. Within each view order by exact TsTo
then CSV line (header 1). Drop all ties and nonbinary Focal. Break
permanently at each excluded row, REC change or date change. Split
each remaining run after a gap strictly over ten seconds. Retain
singletons. Require 2,888 rows in 221 blocks and 1,278 changes. Pick
the date with most retained rows, breaking ties by earliest date.

For each resulting block let S count adjacent changes, a and b count
the two labels and U=2ab/(a+b). Sum S−U, including zeros. U is the
expected score S under a hypothetical unrestricted shuffle of the
**resulting** counts within each block. This statistic is a property
of a list. Calling it positive does not exclude resting time, shared
arousal, mislabeling, echoes or missing calls.

## Four order models

Subtract a delay d in [0,D] from each TsTo. Within each existing
block order corrected marks by nondecreasing corrected time. At
equal corrected times choose any compatible order including either
order of opposite labels. This definition concerns weak orders, not
a claim that ties have positive probability. Keep each block and
its membership fixed. Apply the following constraints separately
in every block.

* C. Ones have zero delay and zeros share one common delay.
* M. Ones still have zero delay. Between successive zeros with
  recorded time difference h, allow delays to differ by at most
  2h/149. Under a hypothetical constant sound speed 1,500 m/s
  as in [T-297](../../theories/current/pair-range.md) and source and
  receiver speeds each at most 10 m/s, the direct distance can
  change by at most 10(h+|Δd|)+10h metres. Thus 1490|Δd| ≤ 20h.
  This is a necessary restriction for those scenario speeds.
  A feasible delay sequence need not describe an actual trajectory.
* P. Ones have zero delay, zeros can have arbitrary individual delays.
  Several callers may contribute zeros.
* A. Everyone can have an arbitrary individual delay. This includes
  pure picking uncertainty of ±D/2, up to translation. It need not
  be produced by direct paths or preserve arrival order.

For each model on both panels, compute the minimum S−U at D=0,
0.02, 0.2 and 1 second and the **smallest D** permitting a nonpositive
sum. Search the exact breakpoints in the original decimal data. Show
whether the previous distinct breakpoint still forces a positive
sum, and report impossibility if no D suffices. For C/M/P use bins
between consecutive ones for the zeros and intersect feasible delay
intervals. Prove which breakpoints suffice, including possible ties.
For P/A justify preserving order within each observed binary label
without restricting the optimum. Verify examples with enumeration
and check attaining orders separately. Report contributions to the
primary minimum and the range omitting each whole date or each
maximal run of successive calendar dates.

## Errors, selection and boundaries

1. Under A, allow any recorded role to be wrong at unit cost and
   recompute both S and U from the corrected labels. Delays remain
   unconstrained by those labels. Find the fewest role errors to
   erase the excess for D=0, 0.02 and 0.2 on both fixed panels. Check
   the zero-delay result against #3974, the preceding budget and an
   attaining solution. No addition or deletion of calls.
2. Repeat the fixed-order-model comparison at 0.2 s on the screened
   subset below. Reconstruct the panel as in
   [the interval plan](https://github.com/weals-theater/whales2human/blob/e9e7b101cb86bdd2567fb74068cd8ffae2a8db0c/experiments/role-intervals/plan.md)
   before any occupied-role restriction. Require integer nClicks
   3 through 41 with all first nClicks−1 numbered ICIs at least
   .015 s. Calculate click times from TsTo and cumulative gaps.
   Flag both rows of every pair of valid rows in the same original
   block with any two marks within 1 ms inclusive, or with onsets
   within 1 s inclusive, equal click counts and every matching gap
   within 2 ms inclusive. Also flag both rows for all S19A links
   in the paired table whose part is nonzero or whose two Focal
   values both equal one. Drop invalid and flagged rows and those
   at or after the listed time breaks in s06-skipped-seconds
   (known faults, Tag suffix and TsTo). Split on every removal.
   Expect 2,393 rows in 335 pieces. Keep the original largest-date
   definition. No inference of silence where there is no mark.
3. For the original unscreened roster examine a distinct variant
   of C. Require a common delay for all zeros within each permanent
   run, letting different runs have different delays. At D=0.2 and
   1 second re-sort and **rebuild** all ten-second boundaries from
   the corrected times, permitting both splits and joins. Respect
   permanent breaks. Compute the minimum sum versus the same model
   with fixed blocks. Account for all order and gap breakpoints,
   their open intervals and all possible tie orders.
4. Test synthetic cases with constant roles, nested uncertainties,
   exact ties, a moving source near the allowed rate and changing
   ten-second cuts. Give an independent implementation for key
   numbers or exhaustive checks. Document failed attempts and scope.

All analyses concern retrospective time and role annotations. Neither
[close timing](../../theories/current/joining-summary.md) nor a
delay-compatible ordering identifies an animal or establishes that
a recipient heard a sound. No trained predictor, listener outcome,
new encounters or behavioral horizon. Independent assignment, direct
paths, clocks and coverage would be needed for such claims.
