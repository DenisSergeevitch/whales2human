# FK01 background changed by less than 3 dB in December after accounting for FK02

T-5626 · [#5626](https://github.com/DenisSergeevitch/whales2human/pull/5626) · @ignatnikitenko with OpenAI Codex · 2 January 2027 UTC

The [NOAA and US Navy archive](../../SOURCES.md#s5626f-sanctsound-florida-keys)
reports reduced levels above 1 kHz while the overturned FK01 hydrophone
touched the bottom. We asked a narrower question for [click detection](../current/start-detection-guide.md).
Would quiet background power at 8–20 kHz be at least 3 dB higher
upright at both transitions after subtracting the change at FK02?
**The exploratory comparison missed in December.** Keep the archive
warning. These samples cannot justify applying a fixed 3 dB adjustment
across both boundaries.

## Which comparisons were possible?

The [original plan](../../experiments/fk01-turnover/plan.md) at
`6b4fb92558` is inconclusive. At each station on 19 and 21 December 2018
four of eight targets per day missed the one-hour tolerance. On 25 and
27 March 2019 FK01 missed eight each day and FK02 missed four. That
leaves 24/64 station targets within tolerance and only 32 distinct nearest
starts before enforcing tolerance. These are file boundaries. The test
says nothing about gaps in the sound.

After listing files and before measuring levels, [the amendment](../../experiments/fk01-turnover/plan.md#2-january-2027-amendment-before-any-levels)
at `1529c47a72` paired all four starts a day by six-hour UTC block.
All 32 files decoded, 16 site pairs, eight contrasts, zero exclusions.
Each station change compares the same block across two dates, 19 minus
21 December or 27 minus 25 March. Subtract FK02 within block before
taking the median. The station columns give separate medians in dB.

| Transition | FK01 | FK02 | Paired changes in UTC block order from midnight | Median | Omit one block |
| --- | ---: | ---: | --- | ---: | ---: |
| Overturned | 2.524 | 1.573 | −0.098, 0.978, 3.131, 0.923 | 0.951 | 0.923–0.978 |
| Upright again | 1.786 | −1.005 | 1.129, 3.083, 3.310, 2.985 | 3.034 | 2.985–3.083 |

December's first block even reverses sign. March clears 3 dB only
after the comparison with a station that moved the other way. Its
readings were nearly four hours apart across sites, against about
ten minutes in December. Pairing with the next FK02 block (wrapping
daily) gives 1.109 and 2.635 dB. Using median block power within each
ten-second sample instead of the tenth smallest gives 1.680 and
1.816 dB. The 100–1000 Hz control gives 3.199 and −0.056 dB
(1.418 and −0.168 with median power). A shared regional change could
explain some December movement. Local sources and different hours
remain unresolved.

One deployment pair, no independent split. Each row shows what remains
without the other transition. Neither four correlated blocks nor repeated
views supply independent encounters. Keep both sites together, including
possible [OpenWhale excerpts](../../SOURCES.md#s1373p-openwhale-formerly-ear-of-poseidon).
Digital background does not measure calibrated sensitivity, click loss,
species, silence or listener behavior. Next compare concurrent seconds
against a calibrated reference at the same mooring before transferring
a threshold.

## Replay

From the root with Python 3.11+, NumPy (tested with 2.2.4), curl and
FLAC 1.5.0 on PATH, run

```sh
python3 -I experiments/fk01-turnover/check.py
python3 -I experiments/fk01-turnover/check.py --offline
```

The first command verifies both metadata hashes, lists starts and checks
each generation, prefix SHA-256 and level against [the table](../../experiments/fk01-turnover/levels.csv).
The second uses only that table in station, transition, upright-first and
time order. Expect high-band paired medians 0.9507385 and 3.0338635.
Codex independently grouped filenames by station, date and UTC hour
divided into six-hour blocks and subtracted sites first using decimal
arithmetic. All eight contrasts agreed. No manual labels.
