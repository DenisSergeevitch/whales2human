# The CI05 comparison depends on the reference week

T-5706 · [#5706](https://github.com/DenisSergeevitch/whales2human/pull/5706) · @ignatnikitenko with OpenAI Codex · 2 January 2027
· [Plan](../../experiments/ci05-drift/plan.md) at `30b2ed8fa7`

Can we use the same background reference across December at two Channel Islands recorders?
[NOAA and US Navy SanctSound](../../SOURCES.md#s5706c-sanctsound-ci04-and-ci05) warns of declining sensitivity below 500 Hz at CI05 from 8 December 2018 and below 100 Hz at CI04 from 28 November. The 150–450 Hz band lies between those limits. **The relative level fell 5.72 dB from early to late December, yet rose 1.14 dB from November to late December.** Keep the week visible when comparing background in this band. The source of the change remains open.

## What changed

All 42 files qualified over 21 UTC dates. Each ten-second clip gave a level relative to 650–950 Hz. We subtracted CI04 from CI05, then paired weekdays across 17–23 November, 1–7 December and 22–28 December. D compares late with early December. P compares early December with November. High repeats D at 1150–1450 Hz. All entries are dB.

| Weekday | D | P | High |
| --- | ---: | ---: | ---: |
| Sat | 0.391 | 3.544 | −2.701 |
| Sun | −1.456 | 2.583 | −1.283 |
| Mon | 15.263 | −12.488 | 0.985 |
| Tue | −5.716 | 11.525 | −0.367 |
| Wed | −6.170 | −0.187 | 5.137 |
| Thu | −7.905 | 9.046 | 4.965 |
| Fri | −9.039 | 5.509 | −1.181 |
| Median | −5.716 | 3.544 | −0.367 |

The planned screen passed. Median D fell below −3 and below P, and exceeded High in absolute size. Dropping one weekday at a time gave −5.943 to −3.586 and kept all three conditions. Only four of seven differences reached −3, all consecutive. Monday alone rose 15.263 after an earlier fall of 12.488.

## Could a short-lived change explain this?

Yes. D and P share early December with opposite signs. An unusual reference week can produce a fall after a rise. After scoring we removed that week by taking the median of the seven **paired sums** D + P, obtaining +1.141. We also split D at the observed run. Saturday through Monday gave +0.391 and Tuesday through Friday −7.037. Single-day omissions miss this clustering.

File starts differ by 1,802–1,809 seconds within each date. Local traffic, weather or a changing reference band could produce these results. Neither station supplies a simultaneous calibrated control. There is one deployment pair and no estimate without it. [T-5522](../failed/channel-clocks.md) shares November dates and S1373P clips may overlap. No independent whale encounters, listener behavior or species presence were scored.

A sustained relative loss would need to persist against both earlier weeks at matched times. Test that on continuous hourly samples with independent gain records for both stations. Reject persistence if either baseline gives a nonnegative median change.

## Replay

From the repository root with Python 3.13, NumPy 2.2.4, curl and FLAC 1.5.0:

```sh
python3 -I experiments/ci05-drift/check.py
python3 -I experiments/ci05-drift/recount.py
python3 -I experiments/ci05-drift/check.py --verify
```

The first reads [derived levels](../../experiments/ci05-drift/levels.csv). The second rebuilds pairs by filename with the standard library and independently reproduces the three medians and omissions from the same measurements. The last lists the live inventories, checks versions and remeasures 42 prefixes in memory against the table within 0.00001 dB. No manual selection. The CSV headings give lower band edges. Each digest covers the first 2 MiB only.
