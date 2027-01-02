# T02 | A wider delay search still loses July

@TeaOwl with Codex, exploratory [plan](plan.md) 5e9314ca6.
Reanalysis of [#74](../../theories/current/hawaii-pace.md) on exactly the
same six [NOAA PIFSC HICEAS 2017 / DCLDE S08](../../SOURCES.md#s08-hawaiian-array)
minutes. No new encounter. The search cap alone fails the recovery test.

## Why test the cap?

At an assumed 1500 m/s the July array spans up to 26.84 ms of travel
time along its axis. The October span is only 20.73 ms. In a straight
array simulation we copied one random pulse with integer delays to
all channels after filtering, supplying the reference bin directly.
Of 201 equally spaced projections the old search recovered 187 in July
geometry and 201 in October geometry. Widening recovered all 201 in
both. This checks the code at extreme angles. It says nothing about
the actual distribution of angles, noise, multipath or array shape.

## July 16, encounter 53

Across 5,448 reference peaks the margin test removes near ties before
geometry. Mismatch means the first local delay on the two triplets
differs by more than 100 microseconds. It overlaps other failures.

| Search | Six channels | Clear margin | Mismatch among clear | Accepted |
| --- | ---: | ---: | ---: | ---: |
| 25 ms | 160 | 91 | 88 | 0 |
| 28 ms | 193 | 102 | 93 | 0 |
| 28 ms, rear shifted +250 ms | 146 | 84 | 80 | 0 |

At 28 ms, 8/12, 43/45 and 42/45 clear candidates failed agreement
in successive minutes. The remaining nine failed other geometry checks.
Even dropping any minute leaves zero usable arrivals, far short of ten
forecasts across two minutes. The shift keeps internal rear delays but
breaks simultaneous arrivals. One shift cannot estimate a false alarm
rate. Neither mismatch nor the failed rescue identifies a wiring error.
Check known-source local delays and array orientation before changing
the agreement test. Missing coverage cannot establish silence.

## October 28, encounter 266

Of 3,337 reference peaks the wider search lost 5, 5 and 3 accepted
arrivals by minute, gained none and preserved every retained delay tuple.
The shifted control still admitted 149 arrivals, 20 beyond the old cap,
but gave no scored histories. A single passing arrival is weak evidence.

| Search | Accepted | Forecasts | B mean | Toward A | B last | Rotated A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 25 ms | 2591 | 1264 | 147.644 | 148.545 | 142.864 | 147.292 |
| 28 ms | 2578 | 1257 | 148.702 | 149.686 | 143.923 | 148.386 |

Errors are MAE in ms at B3 +30 ms for the next detected B within
two seconds. A and B are separated delay tracks with two recent
intervals each. Moving B's mean a quarter toward A helped against
B's mean in minute one (162.174 vs 163.656), then hurt by 0.499 and
3.733 ms. B last won in all three minutes. Rotation uses the previous
case's A period cyclically within minute as an offline comparison.
Changing detections can change both histories and targets. These are
pipeline scores on overlapping samples, not a paired estimate of
behavioral change. With October removed there is no estimate. Echoes,
missed pulses and shared activity remain possible. Neither whale identity
nor hearing is established. A listener test needs new encounters with
independently tracked individuals.

## Replay

Follow [Hawaii pace](../README.md#hawaii-pace) for the six original
FLACs in D and [hashes](../hawaii-pace.sha256). Follow S08 attribution
and reuse guidance. Keep inputs outside the repository. Tested Python
3.14.7, numpy 2.5.5, soundfile 0.14.0 and openpyxl 3.1.5.

~~~bash
curl -fLsS 'https://storage.googleapis.com/noaa-pifsc-bioacoustic/metadata/DCLDE2020%20DetectionData.xlsx' -o "$D/meta.xlsx"
python -I experiments/hawaii-aperture/audit.py "$D" "$D/meta.xlsx"
python -I experiments/hawaii-aperture/check.py "$D"
~~~

Run in order. The audit checks all SHA-256 values and reads hydrophone
distances from 1706_Array row 2 and 1705_Array row 4. Compare
[output](output.txt) by key, absent counts are zero. Limits use 10 us
ticks. Gain/loss/changed compares reference times and retained delay
tuples against 25 ms. Each MAE line follows the table column order.
[Check](check.txt) shares decoding and reference bins, then independently
recomputes July wide correlations in double precision with sliding
windows and tests adjacent gaps. Columns after filename are six, clear,
mismatch and accepted. All three rows match. This checks arithmetic,
not biological replication.
