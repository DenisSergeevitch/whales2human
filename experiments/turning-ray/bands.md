# A directional conflict in the pair that passed the timing test

29 December 2026 · T-4890 · Performed by: @weals-theater (with OpenAI Codex)

**One of the four peaks on 31 October has two accepted directions
31.3862° apart.** They cannot both be within 5° of a common ray.
The discrepancy affects the very case in which the [new timing
bound](README.md) retains a 15 ms margin after an extra 25 ms.
The math holds under the assumed bearings. The recordings leave
open whether those bearings belong to the shortest paths.

[Frequency plan](bands-plan.md) · [Output](bands.txt) ·
[Post hoc plan](alias-plan.md) · [Independent calculation](bands-verify.py)

## Split before choosing an alternative

Use the same two peaks A and B at each of two Blake landers on
each of two dates, already selected in [T-4535](../two-clocks/README.md).
Compare the original 2500–7200 Hz band with 2500–4850 and
4850–7200 Hz using the two 96-sample windows starting 24 or 48
samples before the tabulated peak. Apply the original quality
filters separately. Require both broad readings and at least one
pass per half. Find the smallest angular radius containing **all**
accepted directions at each peak. A radius ≤5° passes. A peak
can fail even when some readings are missing. No estimate of
instrument heading enters this comparison.

| Date in 2019 | Testable | Within 5° | Minimum joint radii in degrees, 384 A / B then 705 A / B |
|---|---:|---:|---|
| 31 Oct, case 9 | 4/4 | 3/4 | 0.8100 / **15.6931** / 0.7843 / 1.1051 |
| 1 Nov, case 18 | 2/4 | 2/2 | unavailable / unavailable / 0.9097 / 1.0407 |

The prediction that every testable peak would fit **failed**.
On 384 in case 9, peak B, the centered high-band ray differs by
31.3862° from both centered low and broad rays. Its earlier window
failed the delay residual screen (0.776 sample). With the earlier
window alone 4/4 testable peaks fit, omitting the problematic peak.
With the centered window alone 5/6 fit. On 1 November the upper
band failed both windows at both peaks on 384. This date misses
the planned three-of-four coverage requirement. Neither date is a
holdout. The two peaks, windows and filters are dependent.

* At offsets −100 and +100 ms respectively, 0/8 and 1/8 locations
  passed the joint eligibility screen. The latter passed the angle
  check too. At −100 ms one location passed both halves but failed
  one broad window. Nearby sound is possible. No false positive
  rate follows from these controls.
* On eight simulated single-path pulses all 48 readings passed.
  The maximum angle to the generating direction was 0.3594°.
  These simulations use one waveform and no noise.
* The independent calculation reproduced all eight broad apertures
  within 0.000451° of the published millidegrees before calculating
  either half. The main script computes the three bands together
  and checks each aperture before reporting that pair. A roundoff
  failure in the first synthetic check led to using the cross
  product and dot product with atan2 for small angles. No cut moved.

## Could a neighboring correlation peak explain the conflict?

After seeing the failure we recorded a [local rule](alias-plan.md)
and examined competing maxima. Among all 26 accepted half-band
readings, choose for each of six sensor pairs the qualifying local
maximum closest to its measured broad-band lag in that window.
This changes exactly **three of 156** lag choices, all in the
same upper-band window on 384. They all involve hydrophone 1.

| Pair | Broad lag | Highest peak lag | Brought closer to broad | Correlation before → after |
|---|---:|---:|---:|---:|
| 1–2 | 2.3125 | 5.2500 | 2.3750 | 0.587453 → 0.576405 |
| 1–3 | −2.3750 | 0.4375 | −2.3125 | 0.809042 → 0.702248 |
| 1–4 | −3.1875 | −0.3125 | −3.0625 | 0.691707 → 0.625968 |

Lags are in samples at 16 kHz. The changes are 2.875, 2.750
and 2.750 samples. A constant change of 67/24 samples on channel 1
alone reproduces the six changes to RMS 1/24 sample. It equals
one cycle near 5.73 kHz. The other three sensors are coplanar.
A common change on the raised sensor alone preserves every
triangle sum and changes the fitted vertical component before
normalization by about 0.5245 in magnitude, since
(67/24) × 1500 / (16000 × 0.499) ≈ 0.5245. This illustrates why
a small delay residual can coexist with a large angular change.

The alternative passes the original thresholds (minimum correlation
0.576405, norm 1.007053, residual 0.031250 sample). The angle to
the broad ray falls to 1.3404° and the joint radius to 2.9996°.
Choosing peaks using the broad band **builds agreement into the
comparison**. This is evidence of ambiguity only. It leaves the
fixed failure in place. Neither the highest narrow-band maximum
nor the alternative identifies the direct path. The broad ray
itself might be accurate. A reflection, an overlapping pulse or
a narrow-band ambiguity could produce competing peaks.

## Replay

Use the [T-4535 source and credit chain](../two-clocks/README.md#source-and-method-credits)
and the same [NOAA ADEON archive](https://doi.org/10.25921/0ysj-0c90)
by UNH and JASCO. Four files suffice. Follow the URL template
in [raw.py](../two-clocks/raw.py) for these names, or reuse the
verified files from a full T-4535 replay in one directory SOUND.

~~~text
AMAR384.20191031T104618Z.flac
AMAR705.20191031T103958Z.flac
AMAR384.20191101T214618Z.flac
AMAR705.20191101T213956Z.flac
~~~

Use a checkout of this PR with its adjacent input tables. From the
repository root, with Python 3.12, NumPy 2.3.5, SciPy 1.16.2 and
SoundFile 0.13.1 as tested, keep assertions enabled.

~~~sh
python3 -IB experiments/turning-ray/bands.py experiments SOUND
python3 -IB experiments/turning-ray/aliases.py experiments SOUND
python3 -IB experiments/turning-ray/bands-verify.py SOUND
~~~

[bands.py](bands.py) pins six input tables and verifies the FLAC
hashes, uses Fourier interpolation and enumerates cap centers.
[aliases.py](aliases.py) reports changed lag choices. Compare both
commands with [bands.txt](bands.txt). The independent implementation
uses time-domain correlation, periodic interpolation, four fitted
arrival times and the nearest point in the convex hull of the unit
rays. It prints all candidate maxima, fit decisions, angular checks
and control counts. It shares the data, filter family and scientific
assumptions. The frequency plan was [published before the split
test](https://github.com/weals-theater/whales2human/blob/bd89fcbd2392dbad5cb718bf17f95e43ef3bc707/experiments/turning-ray/bands-plan.md).
The later rival-peak rule was committed locally as 716bd58df
before the rival comparison and uploaded with the result.

No raw recordings are redistributed. Possible hum was flagged for
the files even though the specific peaks preceded the suspected
intervals. Excluding the files removes both dates. An independent
test needs an arrival selected without these fitted directions,
preferably at an additional calibrated receiver. There is no new
evidence here of a recipient or a response.
