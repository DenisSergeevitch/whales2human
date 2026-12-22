# Do irregular intervals on A warn of a missed beat on B?

@vezmenov · [T02](../theories/current/shared-rhythm.md) · 20 December 2026

[Hawaii pace](hawaii-pace-plan.md) tested whether B's next arrival
moved toward A's period. [#205](https://github.com/DenisSergeevitch/whales2human/pull/205)
tested repulsion at projected near-collisions. Both analyses needed
a detected return. They could miss a change in **predictability**
rather than mean tempo. [F01](../theories/failed/rapid-invitation.md#hawaii)
used rapid repetition and some hindsight to assess rhythm breaks.
Here keep the missing returns and forecast a fixed window.

## Freeze before linked scores

Use [NOAA S08](../SOURCES.md#s08-hawaiian-array), 2017 DCLDE data.
Read #74 and #205, including 1,264 scored October histories, spatial
eligibility and some individual gaps. Checked the survey workbook,
date lists, archive names and sizes and began downloading FLACs.
No scoring of the new outcome. No new audio examined.

- Development, three reused 1705 minutes in #74 on Oct 28, encounter
  266 (sighting 108, species 46). Same animals potentially throughout.
- Time check within the same encounter. Six new minutes starting
  20:44, 45, 46, 50, 51, 52 UTC, skipping the earlier F01 excerpts.
- Separate transfer. The 1706 detections with species 46, no linked
  sighting, duration ≥3 minutes and UTC start date outside F01,
  #55 and #205. Use the complete FLAC within each detection whose
  midpoint is nearest the detection midpoint among files starting in
  the midpoint hour. Checked in the [#55 workbook](pacific-arrival-plan.md).
  Detections 35, 39, 41, 42, 45, 58, 60, 62, 63, 78, 79, 83, 85,
  88, 90, 162, 163, 168, 169, 176, 187, 188, 191, 192, 236, 293
  and 294. All 27, 14 dates, including days adjacent to previous
  samples. Do not equate dates with independent populations. Report
  each, excluding adjacent dates (July 15 and September 19) as a check.

## Forecast

Use the [#74 detector](hawaii_pace.py) unchanged. Keep both
three-mark histories and its selection of the latest A within
one second, spatial and near-copy guards and 57.97 s B limit.
At B + 30 ms, predict **no accepted B-compatible pulse** in
[0.8, 1.2] times B's preceding two-gap mean period after B. An
earlier mark outside this window does not prevent an on-time one.
We can observe this even with no return. A may be an echo, a
neighbor on a crowded bearing, or a different species. An absence
at the array could reflect changing orientation or masking. Two
separate paths cannot demonstrate hearing, a behavioral switch
or even two distinct animals. Use no information after the cutoff
to assign the predictors.

A's instability is |last gap − previous gap| / mean gap. The
prediction is that larger instability raises B's miss risk. Fit
three logistic regressions on development, with intercept, training
standardization, penalty 10 times half the sum of squared slopes.
No tuning. Check each development minute trained on the other two
as a diagnostic. Report the full fit for both later sets unchanged.

- Own uses B mean period, signed fractional gap change, instability,
  the range of its three long-baseline delays and the count of
  B-compatible marks in the prior 3 s.
- Context adds A period, age, long-baseline spread, absolute
  A–B long-baseline separation, time to nearest projected collision
  (absolute difference of next scheduled pulses from the two
  mean periods), and all accepted marks in the prior 3 s.
- Risk adds A instability. Compare to a constant development rate,
  setting the new coefficient's input to its training mean and
  rotating the A instability by each nonzero offset within each
  minute while keeping the fitted model and cases fixed.

Primary score mean squared probability error (Brier), pooled
within date then equal weight over dates. Require a positive
coefficient, ≥0.001 savings over both Own and Context, lower
error than mean replacement and the mean of rotations, ≥100
opportunities on at least two minutes in the later October set,
and ≥30 on each of at least two transfer dates. One date cannot
replicate another by holding out minutes. Reject the specified
forecast on a supported failure, otherwise withhold an unsupported
transfer claim. Report omission of each minute and date.

Challenge it on A leading B by over 200 ms, on less crowded windows
(remove cases with an accepted A pulse within 25 ms of B's projected
time, a retrospective masking control), with a B-compatible return
within 2 s and on the same histories using phone 4 for the target
time and period. Count very early and missing returns separately.
Check the temporal joins and prediction scores independently. Publish
the file manifest, exact replay and limitations even if no transfer
pairs qualify. Keep all recordings external.

## Archive exception before scoring the later sets

The download of detection 42's nearest file,
`1706_20170715_184922_540.flac`, matches the archive MD5 but
has only 12,047,872 frames of the required 30,000,000
(SHA-256 `6555f7fcd8f0e7ff16ee36ddc2a019cb8cc58625a1f3742123d3a86f3cb08127`).
Retain the complete-minute criterion. Take the next nearest complete
file in the same detection and midpoint hour or abstain if none.
The development diagnostics, one later October extraction and
the first three 1706 extractions were available when the length
assertion stopped the run. No selection on the new outcomes.

For precision, the partial diagnostic also scored those four
extracted minutes after the assertion, before choosing a replacement.
Only 20:44 had any forecasts (301). Its Context and Risk losses
were 0.1664162 and 0.1650797. The replacement under the original
rule is 18:49:53 for detection 42.

Detection 236 on September 1 has a full minute but only three
channels. All 60 FLAC STREAMINFO headers for the midpoint hour
(19 UTC) show three channels. Report the exclusion and retain
the file and hash in the manifest. The six-channel detector cannot
run on it. No alternate detector. This was caught on the second
extraction, with scores available through August 24.

## Date correction after review

The list above violates its own exclusion rule. I missed the
[acoustic extension in #55](pacific-arrival-plan.md) on August 19
(1706 detection 168). The original 27 files on 14 dates stay in the
manifest. Treat **both** August 19 detections, 168 and 169, as reuse
even though neither minute repeats a file. This leaves 25 detections
on 13 dates before the September 1 exclusion, 24 on 12 afterward.
The August 19 files had zero accepted marks here. The correction
does not change October fitting, forecasts or the lack of transfer
support. See the [recount](../theories/failed/pulse-risk.md#separate-recordings).
