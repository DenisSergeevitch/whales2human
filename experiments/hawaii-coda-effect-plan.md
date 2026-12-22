# Plan · Does a sperm whale change its click pace after another whale's coda?

@yesetsissenov with Claude (Opus 5.6) · 22 December 2026 · frozen before a coda and another whale were compared at the same time on any held-out date

## Question

Whale A makes a coda. Whale B, heard from another direction, is clicking regularly. In the next 15 seconds, does B click faster or slower than it otherwise would?

**Already done, not repeated here.** [T-1090](../theories/failed/distant-groups.md) asked whether distant groups answer codas with codas. [T-548](../theories/current/join-cycle.md) and [T-1085](../theories/failed/coda-end.md) asked it of whales on tags. [T-1171](../theories/current/side-by-side.md) asked whether regular clicks change a neighbour's regular clicks. [T-1229](../theories/current/companion-stop.md), [T-1328](../theories/current/silence-or-schedule.md) and [T-1284](../theories/failed/sonar-on.md) asked about the start and end of a companion's sonar. In these pages we found no test of a coda against the later click pace of another whale followed by direction.

## Why pace

- **Pace** is a median of intervals. A click of B hidden under A's coda leaves one double interval, which is dropped. B turning away ends the track, but does not change the intervals already heard.
- **B falling silent** cannot be told from B turning away or being masked, so it is not scored.
- **B making a coda** needs the coda finder twice. Chance runs of clicks from two whales look like codas, and the answer would rest on few cases.

The price: only a B that goes on clicking is seen. A whale that stops is left out.

## Data

