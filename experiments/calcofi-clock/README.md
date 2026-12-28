# T-3740 · Match CalCOFI observation times to FLAC samples

[Result](../../theories/failed/calcofi-clock.md) · [Original plan](https://github.com/ormeilu/whales2human/blob/e3cfcfc323bcdd487c9f4f33500e6529563a82d7/experiments/calcofi-clock/plan.md) · [Hour sensitivity and parser note](hour.md) · [Visual](../../SOURCES.md#s3740v-calcofi-visual-surveys) · [Sound](../../SOURCES.md#s3740a-calcofi-sonobuoys)

Use Python 3.11+, curl with byte ranges and, for the spot check, FFmpeg (tested with Python 3.15.3 and FFmpeg 9.1). Replace CACHE with a new directory outside the checkout. The first run makes 797 small header requests. Run again offline with the same cache.

```sh
python3 -I experiments/calcofi-clock/audit.py CACHE
python3 -I experiments/calcofi-clock/slice.py CACHE
```

[audit.py](audit.py) checks both CSV digests, the combined list of 7,701 FLAC objects including generation and MD5, and the 797 selected headers. The 13 NOAA directories span 222 distinct file-start dates. The header sample includes all four planned clocks and both exploratory hour shifts. Of 797 files, 621 are mono, 175 stereo and one has three channels. All durations were readable. A date hit uses any file start that day. A full hit requires at least two channels in one file for the whole window, even at a file boundary. We treat timestamps as printed, without assuming the clocks agree to the second.

## Counts to expect

In 40,054 log rows, 115 carry PM including ten weather entries (W). Keep the 53 starts, 29 ends, 13 combined sightings and ten updates for the visual test. No PM timestamp is missing. Count a sighting number only within cruise and local date. The separate on-effort table has 56 PM rows among 5,421. Its summary rows cannot supply observation sequences. Never add the tables together.

| Table | Dates | Dates shared | Rows | Same day | In file | Full window | Full window with visual history and follow-up |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full log including W | 51 | 10 | 115 | 30 | 4 | 4 | 0 |
| Sighting entries only | 51 | 10 | 105 | 28 | 4 | 4 | 0 |
| On effort | 44 | 11 | 56 | 16 | 2 | 2 | unavailable |

The script prints every shared date. The 28 sighting entries break down as follows.

| UTC dates | Entries in date order | Full |
| --- | --- | --- |
| 2009-07-16 | 12 | 4 |
| 2010-01-24, 01-29, 01-30 | 2, 2, 2 | 0 |
| 2011-01-26, 02-04 | 2, 1 | 0 |
| 2012-01-31 and 2013-01-21 | 2, 2 | 0 |
| 2021-07-29, 07-31 | 1, 2 | 0 |

On effort adds 2011-04-18 without a file hit. Across the full visual log 50 sighting keys have one distinct time, 15 have two, one has six. The six times are 16:44, 16:49, 16:50, 16:53, 16:55 and 20:03 GMT on 22 July 2006. Even grouping all six as one encounter gives no qualifying triple.

| Reading of sighting time | Full log, full window | Of those, sighting entries | On effort, full window |
| --- | ---: | ---: | ---: |
| Recorded GMT | 4 | 4 | 2 |
| Local as UTC | 0 | 0 | 0 |
| −24 h / +24 h | 4 / 4 | 4 / 4 | 2 / 2 |
| −1 h / +1 h | 4 / 7 | 4 / 7 | 2 / 4 |

For +1 h, eight log entries hit a file at the instant and eight pass if adjacent files can be joined. Otherwise neither relaxation changes the full counts. No shift creates the missing visual sequence. The logged GMT differs from local plus the listed offset by an hour twice on CC2211SR and once on CC2501RL, both later than the selected recordings. The date shifts measure incidental coverage under ship schedules. They provide no independent trials.

## Check the recording

Open [0907M2_Acoustic_Effort.xlsx](https://storage.googleapis.com/noaa-passive-bioacoustic/mbarc_calcofi/audio/swal_0907m2/ancillary/nav_files/0907M2_Acoustic_Effort.xlsx?generation=1792076624479542) manually, first sheet, SB05 in column B, times D/E, notes J/K, rate L. SHA-256 `0b14b46eddb26b5011b582fc63af19fba80faad206af839b68f66ee3e5722d4f`. Read 15:03–16:00 at face value. The sheet's GMT label also mentions −7, whereas the observers use eight hours. This is a relative-clock uncertainty. No known correction was applied. In the full log filter CalCOFI0907M2 on July 16, sighting numbers 22 and 23. Inspect the event times, bearings and best group estimates.

The later file `CC0907-SB05-090716-181000.flac` has 26,460,000 samples per channel at 44,100 Hz. [slice.py](slice.py) checks the selected object after the join. It uses its seek table and decodes three whole FLAC frames per time. Expect the following SHA-256 prefixes of 100 ms of interleaved little-endian 16-bit samples at the indicated offsets.

| Seconds | Hash prefix | Distinct sample values left / right |
| ---: | --- | --- |
| 60 | 39a67ccc9bb7 | 4008 / 4029 |
| 180 | c8731342c534 | 4005 / 4037 |
| 360 | e7b2e01ef121 | 3992 / 4064 |

An initial partial read also fed the decoder a truncated fourth frame. Stopping at its header removed the errors without changing any of the three hashes. Variable samples can include radio noise and the ship's sounder. We did not identify clicks, test direct paths against echoes, estimate masking or infer silence, attachment, or hearing.

**Independent check.** A separate SQLite recount used positional CSV columns, Unix seconds and direct byte slices of STREAMINFO for rate, channels and duration. After correcting a one-column species indexing error in that check (empty input), interval joins reproduced both tables' day and full counts at GMT and all four shifts. Two existence queries on earlier and later timestamps returned zero qualifying triples. The same recordings underlie both checks.

All dates are exploratory. Keep all channels, all sightings on one date and any overlapping [SDCLDE11](../../SOURCES.md#sdclde11-dolphins-of-the-2011-workshop) or stationary HARP excerpts together. The [Mediterranean date](../mediterranean-repeats/README.md) of 16 July 2009 is geographically separate. No previous use of this SB05 file surfaced in the ledger, log or open PRs. No holdout was spent, no encounter was certified independent and no training or response estimation was done.
