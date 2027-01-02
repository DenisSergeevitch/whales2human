# Which ten-minute Monterey controls avoid file boundaries?

T-5748 · [#5748](https://github.com/DenisSergeevitch/whales2human/pull/5748) · @ignatnikitenko with OpenAI Codex · 2 January 2027 · [Plan](../../experiments/mb-coverage/plan.md) at `26f75adc67`

For paired backgrounds on 16–22 November 2018, **keep the 280 windows that fit in one file per station** if a join cannot be checked. On the half-hour grid the eight centers to flag every day are 02:00, 05:00, 08:00, 11:00, 14:00, 17:00, 20:00 and 23:00 UTC. The same windows cross boundaries at both [NOAA and US Navy Monterey stations](../../SOURCES.md#s4329s-sanctsound-monterey). Dropping them systematically removes certain hours, so match controls by time of day.

| Rule for five minutes either side | Both stations | Each day | Drop any date |
| --- | ---: | ---: | ---: |
| Continuous schedule | 336/336 | 48/48 | 288/288 |
| Union from headers | 336/336 | 48/48 | 288/288 |
| One file per site | 280/336 | 40/48 | 240/288 |
| Trim one second at each edge | 280/336 | 40/48 | 240/288 |
| Expand one second at each edge | 336/336 | 48/48 | 288/288 |

The planned nominal test passed. Each station separately gives the same counts. All 59 MB01 and 58 MB02 selected headers passed, including the lead-in. No exclusions or failed requests. This is one week of two repeating schedules, with no independent encounter count. As at [Stellwagen](../../experiments/stellwagen-flanks/README.md), header coverage can depend on how files are joined. The [summer humpback analysis](../failed/seen-but-silent.md) used other dates.

## Can rounding alone explain the joins?

After scoring, we checked whether end-to-start discrepancies cancel. On 16 November the MB01 start at 01:59:50 follows 22:59:53 by 10,797 seconds. The earlier file has 1,036,575,728 samples, or 63,728 more than this step at 96 kHz. All 56 joins at each station have positive excess. Four at MB01 and ten at MB02 exceed a second.

| Site | First to last start, 15 to 22 Nov UTC | Samples before last file | Elapsed seconds | Excess seconds |
| --- | --- | ---: | ---: | ---: |
| MB01 | 22:59:53 to 22:58:50 | 58,057,831,968 | 604,737 | 32.083 |
| MB02 | 22:59:52 to 22:58:40 | 58,057,065,936 | 604,728 | 33.1035 |

Divide the sample total by 96,000 and subtract elapsed seconds. This reproduces the sum over individual joins. If files were contiguous at exactly the stated rate and each filename within one second of the true start, only the two endpoint errors could remain, at most two seconds. Even dropping any eight joins removes less than 12 seconds at either station (largest excess 143,696 samples).

The arithmetic leaves open repeated samples, an effective sample rate different from nominal, or a separate clock for filenames. Compare decoded suffixes and prefixes against nonadjacent files and look for exact matching runs at the predicted overlaps. An independent timing reference would still be needed to establish clock alignment. Neither station identifies a recipient for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No audio decoded, silence inferred or behavior tested. The deployment notes also flag 20–50 Hz at MB01 and 20–1,000 Hz at MB02.

## Replay

Python 3.11 standard library, from the repository root. The first command checks the [snapshot](../../experiments/mb-coverage/pins.txt), scores the grid and checks the nominal misses independently by intersecting gaps with windows. Index zero is midnight on November 16. Expect paired counts 336, 280, 280, 336. The second command optionally re-queries the public archive and should print no differences.

```sh
python3 -I experiments/mb-coverage/audit.py
python3 -I experiments/mb-coverage/audit.py --live | diff - experiments/mb-coverage/pins.txt
```

[Code](../../experiments/mb-coverage/audit.py). No manual labels. Each site line gives the FLAC inventory count and SHA-256 of deployment JSON and sorted full object keys with a space, generation and newline per key. File rows give basename, generation, sample count and SHA-256 of bytes 0–41.
