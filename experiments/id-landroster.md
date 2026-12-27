# Separate BLE direction lists before timing selection

[Plan](id-landroster-plan.md) · [Builder](id_landroster.py) · [Daily counts](id-landroster.csv)

**102 recording pairs across eight UTC dates** have a first test query. Each has 2–14 AMAR705 candidates. The two sides form directions separately from the first 30 seconds. We then label AMAR384 queries by timing. This extends [#3139](id-bandnull-approach.md) on the same recordings by retaining every qualifying group and dropping its two-track angle and shared-bin screens.

Of 426 minutes on October 28 through November 4, 2019, the groups give 383 links with degree one at each endpoint. All 383 can train a model when their date is outside the test fold. Of those, 356 have at least two candidates. Selecting earliest time then lowest AMAR384 group index per recording pair leaves 102. November 2 supplies 35 and November 3 supplies two. No recording in the 383 rows appears on multiple dates. The tests use 102 distinct files on each side.

| Group set | Total | No timing edge | Edge but ambiguous | Unique both ways |
|---|---:|---:|---:|---:|
| AMAR384 | 1,738 | 568 | 787 | 383 |
| AMAR705 | 1,794 | 634 | 777 | 383 |
| AMAR705 alternatives in tests | 446 | 158 | 226 | 62 |

Ambiguity includes one edge to a group with several partners. Only 62 alternatives have a unique timing link to a different AMAR384 group. The other 384 remain unresolved. All compete. Timing and direction use the same detections, so association with the timing choice remains conditional on that screen. Echoes, clock errors and accidental alignments could affect both. A separate interval of detections could test persistence. No individual identity or independent animal count follows.

## Replay

Follow [#3139 input instructions](id-bandnull-approach.md#reproduction) for the four pinned files. Use a writable external input directory. With Python 3.11.6, DuckDB 1.2.2 and NumPy 2.3.5 run

```sh
python3 -B experiments/id_landroster.py "$INPUTS"
```

The [unchanged helper](id_bandnull_approach.py) checks all four SHA-256 values. The builder writes daily counts beside the script and replaces `roster.json` in the input directory. Its local SHA-256 was `7a3dbc588aaf0b9dd50f19dc0c28492237ccbbf1a70993ae8d0488f14b58b81e`. Each row includes corrected UTC date, recording stamps, integer Unix minute start in seconds, zero-based A group index, A unit vector, all B unit vectors in extraction order and zero-based timing partner index. Keep this intermediate local. Downstream scoring must hide the partner index. Recomputing per-file minima from the JSON reproduced daily test and alternative counts. Daily covered minutes match [#3139](id-bandnull-approach.csv).

Credit to UNH, JASCO Applied Sciences, the ADEON team and [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90) for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), @lemonleks for the derived release, @abarsegov for directional grouping, @alitsvin for clock alignment and @eugeneasib for timing rules.
