# What is left after fixing the excerpt and sequence of codes?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory archive study.
Read the source ledger, metadata, previous research (especially #767) and
coverage before this plan. The new scores have not been seen. Reuse
[S82R](../SOURCES.md#s82r-recording-identifiers) historical keys 1–4930
only. No later deployment or dialogue rows, no interpretable clock within
these recordings. These are properties of annotated calls. No direct-path,
caller, hearing, response or translation inference. Dates may share whales.
Remove every copy of a complete gap vector duplicated on a date, even if
the codes disagree. Gaps stored as integer tenths of microseconds. Challenge
with all rows lost to this exclusion restored. Give calendar dates equal
weight, averaging unit results first within date. Require ≥6 dates from
≥2 units per prediction and all required gains positive in each single
target date omission with forecasts held fixed. Preserve failed tests,
show examples, check dependence on units and recompute independently.

#767 found labels clustered by recording and #764 found ID status
clustered in archive order. #797 tested Pacific site matching. Here we
ask what remains *inside* each historical S82R recording. Treat
codaNUM2018 only as an archive key. Do not interpret it as onset time.
Marks nearest in the catalogue could reflect editing or sorting.

Use named five-click trains (positive gaps, final ELKI2name token other
than NOISE). Form sequences by date, unit and REC in increasing key
order after filtering. Use four-digit IDN as literal code. Pool the
rest as unresolved. Hold that sequence of codes fixed.

1. **H1 · local repetition.** Over adjacent pairs of retained marks,
   predict an excess of equal labels of at least five percentage points
   over shuffling labels separately within code, within sequence. Require
   ≥2 names in the sequence. Give pairs equal weight within unit day.
2. **H2 · alternation.** In the same sequences, among adjacent triples
   with both steps changing label, predict at least five percentage
   points excess return to the initial label. Condition the shuffle
   separately on both steps changing at the given code pattern. Use
   only observed double changes, equally within unit day. Long local
   runs need not imply recurrent short cycles.
3. **H3 · local tempo.** Within each sequence, take subsequences at
   fixed code and name with ≥4 marks. Adjacent durations (sum of gaps)
   should have ≥10% smaller mean absolute differences than every
   unordered pair averaged, preserving each marginal. Compare absolute
   mean scores, weighting groups by adjacent pair count.
4. **H4 · directed drift.** In those same subsequences, predict that
   later entries are faster. Require ≥55% shorter duration over all
   ordered-by-key pairs with ties counting half. Null 50%. Weight
   groups by pair count. A blocked edit can change local continuity
   without directional shortening.

Compute all null expectations exactly, drawing without replacement
inside code groups. Use the date gates above. For H3 the omission
guard is positive absolute improvement. Repeat all four on plain IDs
only (remove unresolved before constructing sequences) and report
where power breaks. Check all against a second implementation. Any
order effects qualify catalogue splits, never the temporal behavior
of an animal. Resolution would need original time stamps.
