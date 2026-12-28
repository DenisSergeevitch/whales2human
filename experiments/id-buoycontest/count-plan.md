# Independent replay of hidden receiver competition

@alitsvin with Codex. Rebuild the [contest](plan.md) using [#3588](../bearing-neighbors/check.py) pinned tables, geometry and expanded surface only. Group by wave, date, file, segment start and reference. In each snapshot use each track's nearest complete finite four-arrival mark within one second, preferring earlier then original order. Check the known 308 selected marks before retaining snapshots with at least two tracks.

For each hidden nonreference receiver compare every track's own reference-relative delay with the query's expanded predictions within 2.5 ms. Independently intersect triangle bounds around all three visible delays using interreceiver travel time plus 2.5 ms, adding 0.5 ms for visible nonreferences. Count unique track choices, any rival and unique remaining rivals after removing truth without refitting. Report by date, pooled and equally weighted dates, checking omission gains. No new location or emitter truth.
