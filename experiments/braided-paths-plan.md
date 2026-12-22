# Can arrival differences separate two interleaved trains without role labels?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory · before scoring

[#715](https://github.com/DenisSergeevitch/whales2human/pull/715) found
35 paired boundaries labeled overlap on both receivers. #395 and #638
tested differences between calls, #640 vertical bounds, #713 interpolation
and #726 uncredited sources. Here test **simultaneous paths** within
overlaps, including all interleaved marks. All dates reused, offline,
no caller assignments, listener prediction or fresh validation.

Use [S19A](../SOURCES.md#s19a-retagged-deployment), alphabetical A,B.
Match complete trains ≥4 clicks by count and each gap within 2 ms,
unique both ways within same-date tag pair. Take **all** pairs of
links with earlier and later onsets ordered the same way, strictly
overlapping on both clocks and onset lags within 100 ms. One pair
per comparison. For click rank within each row use time t on A and
lag B−A. Exclude equal A times from path scores. No fitted population
parameters. Report score by date and after dropping each date.

1. **H1 · distinct paths necessary.** Compute the least uniform lag
   error needed for a single path varying by ≤6 ms/s across the union,
   versus two such independent paths. At 1 ms error expect at least
   one union failure with both rows feasible which survives dropping
   any one mark. Count planted separations adding 5 ms to the second
   series. With ≥15 overlaps and ≥50% raw planted detection, zero robust
   cases retires this separation test. Otherwise a null is inconclusive.
2. **H2 · opposite motion.** Under reciprocal emission linear delay
   slopes should move oppositely. Center each train in time and lag,
   fit one least-squares slope with opposite signs versus the same
   sign or separate constant lags. Leave each mark out in turn,
   recomputing centering. Average squared error within pair then date,
   weight dates equally. Require ≥10% lower error against both and
   savings over common slope after omitting each date. Need ≥15 pairs
   and ≥2 dates. Check a common clock slope up to 0.05 ms/s, and the
   subset with reciprocal single credits.
3. **H3 · grouping.** Hide memberships of all pooled A marks except
   the earliest. For ≤16 total marks, exhaustively assign the original
   counts preserving overlap, order of starts and the earliest mark.
   Keep each individual mark's B correspondence fixed. Does minimizing
   sum of squared deviations from each group's own mean lag uniquely
   recover the observed partition? Compare with minimizing within-group
   squared deviations of each successive A gap from its group's mean
   gap, and uniform assignments. Count ties as misses. Require ≥50%
   exact recovery and ≥10 points above both controls on ≥12 pairs.

Retire H2/H3 on a miss with enough support, else inconclusive. Show
competing row or mark reuse, examples, numerical checks and results on
row-disjoint pairs. Verify main counts independently. Timing selection,
ambiguous ranks, path changes and echo picks limit every interpretation.
