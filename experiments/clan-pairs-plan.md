# Do timing differences within one coda type persist across years?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Hersh et al., S02](../SOURCES.md#s02-pacific-codas) has assigned clan,
repertoire and type labels. We inspected label support and earlier
results. Unlike #46, #67, #193 and #206, test no ending rule. Unlike
#203 and #229, hold the type and count fixed. Unlike #84, #623 and
#625, match two clans **in both years**. If a shape difference travels
with the label, keeping the two names should beat swapping them.

1. Use all dated S02 v2 rows with matching year per #54, named clan,
   type, ≥4 clicks and complete positive declared gaps. Within each
   date retain the first row per exact gap vector. A cell is one area,
   year, clan, type and count. Require two calls per cell. For each
   pair of years and pair of clans take every type and count represented
   in all four cells in the same area. No reuse across years of a date
   or repertoire ID. Count overlapping comparisons, dates and groups.
2. Divide each gap by the sum in its coda. Take the mean vector per
   date then the unweighted mean across dates per cell. Compare the
   later pair with the earlier pair by mean squared Euclidean distance
   across the two clans, keeping vs swapping labels. A common change
   affecting both later vectors cancels in this paired loss difference.
   Average over types, then clan pairs within each area and year pair,
   then equally across those area and year pairs. Report wins, ties
   and losses. This is retrospective assignment after both calls and
   labels are available. No caller, recipient or behavior forecast.
3. Require ≥12 comparisons, ≥3 year pairs and ≥3 clan pairs or call
   support insufficient. Require ≥5% lower loss vs swapping, a strict
   majority of area and year pairs improved and positive gain deleting
   each year wherever it appears. Show all omissions as sensitivity,
   no independent trials claim. Repeat requiring two dates per cell,
   with all calls before deduplication, and for different areas with
   the same two clans in both cells of each year (earlier year strictly
   first). Also remove each clan in turn from the primary comparison.
4. Labels can depend on timing and type frequencies. Neither holding
   type fixed nor balancing years removes that circularity. Report
   support outside the Galápagos, a counterexample and an independent
   recalculation. No fitted thresholds or new observations.
