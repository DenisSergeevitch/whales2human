# T02 · A click near the middle of another train's interval

[Read the result](../../theories/failed/sonar-midpoint.md) · [Plan and changes](../sonar-midpoint-plan.md) · [Source ledger](../../SOURCES.md)

The fixed correction failed. Repeating the previous gap gave a
smaller test error on every scoreable set of pressure recordings.
The biological question remains unresolved. **Start with the four
short commands** to check the strength of the failure and how the
same primary records can support opposite chronologies.

| Question | Where to look |
| --- | --- |
| Could another strength of adjustment win? | [Error bounds, missing returns and wrong matches](limits.md) |
| Could 3 ms of uncertainty change a 0.37 ms gain? | [Vary each target with the forecasts fixed](limits.md#what-if-a-recorded-return-time-is-off-by-3-ms) |
| What if earlier peaks also move by 3 ms? | [One simultaneous reversal among four sets](limits.md#what-if-the-same-peak-also-supplies-a-previous-gap) |
| Could the simulation seed explain the failure? | [All day resamples and bounds for all file rotations](#verify-the-uncertainty-without-a-random-seed) |
| Which packets qualified and how were they scored? | [Forecast and counts](#forecast-and-counts) |
| Did all forecasts point to a future recorder time? | [Check issue and the target horizon](#were-the-predicted-times-still-in-the-future) |
| Did we measure the right species or calibrate the array? | [Measurement checks and negative controls](audits.md) |
| What if the same pulses arrived in the other order? | [Independent search, alternative assignments and the fourth station](opposite-order.md) |
| Can we say anything even with two positive gaps? | [Range and phase constraints](arrival-bound.md) |
| Can the cue switch from early to late before a return? | [Two-station geometry, 73 truncated checks and a counterexample](angular-limit.md) |
| Does this depend on seeing the next click at all? | [Recheck both views with the outcomes masked](prior.md) |
| Do we have to trust the estimated bearings? | [Bounds from two earlier pulse trains](localpair.md) |
| Does a 431.69 ms contradiction survive a different assignment? | [A possible 25.85 ms wait on the same primary record](slip.md) |
| Was the pulse already emitted when we forecast its arrival? | [Audit the emission clock](deadline.md) |

## Reproduce

Use a POSIX shell at the repository root. The four short checks need
only Python 3.11 or later. They verify arithmetic on supplied derived
values. They do not re-extract or identify sounds.

```sh
python3 -I -S experiments/midpoint/bounds.py
python3 -I -S experiments/midpoint/case78.py
python3 -I -S experiments/midpoint/timingcheck.py
python3 -I -S experiments/midpoint/slip.py
```

Expect upper gains over the last gap for **any nonnegative common
multiplier**, rounded to nearest, of −0.087891, −6.216583 and −3.757398 ms for Norway
B, C and X with the unresolved outcomes as favorable as possible.
Hawaii is unbounded under that stress. The second script's joint
calculation gives 131.71637 ms at 50 m excess path, and also shows
a positive wait of 0.77934 ms if the B4 angle is allowed to be 90°.
The third enumerates 8, 96 and 744 combinations with 50 m
lower bounds of 188.013505, 431.694358 and 125.792413 ms after
emission. The last checks a [different assignment](slip.md).
For C1 expect angles 133.247° and 48.1457° and 25.851298 ms
of possible waiting time.

For the optional target-time test add `--timing` to the first
command. On C the gain over the median can range from −0.076
to +0.548 ms for 3 ms of target uncertainty, while the gain
over the last gap stays below −17 ms on the scored rows.
The [exact resampling check](#verify-the-uncertainty-without-a-random-seed)
also runs without recordings or external packages.

### Environment for full replay

Tested on Python 3.12.13 with libsndfile 1.2.2. Use a new directory
outside the checkout. The selected inputs alone used **66.13 GiB**.
We checked 143 Hawaii minutes and the survey workbook, 227 prepared
Norway inputs, three annotation inputs and one Dominica workbook.
Of those 375 files, 374 have byte digests. The station track check
hashes the decoded arrays in B, A, C, D order instead of the container.
The full archive objects are much larger. Network reading
is confined to input acquisition and optional track verification.
Keep the source files and the output directory private.

```sh
set -eu
umask 077
D="$(mktemp -d)"
mkdir -p "$D/S08" "$D/S09/Recordings" "$D/labels"
python3.12 -m venv "$D/env"
export PYTHON="$D/env/bin/python"
"$PYTHON" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 \
  openpyxl==3.1.5 h5py==3.16.0 requests==2.34.2
M=experiments/midpoint
"$PYTHON" -I "$M" . --checks
```

The artificial checks need no archive. They recover both imposed
corrections, reject an earlier rival, enumerate 100 small assignment
problems and 125 error bounds, check wave propagation with moving
receivers, and demonstrate an improvement with two unresponsive clocks.
Keep assertions enabled. No third-party notebook, model or pickle is
used. Do not execute analysis from an unreviewed branch with credentials.

### Hawaii and Dominica

[S08](../../SOURCES.md#s08-hawaiian-array) uses the survey workbook and
143 one-minute FLACs. [S120](../../SOURCES.md#s120-dominica-pulse-intervals)
uses a pinned workbook. The scripts verify all hashes before use.

```sh
N=https://storage.googleapis.com/noaa-pifsc-bioacoustic
curl -fLsS --retry 3 "$N/metadata/DCLDE2020%20DetectionData.xlsx" \
  -o "$D/S08/DCLDE2020 DetectionData.xlsx"
cat "$M/dev.sha256" "$M/test.sha256" | while read -r digest key
do
  file=${key#S08/}
  curl -fLsS --retry 3 "$N/${file%%_*}_FLAC/$file" -o "$D/$key"
done
repo=Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics
rev=547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c
curl -fLsS --retry 3 "https://raw.githubusercontent.com/$repo/$rev/IPI_dataset.xlsx" \
  -o "$D/IPI_dataset.xlsx"
```

To stop here with the two original tests, use
`"$PYTHON" -I "$M" "$D" --test --audit --reach --out "$D/first"`.
Each can also run separately with `--source array` or `--source ipi`
(omit `--reach` for the latter).

### Norway

For the species check use [S87M](../../SOURCES.md#s87m-norway-annotations).
The WAV is the short fully annotated clip. Do not substitute the
15-minute WAV with a similar name.

```sh
Z=https://zenodo.org/api/records/24194869/files
for file in annotated_no_orca_clicks.csv annotated_with_orca_clicks.csv
do
  curl -fLsS --retry 3 "$Z/$file/content" -o "$D/labels/$file"
done
clip=2023-12-19--22-10-13--fully_annotated_clip.wav
curl -fLsS --retry 3 "$Z/$clip/content" -o "$D/labels/check.wav"
```

For [S09](../../SOURCES.md#s09-whalesonic), use the public Recordings
directory linked from [the ETH archive](https://doi.org/10.3929/ethz-b-000722140).
There are two alternatives.

1. Place the selected HDF5 files under `$D/S09/Recordings/`.
   To list the 38 source names exactly, run the following from the root.

   ```sh
   (cd "$M" && "$PYTHON" -c 'import prepare as p; print(*sorted(p.manifest(p.SETS)), sep=chr(10))')
   "$PYTHON" -I "$M/prepare.py" "$D"
   "$PYTHON" -I "$M/spacing.py" "$D"
   ```

2. To avoid downloading whole multi-hour files, set
   `WHALESONIC_RECORDINGS` to the current public ETH HTTPS WebDAV
   directory ending in `/Recordings` under `libdrive.ethz.ch`, from
   the archive's public data link. The URL pattern is
   `https://libdrive.ethz.ch/public.php/dav/files/<public-share-id>/Recordings`.
   Use the archive's public share identifier locally. No account,
   access token or login is needed for the recorded version.
   This option requires the server to honor byte ranges.

   ```sh
   export WHALESONIC_RECORDINGS
   "$PYTHON" -I "$M/prepare.py" "$D" --remote
   "$PYTHON" -I "$M/spacing.py" "$D" --remote
   ```

[prepare.py](prepare.py) reads only the selected slices, hashes the
decoded little-endian float32 values or the relative tracks and
rechecks existing files. Expect 227 inputs. These comprise 2
development, 59 transfer, 72 extension, 5 negative context, 13 extra
station, 1 annotation and 74 calibration files, plus one relative
track file. The selection and pre-decode archive checksums are in
[buoys.csv](buoys.csv), [extension.csv](extension.csv),
[check-windows.csv](check-windows.csv), [witness.csv](witness.csv)
and the [ledger](../../SOURCES.md#s09-whalesonic). The files ending
in `.sha256`, [calibration.csv](calibration.csv) and the constants in
[prepare.py](prepare.py) pin decoded input. A partial download
checks decoded values only. [spacing.py](spacing.py) separately checks
the 30 lower spacings, all 69 travel gates and 29 time-varying
[distance bands](prior-spacing.txt) against archival tracks.
That optional check requires the archives or their public range
reader. Full replay uses the fixed gates.

### Offline analysis

```sh
sh "$M/replay.sh" "$D" "$D/out"
"$PYTHON" -I -S "$M/bounds.py" "$D/out"
```

Use an absent output directory. [replay.sh](replay.sh) lists each
step in dependency order. It sets the numerical libraries to one
thread and uses the exported interpreter. No network is needed once
the selected files have been prepared. It verifies all residuals in
[scores.csv](scores.csv) against the primary sample locators. Add
`--emit` to the last command to write that compact table to stdout.
Individual solver examples can differ across library versions when
there are multiple feasible assignments.

- `*-flow.csv` keeps every file key, day group, marks and exclusions.
  `*-cases.csv` lists histories, the first wider-band mark, status,
  issue time, forecasts, errors and source locators. Pressure indices
  start at zero. Workbook locators are one-based sheet rows.
- `array.log` includes the workbook comparison. `literal/` retains
  the original floating-point check. `nominal*.log` preserves the
  failed scale. `buoy.log`, `second.log` and `extension.log` use
  the exploratory scale. `sensitivity.log` checks reuse and leverage.
- `test-paired-40.csv`, `independent_matches.csv`, `witness.csv`,
  `assignments.csv` and `angles.csv` trace the timing challenges.
  The two files named `witness.csv` serve different purposes. The
  one in the checkout lists inputs and the output gives the audit.
  `bearing.log`, `case78.log` and `geometry.log` cover the selected
  packet separately. No manual picking or visual reassignment follows
  the schedules.

### Does the forecast need any later sound?

This optional pressure check rereads each available single-cue
recording only through issue time. Run it after the main replay.

```sh
"$PYTHON" -I -S "$M/horizon.py" "$D/out"
"$PYTHON" -Es -u "$M/prefixes.py" "$D" "$D/out"
```

The first command checks [both ends of the prediction window](#were-the-predicted-times-still-in-the-future)
on the stored tables. The second reads the pressure again.
Compare **all** marks through the cutoff, erase the marks in the
last 50 ms, then compare both histories, the pre-cutoff return
flag, all input features, the issue time and all ten fixed
forecasts. The check passed on 2,355 of 2,360 cases. In the other
five the recording ended before issue and the check was impossible.
The verified counts in argument order `h b c H B C X` are 299,
158, 9, 43, 543, 719 and 584. Lowercase selects development. Pass
any of these letters as separate arguments to restrict the replay.
This checks input availability. Whether an arrival occurred in
the processing buffer is still judged retrospectively.

All truncations here operate on the released pressure and station
tracks. The [public conversion routines](../../SOURCES.md#s09p-whalesonic-processing)
include GPS smoothing, time interpolation and pressure resampling.
An earlier timestamp on that output need not imply availability
of the processed sample on the original instrument at that instant.
No claim of real-time operation follows from these checks.

### Does requiring an observed return change the geometry test?

These optional, slower checks use the same decoded S09 inputs.
The first command needs no field data. The second checks packet
78 at two deadlines. The loop builds new tables from pressure,
without access to any result file. The last two commands join the
earlier scores and audit exact sample boundaries, respectively.
Use absent output filenames. `-Es` ignores interpreter environment
settings and user site packages while allowing sibling modules.

```sh
"$PYTHON" -Es "$M/motion.py"
"$PYTHON" -Es "$M/band.py" "$D"
for view in B C
do
  "$PYTHON" -Es -u "$M/prior.py" "$D" "$view" "$D/out/prior-$view.csv" \
    > "$D/out/prior-$view.log"
done
"$PYTHON" -I -S "$M/tally.py" "$D/out"
"$PYTHON" -Es "$M/band.py" "$D" "$D/out"
```

Expect 100,000 moving examples each at 0 and 50 m, a 34.965 ms
shortfall on both extreme travel gates if path excess is omitted,
and **527** and **693** active opportunities before any outcome
filter. Each opportunity has two history lengths and four shifts
including zero. See [the derivation and counts](prior.md).

### What can the earlier pairs and the forecast clock tell us?

Continue in the same environment with the masked tables above.
Run the two slow prefix searches before joining B5. The earlier
pair search uses only the primary history locators. The deadline
search uses the earlier B matches and checks the reduction against
the original angle calculation where available. The last group
of commands uses the original outcomes.

```sh
"$PYTHON" -Es "$M/localcheck.py"
"$PYTHON" -Es "$M/aligned.py"
"$PYTHON" -Es "$M/deadlinecheck.py"
for view in B C
do
  "$PYTHON" -Es -u "$M/localpair.py" "$D" "$view" "$D/out"
  "$PYTHON" -Es -u "$M/deadline.py" "$D" "$D/out" "$view"
done
"$PYTHON" -Es -S "$M/localcounts.py" "$D/out"
"$PYTHON" -Es -S "$M/returntime.py" "$D/out"
"$PYTHON" -Es "$M/timingcheck.py" "$D" "$D/out"
"$PYTHON" -Es "$M/slip.py" "$D"
for view in B C
do
  "$PYTHON" -Es -u "$M/pulsecheck.py" "$D" "$D/out" "$view"
done
"$PYTHON" -Es -S "$M/deadlinecount.py" "$D/out"
"$PYTHON" -Es "$M/deadlineverify.py" "$D" "$D/out"
```

Expect 250 rational enumerations, two separate 200,000-scene
motion checks and 192 / 277 strong past-spacing pairs in B / C.
The real three-mark emission checks start with 388 / 510 strong
B histories regardless of the A match. [Outcome comparisons](localpair.md)
keep incompatible combinations. [Pulse separation](pulsecheck.py)
reports the effects separately. Pass `--tracks` to `slip.py "$D"`
to verify the station movement using the January 11 HDF5 file.
Include `--remote` if using that acquisition option.

The raw timing alternatives in the last pressure check were selected
by a separate analyst and by inspecting rival solutions after the
outcomes. Those choices are specified in [slip.py](slip.py).
The commands recheck the selected examples, not the completeness
of the search for counterexamples.

## Forecast and counts

[The first commit](../sonar-midpoint-plan.md#prediction-before-scoring)
set the acoustic distinction and target. For each B endpoint take the
last four marks within its outer feature radius in the preceding
4.1 s, including itself. All four must be within the inner radius,
their pairwise distances within the span, and ≥2 corroborated
including ≥1 of the last two. The median P of the three gaps must
be 0.35–1.2 s with each within 12% of P. Apply the same screen to
A independently. See [predict.py](predict.py) and [measurement
details](audits.md).

| Feature | Inner | Span | Outer | Minimum separation | On corroborating estimates |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hawaii, delay per metre in µs/m | 12 | 16 | 22 | 80 | 55 |
| Dominica, within-click spacing in ms | 0.12 | 0.18 | 0.20 | 0.55 | 0.35 |
| Norway, chord of normalized delays | 0.105 | 0.14 | 0.18 | 0.36 | 0.28 |

Use the endpoint features and the mean of the available corroborating
features. Their A minus B contrasts must have positive dot product.
Reject histories with a delay range ≤15 ms either aligned on all
four or displaced by one click on three. This guards against some
echoes and also removes genuinely regular pairs. Require exactly one
remaining A end at time a from B4, with 0.25P ≤ a ≤ 0.75P.

At B4 + 0.75P + 50 ms, predict the next B arrival interval Y as

    P + d,   d = 0.10 (a − P/2).

The 50 ms allowance exceeds the extraction look-ahead. We can
compute the proposal using marks through B4 + 0.75P. The first
subsequent outer-cone B candidate through B4 + 1.5P stops follow-up.
Count returns through cutoff, then returns in the 50 ms processing
buffer as too late to forecast. This timing screen is retrospective.
A live forecaster might issue despite such a recent return. We also
count all these misses [against the last gap](limits.md#how-the-conclusion-can-break).
A disputed, shared, weak or truncated target never licenses skipping
ahead. No detected return within full coverage is called missing.
This records a detector outcome. No claim of silence follows.

### Fixed samples

- **H** uses the [six-channel schedule](schedule.csv). Train on
  six October 28 minutes, field IDs 264 and 266. Test 137 minutes
  in 55 field IDs, 33 calendar dates, 31 groups. Keep July 31 with
  August 1 and September 18 with 19 across midnight. Selection used
  species field 46, survey geometry, sighting, beam and recording
  metadata. [The schedule rule](../sonar-midpoint-plan.md) predates
  the test sounds. No histories cross a file boundary.
- **B** and **C** use [the same deployments](buoys.csv). Train on
  240 s of December 29, 2023 at each station. Test 30 three-minute
  windows, 20 files in 16 groups. B uses Rec-B except December 3
  which lacks Top, leaving 29 windows in 19 files and 15 groups.
  C uses Rec-C except Rec-A on December 1. December 18 and 19
  stay together. There is no cross-view train/test split.
- **X** uses [four additional three-minute windows per day](extension.csv)
  on Rec-B, 216 minutes over 25 files and 18 groups. Start at the
  nearest eligible 30 s grid point to each equal time block's center
  per file, respecting earlier windows and annotations, ≥300 s at the
  start, ≥20 s at the end and the speaker exclusion plus 60 s at
  each end. Cross-midnight December 15–16, 18–19 and 24–25 recordings
  remain together. Fifteen groups and 16 files overlap B. No samples
  overlap, five windows abut previous exposure. The schedule was set
  **after** seeing the B and C scores. Two previously unexamined dates
  (December 21 and January 5) gave no score. New files alone yielded
  24 scores in two groups and −2.485 ms gain.
- [The Dominica transfer](audits.md#within-click-spacing) has zero
  systematic scores. Keep its targeted first-click control separate.
  We excluded all 2015–16 material. No launch recording was reused as
  an independent confirmation.

All Norway scores below use the exploratory 0.40 m scale. The 0.50 m
test yielded 95, 130 and 182 local marks, 20, 33 and 53 corroborated,
0, 0 and 4 stable endpoints respectively for B, C and X. **No pair**
in any set. The [calibration gate](audits.md#calibration) failed.

### From peaks to forecasts

| Stage | H | B | C | X |
| --- | ---: | ---: | ---: | ---: |
| Peaks | 10,514 | 49,127 | 52,720 | 91,681 |
| Local marks | 8,475 | 29,489 | 31,818 | 49,805 |
| Of those, corroborated | 1,645 | 28,424 | 30,499 | 47,930 |
| Tight histories from all local marks | 3,804 | 14,514 | 16,487 | 27,064 |
| Adequate support | 859 | 14,392 | 16,252 | 26,750 |
| Stable | 514 | 2,932 | 3,170 | 3,898 |
| No remaining cue | 469 | 2,316 | 2,302 | 3,185 |
| Multiple cues | 2 | 72 | 147 | 127 |
| One cue | 43 | 544 | 721 | 586 |
| Already back by cutoff | 1 | 16 | 26 | 28 |
| Returned in processing buffer | 1 | 4 | 6 | 4 |
| Recording ended before issue | 0 | 1 | 2 | 2 |
| **On time through issue** | **41** | **523** | **687** | **552** |
| Short follow-up after issue | 1 | 1 | 0 | 1 |
| No detected target | 1 | 88 | 112 | 94 |
| Outside inner gate | 1 | 7 | 10 | 11 |
| Inner but uncorroborated | 21 | 3 | 2 | 1 |
| Shared targets within set | 0 | 0 | 0 | 0 |
| **Scored** | **17** | **424** | **563** | **445** |
| Early / late cues scored | 9 / 8 | 203 / 221 | 275 / 288 | 223 / 222 |
| Field IDs or recording files with scores | 1 | 8 | 10 | 9 |
| One- or three-minute slices with scores | 3 | 16 | 18 | 18 |

The fixed-delay guard rejected 23, 23, 30 and 24 **candidate pairs**
before counting cues. Those counts are not extra B exclusions.
The raw flow files combine the two recording-edge rows as `edge`.
The log's first unresolved comparison retains even a partial issue
clock. [scores.csv](scores.csv) and [the exact bounds](limits.md)
exclude the five pre-issue edges. The CSV also identifies 15
buffer misses separately. Training scored 186/299 single-cue cases
in H (39.501 → 40.305 ms), 131/158 in B (41.666 → 43.140) and
5/9 in C (36.006 → 32.703). B and X use the same training.

### Comparisons

Measure |Y−forecast| in ms on identical returns. Take the mean
within day group and then give each scored day equal weight.
**Positive gain** is lower error than P. Projected A replaces
a with the third A time relative to B4 plus the mean of its two
previous gaps. L repeats B's most recent gap. Blend averages P
and L. Lag 2 repeats B's penultimate gap.

| Forecast, mean absolute error in ms | H | B | C | X |
| --- | ---: | ---: | ---: | ---: |
| P | 23.028 | 31.711 | 48.798 | 44.244 |
| P + d | 24.774 | 34.175 | 48.431 | 44.539 |
| P − d | 22.893 | 31.995 | 50.919 | 45.209 |
| Projected A | 24.109 | 34.886 | 48.517 | 43.501 |
| L | 11.167 | 27.012 | 30.031 | 33.390 |
| L + d | 16.071 | 29.855 | 30.585 | 33.806 |
| Blend | 17.080 | 26.741 | 38.400 | 38.375 |
| Blend + d | 18.956 | 29.771 | 38.011 | 38.682 |
| Lag 2 | 23.944 | 33.882 | 50.427 | 43.447 |
| Lag 2 + d | 25.690 | 36.202 | 50.140 | 43.728 |
| Context | 17.988 | 26.889 | — | 37.094 |
| Context + d | 16.299 | 30.022 | — | 37.303 |
| Context + unexpected part only | 17.934 | 26.209 | — | 38.360 |

[analysis.py](analysis.py) fits the fractional residual Y/P − 1
on development only, ridge penalty 10 on standardized features,
unpenalized intercept. Features are P, prior B gaps and two earlier
A gaps relative to P, the two endpoint directions, preceding
four-second mark count and projected correction divided by P.
Require 30 training cases. C has five. No movement, prey field
or independently verified receiver identity is available. The
last row adds d minus the projected correction. Its small initial
gain on B failed on X. [More controls](audits.md#alternative-forecasts).

### Were the predicted times still in the future?

The [recorder clock audit](../sonar-midpoint-plan.md#verify-the-recorder-horizon-on-the-stored-forecasts)
checks a different question from whether the [source had already
emitted a sound](deadline.md). An eligible last gap can be as
short as 308 ms when issue comes at 312.5 ms. We therefore
reconstructed all ten fixed predictions in twentieths of a sample
from the A and B locators in the offline replay. On every scored
row every predictor including the fitted alternatives gives a time
after issue and no later than 1.5P.

Minimum **lead past issue** among the ten fixed predictions, in
ms. The last column instead uses the assigned arrival. Do not
add counts across the three nested samples.

| Set | Scored | Issued | Including returns during processing | Earliest scored arrival after issue |
| --- | ---: | ---: | ---: | ---: |
| H | 42.4032 | 17.4224 | 17.4224 | 12.860 |
| B | 5.9450 | 4.6130 | 4.6130 | 0.135 |
| C | 13.6140 | 13.6140 | 6.0825 | 1.315 |
| X | 18.6250 | 13.8275 | 13.8275 | 11.150 |

Across the broadest samples (42, 527, 693 and 556 cases), none
of the ten fixed times goes beyond the horizon. The smallest
remaining margins are 207.5008, 152.9845, 158.761 and 148.794 ms.
The nominal B and C arrival leads include one and three measurements
within the 3 ms pick tolerance used in the physical checks. Their
true receipt after issue is not assured.

Two fitted predictions on **one unscored B row** fall before issue.
On January 11 at offset 2700 s in the 08:00:48 file, B4 at tick
9083666 has P = 476.33 ms, L = 421.31 ms and issue 407.2475 ms
after B4. The context estimate is 415.28257 ms. Adding d gives
405.83307 ms and adding only the unexpected shift gives
405.49607 ms. Neither is a future time there. No accepted return
was detected. The [missing-target calculation](audits.md#was-the-cue-surprising)
for the unexpected shift keeps this row. Its two-sided allowance
is still conservative by the triangle inequality. We did not clip
either time or change any score.

### By day group

Each cell gives scored / on-time through issue, then gain vs P in
ms. A dot means outside the schedule or unavailable. A zero means
examined with no on-time forecast. Groups with no forecasts in any
column are in the flow files. H's 17 scores were all on August 1,
field ID 121 in the group starting July 31.

| Day group | H | B | C | X |
| --- | ---: | ---: | ---: | ---: |
| 2017-07-31 | 17/41 −1.746 | · | · | · |
| 2023-11-30 | · | 1/1 −4.217 | 3/4 −5.442 | 6/7 −6.196 |
| 2023-12-01 | · | 1/2 −8.385 | 6/8 −4.633 | 58/79 −1.324 |
| 2023-12-03 | · | · | 1/2 +0.827 | · |
| 2023-12-11 | · | 0/0 | 0/0 | 2/2 +2.618 |
| 2023-12-14 | · | 0/0 | 2/3 +2.875 | 0/0 |
| 2023-12-15 | · | 36/45 −2.223 | 53/65 −2.550 | 37/46 +1.956 |
| 2023-12-18+19 | · | 2/3 +1.096 | 1/1 +8.922 | 0/0 |
| 2023-12-24 | · | 0/0 | 0/0 | 1/1 +5.795 |
| 2023-12-28 | · | 0/0 | 0/0 | 2/3 −3.481 |
| 2024-01-01 | · | 57/70 +0.524 | 40/51 +0.189 | 28/44 −0.136 |
| 2024-01-04 | · | 0/0 | 2/2 +4.182 | 0/0 |
| 2024-01-11 | · | 327/402 −1.585 | 455/551 −1.072 | 311/370 −1.597 |

### Precision and failure decision

| Statistic | H | B | C | X |
| --- | ---: | ---: | ---: | ---: |
| Wins / losses vs P, no ties | 7/10 | 178/246 | 252/311 | 191/254 |
| Days with ≥10 scores | 1 | 3 | 3 | 4 |
| Equal-day gain, ms | −1.746 | −2.465 | +0.366 | −0.296 |
| Pooled gain, ms | −1.746 | −1.365 | −1.129 | −1.209 |
| 95% day bootstrap | — | [−5.178, −0.094] | [−2.328, +3.235] | [−2.696, +2.119] |
| Omit one day, min to max | — | −3.177 to −1.281 | −0.703 to +1.092 | −1.166 to +0.547 |
| Days flipped, upper tail | — | .9375 | .4121 | .5938 |
| Cases movable in rotations | 17 | 420 | 560 | 442 |
| Mean rotated gain, ms | −1.573 | −2.587 | +0.780 | +0.340 |
| Rotation upper tail | .4836 | .3523 | .6487 | .7107 |

Resample whole day means 19,999 times with replacement (seed 482),
take percentile endpoints, and separately flip every combination
of signs assuming symmetric day effects. The within-file control
rotates dimensionless phase offsets, rescales by each B period and
keeps the original outcomes. Use 9,999 joint rotations (seed 481),
including the identity among possible shifts, with one added to
both tail count and draw count. H also gives 58/120 by complete
enumeration. Days may still share sources. Sparse-day intervals are
descriptive. One day cannot supply a between-day interval.

We required ≥5 days with ≥10 scores, both shift signs, ≥0.5 ms
mean gain, every day omission positive, positive bootstrap lower
limit, rotation tail ≤.05 and superiority to pace and projected A.
**No test met the requirements.** The result retires this rule
as a forecast on these views. No claim of independent validation
or of absence of communication follows.

### Verify the uncertainty without a random seed

This [numerical audit](../sonar-midpoint-plan.md#numerical-verification-without-simulation-noise)
was specified after the simulations. It keeps the same observations,
scores, signs, day weights and within-file rotations. The first
command uses only Python 3.11 or later and two derived tables.
The optional second one checks all 1,449 scored residuals and
rebuilds the rotation table from the full offline analysis.
Append `--emit` to that command to print the table instead.

```sh
python3 -I -S experiments/midpoint/finite.py
python3 -I -S experiments/midpoint/finite.py "$D/out"
```

For n scored day groups, count all nⁿ ordered bootstrap draws.
If group j occurs kⱼ times, that multiset contributes n! / ∏ kⱼ!
draws. Use the smallest mean gain whose cumulative fraction
reaches 1/40 and then 39/40. Use exact rational day means from
[scores.csv](scores.csv). Sign flips agree with the table above.

| Set | Ordered draws | Exact distribution, 95% endpoints in ms | Rotation combinations | Fraction at least as good |
| --- | ---: | ---: | ---: | ---: |
| H | One date | — | 120 | 58/120 |
| B | 46,656 | [−5.178383, −0.094438] | 23,806,493,019,429,120 | [0.350883, 0.352010] |
| C | 387,420,489 | [−2.294005, +3.246209] | 14,567,332,629,638,283,264 | [0.644904, 0.645474] |
| X | 16,777,216 | [−2.708955, +2.139908] | 112,266,008,709,120,000 | [0.714800, 0.715361] |

For each file, compute its contribution to the change in mean
gain when rotating the cue phase by k positions. A cue with
adjustment d and period P contributes an adjustment of d P′ / P
when assigned to a row of period P′. Scale each gain change by
the reciprocal of the number of scores on that day and of the
number of scored days. [finite.py](finite.py) uses exact fractions
then rounds each weighted file change **down** to a multiple of
0.0001 ms. [rotation-floors.txt](rotation-floors.txt) stores these
integer bin indices in shift order, one file per line, sorted by
set in table order, date and filename. The first entry is always
zero. No waveforms or recording clocks are needed for the count.

Add the file histograms by convolution, retaining multiplicities.
For a total bin index S and m files with multiple shifts, the
unrounded change in bins is at least S and less than S + m
when m > 0. Counting S ≥ 0 gives a lower bound on the number of
ties or improvements. Counting S ≥ −m gives an upper bound, even
with the original 10⁻¹⁰ ms tie allowance. Singleton files add
exactly zero. Divide by the product of the numbers of shifts,
including the identity. Fraction endpoints in the table are
rounded outward.

The bounds are for the full rotation distribution under fixed
assignments. A finite Monte Carlo estimate can fall outside
them. Neither the day criterion nor the rotation decision changes.
One check enumerated small products directly. Another recovered
all 55 file rows using common integer denominators, added the
histograms by a separate array calculation and recovered the
original random tails at seed 481. The bounds cannot correct
for bad assignments or dependence between days.
