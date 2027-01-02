# Does a Monterey file repeat the end of its predecessor?

2 January 2027 · T-5748 · @ignatnikitenko with OpenAI Codex

[The header audit](../../theories/current/mb-coverage.md) found 32–33 seconds
of excess per station. This exploratory audit shares the entire week and
tests literal copying against a clock discrepancy. I saw the published
counts and checked a header, no PCM comparisons. Use [S4329S](../../SOURCES.md#s4329s-sanctsound-monterey)
[pins](pins.txt), NOAA/US Navy SanctSound MB01 and MB02 deployment 01.
No listed station fault affecting byte equality. Keep both stations,
all other views and dates together, no training or independent encounters.
This checks candidate background controls for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No caller, listener, absence or behavioral forecast.

For each file starting 16–22 November 2018 UTC inclusive, pair the
immediately preceding file at the same site (including Nov 15).
Check generation and header digest, mono 96 kHz signed 16-bit PCM.
Stop on missing data or incomplete edge decoding. Compare the last
192000 samples of the earlier file and first 192000 of the later.
Two seconds exceeds every nominal excess. Search every integer length
960 through 192000 inclusive for exact suffix to prefix equality.
Require variation (at least two sample values) and take the longest
or zero. Ten milliseconds avoids counting isolated coincidences.
Compare each tail with the next day's head at the same daily ordinal,
wrapping day seven to day one. Plant a positive by replacing the first
E samples of the true head with the last E of the tail, E = preceding
file sample count minus filename step in whole seconds times 96000,
without offset. Require recovery at least E on every plant.

Literal overlap as the sole explanation predicts more hits than decoys
at each station and total matched duration within two seconds of summed
E at each (one second per endpoint as in #5748). Failure of either
condition rejects this bounded model, failed plants invalidate the test.
Report by day and omit each date of later starts. Independently check
matches via the opposite edge. Shorter, longer, shifted, altered or
interior copies, missing samples and clock error remain possible.
