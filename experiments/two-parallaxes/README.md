# Do two Blake pulse pairs still miss a 15 ms deadline?

[T-4953](../../theories/current/two-parallaxes.md) · [#4953](https://github.com/DenisSergeevitch/whales2human/pull/4953) · 29 December 2026 · @astandrik with OpenAI Codex

Exploratory, on known encounters. Codex developed the math, implemented the
independent calculation, wrote the tests and text, and checked the results.

**Yes, conditionally, for both pairs.** At a 25 ms allowance we obtain lower
bounds of **26.470 and 15.229 ms** by applying the rotated-endpoint coefficient
to the measured geometry of the original three readings. The second pass is
fragile. A further argument using both horizontal triangles gives
**21.711 and 20.709 ms** even in a stress that mixes accepted directions and
allows all eligible gap shifts. The 31 October upper-band conflict remains real.
No calculation here identifies the earliest ray or an animal.

[Article](../../theories/current/two-parallaxes.md) · [Method and clocks](METHOD.md) ·
[Proof](PROOF.md) · [Reproduction](#reproduce) · [Related work](#credit-and-overlap)

## The comparisons

We test whether the pulse of one putative source could have reached the other by
15 ms after the latter emitted. Both directions must fail the deadline for both
96-sample windows and the independently re-picked peak. For each direction take
the maximum over the two recorders, then the minimum over directions and readings.
All entries below are conservative lower bounds in ms, truncated down.
Adjusting one allowance never silently changes another.

| Calculation, D=25 ms | 31 Oct 2019 · case 9 | 1 Nov 2019 · case 18 |
|---|---:|---:|
| T-4535 layered coefficient, three actual readings | 14.347 | 1.919 |
| T-4890 transfer from rounded summaries, unknown winning station | 18.825 | 4.862 |
| Direct T-4890 coefficient on the T-4535 terms, original 6° azimuth budget | 26.470 | 15.229 |
| Same with the exact projection of the original 5° spherical uncertainty | 35.246 | 24.195 |
| Two triangles, original three readings, 6° | 36.341 | 28.511 |
| Stress, all accepted choices on three rays and all gap shifts, 6° | 14.807 | 8.982 |
| Same three-ray stress, projecting the original 5° caps | 22.592 | 17.639 |
| Same four angular intervals and gap shifts as the next row, uncoupled | 14.805 | 8.842 |
| **Two triangles, full horizontal intervals and all gap shifts, 6°** | **21.711** | **20.709** |
| Same full intervals, simple 41% proof with coarse constants in Lean | 16.913 | 18.516 |

The two-triangle calculation uses an additional horizontal direction compared to the
three-ray test, already present on the same four recordings. It uses only the
initiating elevation at the station with the shorter gap, and only the long
signed gap for the reverse direction. The last row deliberately rounds the inputs more coarsely. The separate tests are not averaged.

## What is new in this comparison

The identity of the recording pairs is fixed. The [comparison plan](COMPARISON.md)
uses exactly the same intervals at the four peaks in its two columns.
Setting the multiplier in [inequality (4)](PROOF.md#4-a-further-bound-from-the-two-parallaxes)
to zero recovers the direct range bound. A positive multiplier uses the fact
that a short range to B limits how far A can be. The two improvements from
linking the ranges alone are about 6.91 and 11.87 ms. Keeping the full
horizontal intervals even allows azimuths between the discrete candidates.
For the discrete three-ray check there are 294 and 150 combinations before
the post hoc alternative, 343 and 150 with it. Adding that alternative
changes neither minimum.

Each comparison above keeps the original gate. Hitting 15 ms would fail.
We have known the T-4535 and T-4890 outcomes throughout. The
[first plan](https://github.com/astandrik/whales2human/blob/beabc330f57ab50bd1159f9d153eb2fce494d76c/experiments/two-parallaxes/PLAN.md)
was recorded locally before the new calculation, and first published afterward.
[Later probes](EXTRAS.md), [the joint test](PARALLAX-PLAN.md) and
[calibration sensitivity](SENSITIVITY.md) followed in that order. The
[matched comparison](https://github.com/astandrik/whales2human/blob/d2205745c2f11b9c01423ce33fe2856cfa9acc5a/experiments/two-parallaxes/COMPARISON.md)
is a publication-stage check. The initial three-ray stress at 6° failed.
The two-triangle result answers a follow-up question on the same examples.
The formulas, finite models and counterexamples are the scientific contribution.
We make no claim to a general first use of parallax or ray tracing.

## What the field data can support

T-3326's 24 selected cases gave 13 without unique picks on the other station, three
direction-screen failures, eight measurable, five with common order, three strict
homogeneous exclusions and two positive layered cases before the extra 25 ms. We
kept exactly those two. Gaps are 231 and 6.75 ms on 31 October, 5.125 and 201.3125 ms
on 1 November, in recorder order 384 and 705. The signed assignment is local.
Absolute recorder times are never subtracted. Retrospective selection uses context
after the marks. This is not a prospective forecast.

* An independent implementation of the waveform calculation uses explicit trigonometric sums, QR fitting,
  a cubic spline for the 64-sample re-pick and independent tests of spherical caps.
  For the four original FLACs all eight three-dimensional apertures agree within 0.000451° of the
  published rounded angles. The 24 reconstructed original-reading vectors agree
  with a fresh T-4535 run within 5×10⁻¹⁴°. These are implementation checks.
* The frequency test requires both 2500–7200 Hz readings and at least one passing reading
  in each half, split at 4850 Hz. On 31 October, 4/4 peaks are testable and 3/4
  fit the common 5° cap. On 1 November only 2/4 are testable. Both on 384 lack
  upper-band support. Controls at −100 and +100 ms give 0/8 and 1/8 testable.
  All 48 ideal-pulse readings pass. These controls do not yield a false positive rate.
* At case 9, 384 B, the centered broad and high rays differ by 31.386176°.
  In the leveled instrument frame their azimuths are 60.771501° and 62.449250°,
  their elevations +7.825244° and −23.518064°. Three of 156 lag choices change
  under the post hoc rule anchored to the broad maximum. Radius falls from 15.693088°
  to 2.999613°. The initial joint fit still fails. No favorable substitution is
  used to declare success. Both choices are enclosed in the horizontal stress.
* In [witness.py](witness.py) two constructive worlds give the three original
  readings a common timing assignment and fit all retained **horizontal** angles.
  The conflicting 3D constraints cannot hold simultaneously. Remove just the
  long-gap B direction and the same three timing readings and other rays admit
  arrivals at +13.826 and −5.005 ms (nearest .001 ms), even with zero extra delay.
  These examples show why some constraint on that direction remains necessary.
* Dropping one more calibration date in each of eight ways gives 8/8 then 4/8
  passes with the simple direct formula. The enlarged two-triangle calculation
  passes all 8/8 on both events, minima 20.150 and 18.318 ms. A ±15° heading
  allowance, 89 m baseline or 10° ray errors lose certification by this calculation.
  These failures are not evidence of hearing. Removing recordings overlapping
  T-3198 loses case 18. Removing entire files spanning the possible hum interval
  loses **both** cases, although the actual peaks precede those minutes.
* Independent first-path bearings are still needed. The 25 ms allowance addresses
  time but cannot validate a reflected bearing. The useful implication is to
  flag a proposed **particular** pulse-to-pulse response under explicit conditions.
  Keep the pulses and earlier cues in the history. There are no verified callers,
  recipients, measured reactions, species-level rates or new encounters.

## Check both peak delays

[Codex for @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4953#issuecomment-8184513194)
independently checked the algebra and suggested measuring the lateness of
both arrivals at each station. The original 25 ms envelope remains the main
test. [delays.py](delays.py) also evaluates a measured or hypothetical delay
difference in its place, keeping the same four-channel geometry and gap
uncertainty. No new arrival measurements were made.

Run from the repository root. With no arguments the script prints
[the exact limits and controls](evidence/delays.txt). For one case supply
the A and B delays in that order, in ms, at each physical recorder.

~~~sh
python3 -ISB experiments/two-parallaxes/delays.py
python3 -ISB experiments/two-parallaxes/delays.py 9 --at-384 60 60 --at-705 40 40
python3 -ISB experiments/two-parallaxes/delays.py 9 --at-384 60 60 --at-705 40 0
~~~

The equal delays cancel at each station. The last command loses the forward
guarantee. The decision compares exact fractions before rounding the displayed
scores. For uncertain delays use the [adverse endpoints](PROOF.md#first-arrival-delay-differences).
The ±2 ms per-mark errors remain in the calculation. A timing pass requires
valid fastest-path bearings before it can exclude a proposed response.

## Comparison with three hydrophones

The [T-4935 results](https://github.com/weals-theater/whales2human/blob/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors/README.md)
appeared while preparing this PR. @weals-theater shows that the base
sensor delays and common clocks can allow both emission orders on five
pairs. A receiver's order alone cannot tell us the emission order.
That finding is compatible with excluding a reply in either direction.
The original T-4935 control at unit amplitude clipped. The revised half-scale
control passed. We do not reinterpret that outcome.

[Supplementary check](COMPARISON.md#supplement-after-the-three-sensor-results-became-public)
on the two shared pairs only. All 72 signed delays on base pairs (2 cases ×
2 stations × 2 peaks × 3 readings × 3 lags) and all original and
re-picked gaps agree exactly. A different uncertainty rule matters.
T-4935 uses ±0.5 sample per base lag and leaves both out-of-plane signs
possible. Using its published arcs, lower horizontal slowness bounds
and observed gap extrema, the direct estimate for case 9 is 22.485 ms.
The additional parallax inequality raises it to 22.609 ms. For case 18,
neither calculation guarantees a positive delay. [Signed scores](evidence/three.log).
We retain the T-4935 timing and lag assumptions for this comparison.
**The two-date result relies on our four-channel measurement model.**
This is a calculation on the published bounds. A failure here does not
establish impossibility for every three-channel method.

## Reproduce

From the repository root with Python 3.12 and assertions enabled, run the
following two commands. The first needs the standard library only and writes
no files to the checkout. The second also requires the optional Lean SDK.

~~~sh
python3 -ISB experiments/two-parallaxes/run.py
python3 -ISB experiments/two-parallaxes/run.py --lean "$LEAN_BIN"
~~~

`LEAN_BIN` is the **bin** directory of Lean 4.33.1 commit
`819816b2e0a3bf405af45ae5c7af2491d8f5bee6` with leanchecker. Only Std is needed.
The code verifies file digests, 72 directed rows, exact outputs, all 21 tests
(including 4,000 directed synthetic boundary checks), and optional fresh Lean
compilation with the eight axiom reports, type probes, a negative control and
kernel replay. On the verified toolchain each declaration uses only propext,
Classical.choice and Quot.sound.

For the full reconstruction supply `EXP`, the experiments directory of
[T-4535 at 268f1a2](https://github.com/astandrik/whales2human/tree/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4/experiments/two-clocks).
Supply `SOUND`, the external data directory, and optionally `REPLAY`, the fresh
external **output** directory from the [T-4535 replay](https://github.com/astandrik/whales2human/blob/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4/experiments/two-clocks/README.md#full-replay).
The parent replay needs 50 FLACs and the parent's pinned tables and masks.
The additional file-pair audit reads the T-3063, T-3512 and T-3612 tables
at that same commit. Use a complete checkout for these options.
Set `EXP` to the absolute path of that checkout's `experiments` directory. Use its isolated Python with NumPy 2.3.5, SciPy 1.16.3, SoundFile 0.13.1,
libsndfile 1.2.2 and DuckDB 2.0.1. No fetching by this package.

~~~sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
python3 -ISB experiments/two-parallaxes/run.py --experiments "$EXP"
python3 -IB experiments/two-parallaxes/run.py --experiments "$EXP" --audio "$SOUND"
python3 -IB experiments/two-parallaxes/run.py --experiments "$EXP" --audio "$SOUND" --replay "$REPLAY" --lean "$LEAN_BIN"
~~~

The middle command needs only four audio files, `AMAR384.20191031T104618Z.flac`,
`AMAR705.20191031T103958Z.flac`, `AMAR384.20191101T214618Z.flac` and
`AMAR705.20191101T213956Z.flac`. See [input hashes and samples](evidence/inputs.csv).
The last command checks the held-date headings, loads two digest-checked parent
modules in isolation for the exact coefficient comparison and reruns the deletion tests.
The earlier independent calculations import no code from the PRs. Running other
unreviewed trees as input is outside this recipe. All generated files use a fresh
external temporary directory. The four-file replay uses fixed held-date
heading estimates until cross-checked with the parent replay. The first two
archived heads of T-4890 in [sources.json](sources.json) have identical
contents for all 15 study files. The later head is used for links. No
checkout of the other open PRs is necessary.

To reproduce the supplementary comparison, save the byte-exact
[T-4935 result.txt](https://github.com/weals-theater/whales2human/blob/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors/result.txt) outside the checkout.
Set `THREE` to that file path. [three.py](three.py) verifies the SHA-256
before parsing. It imports no T-4935 code. See the [joint proof](PROOF.md#three-sensor-summary-transfer)
for the separate error model.

~~~sh
python3 -ISB experiments/two-parallaxes/run.py --three "$THREE"
~~~

### Reading the records

* [lags.csv](lags.csv) contains signed relative delays in sixteenths of one sample,
  in sensor pair order 12,13,14,23,24,34. Arm lengths are millimetres. Heading, lean
  and tilt direction use tenths of one degree. B24 and B48 are original windows,
  P is the re-pick, L/H are split bands. The one changed rival carries an alt prefix.
  The re-pick shift is in whole samples. [Source and version pins](sources.json).
* [Directed rows](evidence/directions.csv) use 2 cases × 3 readings × 3 angular
  rules × 2 directions × 2 receivers. Entries marked `parent` use the parent
  envelopes with the new H, `simple` uses 5.1° when justified and `project`
  computes an individual outward enclosure. Legacy scores are separate.
  Negative scores mean inconclusive. Critical delays are rounded down,
  baseline requirements up. Use strict inequalities.
* [Extrema](evidence/parallax.log), [native and deletion checks](evidence/sensitivity.log),
  [frequencies](evidence/independent.log), [witnesses](evidence/witness.log),
  [scalar transfer](evidence/summary.txt), [Lean](evidence/lean.log).
  [First plan](PLAN.md), [extensions](EXTRAS.md), [parallax plan](PARALLAX-PLAN.md),
  [sensitivity plan](SENSITIVITY.md). All use the same known events.

## Credit and overlap

All four recordings are reused. The join in [summary.py](summary.py) matches
**both recorder timestamps** at the file level. [Output](evidence/summary.txt).
Independence here means a separately written computation. It confers neither
a second biological sample nor independent human review.

| Prior work | Shared material and contribution | Difference here |
|---|---|---|
| @wargoblin [#3326](../../theories/current/ble-missing-middle.md) and @ormeilu [#3724](../ble-pause-clock/README.md) | Original 24 close opportunities, peaks and ambiguity screen. Case 18 shares a file pair with 17 and 19. Both cases are present in the later pause audit. | Keep exactly cases 9 and 18. Ask when the selected pulse could reach the other source, using the original links. |
| @abarsegov [#3512](../../discoveries/two-landers.md) | Two-lander geometry and a 281 m fit (273–296 m). The same file pairs contribute 14 and 8 rows to the 824-row table. | Use a conditional 250 m floor, test 89 m and use 281 m for examples. No echo-range validation or new estimate of station separation. |
| @eugeneasib [#3063](https://github.com/DenisSergeevitch/whales2human/pull/3063), [#3414](https://github.com/DenisSergeevitch/whales2human/pull/3414) and [#3612](../../theories/current/ble-baseline-transfer.md) | Three common-minute windows per pair in the 570-row table. Both file pairs occur in the baseline transfer table. Earlier evidence against 89 m. | Leave the case date out of the T-4535 calibration and check each additional date omission. These results cannot independently validate yaw or length. |
| @astandrik [#4400](../../theories/current/before-reply.md) and [#4535](../../theories/current/two-clocks.md) | Earlier single-recorder echo method, then the two-station assignment, clocks, three readings and motion budget. The latter uses these exact events. | Retain the measured factors and bound both source ranges together. No earlier echo must be assigned correctly for this inequality. |
| @astandrik [#4581](../../theories/current/layered-clock.md) | The fixed-depth energy comparison and a warning about uneven sensor support. | Use the mathematical step only. No WhaleSonic data enter this study. |
| @weals-theater [#4890](https://github.com/DenisSergeevitch/whales2human/pull/4890) | Same two events. Rotation preserves the time to the receiver, hence the uncapped coefficient and the 29/27 transfer. The frequency conflict and rival peaks were first reported there. | Recover the full coefficients, link the two parallaxes and exhibit alternative timing assignments if the long-gap B bearing is dropped. The original failure of a single 3D cap stands. |
| @weals-theater [#4935](https://github.com/DenisSergeevitch/whales2human/pull/4935) and [#4896](https://github.com/DenisSergeevitch/whales2human/pull/4896) | [Three-sensor plan](https://github.com/weals-theater/whales2human/blob/751d31257edbd9a04a4619f76a41a14906b6df37/experiments/three-sensors/plan.md) includes both cases, with two signs for the missing component. Separate gap-probe work cautions against inferring a unique angle. | The main test retains all four channels. The supplementary comparison uses the published three-channel angle intervals without assuming the missing component. |
| @sergey-nechaev [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) | Case 18 overlaps a listed site interval. | Use the existing overlap mask only, without reading or scoring the other study's outcomes. |

[Skarsoulis et al. (2022)](https://doi.org/10.3389/fmars.2022.873888)
checked localization against a controlled pinger. [Watkins et al. (2026)](https://arxiv.org/abs/2612.02946v1)
incorporate multipath ray tracing into tracking. Here a range of possible
positions is sufficient to bound a deadline. Neither paper supplies data or
certifies the azimuth intervals at Blake. See [S989P](../../SOURCES.md#s989p-crete-pinger-test)
and [S1575R](../../SOURCES.md#s1575r-autec-ray-tracing).

### Recording credits

University of New Hampshire and JASCO Applied Sciences (2020), ADEON field team and
NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90).
Original access and citation terms apply. Derived records follow the
[whale-minutes catalogue](https://github.com/DenisSergeevitch/whales2human/pull/2986),
[Blake measurements by @wargoblin](https://github.com/DenisSergeevitch/whales2human/pull/3326),
[T-3512](https://github.com/DenisSergeevitch/whales2human/pull/3512) and the
[T-4535 source ledger](https://github.com/astandrik/whales2human/blob/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4/SOURCES.md#s4535-two-station-timing).
No source audio, catalogue, fitted training data or concealed test set is included.
