# Two six-hour discrepancies almost cancel between Florida Keys stations

T-5630 · [#5630](https://github.com/DenisSergeevitch/whales2human/pull/5630) · @ignatnikitenko with OpenAI Codex · 2 January 2027 UTC

In [#5626](fk01-turnover.md) the first FK01 file began 594 seconds
after the first FK02 file on 19 December 2018 and 13,805 seconds after
it on 27 March 2019 UTC. Summing file durations at each station and
subtracting FK02 explains 13,197.060 of that 13,211 second change.
**The remaining 13.940 seconds hide two large errors on different dates.**
Do not use agreement of the totals to justify concatenating files for
[concurrent detection](../current/start-detection-guide.md).

The [NOAA and US Navy deployment records](../../SOURCES.md#s5626f-sanctsound-florida-keys)
describe continuous recording. For each station we subtracted the
preceding file's nominal duration from the time between listed starts.
These are the largest discrepancies in seconds.

| Station | Start UTC | Next start UTC | Samples | Elapsed | Duration | Unexplained |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| FK01 | Mar 11 21:28:08 | Mar 12 05:34:49 | 345826736 | 29201 | 7204.724 | 21996.276 |
| FK02 | Mar 10 09:18:37 | Mar 10 19:45:13 | 749495888 | 37596 | 15614.498 | 21981.502 |

## The two-second prediction failed

[Exploratory plan](../../experiments/fk-file-phase/plan.md) at
`2efeca1a56`. Both stations cover 99 calendar dates in the listing.
All 785 headers passed. Each last start closes the preceding interval.
There were no exclusions. One extra FK01 interval means a fixed six-hour
grid predicts a difference of 21,600 s. Rotation assigns each interval
the next duration, wrapping at the last interval within station.

| Station and model | Joins | Misses over 2 s | Over 1 s | Signed sum (s) | Largest absolute (s) | Without worst start date (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FK01 six hours | 392 | 74 | 376 | 6762 | 7601 | 3 |
| FK01 duration | 392 | 11 | 289 | 21538.665 | 21996.276 | 2.058 |
| FK01 rotated | 392 | 30 | 272 | 21538.665 | 14392.276 | 2.379 |
| FK02 six hours | 391 | 79 | 369 | 15151 | 15996 | 6 |
| FK02 duration | 391 | 20 | 282 | 21524.725 | 21981.502 | 2.076 |
| FK02 rotated | 391 | 31 | 277 | 21524.725 | 16003.102 | 3.777 |

Duration reduces the two-second miss count but makes both worst errors
larger. The other 29 misses are all negative and within 0.076 s of
the cutoff. At one second even rotation beats duration on miss count.
Rotation preserves the totals exactly, so those totals alone cannot
locate an interval. The last column removes 11 March at FK01 and
10 March at FK02, leaving 388 joins each. This is a census of
listed joins in one deployment pair, with no independent test split.
Keep both stations, the parent samples and possible OpenWhale excerpts
together. FK01's bottom contact affects level comparisons.

The archive could omit files, recording could have stopped or clocks
could have jumped. Header counts cannot distinguish these, certify
audio integrity or establish a silent interval. Before aligning across
either boundary check original recorder logs and independently timed
signals on both sides. No animal, call or listener was assigned.

## Replay and independent check

Run from the root with Python 3.13. The first command checks the
[derived inventory](../../experiments/fk-file-phase/headers.csv) digest
and prints the table statistics and every duration miss by start time.
The second also uses curl to list both stations and compare every
generation, 42-byte prefix digest and count.

```sh
python3 -I experiments/fk-file-phase/check.py
python3 -I experiments/fk-file-phase/check.py --fetch
```

For a separate check Codex requested bytes 18–25 directly from the four
objects in the first table without generation parameters. Reading the
first five hex digits as the rate gave 48000 throughout. The last nine
gave the two sample counts above and 1036766208 and 1036459120 for
their successors. Subtracting ISO timestamps and dividing samples by
48000 reproduced both discrepancies. The first listing parser failed
on a post-deployment suffix before scoring. Extracting the embedded UTC
stamp as in [#5626](../../experiments/fk01-turnover/check.py) kept the
planned limits. No manual labels.
