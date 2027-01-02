# Do the same two timing links survive without the target clicks?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Both links survive in minutes 0 and 1.** No competing link
involves any of those four track IDs on the same device. Three
other disjoint links survive in minute 0, two in minute 1.
These are checks on the same recordings. The original direction
groups and selection of the pairs already used the target clicks.

## Why the letters switch

On 30 October 2019, AMAR384.20191030T100618Z and
AMAR705.20191030T095956Z record both cases. In
[T-3326](https://github.com/DenisSergeevitch/whales2human/pull/3326),
[score.py](../ble-missing-middle/score.py) lists track IDs as
witness, remote, witness, remote. [return_cases.py](../ble-missing-middle/return_cases.py)
orders the two arrivals **by time on the witness** before assigning
letters. Read the [unshifted cases](../ble-missing-middle/cases.csv)
and [sample indices](../ble-missing-middle/echo-cases.txt).

| Case | Witness | ID list | ID at A | ID at B | Track order |
|---|---|---|---|---|---|
| 1 | 384 | 1/5/3/7 | 3 | 1 | X,Y |
| 3 | 705 | 5/1/7/3 | 5 | 7 | Y,X |

[links.py](links.py) checks all four witness IDs at the original
sample indices. Following the proposed links, X is 384:3 with
705:7 and Y is 384:1 with 705:5. The remote centres were found by
a guided search. This check cannot assign a particular remote pulse
to either caller. [T-3063](../two-track-minutes/audit/windows.csv)
selected the links 0–6 and 1–5 in minute 0, then 1–5 and 2–8 in
minute 1. Here we compare every eligible track in the two files.

## Removing the neighbourhoods

Follow the [plan](plan.md). Use [T-4535 frame.py](../two-clocks/frame.py)
to select tracked non-echo detections with finite times and
direction-vector length within 0.12 of one, strictly. Round at
16 kHz. Remove all detections within 80,000 samples, endpoints
included, of any of the four original marks on that device.
For minute m, start at 60m seconds on 384 and 331 + 60m seconds
on 705, using the filename epochs and the −51 s alignment.
Retain IDs with at least 12 marks in that half-open minute.

T-4535 takes 705 minus 384 within-minute differences strictly
inside ±2 s. Use the earliest most populated 480-sample half-open
window starting at a difference. Require at least 12 entries and at
least twice the population of every window starting over 1,600
samples from that start. Pair in chronological order, taking the
first unused eligible 705 mark, and require at least 12 pairs.
Keep an edge only when each endpoint has degree one in the
original graph of passing edges. Five IDs per instrument qualified
in each minute. A separate integer scan in links.py checks all 75
decisions and median differences using the same loaded marks.

| 384–705 | Minute 0 | Minute 1 | Minute 2 |
|---|---:|---:|---:|
| 3–7, X | −50838.53125 | −50822.71875 | −50818.15625 |
| 1–5, Y | −50988.78125 | −50996 | −50995.90625 |
| 0–6 | −51059.625 | — | −51062.875 |
| 2–8 | −50938.9375 | −50936.375 | −50941.84375 |
| 4–1 | −51037.875 | −51043.75 | −51046.9375 |

Medians in milliseconds, **705 minus 384 with file epochs included**.
The dash is a failed match. Minute 2 is the only other eligible
minute from [T-4935](https://github.com/weals-theater/whales2human/blob/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors/clock-plan.md).
It is outside both exclusions. No edge was lost to a tie.

## Common clock

With level stations 281 m apart, direct paths at 1500 m/s, zero
rate difference and ±2 ms per mark, every correctly paired pulse
must have a cross-station difference within 281/1500 s + 4 ms of
the clock offset C. This follows from the triangle inequality.
The same holds for a median if every contributing pair satisfies
the bound. Intersecting all 14 intervals gives **−51009.490 to
−50871.542 ms**, rounded to 0.001 ms. The nominal −51000 ms
passes. No fitting of the flanking trajectories was attempted.
Agreement cannot certify clock accuracy or a shared direct path.

| Speed budget, m/s | Example C, ms | Medians outside at C | At C−250 / C+250 ms | At C−1000 / C+1000 ms |
|---|---:|---:|---:|---:|
| 4 | −50900.894779 | 0 | 6 / 11 | 14 / 14 |
| 2 | −50903.923294 | 0 | 6 / 11 | 14 / 14 |
| 6 | −50898.337192 | 0 | 6 / 11 | 14 / 14 |
| 10 | −50899.294682 | 0 | 6 / 11 | 14 / 14 |

## Replay

Use the LF [input checkout](https://github.com/DenisSergeevitch/whales2human/tree/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4)
and the two [T-2986 Parquet files](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
BLE2018-384 and BLE2019-705 in the heading directory. The script
checks code, manifest and table hashes. T-4535 checks both Parquet
hashes. Tested with Python 3.12, NumPy 2.3.5, SciPy 1.16.2,
SoundFile 0.13.1 and DuckDB 1.4.4. No audio is read.

```sh
python -IB links.py PINNED_CHECKOUT HEADING -50900.894779 -50903.923294 -50898.337192 -50899.294682
```

Append any number of candidate clock offsets in milliseconds.
Each is also checked at ±250 and ±1000 ms. Comparisons use exact
fractions. Our first synthetic positive check failed. Twelve evenly
spaced marks allow an eleven-match one-beat slip. This remains a
negative control. Uneven intervals recover the planted 10 ms lag,
and duplicating either stream removes both competing edges.

Credit to UNH, JASCO Applied Sciences, ADEON and NOAA NCEI
for [SADEON](https://doi.org/10.25921/0ysj-0c90), @abarsegov
and @lemonleks for detections and tracks, @wargoblin for paired
marks, @eugeneasib for the minute windows and @astandrik for
the timing matcher.
