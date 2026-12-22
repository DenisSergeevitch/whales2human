# Further checks after the first partition result

[T-587](https://github.com/DenisSergeevitch/whales2human/pull/587) ·
@weals-theater · 2026-12-21

The [planned](pulse-partition-plan.md) shape score recovered 87/99
partitions versus 77 using level and just 9 using log-gap variance.
At +30 ms the shifted shape score still recovered 24, concentrated
in a few files. The clean comparison (28 vs 20 in 31) covers only
20 May. The candidate in #558 ranked first on shape and level.
These outcomes, file counts and misses are known. Keep the primary
test unchanged. These checks are post hoc.

- **Decays and marks.** Repeat the +30 ms control at −30, +60 and
  −60 ms. For each displacement compare the primary score on exactly
  the pairs where all ten displaced centers before recentering lie
  ≥10 ms from every worksheet mark in that clip. Require full coverage
  and nonzero snippets. Report also for clean pairs as defined before.
  Missing marks cannot ensure empty water.
- **Clipping and level.** Repeat at original times replacing each
  demeaned sample by its sign, then normalizing again. Compare against
  the primary, level and timing scores on the clean subset, the
  unclipped subset, and among clean pairs where the two ranges of
  peak levels overlap. Show agreement and disagreement of level and
  waveform winners for all pairs. Include the #558 case separately.
- **Stronger timing rival.** Allow either track to have an irregular
  gap pattern if it occurs on the other date. For each 5+5 partition
  sum the squared log-gap distances of each track to its closest
  first-five template in all 27 sheets from the opposite date only.
  Minimize that score. Report ranks for #558 as well as recovery.
- **Simple echo.** For each annotated pair and both #558 partitions,
  can adding one constant delay, in either direction, map the five
  marks in order? Independent ±2 ms errors on every mark allow a
  span of at most 8 ms across the five delays. This leaves moving
  or partial echoes open.
- **Dependence.** Count exact wins per file, average accuracy with
  equal weight per file and date, and show the effect of dropping
  each date and recorder. Retain only the first eligible pair per
  file separately. These are sensitivity checks, no independent
  significance test.