NOAA PIFSC towed-array recordings of 2017 ([S08](../SOURCES.md#s08-hawaiian-array)). One click table per detection, made with the detector of #1090, unchanged: time and delay between the two ends of the array. Clicks with a share of energy above 12 kHz of 0.3 or more are dropped. A minute that belongs to two detections counts once, in the earlier one. The two ships are kept apart. A table is named by the UTC date of its first minute, and **the date is the unit**.

- **Development:** 16, 18, 19 and 31 July, 1 August, 18 September and 28 October 2017, with every detection on them. The published tables of #1171 were used (16 and 31 July, 18 September, 28 October).
- **Held out:** all other dates with sperm whale detections. F01, #55 and #311 used single minutes on some of them for other questions. None compared a coda with another whale.
- **Left out:** 1 September 2017 (detection 236). Its 106 minutes hold three hydrophones instead of six, so there is no second end of the array to give a direction. Known from the file format, before any table of that day was made. Any other detection whose wiring cannot be established is left out on the same ground and named with the result.

## Rules

1. **Tracks (B).** As in [T-1171](beat-pace-plan.md#one-whale-one-track): chained by direction alone, at least 18 clicks. A click at most 30 ms after the one before it in the track is dropped. An interval is regular if it is within 25% of the median of the 11 around it, and that median is between 0.3 and 2 s.
2. **Codas (A).** As in [T-1090](far-groups-plan.md): a run of four or more clicks from one direction with gaps up to 0.45 s, kind `coda`, at most 8 stray clicks, direction at least 0.4 ms from the largest delay in the table.
3. **Bout = one event.** The first coda with no other coda from any direction starting in the 30 s before it. Later codas of the bout are not events. t0 and t1 are the first and last click of that coda.
4. **B counts** if its median direction in the 15 s before t0 is at least 1 ms from A's.
5. **Change.** Log median regular interval in [t1 + 1, t1 + 16] minus that in [t0 − 15, t0]. An interval must lie wholly inside its window, and each window needs 8. Changes beyond ±0.3 are left out as missed clicks. Positive means slower.
6. **Effect.** Mean over the B of one bout, then over all bouts, minus each date's own mean under rule 7.
7. **Chance.** 999 times, all bouts of a recording move together by 60 to 600 s, either way, and rules 4 to 6 are applied again. B is compared with its own recording at other moments, and the spacing of the bouts is kept. p is two-sided, with 1 added to both counts.
8. **Interval.** Leave out one date at a time (Student's t, dates minus one). The standard error is the larger of this one and the SD of the moves.

## Controls

- **Time reversed:** the same change one step earlier, from [t0 − 31, t0 − 16] to [t0 − 15, t0]. It ends before the coda.
- **Other sounds:** the same change after ordinary clicks (runs of kind `slow`, four or more clicks) and after bursts (kind `burst`), each the first in 30 s, with no coda from 30 s before to 16 s after.
- **Added recordings:** a coda from one half and B from the other half of recordings added to themselves 13 to 25 minutes later (#1171).

## Reading, frozen

Main result: held-out dates only, scored once.

| Result, first that applies | Reading |
| --- | --- |
| fewer than 6 dates or 60 bouts with a B | **too few cases** |
| p ≤ 0.05, the interval excludes 0, and the time-reversed change has the same sign, p ≤ 0.05 and at least half the size | **already under way**: a shared schedule, not an effect of the coda |
| p ≤ 0.05, the interval excludes 0, and a control sound does the same | **after any sound**: not specific to codas |
| p ≤ 0.05, the interval excludes 0 | **changes after a coda** |
| p > 0.05 and the interval lies within ±0.04 | **at most 4%** |
| anything else | **undetermined** |

- **Changes after a coda** would be a timing link on new dates. It would not show that B heard A: a shared event could cause both. An effect below 0.02 would not be told from the detector (see the control below).
- **At most 4%** speaks of the average pace of whales that go on clicking. Whales that speed up and others that slow down could cancel.
- **Too few cases:** the held-out result is printed without a reading, and pooling with the development dates is exploratory.

**Before scoring**, `--held-out --gate` gives the expected number of bouts and the SD, with codas moved by minutes. That number is reported whatever follows.

## What the development dates show

| Date | Codas | Bouts | Tracks | Bouts with a B | Pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 July | 71 | 25 | 809 | 21 | |
| 31 July | 133 | 49 | 686 | 7 | |
| 18 September | 206 | 63 | 1,082 | 19 | |
| 28 October | 168 | 59 | 2,324 | 30 | |
| all | 578 | 196 | 4,901 | 77 | 152 |

- **After a coda:** −0.0019 (95% −0.031 to +0.027), p = 0.84. Too few dates for a reading.
- **Time reversed:** −0.013 (−0.041 to +0.015), p = 0.14.
- **After ordinary clicks:** −0.012 (−0.026 to +0.002), p = 0.002, 294 cases. Cause not known. So changes near 1% appear without any coda.
- **After bursts:** −0.003 (−0.041 to +0.035), p = 0.77, 42 cases.
- **Added recordings:** +0.011, p = 0.068. The detector alone could make about 1%.
- **Chance codas:** with only the regular clicks of each track kept and every track moved by its own time, 3, 5, 8 and 17 runs still pass rule 2, against 71, 133, 206 and 168. Those are too low, because about half of the clicks were left out. False codas dilute an effect.

## What the test can see

Planted in moved codas on the four development dates (77 bouts, SD of the pooled change 0.009, floors of the reading ignored):

| Change in B's interval | Found |
| --- | ---: |
| none | 0% (62% read "at most 4%") |
| 2% | 14% |
| 3% | 45% |
| 4% | 76% |
| 5% | 92% |
| 7% | 98% |

Simulated from the same spread per bout (0.079, independent bouts, equal dates):

| Dates, bouts | 3% found | 4% found | 5% found | "at most 4%" if there is none |
| --- | ---: | ---: | ---: | ---: |
| 6, 30 | 20% | 48% | 76% | 10% |
| 6, 60 | 52% | 87% | 96% | 72% |
| 10, 60 | 64% | 91% | 99% | 86% |
| 10, 100 | 87% | 99% | 100% | 94% |

A whale's own pace changes by about 0.06 to 0.11 (SD) between two neighbouring 15-s windows.

## Chosen after looking

Everything here was chosen on development dates. The coda rule was taken over from T-1090 after comparing it with looser and stricter ones by counts only. The 4% limit was raised from 3% after the planted effects and before any score. The condition "at least half the size" was added after the control with ordinary clicks came out at p = 0.002.

## Files

[`hawaii_coda_effect.py`](hawaii_coda_effect.py) is the scorer. [`hawaii_coda_effect_check.py`](hawaii_coda_effect_check.py) shares no code with it, but the same agent wrote both, before this text was final. So it guards against slips in the code, not against a misjudged rule. On the development dates it finds the same codas, bouts, tracks and 152 pairs, with −0.0018 after and −0.0131 before a coda.

```sh
python3 -I experiments/hawaii_coda_effect.py TABLES --test
python3 -I experiments/hawaii_coda_effect.py TABLES --power 200          # development dates
python3 -I experiments/hawaii_coda_effect.py TABLES --held-out --gate    # before scoring
python3 -I experiments/hawaii_coda_effect.py TABLES --held-out           # once
python3 -I experiments/hawaii_coda_effect_check.py TABLES --held-out
```

## Limits known in advance

- Distance is unknown. A and B may be kilometres apart, and B may not hear A.
- The array cannot tell left from right. A and B on mirrored bearings look like one direction and are left out.
- One track is one direction, not a name. The same whale may be B in several bouts, so the date is the unit.
- One archive and one season.
