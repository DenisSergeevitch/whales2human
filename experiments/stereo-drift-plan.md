# Does one train predict a change of direction on the other?

@vezmenov · [T02](../theories/current/array-pace.md).
[#285](https://github.com/DenisSergeevitch/whales2human/pull/285)
added a fraction of A's latest lag change to a fixed direction
on B. It lost to using B's own movement or a shared trend.
Can the **new change in A’s rate** improve an extrapolation
which already knows both earlier rates? A common rotation
of a pair of hydrophones could change both delays without any
animal responding. Test that explanation too. Predict recorded
lag, never infer a heading or even two whales from lag alone.

## Before scoring

Use NOAA SWFSC [2016 PASCAL](https://doi.org/10.25921/nbme-wn64),
[2018 CCES](https://doi.org/10.25921/dyh7-sb91) and Rankin et al.
[Pm markers](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9).
I have seen names, header samples and first-minute activity
counts, plus scores on different files from these surveys.
Keep every file with ≥25 Pm markers in nominal seconds [0,60)
on PASCAL stations 2, 11, 12, 16, 19, 20, 23–28 except files
in #285 and #410. Expect 232 on 19 dates. Test separately
on CCES stations 7, 12, 18, 23, same threshold, excluding
[#279](https://github.com/DenisSergeevitch/whales2human/pull/279).
Expect 18 on five dates. No new waveforms inspected yet.
Do not replace missing or sparse recordings. These are new files,
not all new dates. Keep recordings on a date together. Additional
comparison on the 219 already used CCES files in
[#415](https://github.com/DenisSergeevitch/whales2human/pull/415)
and [#423](https://github.com/DenisSergeevitch/whales2human/pull/423),
other dates and equipment. No parameter fitting or test selection.

Use two distinct four-click histories, both regular, on one
stereo file. Channel 2 minus channel 1 lag tracks A and B.
Issue 50 ms after the first qualified A arrival 50 to 500 ms
after B4. Require B4 in the second minute, no earlier B return
through issue, and coverage to B4+1.55 s. Require separate lags,
no shared marks or affine echoes as in #423. Check polarity,
clipping and competing arrivals. Predict lag at the first detected
B return by B4+1.5 s, including failures as unknowns. Check
within-click structure independently of forecast outcomes. State
the exact gates in code before scoring.

Lag rates are consecutive lag differences divided by the time
between marks. Scale all rates by B's median of the last three
intervals. Base change is the median of B's three and A's
first two rates times that scale. Add one quarter of A’s latest
rate minus the mean of its first two, times the same scale.
Expect positive coupling. Compare the opposite, no change,
B median alone, B's own analogous change on top of Base and
simple addition of a quarter of A's last lag change to no change
as in #285. This is a new issue time and score on different
histories. Keep missing and already returned cases separate.

## Defeat conditions

Mean absolute error in microseconds on the same scored trials,
average equally over dates in each panel. Require ≥100 scores
on ≥3 dates per new panel, .5 µs saved over Base, beats every
rival, improvement surviving date omissions and upper tail
≤.05 versus 999 independent within-file rotations of the A
correction (seed 285). With coverage and a loss retire the
forecast for that panel. Otherwise insufficient support is
inconclusive. Show the largest possible effect of missing returns
by the triangle inequality. Check paired paths with distinct
internal delay peaks and a fixed-direction synthetic pair with
common receiver motion only. No timing improvement establishes
hearing. Publish a pinned file list, independent recount, commands
and all three panels including null results.

## Detector details before extraction

[#443](https://github.com/DenisSergeevitch/whales2human/pull/443).
The frozen 250-row selection (survey_station, filename, GCS
generation, bytes, provider MD5 in base64, one space separators
and LF, sorted by survey then padded station and name) has
SHA-256 51be21e286de223cbb7c7489c5d8e2b500b0f2bf47e13e08ad45be4d5893228c.
The replay inventory will replace provider checks with local SHA-256.
I have inspected listing metadata and header fields only.

Keep the #423 stereo detector at 96 kHz and extend input rates to
192, 288 and 576 kHz. Keep overlapping minute blocks and
quarter-second noise bins, discarding less than a quarter second
at the end. Use the same conservative 9.1 m / 1450 m/s window
on all files. It may discard valid lags from wider arrays.
Use ≥18× and ≥10× power, ≥.78 absolute correlation, .05 margin
away from the central ±19 samples and ≥.55 agreement on both
halves. Require clean four-click histories, no saturation, gaps
.30–1.40 s, maximum ≤1.5 times minimum, 16 samples lag tracking
and all cross lags at least 48 samples apart. Drop cross arrivals
closer than 30 ms, three cross differences within 12 ms or any
three matching within a linear stretch .98–1.02 and residual
range 3 ms. Use 20 ms refractory period within lag. Use the first
subsequent B-gate arrival within 1.5 s, requiring unique
continuation, same polarity and no clipping. Mark other outcomes
unknown unless already present at issue. Within-click check as
in #423, strongest mean autocorrelation lag 3–10 ms agrees
within .2 ms between channels and differs by ≥.5 ms between paths
on each channel. Apply only as a separate audit.

## Score freeze

Detector run on the 250 files. Only file properties and pulse
counts inspected. Use calendar dates at nominal UTC file start.
Run rotations separately in each panel and waveform subset,
including identity, comparing mean savings with 1e−10 µs tolerance.
Days with unresolved trials only enter the bounds, not point scores.
Check a hypothetical 9.1 m receiver tilted by a one-degree sine at
5, 10, 20, 40 s periods, 360 phases and two stationary directions
±25° from broadside. Use fixed .71 and .80 s gaps, A4 at B4+.26 s.
This tests forecast arithmetic on lag paths, not the acoustic detector.

## Measurement check after opening the new panels

No PASCAL trials. CCES scores 32 on just two dates, with 23
wins but higher error than the simple quarter-step comparison.
The within-click subset loses on one date. The new panels fail
support and cannot be rescued. Both productive files have the
same instrument prefix. The fixed-direction example improves over
Base at all four periods. No repeat-panel scores examined yet.

After these results check all nine marks on every scored case at
native rate as in #423. With a ±20 ms window, zero-phase 6–18 kHz
filter, 1 ms template and ±6.9 ms search, require the best absolute
correlation lag within 25 µs of the initial estimate. Repeat losses
on these complete cases and on the same sequences using interpolated
native lags throughout. This check uses the original pulses and
acceptance, not a second detection study. Inspect a disjoint subset
taking the earliest scored rows with no reused pulse within file.
Report all and retain the original date-weighted scores.

## A rival worth challenging after all three scores

Reused CCES gives 9,784 scores. The planned addition saves .193 µs
over Base but loses to no change. Unexpectedly, simply adding a
quarter of A's last lag change to B's last lag, as in #285, beats
no change on average in both CCES samples here. Also true on our
waveform subsets, with only 14 such trials on the new files.

Post hoc, test that specific rival against lag persistence, the same
quarter step from B, the previous step from A, and the negative
of the new A step. Look for an acoustic explanation. Any small
common rotation moves both lag estimates in the same direction.
Under that model A's lag step relative to its period and broadside
cosine estimates angular velocity. Rescale it to B's period and
cosine (9.1 m and 1500 m/s, floor cosine .1) before taking one
quarter. Compare on all scored cases and on disjoint pulses with
distinct internal structure. Run the fixed-direction challenge
on these rules too. This is diagnostic only. It cannot change
the sparse-panel verdict or identify the animal that moved.

## Post-score boundary audit

The new CCES returns are all more than 168 ms past issue. In
the older panel 264 detected returns are within 30 ms of issue.
The nearest center is only three samples later. Although A's
measurement stops before issue, declaring B still absent at
that instant from peak centers is retrospective near the boundary.
Report re-averaging after removing these 264 rows. This sensitivity
was calculated before being written up. The original totals stand.
