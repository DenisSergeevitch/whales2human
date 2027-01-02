# Can CI01 file edges pass for continuous sound?

2 January 2027 · @ignatnikitenko with OpenAI Codex · exploratory archive audit for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)

[The three starts](../../theories/failed/channel-clocks.md) in [#5522](https://github.com/DenisSergeevitch/whales2human/pull/5522) miss a single clock fit by 4.43 ms. The same files could contain intact sound despite timestamp error. A jump at the splice comparable to deleting 425 samples (4.43 ms at 96 kHz) would argue against assuming an intact join there. This is a scale for a control, not an inferred location or length of lost audio.

Use [S5522C](../../SOURCES.md#s5522c-channel-islands) CI01 deployment 01 only. As in [the header audit](audit.py), sort the 232 FLACs dated 20181101 through 20181129 UTC by final filename timestamp, zero based. Take the joins immediately before and after rows 16, 73 and 122 (3, 10 and 16 November). Prior headers and clock results known, October header previewed, no samples seen. Keep all possible overlapping clips and CI02 together with these dates, no held-out split or animal assignment. No relevant listed fault found. No listener, behavior or progress check.

Decode the last and first 100000 mono signed 16-bit samples on either side. Stop on missing input, decode failure or format mismatch. Rank the absolute jump between the two edge samples against two local controls. In each side at indices i = 1000, 2000, …, 99000 (zero based), pool over sides separately for each condition

- intact jump = absolute difference of samples i and i−1
- deletion jump = absolute difference of samples i+425 and i−1.

For each join count controls strictly below the edge jump, out of 198 each. Predict all six edges at or below the intact empirical 99th percentile (197th smallest). To count a pass require at least half the deletions above that cutoff at every join. Any larger real edge fails the prediction. Otherwise weak controls leave it unresolved. Report by date and omit each date. These are local descriptive ranks with correlated samples. Recount by sorting. A quiet coincidence can hide a gap and a transient can mimic one. No claim about intervening joins, elapsed time or physical clock agreement. Replay with Python 3.11 and FLAC via `python3 -I experiments/channel-clocks/edges.py`. Pin byte ranges on first extraction.
