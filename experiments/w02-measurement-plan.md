# W02 · What measurement differences could change the two March 31 calls?

Exploratory sensitivity check, base 9fd51e07, @weals-theater with Codex.
The [45 decisions](dive-events.csv), individual margins, returns, and the five
disagreements are already known. Prior work includes [the paired opening for
2472](../theories/current/paired-descent.md) and neighboring links near 2552.
The following choices precede the new perturbations and timing comparisons.

Keep [W02](../discoveries/dive.md) exactly as scored. Use S01 and S06, the
same tag, rows, time origin, five-sample trailing median, release guard,
nearest 10 Hz samples at −6 s and −1 s, speed ≥0.9 m/s, first-to-fifth
span <500 ms, and original floor and 50-sample return rule at 20 minutes.
Replay all 45 and check input digests first. No re-selection or fitting.
The caller may be misassigned. No recipient or independent replication.

* Primary alignment diagnostic: shift the pressure clock by one sample in
  either direction, moving both speed endpoints and the depth and follow-up
  together. Also enumerate the grid of integer offsets from −10 to +10 samples
  as a stress test. Apply each common offset to all three sw090b decisions.
  Give the closest grid changes and any lost eligibility, not a best offset.
  Check the finer effects of printed time precision against indexing boundaries.
* Derive the change in the five-second depth difference required for each
  speed decision to switch, the minimum opposing endpoint errors, and the
  effect of a common additive bias. Check on the trace, including the effect
  of the trailing median. Bound robustness of the outcome via the shallowest
  five-second run in the 20-minute window. Do not assume an accuracy spec.
* For clicks, give the signed change to the strict span boundary. Distinguish
  common onset shifts, opposing endpoint errors and numeric rounding of the four
  intervals. Check S19A and S81A by recording and unique onset within 1 ms as
  related copies. Seek another view from sw090a using only neighboring S01
  anchors. Exclude the target on b, apply the [paired-descent](paired_descent.py)
  four-gap (<2 ms), modal-second and one-to-one checks to the remaining pairs.
  Use the median offset of the three nearest anchors within 120 s on b.
  Require exactly one annotated start on a within 100 ms of the projected
  arrival and at least five clicks. Do not use target intervals or role to
  select that view. Report residual and interval differences, even on a mismatch.
  Another arrival includes path and clock effects. Never substitute its depth.
* Report pooled and equal-date accuracy differences on all seven dates.
  Distinguish observed discrepancies from single and joint counterfactual
  switches, leaving other decisions fixed for those scenarios. A change in
  the recorded input is consequential if a binary decision changes. An observed
  crossing warrants review, a hypothetical one is only a sensitivity bound.
  Unknown calibration, missing matches or lack of independent marks leave
  physical error unresolved. No probability inferred from offset counts.

## March 2 extension, after the March 31 analysis

The user requested the same check for S01 rows 232, 514 and 1197.
Known before the new perturbations: baseline scores and margins, 514
and 1197 share a recording, 1197 overlaps 1198, and this date has only one
annotated tag. This is a separate exploratory sensitivity check.

* Repeat the pressure, rounding, threshold, return and conditional switch
  checks above. Use the same primary shifts of ±1 sample and the complete
  −10…+10 sample grid. A clock shift acts on all nine sw061b trips together.
  Keep every eligibility failure visible. If the original fifth click loses
  eligibility, give scores for the remaining eligible decisions with their
  denominator and do not claim a valid fixed-45 score for that shift.
  Also isolate each target on the 45 original decisions, holding the others fixed.
* Check same-tag annotation copies with the original unique onset tolerance
  (1 ms). Report exact REC matches separately. For the known truncated
  sw061b00 key, also require a unique same-tag onset in both tables and show
  the original recording name. See [the earlier recording correction](../theories/failed/local-turn.md).
  Check whether another sw061 tag has annotated starts before trying to link.
  Do not infer a second view from a pressure file. For the first five clicks,
  count other-row marks inside the opening and screen competing marks within
  2 ms as in paired_descent.py. No reassignment or forced match.
* Shortening or lengthening the span hypothetically must preserve click
  order. If a last-click-only change is impossible, say so and use uniform
  scaling of the first four gaps anchored at onset as a numerical scenario.
  Keep all other decisions fixed. Separate a class switch, a change in
  eligibility, and an actual timing discrepancy. Do not infer physical
  measurement accuracy from these tests.

## The March 2 overlap, after checking the single-mark bound

Exploratory follow-up on S01 1197/1198 at 18852.6096 s on sw061b003.
Already seen before this extension: both rows, their gaps, roles, S19A
pulse intervals, the S2B inventory for these IDs, the one-mark bound,
the W02 outcomes and previous S07 placements. A shorter opening for the
putative wearer could remove one sound miss. Keep the W02 rule, pressure
processing, score and 45 original trips above. No new date or recipient.

* Join S01 to S19A and S81A by unique tag/onset within 1 ms as above.
  Check both sequences, roles, coda numbers and all available within-click
  pulse intervals (IPI). Treat these as related annotations. Keep the IPI
  attached to its mark. Compare with the nearest earlier and later complete
  five-click calls per role in the same S01 REC, excluding this pair.
  As a diagnostic only, sum absolute deviations from each role's flanking
  median over all ten marks. Report ties and the best switching alternative.
  No fitting or decision by IPI. IPI may have informed the original labels.
* Enumerate every chronological five versus five assignment of the ten
  existing marks. Count switches by number of exchanged pairs. Separate
  both original starts fixed, wearer's start fixed, and unrestricted.
  Identify which original marks a minimal exchange must move. Include a
  complete role swap and one-way single transfers separately. Four clicks
  lose eligibility. Do not invent a replacement trip or treat 1198 as an
  additional trip. Recompute speed at each onset, fifth-click eligibility
  and outcome from S06. A switch matters if it changes the original score.
  Counts are possibilities, never probabilities or corrected labels.
* Seek the original waveform. Search all 1,501 S07 clips at arbitrary
  offsets for each five-mark pattern and the ten together. Use the broad
  energy filter in recipient/wham.py, sum channels, 100 times median
  energy, peaks separated by at least 4 ms. Anchor on each peak and allow
  ±2 ms for every other mark. Include reversed gaps and a known same-tag
  positive (S01 58 in clip 1260). Check S2B spectra with the existing
  recipient/spectra.py identification rule and its calibration exclusion.
  Verify ordered matches by click offsets agreeing within 1 ms. Timing
  alone cannot identify the recording. Without an authenticated waveform
  leave actual assignment errors unresolved. No relabeling or publication
  of raw data.

### Follow-up after the waveform screen

The five-mark searches both returned clips 1227 and 1255, but no clip
matched all ten marks. Both IDs are in the calibration block excluded
by recipient/spectra.py. Report the planned search separately. Measure
the relative onsets of both patterns in these files and apply the same
spectral rule separately to all excluded 120 kHz clips. Check for 6108
and for other ordered coda matches in those two files. This is a source
lookup, with no change to either the spectral thresholds or W02.

### What if the counts were wrong too?

After seeing the single transfers and five-versus-five counts, check
the minimal number of one-way changes if the series sizes may change.
Keep every time fixed. Move each pair of B marks to A without moving
any back (seven versus three), report the resulting first five and
repeat the pressure and score checks. Include a summary for both starts
fixed. This supplements the planned comparisons. No actual correction.
After finding identical 242.8 ms delays in two clips we also compared
their shared stereo samples directly to check for duplication.
