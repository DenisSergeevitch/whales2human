# How often must the source change on a whole-second clock?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory measurement test.** [@alitsvin's #4493](https://github.com/DenisSergeevitch/whales2human/pull/4493)
allows two nonoverlapping spans in 948 of 1,325 tied Pacific pairs
from [@kirill-developer's #4488](https://github.com/DenisSergeevitch/whales2human/pull/4488).
Can a *whole sequence* still require a change of source even where
**every pair** admits one source? These same recordings have been
examined in [#4403](https://github.com/DenisSergeevitch/whales2human/pull/4403),
[#4408](https://github.com/DenisSergeevitch/whales2human/pull/4408)
and [#4409](https://github.com/DenisSergeevitch/whales2human/pull/4409).
The reported joins, pair results, duplicate discrepancies, headers
and hashes are known. I have not computed joint schedules or bounds
for them. No train/test split or independent replication.

[Joining](../../theories/current/joining-summary.md) and
[shared rhythm](../../theories/current/shared-rhythm.md) need independent
sources to test listener timing. Here a source means only a sequence
of nonoverlapping annotated first-to-last click spans. A missing start
may destroy any particular adjacency in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974),
but can it reduce a lower bound on the **number** of source changes
in start order? This test assigns no speaker identities, cue arrival,
recipient, behavioral horizon, response or cause.

## Input

Follow [@crimeacs's #4403](https://github.com/crimeacs/whales2human/blob/4ab62e83c8aacd7aa58a6574f2a788e22f4b0723/experiments/pacific-clock/README.md)
and [our #4409 clock reconstruction](https://github.com/DenisSergeevitch/whales2human/pull/4409).

* [Hersh, Gero, Rendell, Cantor, Weilgart and colleagues, S02 v2](https://osf.io/download/9hwmj/?version=2)
  SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
* [Bermant, Bronstein, Wood, Gero and Gruber 2019, S20](https://doi.org/10.1038/s41598-019-48909-4)
  [S7](https://pmc-oa-opendata.s3.amazonaws.com/PMC6715799.1/41598_2019_48909_MOESM3_ESM.xlsx)
  `c60e9712dd09a44ac912d4591f672cabc3ffea0241392fcb053ae20cfc16114e`.
  The paper is CC BY 4.0. Separate table terms unclear. Publish code
  and aggregates only.

1. Match S7 CodaNum to numeric S02 coda_number, trimming spaces and
   accepting integer-valued decimal notation, never stripping a prefix.
   Treat a blank interval as zero. All first eleven ICI must match
   within .0015 s inclusive or, failing that, agree with twice S02
   within .0055 s. Require one-to-one accepted links. Parse FullDateTime
   as spreadsheet time or month/day/year and 24 h time. Require integer
   seconds. Stop unless 16,219 links before filters. Work in decimal.
2. Exclude every S7 date with a doubled link and every year from 2013
   on. Keep direct links with matching full date, year and click count,
   2 to 31 clicks and strictly positive first n−1 intervals. Use their
   sum for span duration. Sort by second, then S02 row. Within date,
   drop a mark of ≥4 clicks if any of the preceding 30 kept marks is
   within 2 s, has equal count and agrees on all 30 ICI within .001 s
   inclusive using binary64 as in #4403. Then keep only nonblank types
   other than #N/A. Replay #4493's same-second and one-second pair
   counts. Report and explain any discrepancy before proceeding.
3. Do not treat unmarked stretches as silence. Keep dates separate.
   A complete date must have all its S02 and S7 rows matched to one
   another, without any date, year or count mismatch, before thinning.
   All clocks on a date are assumed common. The recovered time as a
   start marker remains an assumption.

## Schedules and forecast

Put a start with stamp s somewhere in [s,s+1) seconds. Use a half-open
span starting there. The same source can resume exactly at its previous
end. Allow any number of sources, any ordering of ties and no positive
required pause. Minimize changes of source between successive starts
within each date. Count no transition across dates. Report the sum
and its range when omitting one date. This is a finite-record bound.
There is no random sampling inference or presumed complete coverage.

Split before a stamp if the largest possible earlier end (supremum
over all previous marks) does not exceed this stamp's earliest start.
This permits the same source at the boundary. In each resulting block,
ask whether **every** pair separately fits one source and yet its
minimum change count is positive. Include all pairs regardless of lag.
Predict at least one such block on at least two dates, so removing any
one date leaves a counterexample. Fewer dates retire this prediction.
Also report the number of changes supplied by such blocks, their sizes
in aggregate and date support by anonymous groups. Retain results if
only a narrower deterministic bound survives.

Treat false marks as arbitrary row deletions **after** selection,
without undoing thinning. For each block compute the minimum changes
for each allowed number of deletions until zero is possible. Minimize
the total jointly across all dates at budgets 0, 1, floor(N/100) and
floor(N/20), where N is the selected row count. Also find the minimum
deletions to erase all changes. These are stress tests, without any
assumed error rate. Prove whether adding any number of overlooked
starts can lower the bound. No upper limit on the missing count and
no claim about a rate or transition probability.

## Challenges and checks

1. Repeat on complete dates only. Separately use decimal .001 s for
   duplicate checking on all dates, and separately remove **both**
   members of every retained pair within 2 s of equal count ≥3
   agreeing on all n−1 ICI within .010 s in decimal. Apply the latter
   screen simultaneously once. It may discard genuine close rhythms.
2. As a joint adverse case take the main retained rows, complete
   dates only, remove both members as above, reduce each contributing
   interval by .0125 s down to zero and expand each start window to
   [s−.05,s+1.05). [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399)
   reports a 12.5 ms grid on some recordings. We deliberately apply
   it to all and allow an additional 50 ms either way, four such
   steps. Permit reordering even across adjacent seconds. Allow a
   zero span. These tolerances are hypothetical. Report all budgets,
   counterexamples and leave-one-date-out zero-budget ranges again.
3. Compute by dynamic programming over orders, merging dominated
   earliest start and finish states. Verify with a second method for
   fixed orders and small blocks, a separate whole-panel one-source
   deletion count, exhaustive examples and checks at exact touching,
   strict upper edges, competing ties and reversible adjacent stamps.
   Validate an attaining schedule. Specify and date any unresolved
   implementation choice before using it.

An echo, a row split, overlapping recordings with unrelated clocks,
bad onset semantics, or intervals compressed by changes in propagation
can violate the model. Coarsening alone is the rival addressed here.
The next check would use direct arrivals, independently timed source
labels and explicit segmentation disagreements.
