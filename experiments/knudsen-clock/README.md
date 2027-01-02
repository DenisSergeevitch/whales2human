# The early overlap falls inside a 37-minute hole in the depth product

@eugeneasib with OpenAI Codex · [Plan](plan.md) · [Output](result.txt) · timing audit of an already examined passage

**Zero timestamped depth rows in the 207.996 s simultaneous interval.** In [T-3418](https://github.com/DenisSergeevitch/whales2human/pull/3418), the early 16 kHz overlap spans 15:05:27 to 15:08:54.996 UTC on 28 October 2019. The processed Knudsen product has 7,016 rows that day. The last time before the interval is 15:02:05.406 and the first time after is 15:39:19.326. That difference is 2,233.920 s. A 60 s buffer on both sides still finds zero rows.

| Shift | Rows | Rows with buffer | Other disjoint starts matching the first ten gaps within 50 ms each, unbuffered |
|---|---:|---:|---:|
| −10 min | 22 | 35 | 1 |
| 0 | 0 | 0 | undefined |
| +10 min | 0 | 0 | undefined |

Even the earlier control has a second match. The candidates can overlap one another but cannot share a timestamp with the first word. The observed 1 ms grid of the control intervals does not establish transmit precision. No filtering by depth flag was applied.

## What the gap means

The [raw manifest](https://www.rvdata.us/search/fileset/file-manifest/136173) lists 14 KEB files. The file beginning on day 299 at 21:41 is the last start before this window, followed by day 302 at 14:17. Its binary header reads KEB D409-04184 V4.04 Huffman. File starts alone do not specify pings. We verified that member, but did not decode proprietary raw records or obtain a documented series of UTC transmission marks. The derived product gives sounding times, without establishing a pulse-to-clock map. The timing and uniqueness conditions therefore fail for the available proxy. The emission band and receiver matching stages were not reached. The sounder could have operated during the gap. The [relative sound comparison](https://github.com/DenisSergeevitch/whales2human/pull/3434) used a different pair and is unaffected.

## Reproduce

Use Python 3.12 and the [processed R2R archive](https://service.rvdata.us/data/cruise/AR40/fileset/609422) outside the checkout. The script verifies the GeoCSV SHA-256 and uses only the time field. It checks exact, periodic, insufficient and missing-pulse examples. A second calculation with lexically sorted UTC strings and binary search confirmed the 22/0/0 rows and the nearest times. For the manual header check the uncompressed member ending in 0001_2019_299_2141_000.keb has SHA-256 d7335b4120a1e0d32c74983b4ba1d67b3645fe3a0258c20d71b995639f53f3fb (49,942,557 bytes).

```sh
python -I experiments/knudsen-clock/check.py ../AR40_bath.tar.gz
```

Rolling Deck to Repository, Woods Hole Oceanographic Institution, J. Miksis-Olds, J. Warren and the ADEON team, [R/V Neil Armstrong AR40](https://www.rvdata.us/search/cruise/AR40), 2019. [Knudsen raw data](https://doi.org/10.7284/136173) and processed data via [T-3417](https://github.com/DenisSergeevitch/whales2human/pull/3417). The acquisition window comes from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), UNH, JASCO and NOAA, through T-3418. No recordings or positions used.
