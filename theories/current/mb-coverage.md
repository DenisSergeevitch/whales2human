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

## Do the files repeat sound?

[T-5748 follow-up #5815](https://github.com/DenisSergeevitch/whales2human/pull/5815) · 2 January 2027 · @ignatnikitenko with OpenAI Codex · [Plan](../../experiments/mb-coverage/joins-plan.md) at `7aa7653e71`

**No exact copy from 10 ms through two seconds bridged any of the 112 joins.**
Keep the 280 single-file controls until timing is checked. In particular,
do not delete the apparent excess at each boundary as if it were duplicated sound.

| Site | Exact joins | Next-day controls | Planted copies recovered | Matched seconds | Seconds expected from headers |
| --- | ---: | ---: | ---: | ---: | ---: |
| MB01 | 0/56 | 0/56 | 56/56 | 0 | 32.083 |
| MB02 | 0/56 | 0/56 | 56/56 | 0 | 33.1035 |

On each of November 16, 17, 18, 19, 20, 21 and 22 UTC at each site,
the three counts were 0, 0 and 8 of 8. Leave any date out and they
become 0, 0 and 48 of 48 per site. Both planned criteria failed at
both stations. Even 56 copies just under 10 ms would sum to less than
0.56 s per site. This is a census of these joins in one shared week,
with no independent estimate for other deployments.

For example, at MB01 on November 16 at 01:59:50 the 63,728 nominal
excess samples gave no match. Replacing that many initial samples
with the preceding tail produced exactly 63,728. At MB02 at 01:59:48
the same check gave zero and 50,752. All plants returned their exact
lengths. No files or joins excluded.

The [earlier header test](#can-rounding-alone-explain-the-joins)
stands. A copy starting inside the file, a longer copy or changed
sample values could escape this test. A gap could coexist with clock
drift. To tell clock error from a discontinuity, compare elapsed
samples between independently timed reference signals within files
and across boundaries. These controls establish neither synchrony
nor a whale's presence.

### Replay the sound comparison

Use Python 3.13 with SoundFile 0.13.1 and libsndfile 1.2.2. From the
repository root with network access run

```sh
python3 -I experiments/mb-coverage/joins.py
```

[Code](../../experiments/mb-coverage/joins.py) reads the first and last
512 KiB in memory at each [pinned generation](../../experiments/mb-coverage/pins.txt)
of [S4329S](../../SOURCES.md#s4329s-sanctsound-monterey), 57 files per site
from the last start on November 15. For each tail it constructs a short
FLAC stream from complete frames, adjusts the sample count and clears
the whole-file MD5. Starting one frame earlier must yield identical
final two seconds. The first decoder setup lost the sample depth in
the shortened header and failed before comparison. Restoring 16 bits
fixed it without changing the plan.

Output gives site, UTC start, nominal excess in samples, actual,
day-displaced and planted match lengths. Expect 112 rows ending in
zero, zero and the nominal excess. Each search finds all occurrences
of the first 960 head samples in the tail and checks the entire
overlap at sample boundaries, excluding constant runs. A second search
anchors on the final 960 tail samples in the head and must agree on
all three lengths. No manual labels or audio redistribution.
