# Does a second train split the beat?

Owner @BlckLvls. New local research branch, 20 December 2026.
Codex chose the question and will write and check the analysis.
This extends [T02](../theories/current/shared-rhythm.md) to individual
sonar arrivals. [F01](../theories/failed/rapid-invitation.md) tested fast
repeats. [#55](https://github.com/DenisSergeevitch/whales2human/pull/55)
projected future collisions, [#69](https://github.com/DenisSergeevitch/whales2human/pull/69)
tested equal delays between coda starts and [#74](https://github.com/DenisSergeevitch/whales2human/pull/74)
asks about matching periods. Here the cue is the phase of a pulse already
recorded *inside* another train's current beat. No period matching required.

## Prediction before scoring

Call the potential recipient B. Set its last arrival to zero and take
P, the median of its three most recent gaps. Require 0.35–1.20 s and
each gap within 12% of P. Require the same history stability around
a separate A pulse at time a in [0.25P, 0.75P], relative to B, using A's
own period. Require exactly one such qualifying A per B. After 0.75P
plus 50 ms for measurement, before B returns, predict B's next detected
arrival at P versus P + 0.10(a − P/2). A later pulse predicts a later
return, an earlier one an earlier return. For P = 600 ms and a = 400 ms
the shift is +10 ms. This tests a small correction toward equal spacing
at the recorder. Different travel times can erase, reverse or create a
phase relationship there. No inference of what reached an animal's ear.

- One forecast per B pulse. Separate sources by acoustic features before
  comparing phase. Screen competing peaks, unstable tracks, repeated
  paths at fixed delays and possible earlier returns. Freeze the extraction
  and conflict rules using development data before any transfer.
- Score the first subsequent B mark through 1.5P from B's last arrival.
  Count B already back by issue, short coverage, missing or ambiguous
  follow-up and shared returns. No invented silent intervals or targets.
  Keep a miss list with source locators, both predictions and errors.
- The strongest rival is two independently drifting clocks in the same
  scene. Compare repeating the last B gap, the mean of last and median,
  adding the same correction to those forecasts, the opposite sign,
  and replacing a by the time projected from A's preceding three clicks
  (last time plus mean of two gaps). Check B's preceding change and
  plausible masking of one path by another. Shared prey, geometry and
  motion are unobserved. Neither archive identifies both animals.
- Score absolute error in ms. Average paired savings (baseline minus
  adjusted) within date, then equally across dates. Show dates, encounters,
  wins, losses, leave-one-date-out range and a date-cluster interval.
  Rotate phase offsets cyclically within a recording, preserving order
  and B histories. Compare to 9,999 joint rotations (seed 481).
  Report how many cases can actually change under this control.
- A useful gain requires at least 0.5 ms on average, positive savings
  without any one date, a positive lower 95% date bootstrap bound, a
  one-sided rotation tail at most .05 and improvement over the pace
  and anticipated-A alternatives. Require ≥5 test dates with ≥10 scored
  returns each and both shift signs across the sample. Include sparse
  dates in the score. At adequate support, nonpositive savings fail the
  rule. A small or fragile gain misses the target. Below support or with
  unreliable source separation the biological question stays inconclusive.
  Both sources must agree before claiming transfer across collections.

## Samples and separation

1. Use [S08](../SOURCES.md#s08-hawaiian-array) six-channel recordings.
   Develop on 28 October 2017 (264/266). Assign local tracks from relative
   delays across the array. Test on other dates with sperm-whale field
   detections. Prioritize multi-animal sightings 53, 291 and 420 and
   sample other dates by survey metadata. Freeze an exact file schedule
   before test audio, group any cross-midnight encounter, never bridge
   files and report overlap with previous work. Microphones are views.
2. Separately test whether the rule works with pulse spacing inside
   clicks as a source proxy. Use Mevorach et al. (2025),
   [paper](https://doi.org/10.1038/s41598-025-23733-1) and
   [workbook](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx),
   SHA-256 `8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e`.
   Systematic Dominica recordings in 2022 for development, 2023 locked.
   Exclude names crossing dates, units or modes. Check apparent pairs in
   targeted first-click records as a contamination control. Different
   detection filters preclude interpreting this as an exact false-positive
   rate. Exclude 2015–16 entirely, including all spent S01 dates.

Already seen are the repository, related PR descriptions and findings,
the two papers' data descriptions, survey metadata, file names, per-year
counts, ranges, missing and duplicate fields and first-row examples.
No new phase scores or test waveforms inspected. Earlier studies include
some of these Hawaii dates. Treat the development sample as exploratory.
Log all changes before scoring, freeze a runnable replay with checksums
before opening test outcomes and independently reconstruct the key counts.
Inputs stay outside the checkout. No raw data or locations to publish.

### Controls added before any phase scores

A separate reviewer (Codex) found a useful deterministic counterexample.
With s = (−1)^n let two programmed clocks strike at 600n + 300 − 5s
and 600n + 10s ms. Both alternate their own gaps independently. The
latter's three-gap median misses by 40 ms. The proposed forecast misses
by 37.5 ms and the anticipated-A variant by 38.5 ms. Repeating B's
penultimate gap is exact. Both the cue and outcome subtract the time
of B's anchor and depend on P. Even a significant result against a
simple rotation can reflect that shared arithmetic.

Keep the plan above. Also show the penultimate-gap competitor,
the innovation relative to projected A, and shifted A times before
phase selection. Check forecast invariance to truncating waveforms at
issue. For each issued but unresolved forecast, bound its hypothetical
contribution to MAE savings by plus or minus the absolute correction
(triangle inequality). A mechanical effect or unreliable attribution
precludes a biological conclusion. Only development audio, 2022 example
times and distributions, metadata and the published summaries were
available for this addition. The workbook has out-of-time-order rows
and some missing alternative estimates. Sort on arrival within recording,
never treat row order as an animal label.

### Array sampling lock

Development inspection used six October 28 minutes, including F01 and
[#74](https://github.com/DenisSergeevitch/whales2human/pull/74) material.
A provisional screen of strong pulses on phones 4–6 with corroboration
on 1 and 3 yielded 299 single-A candidates, before resolving returns.
The first guessed 18:05 file suffix returned 404. The public index
provided the correct one. A scratch file glob also picked up an
unrelated text file after those six. Rerunning on just the six numerical
names gave the same counts (40, 46, 105, 101, 3, 4). Neither is evidence
about the forecast.

[Schedule](midpoint/schedule.csv) frozen before fetching test sounds.
From [S08](../SOURCES.md#s08-hawaiian-array) use species 46 in the first
species field, six sensors in the array sheet and nominal one-minute files
fully within the detection interval. The survey workbook is
`metadata/DCLDE2020 DetectionData.xlsx`, SHA-256
`ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c`.
Skip 1705/269, just hours after development. No full eligible minutes
for 1706/43, 77, 172, 285 or 236 (three channels for 236).
Use the minute with midpoint nearest the listed UTC beam time if
within the encounter, else its middle. For ≥30 full files take also
+5 and −5 minutes, choosing nearest unused. Emphasize the three other
sightings with estimates above one animal. At 53 and 291 take offsets
0, +3, −3, +7, −7, +11, −11, +15, −15, +19. At 420 take 0 through
+9. At 121 (sighted, no size estimate) use the first six offsets of
the 53 list. Other dates include acoustic-only and solitary sightings.
The resulting test set contains 137 minutes, 55 field IDs and 31 day
groups. Pool July 31 with August 1 and September 18 with 19 in full
due to midnight crossings. Possible reuse by other analyses makes this a
test of the frozen rule on separate dates, with no claim of pristine data.

The last column is the public bucket's base64 content MD5. Compute
SHA-256 on receipt. No test audio will be inspected until the replay
is locked. A download is not a score.

### Measurement choices before development scores

- On S08, use the time of a local energy peak on phone 4. Estimate
  direction as relative delay per metre to phone 6. Require a consistent
  peak on 5. Corroborate across the longer aperture to 1 and 3, with
  competing-peak checks. Reserve phone 2 for an audit. The developmental
  screens above informed cutoffs. Only local windows and a previous noise
  block may affect a mark. Allow up to 38 ms to measure it.
- On the workbook use phase IPI in 1.5–4.5 ms. Require support within
  0.12 ms from cepstrum or autocorrelation for corroboration. The 2022
  screen gave 173 stable histories in systematic recordings and 54 in
  first clicks, **zero pairs**. The original detector may have used
  future information. This is a test on the released marks conditional on
  their availability. Do not use the rows to fill gaps in NOAA audio.
- For each anchor use the last four marks in its direction or IPI band,
  including the anchor. Require two corroborated marks, one in the
  last two, no rival in a wider band, a narrow spread and separated
  histories on both estimates. Reject near-constant lags (range ≤15 ms
  across four, or three displaced by one index). The first wider-band
  match determines follow-up. Require an inner-band match with
  corroboration for scoring. Count buffered returns separately. A
  duplicate target disqualifies all uses. No return is chosen on the basis
  of forecast error. Compare a local-only readout as a sensitivity.
- As an additional baseline fit fractional gap residuals on the development
  sample only, using ridge regression with fixed penalty on standardized
  predictors. Include B history, A's preceding pace and trend, both
  acoustic features, short-term activity and projected phase. Evaluate
  on the same reserved array cases before and after the fixed shift,
  and before and after using only the surprise relative to projected A.
  Report pre-cue and shifted-stream controls too. These secondary
  comparisons cannot rescue a failed fixed rule.

### Source and measurement lock

[signals.py](midpoint/signals.py) fixes the filter, pressure peaks and
delay thresholds. [predict.py](midpoint/predict.py) fixes assignment,
abstention, time and target. A metadata check caught a draft 44 m
aperture guard on a 44.82 m array. The 45 m guard leaves the full
delay search under 38 ms, inside the 50 ms budget (45 × 710 µs plus
2.4 ms, template and filter). No forecast score used. The development
screen's last four inside the narrow band with no wider rival in
between is equivalent to taking the last four in the wider band and
requiring all four inside. Use double precision for local power,
check both short slopes, and require corroboration in the same order.

The ±10 ms alternating B example above has a 10 ms lag range at a
one-cycle displacement and is removed by the repeated-path guard.
Use ±15 ms as well, retaining ±5 ms on A. The displaced range becomes
20 ms, so a purely mechanical advantage can still survive. Report both.

### Scoring lock for development

Run from the repository root, with the survey workbook and the six
[checksummed minutes](midpoint/dev.sha256) in `$D/S08` and the original
`$D/IPI_dataset.xlsx`. Use Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1,
soundfile 0.14.0 (libsndfile 1.2.2) and openpyxl 3.1.5.

```sh
python -I experiments/midpoint "$D" --audit --out "$D/results"
python -I experiments/midpoint "$D" --source array --reverse --out "$D/results"
```

Report the 48 nonwrapping shifts of entire A histories before applying
phase gates (±4 to ±27 multiples of √2/4 s). Compare each shift with
observations on shared dates. For the primary rotation use fractional
phase within file. Bootstrap 19,999 times with seed 482. Use exact day
sign flips through 16 dates, otherwise 99,999 draws with seed 483.
Secondary context regression uses penalty 10 and ordinary development
standardization with a free intercept. It requires at least 30 targets.
No tuning on transfer. The opposite cluster is a measurement sensitivity.
Its noise, coverage and pulse clock differ. It is the same encounter.

### Development result at 0f34e0e

Six minutes, one October date. Of 299 unique cue opportunities, 5 B
arrivals predated the cut and 3 fell in the buffer. Of 291 remaining,
63 only had local support, 2 were rivals, 39 were missing and 1 ran
off the file. On **186** corroborated targets, median 39.500731 ms,
adjusted 40.305260, 87 wins and 99 losses. Savings −0.804529 ms,
rotation tail .8150, missing bounds [−2.944038, +1.915568] ms. Loss
on both encounters. Repeating the last gap gave 32.834839 ms.
The blind-sensor subset lost 1.014949 ms on 83 returns. Reversing
the array left 19 stable histories without a pair. Twelve files' worth
of views still represent six minutes. 2022 systematic and first-click
screens again gave no pair. This is a development failure, with one
day insufficient to extrapolate.

A second implementation using direct convolution, integer sample
comparisons and a backward scan recovered all 299 paired histories,
statuses and follow-up locators. All 249 main or local-only savings
agreed to within 2e-11 ms. Separate XML parsing agreed on IPI counts.
It exposed a boundary issue. Subtracting two decimal IPIs in binary
can place exact ties just outside inclusive limits. Before test use
1e-9 ms tolerance on IPI comparisons and 1e-10 s on time comparisons
(including the 15 ms echo gate). Neither is remotely a sample. Preserve
literal arithmetic as a sensitivity. No change to the predictive rule.

### Development boundary replay and an additional physical check

At 341d649 the six array case tables together were byte-identical to
the earlier run. Systematic IPI histories increased from 173 to 198
and first-click histories from 54 to 58, with zero pairs in either
version. All three samples keep their earlier interpretation.

A forecast at a remote recorder has a geometry problem. After seeing
development errors, before measuring cross-array lag changes, add this
exploratory check following [W03](../discoveries/paired-starts.md),
[#57](https://github.com/DenisSergeevitch/whales2human/pull/57) and
[#68](https://github.com/DenisSergeevitch/whales2human/pull/68).
Even two **positive** lags from A's cue to B's next click impose a
necessary distance limit if B waited for A. For stationary receivers
P,Q a distance D apart with direct sound at speed c and lags 0 ≤ x < y
in seconds, test the ceiling D² / (2c(√y − √x)²) for B's distance to P.
Give a proof and challenge it on artificial geometry. This cannot locate
B or demonstrate a response.

Use scored cases with the blind sensor supporting B, A and the target.
Recheck timing at the full 500 kHz on two baselines (4 to 1, 6 to 3).
Require distinct correlation peaks at least .50 with a .06 margin
outside 64 µs, and consistency with the prior short slope within 35 µs/m.
Require the two baselines to agree on which cluster has the smaller
lag. Take the weaker limit translated to phone 4. For a sensitivity
budget assume straight paths at a common speed ≥1,400 m/s, array motion
≤10 m/s, simultaneous separation at most the nominal difference plus
1 m, and timestamp errors up to 0.25, 1 or 3 ms **per arrival**. Show
unbounded cases, counts below 500 m and 1 km and the smallest upper
bound. These are conditional scenarios, not measured error limits.
Do not use a sighting's group distance as a whale's actual position.
Keep every forecast and the original development loss.

### A third collection, before opening either transfer set

The IPI development screen produced zero pairs. On the towed array the
opposite cluster had no pair either. A different sensor can help separate
a bad rule from a bad view. Add an independent measurement of the
**same** fixed forecast on synchronized drifting buoys in northern
Norway, [S09](../SOURCES.md#s09-whalesonic). Preserve the original
test and criteria. Never pool collections to clear a support threshold.
This extension is exploratory with respect to the original plan.
Related public work includes F01 and
[#68](https://github.com/DenisSergeevitch/whales2human/pull/68).
I have seen summaries, instrument headers, chunk layout and dates, no
pressure values or midpoint results from these extracts.

Use [this manifest](midpoint/buoys.csv), chosen from the field notes
in recording_overview.xlsx (SHA-256 starts 813576277097ad24).
Use the multiple-whale 29 December deployment for development, 180–420 s.
Test 20 other files with reported sperm whales, from 120 through just
before 300 s. Include varying noise and other species, avoid planned
speaker sequences. Add 900–1080 s in six cases described as dense or
dedicated and four further windows in the long 11 January session.
Pool adjacent December 18 and 19 because one deployment continues
past midnight. Treat buoys as views and each window separately for
phase rotation. Do not let the four-hour session carry four hours'
weight. Record the checksums of decoded slices, preserving archive
digests for those with full recordings.

Use the half-metre tetrahedron on Rec-B, Tetra-Top as the clock.
Estimate a three-dimensional relative direction from three short delays
and check closure on remaining edges. Track compact, well-separated
directions, reject repeated lags and score the first compatible return.
Develop only the measurement on December 29. Keep the phase, history
length, periods, correction, time budget, loss and alternatives.
Recompute on Rec-C (Rec-A on December 1, C absent) as a sensitivity.
No calibration of the rotation between buoys assumed. Where possible
check two whole histories and the return independently across buoys,
look for reversed order and test decoy matches before interpreting
any across-buoy link. Such offline checks cannot select or rescue
primary forecasts. A summary mentioning sperm whales does not classify
each pulse. Echoes and different species remain possible.

### Closely related work and overlap check, before transfer

After freezing the schedules I found
[T-91, @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/91).
Our first plan 411fea2 and that public draft both ask about the middle
of an unfinished gap. T-91 uses 80–400 ms gaps inside S01 codas,
other-day neighbors and a different adjustment. This branch tests
longer, stable pulse trains on independent data, with spatial checks
and no S01 rows. It cannot reproduce T-91's coda estimate.
[#87, @vezmenov](https://github.com/DenisSergeevitch/whales2human/pull/87)
tests a close *preceding* pulse and also uses Norway. Review possible
date overlap. Do not count different analyses on the same recordings as
independent evidence.

Of the 137 held-out S08 files, 3 fall in F01's listed minutes, 12
in [#55's manifest](https://github.com/vezmenov/whales2human/blob/6e7df576060b9c85d7005d04c4c1879eb141e56a/experiments/pacific-arrival.sha256)
and 1 in [#74's](https://github.com/TeaOwl/whales2human/blob/a1d06e40f2a39c8cf19c13ecd3a4eed4363df299/experiments/array-pace.sha256).
The union is 15. Repeat the score after removing **all** 11 day groups
touching a date in those three lists (63 minutes remain), including
dates with no exact file in common. This is a sensitivity, not a
guarantee that the remaining audio is novel.

Before transfer, include a synthetic check of a real imposed shift,
the two independent clocks and the distance inequality. For a size
check after scoring, mechanically add zero, half, one and two full
corrections to observed gaps and rescore the same cases. This tests
sensitivity of the loss conditional on labels. It is neither an estimate
of detection probability nor independent evidence.

### Positive and negative implementation checks

Run `python -I experiments/midpoint . --checks`. The first check assumed
one directed opportunity in a two-way sequence. It also contains the
reverse orientation with no follow-up. Check the specified focal anchor
for the arithmetic and retain both directions in the real analysis.
A floating-point equality in a geometry check needed a tolerance.
No field extraction changed. With the second clock perturbed by ±15 ms
the forecast improves 60 to 56.5 ms, projected A 57.5 ms, lag 2 exact.
In synthetic six-channel data both imposed ±12 ms corrections are
recovered. The cone, prefix, coverage and earlier-return checks pass.
On the original 186 targets, adding half, one or two copies of the
correction after the fact yields −0.439394, −0.004125 and +1.127333 ms.
The real case table is byte-identical.

For an offline sensor check, use [Mine et al. v6.0](https://doi.org/10.5281/zenodo.24194869)
species annotations on another section of the same December 19 S09
recording, if alignment can be independently verified from waveforms.
Check coverage of sperm-whale and competing killer-whale boxes by
admitted marks and stable histories, against time-displaced boxes.
Set timing rules before comparing marks. No new timing scores, model
selection, adjustments to the detector, or additional independent dates.

### Precision of the range check, still before transfer

An independent synthetic audit of b264e6e found a division by zero
at exact interval contact represented as two floats one unit apart.
Example smaller lag 52.320 ms, larger 54.080 ms, ±0.25 ms picks.
Treat overlaps within 1e−12 s as unbounded and rationalize the root
difference. This changes no forecast. Keep both the original limit
and the following optional refinement for each case, with the same
error scenarios. It arose from geometry after the first development
limits were known. In distance units x, y for the lags and r, s for
the across-phone differences of A and B respectively, h=y−x>0.
The tighter candidate at the lower-lag receiver is

    x/2 + (√((D²−s²)y) + √((D²−r²)x))² / (2h²).

Give the derivation, numerical checks and both answers. A large upper
bound remains uninformative. No assumption of a straight tow for a
lower bound on range. With just two receivers, positive lags and
physically feasible across-phone differences always admit a causal
in-line construction. Seek an independent constraint instead of
interpreting consistency as proof of a response.

### Buoy measurement before development inspection

Use a centred 97-tap 3.5–19 kHz FIR at 100 kHz on each sensor. Detect
0.21 ms peaks on Top over ±8 ms and above 25 times the preceding
0.1 s median power. Allow 38 ms at edges. Use 1.41 ms normalized
cross-correlations around that peak, ±0.4 ms search, interpolated
delay, margin outside ±60 µs. Two disjoint sets of edges of a regular
0.5 m tetrahedron each give a direction without knowing its compass
orientation. Use T→A→B→C, all edges ≥.65 peak with ≥.08 margin.
Check using T→B, T→C, A→C, each ≥.50 with ≥.06 margin. They share
sensors. Center relative delays and multiply by √8 to obtain a vector
whose norm is slowness in µs/m. Require 610–750 on each reconstruction.
Normalize to unit length, require a chord difference ≤.06 for support.

Track unit directions within .105 of the anchor and .14 of one
another, with intervening competitors out to .18. A and B must be
separated by ≥.36, and by ≥.28 on the corroborating estimate with
consistent vector difference (positive dot product). Use the same
rules for stability, time, duplicates, scoring and controls. Report
every abstention. Correct the threshold rule only for demonstrated
measurement problems and log the original version before any change.

### A physical mismatch on December 29, before any buoy phase score

The attribute `recorders/Rec-B:array_side_length (m)` says 0.5.
On the preselected Rec-B development slice (decoded SHA-256
`a30cd3a00bb19a318e2056b24cdda2fe115057a897961ec894cb08fbbf5c6974`)
that measurement gives 2,523 peaks, 778 weak, 124 rival, 1,606 outside
the physical band, 14 local, two supported, zero stable histories,
**no forecast**. The 1,620 passing the first three correlations have
median apparent slowness 538.46 µs/m assuming 0.5 m. The other tree
gives 537.68 among its accepted matches. With the 17:27:49 sound-speed
profile at the depth nearest 19.1 m (1,469.781 m/s), the first median
implies an *effective* regular edge of 0.396 m. This discrepancy is
large relative to the 10 µs sample tick. It could be an inappropriate
geometric assumption. Waveform consistency alone cannot diagnose hardware.

Check archived speaker signals on a nonstudy date, January 12, 2024,
09:40:29 recording, independent of any animal timing. Use stations B
and C on emissions 1, 5, 9, 13, 16 in chronological order. Inspect
the reference drive first, then specify a matched-signal delay check
before accessing the received waveforms. Compare effective edge
0.40 m and 0.50 m at the local water speed. Scale the 610–750 band
by 0.4/0.5 only if the controlled measurements favor 0.40 m in both
stations. Keep the nominal interpretation as a diagnostic. No change
to any relative direction or forecast threshold.

The new vector implementation reproduced the original S08 development
case table byte for byte, all IPI counts and the artificial checks.

### Calibration decision

Use [S09](../SOURCES.md#s09-whalesonic) file
`2024-01-12--09-40-29--01-18-54.hdf5`, archive SHA-256
`a454c91ec2011d9cf42cca7bec2c8620e5e3f9419d43310d5c843bd97d3cd170`.
The source drive includes broadband sections in seconds 1–4 and
6–9. The latter have higher amplitude. Use eight 100 ms blocks
starting at +6.1 s. Match the drive on each hydrophone after filtering
at 3.5–19 kHz. Use the unique strongest absolute normalized correlation
within ±15 ms of the expected arrival based on the recorded range
at +6 s divided by 1,470 m/s. Require ≥.08 peak, margin ≥.02 outside
±60 µs and all four channels in a block. Compare with the same blocks
of drive one second later. Use the median of each channel delay
relative to Top, requiring ≥4 blocks. For a regular tetrahedron the
effective edge is √2 times the Euclidean norm of centered delays
in seconds times sound speed. Also show 1,440 and 1,510 m/s.

Use the 0.40 m scale if at least three of five emissions per station
are usable and both medians are closer to 0.40 than 0.50 m at each
speed, without a qualifying decoy emission. Otherwise keep the nominal
failure and label any rescaling exploratory. A receiver-only comparison
using separate band-limited cross-correlation will check whether drive
filtering or a common speaker delay explains the result. Assess all
five transmissions, including failures. These archived human-generated
signals enter no animal forecast.

### Can one actually issue the forecast?

Keep the original conditional estimand. At the end of the 50 ms
measurement budget, marks through 0.75P are knowable. A pulse in
the last 38 ms of the buffer may not be. In addition, on pressure
recordings freeze eligibility strictly at 0.75P and try to issue at
0.75P + 50 ms (exclude a file ending before then). Count every first
return in the buffer as too late for a useful forecast, including
those without corroboration. Replay the MAE including the buffer
when its first return otherwise passes the same support and uniqueness
rules. Report any completed-file shortfalls. This does not turn a
late prediction into a usable one. This timing audit was added after
seeing three development buffer cases and before transfer.

On development 294 forecasts were determinable at the phase cutoff,
all had data through attempted issue and 3 were already too late.
Including two corroborated late targets leaves a 0.750132 ms loss
on 188 targets. The conditional table still matches byte for byte.

### Frozen S08 and Dominica transfer

The implementation at 30dbe5a, with the [137 test digests](midpoint/test.sha256)
in this commit, is frozen for S08 and the 2023 IPI sample. The 143
minute files passed the expected byte and public MD5 checks, have 143
distinct SHA-256 digests, and the original six match the development
manifest. Two timed-out transfers succeeded on retry. The reserved
24,765,247,889 bytes have not been decoded here. No threshold changes.
Execute once from this revision and retain the reports, all outcomes
and failed transfers. Independent replay and numerical verification
are allowed. The S09 instrument check continues separately.

```sh
python -I experiments/midpoint "$D" --test --audit --reach --out "$D/final"
python -I experiments/midpoint "$D" --source array --reverse --test --audit --out "$D/final"
python -I experiments/midpoint "$D" --source ipi --literal --test --out "$D/literal"
```

### A workbook parsing failure at 7f8e1fd

The literal 2023 replay stopped in `max` while loading all recordings,
before reporting a single 2023 score. Four finite numeric arrival
times in sheet F&U, cells E25688, E26199, E26766 and E27215, are
stored as decimal strings. All four concern first-click controls.
Cast arrival times to float on input and require finite values.
Preserve all rows and keep missing corroborating estimates missing.
Leave the original combined process to finish the unchanged array run.
Run both workbook modes separately and compare development tables.

### IPI result and first calibration check

The narrow input correction at 7f28a3b reproduced the 2022 tables.
On 24 held-out systematic dates (52,822 rows) there were 1,518 stable
histories, two eligible pairs, neither with a scoreable return. Only
the targeted control produced scores (two overlapping opportunities
in CETI23-337 on July 26). Both improved, 22.625000 to 13.036979 ms
on average, but repeating the last gap did better at 10.489583 ms.
The preceding-gap placebo also gained exactly 9.588021 ms. Literal
comparisons retained no scored control case. A separate XML reader
matched all 227 test recording keys, the four text times, both main
opportunities and the four control statuses. Treat this as a warning
about source assignment and missing coverage.

At ef72c32, at 1,470 m/s the effective edges were 0.39575 m on B
and 0.39541 m on C. Only **2/5** B emissions qualified, versus 4/5
on C. No displaced drive qualified. The 3/5 rule **failed**. The
nominal 0.50 m version stays primary for S09. Report the 0.40 m
version as exploratory even if subsequently supported by calibration.
A receiver-only estimate was near 0.21 m on both views of the most
distant transmission. Keep that failure too.

Test the measurement explanation on the remaining two January 12 grid
deployments at 07:45:06 and 11:16:58 (files ending 01-33-37 and
01-20-09). Use all first 16 transmissions of each 4×4 grid, excluding
the final off-grid signal. Same code, speed checks, coverage proportion
(≥10/16 on each station in each deployment), decoy and interpretation.
Report every block count and the median for each deployment and station.
One date and two instruments do not establish a fleet-wide hardware
specification. The additional check cannot qualify the original gate.
Only published instrument headers and reference descriptions have
been examined on these two deployments.

A channel check before transfer found no Tetra-Top on Rec-B on
December 3. Record the missing 180 s with zero opportunity for
assessment. Keep the planned Rec-C sensitivity. Never substitute
another station or add a recording in its place.

### Reserved S08 and December 29 development

S08 at 7f8e1fd completed both pressure analyses. The combined process
then hit the documented four workbook strings. The 137 minutes yielded
17 scores (7 wins, 10 losses) in just 121, 23.027765 to 24.773976 ms,
last 11.167059. Missing bounds [−4.668663, +3.220585]. No pair on the
reverse array. An independent implementation matched every held-out
status and pick, and obtained 58/120 at least as good by exact rotation.
Removing the 00:05 file reverses the sign on the seven remaining cases.
This is a loss on the observed labels, below the support criterion.

S09 at 2843abc, development on December 29 only. Nominal B and C
had zero pairs. At 0.40 m on B, 131 targets, 41.665954 to 43.140160 ms
(−1.474206), 64 wins and 67 losses. At C five targets, 36.006000 to
32.703100 ms (+3.302900). No pooling these views. Keep both versions,
no further detector tuning.

### Human marks, after verifying time and before checking coverage

For Mine et al. v6.0 the clip header and all CSV configurations give
100 kHz. I first tried unfiltered 0.1 s waveforms. Strong low frequencies
gave inconsistent alignments. With a 65-tap 3.5–19 kHz FIR, seven
one-second segments at 1, 10, 53, 81, 150, 210 and 263 s independently
recovered [#87's](https://github.com/DenisSergeevitch/whales2human/pull/87)
offset 1325.14030 s into the 21:55:13 recording (correlations .884–.998).
The indicated file time alone would be misleading.

Use S09 Rec-B seconds 1310–1610 for detector coverage only. In each
annotation task count marks inside the union of labeled intervals for
each species, every box touched, duplicates and simultaneous labels.
Use the longest annotated region for task 1, both shorter regions
separately in task 2. Check unexpanded boxes and ±2 and ±5 ms. Show
the effect of 99 circular shifts in increments of 1% within each
annotated region. Compare local marks, corroborated marks and stable
endpoints at both scales. Keep the two annotation tasks separate.
Neither the starts nor ends of annotation boxes identify an individual.

### Two-buoy timing audit, before matching the two views

After the primary forecasts, for each scored buoy case look up the
same two **four-mark histories** independently among stable histories
on the companion station. Bound each lag by the [window limit](midpoint/limits.txt)
in milliseconds, the ceiling of (maximum logged station separation
over all whole seconds + 20 m) / (1,400 − 10) m/s, converted to ms.
That engineering allowance is an assumption. Do not publish positions.
Allow a linear trend of at most 15 ms/s and residuals ≤2 ms. Require
unique matches for both histories and separation on the companion
station as well. Match the first subsequent wider-cone B, using the
same inner and support criteria. Require its arrival within 5 ms
of the extrapolated travel delay. Reject reusing a pulse in opposite
roles within a case. Count all losses of coverage.

For mapped events compare the sign of the time from A to B's next
mark. Flag a reversal beyond 10 ms. Also report whether the cue
remains in the middle half or changes side of the midpoint. Compare
with 48 shifts of the full primary clock by ±k√2/2 seconds for
k = 4,…,27 before matching. A second view cannot validate an
identity. Inspect correlation of the two anchors and target (1.41 ms
waveforms, ±0.8 ms search, absolute normalized peak ≥.60 with ≥.08
margin outside ±60 µs) to assess allocation errors. Allow an
independent check on another buoy if a consequential reversal
appears. All searches are retrospective and retain the primary results.

### Measurement checks and a listener-side constraint

At e11662f all four new calibration medians (two deployments × two
stations) lie between 0.386 and 0.395 m at 1,470 m/s. Usable 11/16
and 12/16 on the first grid, 8/16 and 11/16 on the last. One again
misses coverage. No displaced drive block qualified. Near-horizontal
incidence can leave the vertical dimension unidentified. A .40 m base
with longer slant edges also fits such arrivals.

At e19e202 the labeled segment gave 1 corroborated peak at 0.50 m,
zero in sperm-whale boxes ±2 ms. At 0.40 m, 446 of 2,581 corroborated
peaks touched 440/527 sperm-whale boxes (mean 45.56 peaks shifted).
Of 11 stable endpoints, five touched. In task 2, 42/60 corroborated
peaks also touched killer-whale clicks, 12/60 touched sperm-whale
clicks and two touched both. There were no stable endpoints there.
This rules out species certainty from simple corroboration.

The b09ab1f development alignment linked only 1 of 131 at 0.40 m.
Its phase changed from .332 to .160 but none of its three cross-buoy
waveform checks passed. No conclusion from that alignment.

After these outcomes and before checking listener-side phase bounds,
test an **exploratory physical consequence**. For the blind-subset
S08 targets with verified cross-baseline lags, additionally remeasure
B's anchor exactly as A. Require agreement on which cluster has
the larger cue delay from B's anchor. Take the smaller of the two
pairwise maximum delays. Use the previous P on phone 4. Show whether
the correction implied by an early recorded pulse could still have
been early at B's moving position. Compute a lower limit on the
received fraction at both signs and check .50 and .75 crossings at
the original three error budgets, with B speed bounded at 15 m/s.
As a sensitivity require all eight history marks corroborated too.
On linked buoy cases use the two stations themselves and require
waveform agreement for any strong physical interpretation. Direct
paths, time picks and the source assignments remain conditional.
Do not change the forecast or its comparison.

### Prior-window sensitivity in Norway

Count prior overlap conservatively even when a planned station was
missing. [#29](https://github.com/vezmenov/whales2human/blob/80aec37e734d266daeb26adda4a55fc0d0059f2c/experiments/array-pace.sha256)
shares the first 60 s of five test windows (Dec 1, 7, 24,
Jan 1 at 17:01 and Jan 11). [#87](https://github.com/vezmenov/whales2human/blob/f26a6b35b6eaf40451f9f577aa2dbabfc8d9676c/experiments/close-lead-plan.md)
planned the same overlap with Nov 30, Dec 3, Dec 11 at 22:17,
Dec 14, Dec 15 at 23:43, Dec 28, Jan 1 at 19:25 and Jan 8.
Its Dec 3 and 14 comparisons lacked B Top and D respectively.
Our B Top is missing on Dec 3 too. Recompute the gain dropping the
entire 180 s in all those windows, without dropping other windows
on a shared date. Also give a stricter sensitivity dropping whole
days shared with either, the Dec 18–19 group (including the label
audit and [#70](https://github.com/DenisSergeevitch/whales2human/pull/70))
and the Jan 2 example date in F01. That leaves only Dec 22 and Jan 4.
[PR 68](https://github.com/DenisSergeevitch/whales2human/pull/68)
begins at 480 s on the development deployment, after our 180–420 s.
Unspecified F01 windows could still overlap any of these observations.

### Negative contexts and timing checks before Norway transfer

The Dec 19 annotation task could not check stable endpoints in its
two killer-whale-marked intervals. On six other days use the
[fixed context windows](midpoint/check-windows.csv), 120 to 300 s
on Rec-B each. Four reports of killer-whale clicks with no sperm whale
mentioned, and two quiet or mechanical-noise reports. Count detected
and corroborated marks, stable endpoints and otherwise scoreable
pairs with the identical detector. Do not pool these windows with the
forecast sample. These field notes cannot establish true species
absence or a false positive rate. No replacement if Rec-B is incomplete.

Retain all pressure scores in the given schedules. Examine how the
answer changes when one date or the largest contributor is removed.
An additional synthetic check exercises the extreme movement and timing
bounds. It changes no forecast. The input correction for four IPI cells
has no effect on either pressure detector.

### Frozen Norway replay

At f741088 the scoring, cross-station audit and development choices
are fixed. The [test hashes](midpoint/buoys-test.sha256) in this commit
cover 59 distinct decoded windows (16,992,000,000 bytes). No selected
test waveforms or outcomes inspected yet. These were obtained by HTTP
range requests. HDF5 verified chunk checksums. Archive digests are
publisher-supplied, not full-file hashes independently recomputed here.
The annotation and instrument checks above used separate windows.
The same study date for validation is explicitly noted. For each of
the two apertures, run the following with and without `--effective`.

```sh
python -I experiments/midpoint "$D" --source buoy --test --audit --out "$D/final"
python -I experiments/midpoint "$D" --source buoy --second --test --audit --out "$D/final"
python -I experiments/midpoint "$D" --paired --test --out "$D/final"
```

No change to the 0.5 ms criterion, five-date requirement, missing-case
bounds, whole-clock shifts or interpretation. Keep every held-out
window spent after the scoring.

### Norway transfer at 57b3b19

Neither nominal station yielded a pair. Exploratory 0.40 m on Rec-B
yielded 424 of 524 conditionally followed, 31.710553 to 34.175340 ms.
Only three of six score-bearing days had ≥10. Repeat last 27.012484,
context 26.888878, context plus original shift 30.022300, context plus
innovation 26.209124. On the companion views, 563 scores, 48.797748
to 48.431349, only three days with ≥10 and 455 scores from January 11.
The date-weighted gain .366399 becomes −1.129128 pooled. These are
different samples from the same deployments.

A small exploratory clue merits a check. On Rec-B the predeclared
context comparison improved by 0.680 ms using only the unexpected
component of A. S08's 17 observations improved .054 ms. These outcomes
are already known. Recompute by date and with file rotations of that
component, test adding it to median, last and blend on the same rows
and to the **preceding** B change. Check exact duplication of pulse
uses and nonoverlapping packets, removing sparse days together,
dominant-day and missingness effects. A single favorable secondary
number cannot rescue the original rule. Any follow-up measurement
on the same dates remains exploratory.

The planned negative context on December 4 has no Rec-B Top. Keep
this as an unavailable window. Five extracts have all four channels.

### Order reversals require an adversarial check

After 57b3b19, before inspecting Rec-A and Rec-D waveforms. The two
0.40 m views of 424 Rec-B scores permit 31 paired timing assignments
versus none under the 48 joint time shifts. Nine reverse order by over
10 ms, all on January 11. None of the 31 passed all three waveform
checks. A timing path may be an echo, different source, or a one-beat
slip. No claim about direct arrivals. The five available negative
contexts produced stable endpoints (18 at 0.40 m, all on the three
killer-whale days) but zero eligible pairs on either scale.

Test every joined window on [the other stations](midpoint/witness.csv),
including development and all positive orders. These are new views
of selected examples, never new encounters. Reapply the four-mark
history and companion return match unchanged, with a travel limit
for each station pair. Also look for witnesses of either train on
its own. Require an independently matched target when checking a
B train. Preserve negative results. Do not infer that the recorded
pulse must have been the direct path.

An adversarial alternative search at Rec-C will ignore direction.
Use every 3.5–19 kHz Top power maximum within ±4 ms above eight times
the prior median (more permissive than ±8 ms, 25 times). Enumerate
all complete 4-pulse A and 5-pulse B assignments bounded by travel,
affine delay drift ≤15 ms/s and residual ≤2 ms, then stress with
30 ms/s and 5 ms. Count alternative assignments with a nonnegative
gap even if the alternative is weaker. Include the original picks in
the candidate list. Check whether another matched sequence could
change the order, as well as adjacent-pulse substitutions. Report
clustered repetitions and unresolved events. Another analyst received
all 424 shuffled references without companion matches or lag signs,
for a separate timing check using their own rules.

### One triangle, many possible paths

The [station challenge](midpoint/witness.py) at 4d20bc1 links both
histories and the first return on one more station in **1/31** cases.
At Rec-A, 7 cue and 7 target matches in 29 available, one joint.
At Rec-D, 4 cues, 3 targets and no joint matches in 31. Neither
additional station had a joint match in development. Seven of nine
reversals have a nonnegative alternative on direction-free tight
peaks. **All nine** do under the wider search. The surviving tight
cases have Rec-B anchor ticks 8053015 at 6300 s and 4558720 at 13500 s
on 11 January. These include the largest reversal observed.

A second Codex analyst independently locked a [different test](midpoint/blind-plan.md)
(SHA-256 fa71bc0a27aee9ab1d82fd1d138145886b160f25519fea75f43ad2cb9e8f9e49)
on shuffled primary histories and travel limits, without the other
station's assignments. 183/421 in-bounds cases have strong A4 and B5
tracks vs 1/2,343 displaced. **None** resolved all rivals at 1 ms.
Three of my nine had strong tracks with only negative lags even after
including that method's broader routes. Two others admitted both signs,
four had only weaker joint support. These are the same pressures.

Focus on the only three-station assignment (shuffled row 78, anchor
8053015). Its local B return minus A cue is +105.43 ms on Rec-B,
−584.86 ms on Rec-C, −71.14 ms on Rec-A. The independent analysis
permits −603.02 to −564.90 ms on Rec-C. Rec-D already failed the
original search. None passed all primary waveform criteria. This is
a selected, **exploratory** challenge. Reconstruct the trajectory
constraints on all nine pulses, no changes to any score.

- Derive necessary margins for this order reversal with moving
  receivers, 3 ms pick errors, and a possible flat-surface reflection
  at depths up to 25 m. Show the cue detour needed for waiting and
  minimum separation of the two emission positions. Stress larger
  errors. Test on synthetic examples and require no coordinates
  for the inequality.
- Check independent spatial consistency of the two arriving directions
  at each station against three-station travel times. Use uniform
  1470 m/s and 1440, 1510 sensitivities. Construct free-range
  three-dimensional solutions below the surface without exporting
  any positions. Report sensitivity to direction estimates and possible
  slant edges. Compare predicted delays to Rec-D peaks **after**
  locking the possible delays. Use the blind reconstruction's tests
  and clock displacements on these other stations, without tuning
  its cutoffs. A compatible solution is not a measured location.
  If the three stations disagree or ambiguities survive, keep them.
- Check for one-beat mistakes using continuity outside the original
  packets. Compare both signs under the more permissive peak search.
  Established paths are necessary for an empirical exclusion.
  The bottom instruments were 4.5–12.8 km from Rec-B for the two
  January dates, so use the nearer remaining buoys first.

The blind method, its rerun and these tests are diagnostics of links,
never additional independent observations or a substitute acceptance rule.

### One fixed exposure extension

A score based on a single pulse can move the Norwegian mean as much
as an entire day of dense activity. The original results are final.
Before acquiring further audio, fix [72 more Rec-B windows](midpoint/extension.csv)
to test sensitivity to **equal recording duration** per day group.
This is the only such extension. Do not keep adding data up to a
threshold. Keep its results separate, even if signs disagree.

Use four 180 s windows per group. Select files from the field notes
with sperm-whale reports, including low density, noise and competing
species. Where two files were selected split 2+2, otherwise use 4.
Use the nearest available 30 s grid start to center each in its
equal fraction of file time. Require ≥300 s from file start and
≥20 s from end, no earlier window or annotation-check overlap, no
other chosen segment, no overlap with any archived emission padded
60 s on both sides. Use every group with Rec-B coverage from the
first forecast, omit 3 December (no Top), and include 10 and 21
December and 5 January. The 10 December negative soundscape already
used a different file. Only the last two are new dates here. Keep
cross-midnight files with their start dates (15+16, 18+19, 24+25
December). A different hour is **not** an independent encounter.
Some follow directly after original windows. Report forecasts on
previously unscored files and on the two new dates separately.

Keep both 0.50 m and exploratory 0.40 m screens, eligibility,
forecast, date weights, group criterion, alternatives, decoys and
training unchanged. No search for another favorable coefficient.
Rerun the fixed innovation diagnostic including the past-gap placebo.
Keep the exposed 29 December development data out of transfer.
Whether gain, loss or zero opportunities, finish after this schedule.

### Fourth-station predictions before a second search there

Case 78. Using seconds 6300–6479 relative tracks on 11 January
(S09), Rec-B/A/C arrival times and a plane perpendicular to each
station's Top axis as horizontal, I get a nearly consistent submerged
geometry. No location or animal identity implied. At 1470 m/s the
minimum worst elevation differences in a range scan are 0.25–2.03°
on the nine marks under the regular model. The end-of-train angle
between the sources measured separately at Rec-B, A and C is
110.19°, 93.14°, 114.46°. A two-range fit can reproduce these to
about 0.71°. The measured sound profile in this deployment spans
1467.72–1472.07 m/s over about 2–187 m. The slant-edge alternative
and 1440 or 1510 m/s give different predictions.

The fourth station failed the strict joint history search. Before
any further Rec-D waveform inspection, fix predictions relative
to Rec-B. At 1470 m/s the near-upright solutions predict ~+318 ms
for all four A pulses and −187 to −200 ms for the five B pulses.
The angle fit without an upright assumption predicts +311 and
−203 ms at the endpoints. Test reference lags **+318 ms and
−195 ms, ±20 ms per pulse** on unchanged independent waveform
routes. Also report whether all pulses fit the much less selective
envelope +180 to +355 and −340 to −115 ms from the free-depth
scans with additional rounding. This is a diagnostic on known
negatives of a different detector. Require a strong A4 and B5
route to call the prediction met, report any broad routes outside
and any changed B4 assignment. Check both signs without using the
prediction to pick a route. Include the same six time controls
and report all available directions. Use Rec-A and C as consistency
checks. No trial in this follow-up can rescue an ambiguous link.

### Stress on the selected packet, without changing the match

The prediction at 5f5d2d6 missed. On Rec-D the A train had 20 broad
routes (5 strong). All four times on all routes fell inside the
narrow predicted band (317.99 to 330.96 ms total span), versus no
complete A on any of the six shifted searches. No B4 or B5 route
passed the independent direction screen. No strong joint match on a
shift. At Rec-A the broad lag range −92.77 to +5.07 ms includes both
orders. At Rec-C the strong B5 routes have no strong B4 fit.
The independent geometry reconstruction agreed on the large delay
envelopes, including the far limit. Keep these as conditional checks.

For the promised slip diagnostic, the windows have already been
processed. Before inspecting individual neighboring pulses, take
at most the eight seconds immediately preceding each packet and
eight seconds after it on Rec-B. Use every mark within .105 of its
A or B endpoint direction with corroboration. No requirement to be
regular. Do not use the middle of the packet itself. On Rec-C use
both the tight local direction within .105 of its matched endpoint
and the direction-free peak list from 4d20bc1. Extrapolate the delay
line from each possible set of four or five marks in the wide search.
Count exterior pulses with a peak within ±5 ms, and ±15 ms. Compare
the original assignment with the best nonnegative order and the
best unrestricted. The comparison favors the many rivals, which is
intentional. Report counts before and after. A change in direction or
speed may break the extension. Compare the observed slope's support
with shifting it one train period in either direction. Repeat on all
nine reversals. No new data, no promotion of a rejected path.

### Let delays drift nonlinearly

The independent replay from the shuffled test-case locators on the
clean environment is byte-identical to the analyst's 2,968-row CSV
(SHA-256 2230280fbb1f6075234c82b3f8dbd8668e25759e3354aa7d8f7bac9d57fd3b88).
On row 78, b33cba5 extrapolated both delay lines to 48/48 surrounding
primary marks within 5 ms of direction-free peaks. The best straight
line pair with nonnegative order got 36/48. Some other reversals
admit better fits under the rival. This is a weak test of a curved
path. It is not evidence of unique arrivals.

Replace the lines by arbitrary order-preserving paths through the
same direction-free peaks on the second buoy. For adjacent matched
reference times distance p apart, allow companion separation
[(p−2ε)/q−2ε, (p+2ε)q+2ε], where q=(c+u)(c+v)/[(c−u)(c−v)],
c=1400, u=10, v=15 m/s and ε=0.25, 1, 3 ms. Allow each interval its
own extreme speed and endpoint errors. Keep the original travel
limit plus 2ε. Require all four and five core marks, allow missing
exterior marks, and maximize the number matched on each side of
the core as a function of the two final core arrival times. Give
both signs every benefit, including reusing a peak across tracks
and ties for the nonnegative sign. Run on all 31 links, preserving
the original sign and using only interior windows for comparisons
with the six shifts of the blind check. The candidate list can omit
a true arrival. Thus even a gap in maximum coverage would only be a
conditional constraint. Brute-force small assignments independently.

### Require one time per arrival and no reuse

At 3d1341d, on row 78 the optimal nonlinear negative/nonnegative
exterior counts were 48/45, 48/46 and 48/48 for ε=0.25, 1, 3 ms.
At 3 ms all nine reversals now admit full coverage in both orders
under the **relaxed** test. It permits a different pick error when
the same pulse is an end versus a start and allows sharing a peak
between roles. The 3 ms shifts admit complete matches 32/169 times
on 31 targets, so a timing-only fit need not identify the signals.

Check these relaxations on every reversal. Solve for a complete
chain for each sign with all exterior pulses, a single time within
each pick interval at each station and no shared peaks. Preserve
the same ratio q and travel limit with continuous times in seconds.
For every adjacent pair require increasing times with companion
gap in [primary gap / q, primary gap × q]. Allow nonnegative order
including ties at the true time, require at least one 10 µs tick
for reversal. Save discrete assignments and actual feasible times
for inspection, recheck every constraint independently. Re-run
with each core packet fixed to the original companion marks for
comparison. Keep 0.25, 1 and 3 ms and report solver failures. These
conditions are necessary for direct paths given the speed limits
(up to tick resolution). They omit the angular, waveform, acceleration
and three-dimensional consistency tests. A feasible assignment need
not come from any physically realizable trajectory.

### Geometry of the rival clock

The joint solve at b75b751 retained the original nine packets at all
three error budgets. It also admitted nonnegative complete chronologies
in 4, 5 and 9 cases respectively. The selected 3 ms solution for row
78 uses Rec-C ticks 8073324 and 8075324. Its first tick is 240.23 ms
**before** the Rec-B cue. Every broad Rec-D waveform route places
that cue ≥317.99 ms after Rec-B. These imply a difference exceeding
the 424 ms Rec-C to D allowance, even with pick error. A clock
solution alone need not describe a sound path.

For this one case, give each Rec-C core pulse the benefit of every
broad assignment at the extra stations. At Rec-A include the original
and all independent A4 and B5 routes. At Rec-D only A4 has support.
Expand each collection to its full timing interval, independently at
each pulse. Check compatibility with the fixed Rec-C to A and Rec-C
to D limits at ±0.25, 1 and 3 ms. Count feasible full histories of
either sign in the sense of existence, without claiming that all marks
in an interval were observed. This is conditional on the other trains
being real and correctly associated. Keep it separate from the
independent, unconditioned searches. No new forecast or fresh test.

### Checks on geometry and the price of an exception

At 9b1559b both extra stations' broad intervals preserve the original
match but exclude a complete nonnegative assignment at Rec-C under
all three timing budgets. An independent dynamic program relaxing
the pick consistency finds an upper bound of 47/48 for the rival at
3 ms. One loss may matter. Check exact feasibility after deleting
each one exterior mark, then if needed two. Keep all nine core marks.
Repeat the full calculation without either extra station individually.
Also try the denser independent Top peak list (1.2 ms spacing,
three times block median RMS, no waveform gate) as a deliberately
different candidate set. Show if timing alone now admits both signs.
Do not keep changing peak lists after this check.

For the geometry scan, seconds use nominal depths from track/depth,
not a fixed tide reference. The independent reconstruction used
track/z relative to the start. A conservative 126 ms lower bound on
the hypothetical D cue delay with 6 m uncertainty failed at nominal
depths (125.996 ms). Compute guaranteed bounds on a 0.1 ms grid,
and include the position budgets where the order becomes inconclusive.
The predicted Rec-D sequence remains incomplete.

### Fixed exposure and the limit of the failure

The exposure test at a74dedb yielded no pair at nominal scale. At
0.40 m, 445 scored, 44.243548 to 44.539274 ms (last 33.389969).
Four days cleared ten. Neither new day supplied a score. The context
innovation comparison went from +0.679753 in the first sample to
−1.265932 here. This sample adds time on shared dates, not independent
replication. The two frozen samples will stay separate. No further
windows, no tuning and no selection on this test.

The station check dropped each extra station in turn, tried all 48
single omissions, all 1,128 double omissions of surrounding marks,
and the dense alternative peak list. With the other station evidence
a nonnegative timing fit became possible only with two omissions,
in two pairs on the original peak list. No implication that either
removed mark was indeed a wrong assignment.

A remaining mathematical question uses **only** the errors already
measured. Is the loss just the arbitrary size of the correction?
Use concavity of mean absolute-error savings versus a common
nonnegative multiplier. Bound every size with supporting lines at
0 and the original guess. Include the opposite sign where its
predeclared result permits. Report an inconclusive bound where
appropriate. Do not fit or recommend a new multiplier. Compare the
same original forecast to repeating the latest gap under the most
favorable possible errors for all unresolved cases (keep dates
without a score if they had a forecast). Keep the bounds separate
from sampling uncertainty. This is a post-score diagnostic.

### A useful finite-sample limit

Using the fixed locators (integer clicks, equal day weights), the
benefit slope at zero in units of the original correction is
−1.746212 ms on S08 and −1.914365 on Rec-B. Any positive multiple
loses to the median there. On the companion and extension samples
the slopes start positive. Two supporting lines already cap every
gain at 0.489616 and 0.264626 ms respectively. The original shift
cannot beat repeating the latest gap in **any** of the three Norway
comparisons even granting every unresolved forecast the full
difference between the predictions. These are finite-sample
inequalities conditional on the measured marks, not population
bounds. The 0.489616 cap being close to 0.5 is not evidence about
the population threshold.

As a stronger partial-identification check, ask if both conclusions
hold jointly for arbitrary fixed multipliers, including the reverse,
when unresolved cases have arbitrary missing values. Use the same
two supporting lines, the triangle inequality, and an asymptotic
absolute-value bound; no coefficient fits. Check the algebra by a
separate reconstruction. Report any inconclusive case explicitly.

### Tighten uncertainty without fitting a new rule

At 7b0b3fc plus the three supporting lines the Rec-B upper bound vs
latest, for any nonnegative scale even with arbitrary returns for
all unresolved forecasts, is −0.087891 ms. The companion and
extension positive-side bounds are inconclusive (+9.888411 and
+3.986787), as is the reverse sign on Rec-B (+3.166701).
Compute the **exact worst-case envelope** across slope and missing
returns by a piecewise-linear sweep. The slope can decrease only
at scored error kinks; missing-case absolute values only turn upward.
Check with exact rational arithmetic and an independent calculation.
Do not report a fitted coefficient or select a new rule. A nonnegative
bound indicates a limitation of the evidence. No top-up sampling.

The independent solver reproduced the conditional full-coverage
result for the three-station packet and one of the two marked
counterexamples. Also report the **latest possible** Rec-C arrival
difference under both extra station envelopes for full coverage and
allowing one omission, to quantify the margin and distinguish an
almost simultaneous pair from a substantial reversal.

### How fragile is the bound?

The exact sweep at b560721 caps savings vs the last gap at −0.087891,
−6.216583 and −3.757398 ms on Rec-B, the companion and the extra
Rec-B time. The reverse direction does admit +0.328124 on Rec-B under
favorable completions. With enough unresolved calls even the tail on
S08 has positive slope. An independent calculation reproduced these
limits. No estimate here corrects wrong source assignments.

As a final stress test of this *same* inequality, tabulate it leaving
out each day and with equal weight per decision. At the original
correction only, count how few scored targets, given arbitrary
replacement times, could overturn the result with the unresolved
cases already maximally favorable. Keep histories and opportunities
fixed. Check the mechanical readiness rule too. At issue we cannot
guarantee that a very recent arrival in the 50 ms processing buffer
is known yet. Count **every** opportunity known at the preceding
cutoff with recording through issue, giving every such late case
the benefit of the doubt as unresolved. Keep the offline result
separate. These post-score checks probe the sensitivity of the
negative result. They are not new predictions or independent tests.

### A different check on the two-omission rival

The fixed rule still loses to repeating the last gap after any single
day is left out, even giving unresolved returns the most favorable
times in Norway. The all-magnitudes claim is more fragile. On the
main station it can break after dropping a date or counting late
forecasts. A single misassigned return in a sparse day could suffice
at the fixed correction if all unresolved cases favor it. The other
two samples would need at least two changes. The released residuals
and artificial enumerations reproduce the arithmetic.

The two omissions on packet 78 permit a positive timing assignment
on Rec-C. Does that make a causal reply possible? This is exploratory.
We know all outcomes, local angles and alternative assignments. Use
the large angle between the paths **at Rec-B alone**, and a lower
range bound from Rec-A's time for the target alone. Test the original
match and the entire envelope of independent broad routes. Do not
use Rec-C, Rec-D, the Rec-A cue, or continuity of the 48 surrounding
pulses for this check. Keep 3 ms pick error, speeds 10 and 15 m/s,
sound speeds 1440–1510 m/s and the existing position budgets. Report
the minimum required angle and largest tolerable delay, not a fitted
cutoff. Consider direct propagation and excess paths up to 50 m.
Angles must be between source directions in a common frame. Unknown
rotation, an incorrect regular array model or a reflection can change
their interpretation.

Also try with only the four preceding target-train pulses on Rec-A,
the Rec-B anchor and the cue. Can we bound the earliest feasible
response without using the assigned return to set this limit? Use
all independent B4 routes, plus the paired original, and report how
the limit changes under orientation, timing and path uncertainty.
The assignments are retrospective even if the inequality only uses
earlier events. Preserve the two-omission time fit and the failed
joint waveform tests whatever happens. No new data, forecast, search
for clicks or change in the interpretation of the ambiguous identities.

### Check the angular result away from the chosen example

At c925d63 the two-station replay truncated both waveforms at issue.
B4 gave the original and all 25 alternative routes even before opening
the tails. The lower bound using only history was 182.65 ms for direct
paths, 127.95 ms allowing 50 m excess at either pulse. The observed
105.43 ms is shorter. Those numbers depend on the actual bearing being
close to 110.72°. With excess paths, a true angle of 100° no longer
suffices. The separate B5 rule needs 87.23° and allows at least
59.50 ms of delay of the cue to the mobile source. These simple
bounds count shared measurement errors conservatively. Keep them
as the primary checks. Independently examine the joint error and
motion refinement on this one packet as a sensitivity.

To check selection of the example, apply the same simple bounds to
all 424 scored Rec-B packets, using only the originally scheduled
companion station (Rec-C, Rec-A on December 1). This is a separate
analysis from the Rec-A check above. Keep the fixed broad and strong
routes of the independent replay, including all alternatives. Require
at least one strong B4 or B5 respectively, analyze them separately.
Include the original two-station assignment when available. Check the
most adverse end delay, ignore any cue assignment on the second
station. Use the full packet even where the later outcome would not
be knowable at issue. The case-78 truncation experiment stands alone.
Recompute a lower bound on recorder spacing from the same one-second
tracks used for the travel gates, minimum horizontal separation of
their linear interpolants rounded down, guarding the last second.
Use a 5 m position allowance per station, 3 ms per pick, 0 and 50 m
excess, 10 and 15 m/s and 1440–1510 m/s. Take the smaller local
angle from the two edge trees and require both. Report sensitivity to
0, 5, 10, 20 and 30 degrees of downward error in that angle.

Report coverage and overlap by day and with the previous order test.
Retain abstentions including missing secondary tracks and show whether
the measured error comparison changes on the remaining original rows.
Never use an exclusion computed from the return for a forecast.
No new sounds or selection rules for tracking. This is a check of
whether any one observed pulse could have elicited the next one,
conditional on the source, trajectory, timing and angular assumptions.

### Where the phase premise itself breaks

The first batch angular replay stopped before reporting counts because
the saved broad lag columns came back as strings. Cast the two nonempty
columns to floats before the same label function. At a380766 the B4 and
B5 screens cover 303 and 255, union 308. The union excludes 46 replies
with direct bearings as estimated and 25 allowing 50 m and a 30°
reduction. Only one of those 25 is outside January 11. It is important
to keep missing paths, shared marks and the uncertainty of the angular
and species assignments visible. This is no species rate.

One last diagnostic on these same 424. The original 31 paired links
yield a listener phase above half a cycle in 8/13 early cases and
above three quarters in 10/31 at 3 ms. None passed all three waveform
checks. Can the B4 geometry by itself rule out early arrival even
before asking about the return? Use the same B4 support, angles,
speeds, position, time and excess budgets as above. Compare the lower
bound on cue arrival relative to B4 emission with a conservative upper
bound on the median of the last three emitted gaps. Report half-cycle
crossings for early cues and three-quarter crossings for all. Check how
often the complete B4 search band could even have arrived by issue and
recheck such cases with both waveforms truncated. Report how often B4
and B5 individually pass the strong screen on the existing six shifts.
As a retrospective sensitivity, expand the B4 alternatives with all
penultimate times in the broad B5 solutions and include all independent
single-track delay matches from the earlier two-station screen. Check
joint B4/B5 support, overlap of the flags and repeated pulses. These are
controls for a conditional exclusion, never filters for choosing a new
forecast. Keep the schedule and unqualified losses, no further selection
or expansion of the evidence.

### Verify forecast inputs under full truncation

The day-level prefix checks and 73 complete two-station prefix
reconstructions already passed. For a stronger check of the original
measurements, rerun every primary pressure extraction in development
and transfer through issue time for every single-cue case, even the
processing misses and the cases already back by the cutoff. Omit
only files ending before issue. Compare every mark available through
cutoff, both selected histories and every input feature exactly.
Also check early returns and the untrained forecast calculations.
At cutoff one cannot yet know the processing misses. No target,
score, threshold or selection change. This is an implementation
check on the existing samples, entirely after scoring.

### Closing checks

The [forecast result](../theories/failed/sonar-midpoint.md) is a
failure of the fixed adjustment. The [exact residual analysis](midpoint/limits.md)
also sets a bound for arbitrary common strengths. It can be sensitive
to a single target misassignment. The [timing contradictions and
alternatives](midpoint/opposite-order.md) are conditional checks.
A joint timing reconstruction permitted another order on packet 78
after only two of 48 exterior marks were omitted. The [bearing test](midpoint/angular-limit.md)
using Rec-B and Rec-A alone would still exclude a reply at the
measured angle with the stated allowances. A weaker angle admits a
specific counterexample on B4 timing alone. The joint fourth-station
prediction remains a miss.

On the scheduled pairs, the 50 m, 30° B4 phase check at 7e01524
puts 25 of 142 apparently early cues past half. Of the 73 histories
with complete secondary search coverage by issue, 36 are early and
four cross half. Those four share no marks and span three days. The
same cases and routes survived waveform truncation. Expanding the B4
choices using the penultimate B5 matches changed one latest endpoint
and no decision. These are retrospective checks on scored returns,
without individual identities. They change no score and supply no
independent encounters.

The offline replay on a new output directory matched all 41 CSV
files and 24 text logs byte for byte against earlier runs, including
the separately developed checks. The selected data, original code
and intermediate outputs remain separate. Detailed [input and replay
instructions](midpoint/) and [failed controls](midpoint/audits.md)
preserve both nominal and exploratory results.

A later check of related public work identified several distinctions.

- [#105](https://github.com/DenisSergeevitch/whales2human/pull/105)
  forecasts entry between projected clicks. Our recipient proxy is
  already active. The [#91 distinction](#closely-related-work-and-overlap-check-before-transfer)
  remains important. We do not claim priority for a midpoint idea.
- [#120](https://github.com/DenisSergeevitch/whales2human/pull/120)
  uses the same Project CETI workbook and a different shift, set by
  the sign of an internal pulse-spacing contrast. [#126](https://github.com/DenisSergeevitch/whales2human/pull/126)
  also uses first-click records. The revision and workbook digest
  match the proposed [S120](../SOURCES.md#s120-dominica-pulse-intervals)
  identifier. None of these reuses establishes independence.
- [#87](../theories/current/close-lead.md) and [#70](../theories/current/bottom-pressure.md)
  used some of the same Norwegian material. Preserve the date checks
  above. [#95](../theories/failed/shared-foraging.md) and the
  [#160 minute table](https://github.com/DenisSergeevitch/whales2human/pull/160)
  based on [Wensveen and colleagues](../SOURCES.md#s-wens25-time-resolution)
  can compare independently tagged animals but one-minute bins
  cannot place an individual pulse in a subsecond interval.
- [Foraging-related rate changes](../SOURCES.md#s-fais15-foraging)
  and [burst coordination in another species](../SOURCES.md#s-austin26-dwarf-sperm-whales)
  were considered after scoring. No parameter was selected on this
  basis. A new test needs a recipient recording with identified
  incoming and outgoing pulses and pre-cue movement in new encounters.
  There are no further selections or changes to the forecasts on
  these views.

### Audit the outcome conditioning of the four examples

The [full prefix check](midpoint/README.md#does-the-forecast-need-any-later-sound)
passed at b2803d5 for 466 training and 1,889 test cases. No forecast
input changed on removing all post-cutoff marks. Five more recordings
ended too early. This makes a residual selection problem particularly
clear. The 73 B4 prefix checks above still started from **scored**
returns. The complete-band requirement used whole-slice geometry and
a travel gate intended as a practical screen. In particular an extra
50 m on just one path can itself move a pulse outside that search.

Remove this conditioning as an audit, strictly exploratory after all
scores and the four examples. Preserve the decision, score tables,
data and thresholds. No more pressure samples, no new dates, no
tuning or selection on gains. Use both existing orientations B and C
separately. Count every single-cue opportunity still active at the
cutoff and recorded through issue. This should leave 527 and 693,
including all unresolved targets and the 4 and 6 processing misses.
Keep the missing B channel on December 3 as unavailable. Do not read
the score tables, the timing decisions or the B5 assignments into
this analysis. Join their IDs only after computing the diagnostics.

- Regenerate each eligible prediction from pressure through issue
  with the 50 ms mark buffer stripped. Only use complete half-second
  waveform blocks ending by **cutoff** for the companion reconstruction.
  Use the last whole-second station spacing at or before each primary
  B mark, rounded down to tens of metres, and account for the bin width
  and station motion since that second. Keep only relative distance
  bands. With the same speed, motion, position and pick budgets and
  H = 50 m, search both sides up to at least
  (upper spacing + 2ρ + 2uε + H)/(c₀−u) + 2ε,
  rounded up to milliseconds. Use the maximum over the marks in the
  history. Abstain if any part of the search including the peak and
  filter margins is unavailable.
- Use the smaller primary angle from the two edge trees less 30°
  (floor zero). Demand at least one strong independent B4 route.
  Keep every broad endpoint as well as any original-detector
  four-mark matches computed on prefixes alone. Apply the same phase
  bound, retaining the least favorable result. Keep direct paths and
  no angle reduction as a sensitivity using this same wider support.
  Count crossings of half among early cues and of three quarters
  among all cues. Report coverage, days, exclusions, pulse reuse
  and how many previously reported cases survive.
- B4 often cannot have reached the second receiver yet. Separately,
  **do not seek B4 there**. Seek B1–B3 with the same independent
  waveform, direction, drift and strength requirements. For each
  broad route propagate each earlier minimum range to B4 by allowing
  the full primary path excess, maximum movement of the recipient
  and primary recorder and both pick errors. Take the strongest
  valid lower bound per route and the weakest across routes. Also
  try discarding the strongest of three on each route. As a further
  challenge, retain even individual waveform matches without any
  agreement across the three, assuming just one correct secondary
  match among them. No B5 needed anywhere in this procedure.
- Use the existing backward companion shifts of 7.311, 17.073 and
  29.917 s as decoys. Apply the same travel and waveform gates with
  offsets relative to the shifted anchors. Report matched coverage,
  strong routes and flags. Do not invent a tail probability. A
  convincing timing match or conditional crossing does not establish
  the correct source or validate the bearing. Check the motion
  extension independently and preserve failures. This audit can
  remove an outcome filter, never supply independent replication.

### Check the extra detector's edge margins

During the masked replay, before any crossing totals were available,
an independent code review also noted that the optional four-mark
detector can contribute fewer alternatives near the end or start.
The independent route search needs 4.28 ms of margin. The extra
detector needs 38 ms at the end and a first complete 100 ms noise
block at the start. Preserve the locked results. Recount the same
B4 checks separately requiring the entire four-mark band to fit
both detectors. A missing auxiliary alternative never makes a
unique identification. This does not affect the three-mark check.

### Check the earlier single packet under the wider travel model

The newer coverage test uses Rec-C as companion on January 11.
The selected packet 78 calculation instead used Rec-A. Recheck
that original B4 packet directly with **the same wider travel
formula** used in the masked audit. Use nominal 3D separation from
the last whole second before each B tick, the same 10 m bands and
movement allowance. Enumerate additional independent and auxiliary
routes, including any delayed alternatives. At issue use only the
last completed half-second block for the independent search and the
full processed prefix for the auxiliary search as in the original
calculation. Report coverage at the stricter pre-buffer cutoff even
if that means no check. Recompute the weakest B4 result over both
original and new alternatives with the new lower spacing and the
smaller primary angle. Compare with the old formula on the old
inputs. Separately recheck the original broad A and B5 families on
each of Rec-A, C, D at these wider bands on complete recordings.
Preserve the conditional earlier version and disclose any loss of
a sign, a gap or uniqueness. No new assignment chosen to rescue 78.

A constructed auxiliary boundary match can be lost at a floating
point endpoint. Exact midpoint ties can also appear slightly early.
There are zero exact midpoint ties in any primary test case by
integer ticks, including abstentions. Recheck the optional B4
endpoints of the masked test with exact integer comparisons for
each delay, linear slope and residual. Report differences, if any,
separately. Verify the old four-mark comparisons where feasible.

### The final 3.9275 ms on packet 78

At 89bf3dc the Rec-A B4 search widened from 412 to 453 ms
and retained the same 25 routes. The other stations' broad A
and B5 route sets stayed unchanged. Using the previous track
point and the smaller angle at Rec-B gave 122.915 ms instead
of 127.953 ms with H = 50 m. But the last completed block at
issue ends at 81.0 s, **3.9275 ms after the cutoff**. Thus 78
does not qualify for the stricter pre-buffer B4 diagnostic.

One last check on this same packet. Apply the already specified
B1–B3-only method on Rec-A to that stricter cutoff. Require strong
support, consider every broad route, the two-of-three variant and
the individual-candidate variant. Can the physical contradiction
at the nominal bearing be obtained with all companion data cut at
80.5 s? Use both excess budgets, also reducing the smaller angle
by 30°. Here we have a lower bound on the B4 range itself. Project
the cue path with that bound, retaining the whole B4 excess term,
then use the same adverse motion and excess as before. Report the
bound even if nothing can be excluded. No reinterpretation of a
failure as an alternate confirmation. This ends the single-packet
search, with no changes to the forecasting rule or the masked cohort.

### Can the sign be checked with no bearing angle at all?

A different constraint is possible on the **same** masked list,
without changing a forecast, requesting another station or looking
at B5. We know that some apparent reversals and phase changes occur
in the retrospective results. The B prefix run has finished (the
last line printed zero flags for its single-candidate shifted
challenge), C is in progress. These data have all been studied.
This is a post hoc check of the physical interpretation. There is
no independent test of a new predictor here.

Use only the file, group and eight primary ticks from each of the
527 and 693 active histories. Ignore their angle and phase results
and every earlier score. At the companion seek **A1–3 and B1–3**
separately with the same prefix detector, separate past travel
bands, whole blocks through cutoff, and the same three past shifts.
Require the full band for each, and strong support on both. Record
the broad alternatives even if they share marks. Use no A4 or B4
measurement on the companion. Retain even shared or directionally
incompatible assignments in worst cases. Repeat with a fixed one
second search each way independent of the track, reporting loss of
coverage. This exceeds the largest model band (the largest nominal
10 m bin is 131). Strong paths in a narrower search can be
unresolved in this search. Preserve those failures.

For any such pair, compare the **local** time from an earlier B
pulse i to an earlier A pulse j at the companion. Propagate toward
the known primary A4 and B4 using lower and upper bounds on the
respective emission gaps. Allow both emitting animals speed up
to 15 m/s. Keep all other physical allowances. Use a triangle
through the companion at its two earlier receptions, the earlier
source positions and the candidate recipient at cue reception.
This avoids projecting either estimated incoming direction or
assuming the companion received the latest pulses by cutoff.
Subtract up to 50 m of differential excess in the earlier
comparison and allow 50 m independently for each history gap.
Also check direct paths as before. No inter-station time difference
enters the phase inequality. Alignment still matters to eligibility.

For each pair of routes take the maximum lower bound over the nine
earlier pairs. Keep the minimum over the Cartesian product of all
broad routes. Separately drop one arbitrary match per route on each
side and take the worst result. Finally allow just one correct match
from the whole set of individual candidates in each train, without
requiring that they form a path. Always require dual strong support
for admission. Compare with half on early primary cues and three
quarters on all, as before. Count common-support displaced checks,
overlap with the angle method, reuse of primary marks and date
concentration. If neither threshold is forced under 50 m, report
the resulting lack of evidence without relaxing cutoffs. Verify
the mathematical claims independently on known moving geometries.
A lower bound that survives these checks would still require the
primary and companion assignments and the stated propagation model.

### Further related work and exact overlap

After the original scoring, upstream through 979d1bb added the
[Hawaii pace check](../theories/current/hawaii-pace.md) in
[#74](https://github.com/DenisSergeevitch/whales2human/pull/74).
Comparing [its six hashes](hawaii-pace.sha256) with ours gives
two matches, 1705_20171028_204027_033 in development (266) and
1706_20170716_035121_568 in test (53). Neither is from 121,
which supplies all our Hawaii test scores and is shared with F01.
The [last opening](../theories/failed/latest-gap.md) and
[gap change](../theories/failed/gap-change.md) studies concern
other opening-interval predictions.

The later public work includes [#178](https://github.com/DenisSergeevitch/whales2human/pull/178)
on the phase of **coda starts** and a future-cue check,
[#176](https://github.com/DenisSergeevitch/whales2human/pull/176)
on acoustic support for alternating roles in four calls, and
[#183](https://github.com/DenisSergeevitch/whales2human/pull/183)
on reused first-click assignments. [#186](https://github.com/DenisSergeevitch/whales2human/pull/186)
targets tag pitch. [#180](https://github.com/DenisSergeevitch/whales2human/pull/180)
checks a plotted Gulf bout clock and
[#185](https://github.com/DenisSergeevitch/whales2human/pull/185)
reports that candidate echo paths prevent assignment on its Bahamas
channel. None supplies a newly identified listener's incoming sound
and emitted individual pulse here. No code, scores or recordings
were imported from these pull requests.

### Does any return violate the earlier timing limit?

The B local comparison on fb36f40 has 192 strong joins, 11 of 102
early marks forced past half on the 50 m screen. The flags include
one B4 at sample 14717028 with a lower bound near a full previous
median interval. Two of 24 early marks in the 1 s check force a
half crossing. C is still running. The earlier outcomes are known.
Before checking the new timing bounds against returns, record this
post hoc diagnostic. Use every earlier timing row above and its
original P outcome if scored. No new measurements for eligibility.

In the bound for τ replace the upper emission gap Bi to B4 by
that for Bi to B5. The new measured gap is longer by exactly the
observed B4 to B5 interval. The difference of the two upper limits
is (c₀+u)/(c₀−v) times that interval regardless of i. Thus for
any positive phase floor F and observed primary interval s, check

    F U(M) − s (c₀+u)/(c₀−v) > 0.

This would force cue arrival after B5 emission, conditional on
both track assignments, model and pick limits. Evaluate **both**
bands and views, all three levels of assignment support with
H = 50 and H = 0, real and displaced with matched coverage. Also
report the role of January 11 and the representativeness of tested
rows. Preserve full outcomes including zero. Do not change the
forecast, condition it on this inequality or claim independent
evidence. Check positive margins by direct substitution or check
the closest misses if none. Finish this family with this test.

### Assignment warning inside the return check

An explicit caveat above has turned into a concrete problem.
For B, the earlier comparison gave only one positive 50 m return
margin among 148 tests. At case 98 the strongest A and B solutions
reuse a companion peak. Refined ticks 9820025 and 9820047 came
from the same raw peak at 9820046. The independent checker also
reports a possible cycle slip for case 383. These observations
challenge the input assignments even if the bound is conservative.
C has reached the last slice. Its results have not been read.

Audit the **existing** strong pairs, real and shifted, on the
same prefixes. No revision of the eligibility rule, broad bounds
or shifts. Count whether any combination of strong routes can
use different raw companion peaks and whether any also passes the
existing [blind assignment](midpoint/blind-plan.md) separation
checks. For this diagnostic require all cross-train ticks more
than 100 samples apart, and fitted side-delay difference at least
six samples on both receivers, evaluated at the midpoint of the
two third marks on the respective receiver as in the earlier
two-train comparison. Record if both routes are also individually
unique up to 100 ticks. Keep the least favorable **original** bounds
in every count. Count every loss of an extreme, and keep ambiguity
if later arrival links or isolated candidates disagree. This
checks whether the required inputs even look plausible. It cannot
turn these post hoc examples into assigned speakers or responses.

### Attempts to invalidate the three timing examples

The only 50 m positives in the signed timing comparison are B 98
and two C cases at B4 ticks 7926477 and 14402014. The example near
one prior median (B 383) already fails to exclude waiting. A separate
analyst using Codex found candidate one-cycle alternatives for both
C records and for B 383. They failed the specified delay fit despite
passing several sound checks. Static timing examples at 1440 m/s
with a 665 m illustrative baseline appear possible for those three.
The ±50 m physical allowance is more permissive than a 1.5 ms
regression residual. We must make this tension explicit.

Check alternatives for the **same three positives and 383 only**,
with the same previous three anchors, same full band and same cutoff.
Do not use any new exposures, prediction thresholds or scores. Recheck
individual waveform tests and local delay consistency. Identify which
locked criteria each alternative violates. For a counterexample to
timing alone, allow the earlier arrivals of each train to have a
constant direct delay across stations plus independent 0–50 m excess
on each path. Require distinct markers and record the separate
direction screen. Exhibit the picks, speed, geometry, waiting time
and maximum excess. Check the actual local station track against
the assumed position budget without publishing positions. A timing
construction need not fit waveforms or apparent bearings. Compare
its separation with the earlier angular assumptions before drawing
any conclusion. An example outside the fitted route model qualifies
only the robustness of the interpretation. Keep the original counts.

The selected alternatives in [slip.py](midpoint/slip.py) give
positive waiting times with zero pick error and the original
primary angle. In C1 this uses a later B route instead of an earlier
A route. The earlier Q delay proxies are a further warning.
They range from approximately 23° to 150° for the chosen 98
substitution and are much more stable on the other three, but
differ from the implied angles at Q. We have seen these values.

As a last check of the constructed examples, compare the
implied angles against all nine earlier cross-train combinations
at each recorder and the smaller P angle at A4/B4. Use the given
triples and actual measured rather than recentered primary locators
in the time equations. At a fixed 1440 m/s and the same rounded
station spacing, with zero pick error and up to 50 m of independent
extra path, look for stationary examples within **30° on either
side** of every such proxy, including a possible change of the
last primary path excess. Report an example by direct verification,
an analytic incompatibility, or unresolved. No further selection of
pulses from either recording. These extra symmetric angular tolerances
are a diagnostic choice and do not validate the calibration.

### A clock audit prompted by the C1 example

The response and phase tests are finished. The C1 timing
counterexample raises a **separate guard on the original forecast**.
At a primary B range of 135 m it places B5 emission before the issue
time even though the recorded B5 came later. How often does the
information already available actually require this chronology?

This audit follows all scores and earlier diagnostics. It cannot
make a biological or prospective claim. Do not change a forecast,
the sample, matching or the score. Use only the same B and C lists,
the earlier B1–3 prefix support and assigned P returns. Use no
angle estimate, no A or B4 anchor on the companion and no B5
measurement anywhere until the bounds are frozen. Include all
strong B1–3 matches including those missing an angle. Use the actual
and three previously fixed delayed comparisons. No additional audio
windows. This check concerns **when the recording-based prediction
is issued**, independently of whether B could have responded to A.

For each earlier mark use the previous lower range bound Lᵢ. Transfer
it to a possible B5 instead of B4 using the same H, speed, movement,
position and pick allowances. Rearrange the linear inequality before
looking for B5. Record the **earliest measured primary return**
possible for a B pulse emitted at or after issue. This threshold
uses only earlier data in the released products. Keep the weakest
value across all broad routes and the same two-correct or one
isolated sensitivities. Use 50 m first, direct paths separately.
Check that all previous strong counts and candidates agree. Verify
the threshold independently in moving test scenarios.

Then count strictly earlier **measured** returns on the frozen scored
cases. Report denominators, dates and exclusions, common-support
decoys, pulse reuse, separation by the two-train check, and the
lead relative to cutoff and to the measured cue arrival. Compare
the minimum with repeating the last gap, median and adjusted time
before conditioning on a score. Report zero if the lower bound is
too weak. Count whether the nominal forecast gain survives in the
sense of forecasting a future observation versus a possibly past
emission. Never re-score a retrospectively filtered subset as a
new prediction. A missed exclusion gives no guarantee of a future
emission. A delayed or misassigned path can invalidate the example.
No further forecast model, cohort or response search.

### Final decisions on the clock checks

No change to the original forecast, development or test data,
assignment, scoring, or verdict. Every extension below is
exploratory on the same [S09 recordings](../SOURCES.md#s09-whalesonic).

1. With the [outcomes masked](midpoint/prior.md) (7780aa6,
   fde5bed) there were 527 and 693 active histories. Four earlier
   marks gave 61 and 72 tests. Among early cues, 3/30 and 3/31
   crossed half under the specified tolerances. Only packets 211
   and 241 of the original four had coverage. The three-mark test
   reached 385 and 507 histories, with 23/183 and 24/247 crossings.
   Keeping even isolated matches as possible gives none.
2. With [earlier pairs and no bearings](midpoint/localpair.md)
   (2da5d20, fb36f40, 3ae9309, 044addb), three actual returns were
   conditionally too early, 1/148 and 2/233. On common coverage the
   displaced comparisons already give 0/41 and 4/56 including
   repetitions. The assignment check (99c35f7, 3290f87) removes
   the B example because of a shared peak. That leaves 0/147 and
   2/229. None has unique support for both earlier histories.
3. [Changing the links](midpoint/slip.md) in the four selected
   examples (1cc4aa4, b8a22d6, 3f23f27) allows waiting at the primary
   angle. Only C1 passed the additional two-station angular challenge
   for those substitutions. The substitutions and stationary
   distances are illustrative, chosen after seeing the data. A
   numerical search suggested a feasible region. We chose round
   distances and verified them directly. A separate Codex check
   recomputed the timing and the angles at both stations. We did
   not switch to any further suggested substitutions after fixing
   the four. The alternate C1 route fails the original delay fit.
4. In the separate [issue-time audit](midpoint/deadline.md)
   (87a1df6, e2ba6a1, 623ed50), 72/314 and 101/418 assigned
   returns would already have been emitted at issue. Direct
   integer-tick checks agreed on every positive. On common strong
   support the flags were more frequent under displacement, 40
   against 82 on 223 comparisons and 71 against 86 on 238. A
   correct inequality with a false input match is not evidence of
   a real past emission.

These are SHA-256 checks of private derived files from the replay,
before any aggregation. Use the original LF/CSV writer settings.

```
cf111099462633f071bdff6ed66c27eae8df3ce00a8e88c3f851850ae54e9e1b  prior-B.csv
00d46efbdf0c497a6cdc66428200512fb77847a33e5c51cdb05b96bf165e40a9  prior-C.csv
69c9172bec6e06d975e133eed7e44ac5d683f83c8208912eba52b157a5b38f6e  earlier-B.csv
5aa71d70e402f297a8ac0599fc76999dcf46acdc09e568262ecd753b0716d12b  earlier-C.csv
bc27b2e6039205dcc5e88e5b90f79d2172e267b04adbd48f58f82db777a09df8  separate-B.csv
30065e1948a78bb25bc94acd718f61b9080a987ddbd9d9a435b5ca1ff97cee89  separate-C.csv
1a0f5597621df80dad784e60cd9ce3eeb9fa7d51af30ac874a404a34c65df01d  deadlines-B.csv
07bacd92a5dbd70441ac5dc2ebc67cff40357760152f98f5a8e05efa04288fda  deadlines-C.csv
```

Retire the correction on the measured arrivals. Neither the
positive nor the negative timing examples can settle the behavior
of an independently observed animal. A new test needs incoming
sound at that animal and a local record of its movement and
emissions, on untouched encounters.

### Related samples at the final audit

The [#205 plan](https://github.com/vezmenov/whales2human/blob/8382623436a086456f28389cfdc1a2831b430349/experiments/hawaii-phase-plan.md)
uses a projected collision at 10–100 ms and a 10 ms displacement
30 ms after the anchor. We use a pulse already recorded in the
central half of the interval, a proportional correction and a
later issue time. Its 11 listed test detections include ten in
our [schedule](midpoint/schedule.csv), all but 269. On those ten
IDs (105, 175, 181, 235, 236, 240, 304, 337, 352, 392) our
18 minutes across eight day groups have 29 stable endpoints,
all without a qualifying cue. We checked encounter keys, not file
identity. Exact overlap with that draft's future minutes is unknown.
The development work also shares October 28.

The [#188 draft](https://github.com/DenisSergeevitch/whales2human/pull/188)
examines pulse reuse in Guadeloupe. Our [S120 work](midpoint/audits.md#within-click-spacing)
uses the same workbook and digest as [#126](https://github.com/DenisSergeevitch/whales2human/pull/126).
[#202](https://github.com/DenisSergeevitch/whales2human/pull/202)
includes bottom sensors in Norway. Our pressure comparisons use
buoys there. [#208](https://github.com/DenisSergeevitch/whales2human/pull/208)
concerns replies to codas identified on tags. It is a different
target even if it could clarify the timing problem. We reviewed
descriptions or plans only. No PR code executed.

### Numerical verification without simulation noise

All outcomes and the simulated uncertainty results above are known.
This is a reproduction of the original comparisons. No new cohort,
forecast, response test or decision rule. Before packaging, check
whether finite random draws could account for the missed uncertainty
criteria. Use only the same scored day groups and file order. For
each original pressure test with more than one scored day, give
the exact 2.5% and 97.5% inverse-CDF quantiles over all ordered
whole-day bootstrap draws, weighting repeated days by multiplicity.
Also recount the sign tail. For all four tests bound the exact
probability of a rotation at least as good as observed. Weight each
file shift equally within that file, including zero. Use integer
sample arithmetic, round each file's change **down** in units of
0.0001 ms after day weighting, and allow a full unit per movable
file for the upper bound. Retain the original tie tolerance.
Check against the known 58/120 enumeration, small brute-force
products and the original simulations, which remain the primary
numbers. Report any disagreement over the thresholds and preserve
the original score in all cases. These are checks of arithmetic
on fixed data. The number of biological encounters cannot increase.

[Finite counts](midpoint/README.md#verify-the-uncertainty-without-a-random-seed)
after 33841a3 give no change of decision. The exact day bootstrap
for B ends at −0.094438 ms. C and X span zero. Exact sign tails
agree with the simulations report. The full rotation tails are
58/120 on H, at least .350883 on B, .644904 on C and .714800
on X. The Monte Carlo results need not lie inside the numerical
bounds on the full distributions. The 60 small day enumerations
and 60 small shift products passed. A separate integer calculation
of every row and array-based accumulation of the weights agreed.
This settles the random-draw question for the specified control.

### Verify the recorder horizon on the stored forecasts

This final audit of the score tables is prompted by the shortest
allowed period. At P = 350 ms, L can be as short as 0.88P = 308 ms
while issue is 312.5 ms. Thus eligibility alone does not guarantee
that every comparator predicts a future recorder arrival. We have
seen the scores, the earlier issue-clock diagnostics and the strong
B matches in the emission check. This is a correctness check on the
same rows. No new data, outcome label, coefficient or comparison.

For H, B, C and X read P, a and L from integer locators. Reconstruct
all ten fixed times and check them against the CSV. Include any
available context predictions separately as stored. Report minima of
the lead past issue and slack to the search horizon, counts at or
before issue or beyond the horizon on scored rows, on all issued
rows and when keeping the short processing buffer misses. Omit
only the five recordings ending before issue and cases already
back by cutoff from the broadest group. Check the actual scored
arrival against both times. Do not move, discard or replace
any prediction or score. If any predictor lies outside the target
window, its error can still be calculated but it cannot identify
an admissible return there. Show such cases and qualify the verdict.

The [horizon check](midpoint/README.md#were-the-predicted-times-still-in-the-future)
following 345958a reproduced all fixed times from both replay
directories. All fell inside the recorder window, even keeping
the 15 buffer misses. All 1,449 scored arrivals are inside as
measured. We also checked the existing 3 ms timing allowance
after noticing a 0.135 ms margin. One B and three C receipts
fall within it. Two fitted controls on a single B row with no
target fall before issue. This limits their interpretation and
changes no scored case.

### Could imprecise target times change the interpretation?

The horizon check found four small arrival margins. The only positive
gain over P in a test set was 0.366399 ms on C. Both are already
known. A 3 ms tolerance on a single reported peak, used in the path
checks, is larger than this gain. That comparison alone does not
tell us whether the ordering can change. Nearby changes can affect
both absolute errors equally and cancel out.

Use only the existing [residuals](midpoint/scores.csv) for a post hoc
deterministic sensitivity calculation. Keep the measured histories,
assignments, issued predictions and day weights fixed. Allow each
scored target a separate continuous displacement of at most r in
either direction. Ignore the instrument grid and eligibility boundaries
for an outer bound. Compute best and worst paired gains for r = 3 ms
and the least r allowing a tie or a crossing of the 0.5 ms criterion
on the observed cases. Use P+d versus P, P+d versus L and L+d versus L.
Also check P+d versus L giving all unresolved issued cases their most
favorable outcomes as in [the missing-target calculation](midpoint/limits.md).
Report a crossing only as a possibility in this enlarged set. The
bounds need no independent-error assumption. They do not reassign
clicks, remeasure predictors, model a change of instrument or refit
the correction. They cannot repair the date, identity or calibration
failures. Preserve the primary scores in all cases.

[Results](midpoint/limits.md#what-if-a-recorded-return-time-is-off-by-3-ms)
after d04dbc9. At 3 ms the gain over P can change sign on C and
X. The last gap remains better than either corrected forecast in
all four scored sets. On B, C and X it still beats P+d with all
unresolved issued targets favorable. The 125 artificial checks
also test the new thresholds by direct enumeration. A separate
check using the replay's forecast columns reproduced the extrema
and critical radii exactly by bisection. We then checked whether
the continuous bounds at 3 ms require a target before issue or
beyond follow-up. Clamping to the admissible sample ticks did
not change any endpoint. This check used the existing data only.

### File-level reconciliation once the other manifests were available

Update to the earlier [#205 detection comparison](#related-samples-at-the-final-audit).
The [24-entry manifest](https://github.com/vezmenov/whales2human/blob/ad8049e04b4134ec33e4c9deb02fd000b8401346/experiments/hawaii-phase.sha256)
was available by 20 December 2026. The text was unchanged at
44a64c90a49706e6cae09646e8d66266053c7dbf in that fork. Match the
first column against [development](midpoint/dev.sha256) and
[test](midpoint/test.sha256). I also recomputed the five matching
file digests from the local S08 recordings. The common October 28
minute, 20:40:27, supplies 60 of our 186 development scores.
Among the 21 other minutes, these four are identical to test inputs.

| S08 basename without extension | ID | Stable B | Without A |
| --- | ---: | ---: | ---: |
| 1705_20170905_015655_965 | 105 | 0 | 0 |
| 1705_20171106_224953_253 | 304 | 0 | 0 |
| 1705_20171118_034136_019 | 337 | 0 | 0 |
| 1705_20171126_181619_132 | 392 | 29 | 29 |

These are our own detector's `stable` and `no_A` columns from
`test-array-flow.csv`. The exact matches account for all 29 stable
endpoints in the earlier 18-file comparison and none of our test
scores. Different minutes on the same date still share a group.

[#220](https://github.com/DenisSergeevitch/whales2human/pull/220)
links an example recording to CETI23-016. In our own
`test-first-flow.csv` that name appears on February 25 with 305 rows,
42 stable endpoints and 42 without A. It is in the first-click
control, not the systematic sample. We did not check or use the
example waveform. No independent observation follows from its reuse.

The [#231 plan](https://github.com/weals-theater/whales2human/blob/ce039355a7f2aa4d441e510a27b6bdd063e41aa7/experiments/within-gap-phase-plan.md)
asks about the same directional idea but places A in the **previous,
completed** B interval in coda annotations. Our cue is inside the
**still open** interval being forecast. [#233](https://github.com/DenisSergeevitch/whales2human/pull/233)
concerns second clicks after two openings. [#216](https://github.com/DenisSergeevitch/whales2human/pull/216)
tests regular clicking on tagged pairs in minute totals. None is
an independent listener-clock test of the individual sonar forecast.
We read descriptions and the hash manifest only, without running
any PR code or changing any score.

### Do the earlier timestamps matter for the last-gap comparison?

All primary outcomes and the target-only stress above are known.
A return can itself serve as a history mark in a later forecast.
Holding all earlier times fixed grants the last gap a precision
that the target need not have. We will check the logical limit of
that conclusion, without another fit, score selection or change to
sample membership. This is a post hoc sensitivity analysis.

Keep the scored rows, file and peak identities, weights, two named
forecasts and their forms fixed. Move **each timestamp**, in the
histories as well as the return, by up to the same 3 ms either way.
Recompute P, L and d. Compare P+d to L, using the original signed
absolute-error savings. First give every row its most favorable
continuous shifts separately. A negative upper bound rules out
a reversal even with shared timestamps. Check the bound against
an independent calculation. Report the smallest radius at which
this relaxation would permit a tie if within 3 ms.

Where that relaxation is inconclusive, try to construct changes
on the original sample grid with *one* displacement per mark per
window, preserving order among those marks, stable histories,
the phase and lag-range filters, file boundaries and a return after
issue but by 1.5P on every scored row. Require a direct check of
any reversal, including by group. A failure to find one is not
a proof of impossibility. This treats timing of the selected marks
only. Feature attribution, the pool of rival histories, unscored
cases and waveform detection are held outside the exercise. No
configuration estimates actual pick errors or replaces a score.
Use the existing S08 and S09 replay and no new recordings.

The first independent-row calculation after 186dcd2 rules out a tie
on H, C and X. On B the upper limit is positive. One sweep through
the distinct marks in time order, accepting strict improvements
on the scored rows subject to the stated timing constraints, moves
1,150 of 1,765 marks and gives +1.16346 ms over L. Two and five
passes gave +1.53693 and +1.55002 ms. Keep the first pass. It
uses the outcomes deliberately to test sensitivity.

**Check the missing competition constraint.** Before rerunning
the selection, re-extract all 29 original B test windows. Keep
each mark's features and identity. Apply the one-pass timing
changes to the whole mark list, rerun history selection, rivalry,
return and sharing checks. Compare the identity and status of
every opportunity, including rejected returns. If these change,
report the conflict and try a more restrictive construction that
preserves them. A feasible example still would not establish that
changing the raw waveform could produce those shifts. Check the
group contributions and sensitivity to dropping one day. Do not
give a time warp chosen from the outcomes any predictive credit.

On B, re-extraction of 29,489 marks gave the original 544
opportunities. Eight windows changed on the first pass. Restoring
102 displacements involved in the mismatches left 1,048 changes
with the same opportunity ledger and a gain over L of +0.715708 ms.
The pooled result is −5.470163 ms. None of the three groups with
at least ten scores can tie at the relaxed ceiling. In the same
example, P+d actually does worse than on measured times. L worsens
more. P+d still loses 1.684825 ms to the uncorrected P.

This raises a narrower question about the original cue. Repeat
the same independent-row 3 ms ceiling with P as the comparator
for all four scored samples. A negative ceiling versus either P
or L suffices to rule out beating both on that sample, with
everything else fixed. Compute exact ceilings and check the
second set of row maxima with separate linear programs. This is
a post hoc bound only. No new selections, forecast or noise law.

The P-only ceilings were positive in all four sets. The two
separate ceilings agreed with independent linear programs on
2,898 row contrasts. Only B has both ceilings positive at equal
day weights. This alone does not show that both can be reached
on one configuration.

**Final joint stress.** The previous B example lost to P by
7.485 ms on December 1, which supplies just one score, while the
separate upper gains over P and L on that row are +5.076 and
+5.177 ms. The difference alone could change the result of both
comparisons. Keep the first B example. To check simultaneous
feasibility, first replace only that day's change using B
displacements (0, +3, +1, −3), A (0, 0, 0, −3) and return +3
in ms, calculated from the observed intervals to bring the last
two B gaps close together. If necessary, search shifts within
the same box on the four scores from groups below ten, leaving
the 420 other scores fixed. Require the same 544 assignments,
statuses and coverage at issue. Check both mean gains, omission
of each day and pooled results. The aim is one positive signed
gain over both baselines or a clear limit to the test. We will
not tune this example to hit another target. No such example
can fix the lack of five well-populated days. No adjusted mark
will be used in the original scoring or released as ground truth.

The specified replacement alone worked. After re-extracting all
29,489 B marks with the existing feature rule, [both variants](midpoint/limits.md#can-the-correction-beat-both-clocks-at-once)
kept the identities and statuses of every case in the original
ledger. The joint version moved 1,050 marks. It saved 0.402175 ms
over P and 2.809374 ms over L with equal day weights. The saving
over P becomes −0.524790 ms without December 1. Both contrasts
are negative under pooling. The other three samples cannot tie L
in this timing box, even with independent shifts on every row.
We did not search for more favorable changes. The observed result,
failed control checks and biological limits stand.
