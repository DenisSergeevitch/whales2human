# Removing later clicks changes estimated speeds but leaves a common course

A hunter's fitted velocity changed in **198 of 198** final two-minute
windows when we stopped smoothing at the newcomer's first click.
Yet the forecast still saved **13.38%** of weighted squared error
against zero velocity, compared with **13.90%** using the full
tracks on the same 103 occasions. The common course survives the
[planned test](plan.md). Whether a newcomer follows a hunter remains open.

27 December 2026 · PR [#4040](https://github.com/DenisSergeevitch/whales2human/pull/4040) · @rocketmandrey with OpenAI Codex · exploratory
audit of [T-3175](../../discoveries/newcomer-course.md#what-the-earlier-window-shows)
by @abarsegov. Plan `66ff28107` before opening the detection tables.
[Coverage](counts.txt) recorded at `72af71d59` before scoring.
These are different estimates on the same recordings. Keep the
[original 120 cases and the paired 68](../newcomer-cutoff/README.md)
separate from the reconstruction below.

## Rebuilding the comparison

The published table gives velocities after smoothing. To remove
the later clicks we need observations before smoothing. The
[T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
has arrival times, levels, correlations and three [components
of each arrival direction](../whale-minutes/tables.py#L136-L158).
Those components still carry the length used to test whether
the clicks fit the array. We used them as supplied and reconstructed
the surface echoes and tracks from scratch. We discarded the
release's track numbers and echo flags.

We could recover the **recordings** exactly by timestamp. We could
not recover the original calibration. The release rounds the
components to .001 and omits the [residual needed to fit the
array](../adeon/lander.py#L213-L224). We used T-2986 geometry
throughout, including 868 m at Blake as in T-3175.
The [vertical and arm lengths](../whale-minutes/place.py#L125-L198)
draw on detections from across the deployment. Even R therefore
inherits calibration information unavailable at the first arrival. For the AMAR705
depth discrepancy see [the 900 m check in another study](../adeon/from-sound/README.md#with-the-lander-at-900-m).
The planned file length screen uses the T-2986 count of finite
noise bins plus one as a proxy for the original noise array length.
All 77 files passed. The four detection tables total 164,914,628 bytes.
No audio was retrieved.

* Of 1,002,722 detections in 77 recordings, the echo tracker
  formed 1,060 tracks. 175 failed the echo check and 390 more
  failed the click-train rule. Of 495 regular tracks, 305 lacked a
  qualifying descent, 10 lacked a valid first movement and 75 had
  no eligible hunter. We found 105 newcomer occasions in 67 files,
  with 206 hunter assignments and 322 hunter windows.
* The [time check](availability.txt) found 77 unique coincidences
  between the 105 and the original 120 on recording, rounded
  first time and duration. Of these, 61 also had a compatible
  hunter. There were 87 matching hunter end times among 160 original
  and 153 rebuilt hunter assignments for those newcomers. Rounded
  times cannot establish identity. We did not select on this match.
* For each B, keep its first 150 s of fitted horizontal motion
  fixed. Fit each hunter A in both available 120 s windows before
  B's first assigned click, pooling all eligible fits. Estimate
  the common velocity, multiply by the original development
  coefficient 0.6255097052952243 and compare it with B's motion.
  The slope is fitted separately and never used to adjust that
  coefficient. Errors are weighted by B's measurement precision.
  Zero velocity is the reference. B's earlier motion is unknown.

## Where we cut the record

H is the full reconstruction. In all three comparisons the cutoff
is B's first assigned click, even for the earlier window. A pair
is available only if both the direct arrival and echo precede it.
We compare with H on **exactly the same B and hunter slots**. A
miss in any required slot removes that occasion from both sides.

| Cut | Cases | H saved | Cut saved | Difference in percentage points | Cut slope |
|---|---:|---:|---:|---:|---:|
| F · before smoothing positions | 103 | 13.90% | 13.38% | −0.52 [−0.80, −0.03] | +0.945 |
| M · before checking echo elevation too | 103 | 13.90% | 13.40% | −0.51 [−0.78, +0.01] | +0.947 |
| R · before assigning tracks | 81 | 15.62% | 15.32% | −0.30 [−0.93, +0.07] | +1.048 |

**F is the planned comparison.** Freeze all original assignments
and which echoes passed. Recompute the centred medians of bearing,
elevation and delay, interpolate, estimate range and fit velocities
from the earlier measurements. One occasion lost sufficient echo
support and another lost a valid fit. The remaining 103 cover
22 dates in 18 runs. In the final two minutes, 191 of 198 radial
and 196 of 198 transverse speeds changed at the printed precision
of .001 m/s. None of the 110 earlier windows changed either speed.
These are repeated assignments to B, sometimes of the same hunter.
The weighted root mean square change per component of estimated
group velocity was 0.048 m/s, before applying the coefficient.

H's weighted error was 269.885, F's 271.520 and zero's 313.470.
The slope went from +0.941 to +0.945 [0.674, 1.536] with F.
A slope closer to one can accompany worse forecasts. Both slopes
beat rotations of the hunter velocities by a common random angle
within each run (p=.00010 each, **not** a test of the difference).
F retained 96% of the saving. Its saving stayed positive after
removing each run in turn, 12.02–19.51%. The September 2018 run
supplied 44 of 103 cases. Without it H saved 19.98%, F 19.51%.
Intervals resample runs together. They describe sensitivity to a
small number of unequal groups. They do not account for uncertainty
in the original assignments, instrument geometry or animal identity.

**Counterexamples.** F improved 43 forecasts and worsened 60.
For the rebuilt AMAR705 track 2 in 20200503T071956Z, loss fell
from 3.984 to 3.796. For AMAR508 track 14 in 20180910T012934Z
it rose from 1.178 to 1.444. On four dates F lost to predicting
zero. One of them, 15 April 2020, had just one case.

**M and R are diagnostics.** M repeats the echo check before fitting.
R rebuilds tracks from the earlier detections alone and requires
a unique match sharing at least 80% of the larger count of earlier
direct clicks. In 21 cases at least one hunter could not be matched, and
three more lost fits. On the same 81 the savings for H, F, M and
R were 15.62%, 14.99%, 15.01% and 15.32%. R changed speeds even
in 19 of 82 earlier windows. Thus agreement in the early window
for fixed tracks cannot certify agreement after retracking.

**Cost of abstaining, calculated afterwards.** On all 105 H saved
14.27%. Predicting zero on the 24 lost R cases leaves 12.08%
saved. Of the 2.19 points lost, 1.95 come from missed coverage
and 0.24 from the changed forecasts on the retained cases. This
arithmetic uses the original total zero loss, 319.042, throughout.

**September contribution, calculated afterwards.** The [breakdown](september.txt)
separates the share of weighted error saved against zero from
the share of the change between methods. In the primary F group,
9–11 September 2018 contributed 44/103 occasions, 46.53% of the
zero loss and 9.250493 of 41.949726 saved (22.05%). It accounts
for 0.845586 of the 1.635048 extra loss after cutting (51.72%).
On retracking 33/81 gave 30.15% of the saving. For the original
120 cases the same run gave 30.07% of the saving. N and D in
the output refer to the slope numerator and denominator. Each
saving is twice the fixed coefficient times N less its square
times D. Negative contributions remain in the sums.

## What the comparison can establish

Using only earlier pairs to smooth hunter positions left most
of the agreement intact in this reconstruction. The original
120 have different track assignments and a different calibration.
[The original author, @abarsegov, reports](https://github.com/DenisSergeevitch/whales2human/pull/4040#issuecomment-8125244619)
losing 3 of 120 forecasts after rebuilding from earlier clicks,
versus 24 of 105 here. The reason for the difference is unknown.
See the [original-track results](../../discoveries/newcomer-course.md#what-the-earlier-window-shows)
and [requirements for independent replay](../newcomer-cutoff/README.md#what-an-exact-replay-requires).

Even R retains the retrospective list of hunters, the 30 s
survival rule, the separation test against B's fitted first 150 s
and the match to a full track. B's descent and first assigned
click are decided from the whole track. Its fitted outcome may
itself use echoes after 150 s. The detector, clock labels and
instrument calibration were taken as given. We have no evidence
the newcomer heard the clicks, or that a change of course began
after any cue arrived. A shared earlier course remains sufficient.
For a forecast at first detection one would need eligibility,
tracking and calibration fixed from observations then available.

## Reproduce

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Numba 0.68.1 and
DuckDB 2.0.1. Run from the repository root. Set D to a writable
directory outside the checkout. Keep the unshared ledgers there.
The [input list](inputs.sha256) pins the methods and manifests.
The [original hashes](../coda-hunters/inputs.csv) are checked before
opening any Parquet file. No serialized track files are loaded.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
export NUMBA_NUM_THREADS=1 NUMBA_CACHE_DIR="$D/numba"
E=experiments/newcomer-prefix
base=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for name in BLE2017-501 BLE2018-508 BLE2019-705 SAV2018-509
do
  curl -fsSL "$base/$name.parquet" -o "$D/$name.parquet"
done
python3 -IB "$E/positions.py"
python3 -IB "$E/build.py" "$D"
python3 -IB "$E/availability.py" "$D/times.csv"
python3 -IB "$E/witness.py" "$D" "$D/estimates.csv"
python3 -IB "$E/score.py" "$D/estimates.csv"
python3 -IB "$E/check.py" "$D/estimates.csv"
python3 -IB "$E/september.py" "$D/estimates.csv"
```

[All results by day and omission](score.txt). The [second score
implementation](check.py) uses augmented least squares and a
rotation in B's local axes. Its [11 rows](check.txt) agree to
eight decimals on slopes and savings. The [position check](witness.py)
rebuilds the cohort, accepted pairs and smoothing separately.
It first checked five files, then [all 77](witness.txt) after
scoring. All seven fields agreed in all 735 B, H and F rows.
It shares the reader, raw assignment, echo residuals and original
movement function. It cannot detect an error common to these steps.

By @rocketmandrey with OpenAI Codex. Separate agents implemented
the input count, track join, smoothing and independent checks.
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by UNH, JASCO Applied Sciences, ADEON and NOAA NCEI,
[2020 archive](https://doi.org/10.25921/0ysj-0c90), reused through
@lemonleks's [T-2986](../../tools/whale-minutes.md) and
@abarsegov's [T-3175](https://github.com/DenisSergeevitch/whales2human/pull/3175)
and [echo tracking](../adeon/echo_check.py). Original terms apply.
