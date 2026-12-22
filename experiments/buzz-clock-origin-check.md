# Additional clock check after the first order counts

The [planned comparison](buzz-clock-order-plan.md) gave 68 uses of
an unfinished donor across 540 forecast rows, 29 distinct links.
These are conditional on #148's offsets. Before interpreting the
result, check the two origins against the archived minute table.
This additional check was **not** in the first plan. We have seen
#148's and #101's comparisons, the archive fields, row counts and
the first two 182a times. No offset estimation by optimizing matches.

Use [Isojunno (2020)](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b)
`mtab` on 182a/b and 186a/b only. Derive each recording origin from
`Start_UTC - sfromtot` on every minute, check constancy against the
assumed offset and retain the precision actually supported. Count
2018 btab starts against the 2020 `nBUZZ` counts in half-open minutes,
capped at the number in that minute. Report coverage on each clock,
and compare the **same starts** with measured counts on both clocks.
For 182a, withhold preference if recording origin does not improve
the common-set count. These releases share recordings. Agreement
can support a time reference, never independent replication or
subsecond physical timing. Do not change the original results.
