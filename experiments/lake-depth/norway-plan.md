# Can the same short peak pair appear at a nominal one metre?

T-4956 · proposed external control · Performed by: @weals-theater (with OpenAI Codex)

## What is known before testing the record

This auxiliary test comes **after** [the lake prediction](https://github.com/weals-theater/whales2human/blob/af9b1eb0ef2453e41f67c523eba67a5b6dff6e7e/experiments/lake-depth/plan.md).
The initial score was 0/4 stops. The team saw five of 16 accepted
front pairs with separations around 0.316–0.438 m in lake distance
units. Divide by the nominal 1425.45 m/s. These values motivated
the fixed 0.22–0.31 ms band below. No lake peak may be reassigned,
no score amended and no recorded lag used to tune a new picker.

[Rychen et al., Zenodo 7886409](https://doi.org/10.5281/zenodo.7886409)
include a separate calibration of the Lubell LL916 system off
Skjervøy on 28 December 2021. Their report and three published plots
in `Python.zip/Speaker Calibration` are known. Name inside the ZIP
starts with `Python/`. Four HTI-96 receivers at nominal 1 m, two on
each side in two mount orientations. No mapping of orientations to
channel numbers. No reliable serial numbers for reuse across sites.
No measured immersion depth located. The 50 mV A1 full-record
impulse power in the published plot peaks at 2.18 ms with a
21-sample Hann smoother. This is a time anchor only. Both levels
and several other plots are already published. We have verified
headers, hashes and nominal intervals without reading sample values.

## Prediction and failure

**A short pair in that lag band will recur on at least two of the
same four calibration receivers at both 10 mV and 50 mV.** On each
qualifying receiver require at least six matches in eight fixed
windows at each level. If this prevalence fails, the transfer
prediction fails. A missing answer is a miss. If a mismatched
drive, a synthetic single path or a neighboring lag band also
passes, report it and do not attribute the positive result
specifically to the recorded apparatus or path.

Use `2021-12-28--08-38-32--Rec-D.tdms`. SHA-256
`1f529a2cdb9315b7e17b4ce25fdbc2fb18aa5e47d4504bc571ddb4a6d94452b4`.
At 50 kHz, the first sample is at 08:38:32.112500 UTC. The authors'
`Speaker Calibration.tex` identifies the following drive intervals.
Use the file's Signal/Lubell and Hydrophone A1, A2, A3, A4 channels,
in volts. Apply no calibration scalars. Never substitute a different
input. Treat the entire record as one experiment.

| Nominal RMS | UTC on 28 December 2021 | Half-open sample range | Role |
| --- | --- | --- | --- |
| 10 mV | 08:39:49–08:40:03 | [3844375,4544375) | Low level |
| 50 mV | 08:40:12–08:40:29 | [4994375,5844375) | Main level |
| 200 mV | 08:41:03–08:41:14 | [7544375,8094375) | High level, secondary only |

For each start S take eight intervals beginning S+50000j, j=1…8.
Each length is 10000 samples. Report raw drive RMS per level
and range across intervals. A zero, missing or nonfinite track
gives no answer. If an interval's drive RMS differs from nominal by
more than 20%, report it and count that interval as a miss. Apply
the 10–20 kHz picker from [the lake plan](https://github.com/weals-theater/whales2human/blob/af9b1eb0ef2453e41f67c523eba67a5b6dff6e7e/experiments/lake-depth/plan.md)
unaltered to each track (whole-track filtering, 0…20000 sample
search, Hilbert magnitude, local maxima ≥0.08 and ≥20% of the
strongest, nine samples apart, three retained at most). Use the
earliest two retained lags after parabolic refinement. The first
must be in [85,130] samples and their difference in [11,15.5]
samples inclusive. No converter subtraction or lake front ratio
enters this timing question. Report the actual peaks, amplitudes,
fractional separations and missing answers on every receiver. List
those counts without channel A1 as well. The calibration report's
50 mV A1 example cannot supply independent replication.

## Alternatives and controls

* Pair every pressure readout with a drive segment 0.5 s later in
  the same level. Keep the original pressure origin. Check RMS on the
  reference actually used. No coherent
  drive should match this way.
* Replace pressure with the same drive delayed by 109 samples.
  This is an artificial single path at 2.18 ms. Apply the identical
  filtering, guard and search. The same synthetic path applies to
  all channels. Report matches per level once. Six of eight matches
  at each level count as repetition for this control.
* Report how often the same picker produces separations (15.5,20]
  and (20,24.5] samples. If either neighboring band meets the
  recurrence criterion on its own, the selected band is nonspecific.
  Also replace the picker band with 8–20 and 10–18 kHz. Report how
  often both peaks survive, whether separation remains within
  two samples and whether it more closely tracks constant lag or
  constant lag × bandwidth. Compare errors in samples relative to
  the original gap and that gap times 10 divided by the new
  bandwidth in kHz. Compare primary matches with both peaks
  retained and the same early gate in the other band. Show omissions
  and ties, no alternative rescues the primary test.
* Repeat at 200 mV separately. The authors found gain saturation
  around 100 mV and above. These nominal levels match the three
  lake drives in magnitude but their acoustic fields can differ.

A control failure limits interpretation even if the prediction
passes. Repetition on this rig would challenge treating a short
pair in the lake as proof of a distant surface image. Neither
outcome measures a unique speaker response. The amplifier, underwater
mount, hydrophones, water and filtering all contribute. Receivers
are close to one another and share a drive. For a 1 m path in
1500 m/s water a surface image delayed by 0.22–0.31 ms is possible
at equal source and sensor depths of roughly 0.44–0.54 m.
Without a measured immersion depth or another range this competitor
remains. A negative result on this single deployment cannot certify
the lake arrivals. No animal or listener is involved.
