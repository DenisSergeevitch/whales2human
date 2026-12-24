# Do overlapping file names imply overlapping measurements?

@weals-theater with OpenAI Codex, 2026-12-21. Exploratory sampling audit.
[Mevorach et al. (2025), S120](../SOURCES.md#s120-dominica-pulse-intervals)
compared systematic samples with references from selected first clicks.
[#120](https://github.com/DenisSergeevitch/whales2human/pull/120) screened
recording names, [#126](https://github.com/DenisSergeevitch/whales2human/pull/126)
linked a separate click archive. Neither answers the following within-workbook
question. I have seen the paper, prior work and the four metadata columns:
465 sheet × year × protocol × date × name groups but 457 names. Seven names
span protocols in the same sheet on the same date. Another crosses dates.
I have not compared TOAs or interval estimates. Lock all tests now.

Within each of the seven name pairs, keep finite times in seconds and
require a unique exact time in each list. Do not fit a clock. Use each
recording date once by averaging files within date, then dates. Require at
least three dates and positive leave-one-date margins vs any stated control.
Show all files with counts, shifts and failures. Include each IPI as stored
for the identity check. For distribution comparisons restrict phase IPI to
1.5 through 4.5 ms as in the paper. Never infer individual identity or hearing.

1. **Shared events.** At least half the first-click times occur exactly
   in the systematic series on average, exceeding the highest shifted
   rate (±1, ±2 and ±5 s, computed on the same denominator) by ≥.40.
   Challenge with ±1 ms tolerance and compare distinct filenames from
   the same day and sheet. Mere file reuse could instead mean disjoint
   windows. Count ambiguous hits but credit none.
2. **Same measurement.** Among exact one-to-one matches where all
   three IPI estimates exist on both sides, ≥90% agree numerically
   in all three and beat cycling the systematic vectors one place by ≥.50.
   Require five complete pairs per scored file. Reprocessing a common
   event could change the estimates. Also count phase alone.
3. **Selection.** The systematic clicks with a matching time have
   narrower phase IPI interquartile range than the other clicks in
   that file. Predict ≥.10 ms mean reduction. Compare to all nonzero
   cyclic shifts of the membership mask along time within file, requiring
   ≥.05 ms improvement over the mean shifted reduction. Require ≥10
   in-range clicks on each side, use linear quantiles. Targeted filtering
   might concentrate one spacing, or the entire recording could already
   be homogeneous. Do not infer selection criteria.
4. **Influence on profiles.** Per affected sheet and day, compare the
   19 quantiles (.05 through .95 by .05) of all in-range systematic
   and first-click phase estimates. Recompute their mean absolute
   distance after deleting exactly shared systematic times, keeping the
   first-click reference fixed. Predict a distance increase ≥.02 ms
   over a control deleting the same number by cycling each file mask
   halfway. Require ≥20 rows on both retained sides and ≥1 deletion.
   Show both untrimmed and trimmed distances. This is a new diagnostic,
   not the paper's KDE, its classifier, or evidence about its accuracy.

No training or unseen cohort. Same date, device, animal, time quantization
and path can couple measures. Never add pair counts to count independent
animals. Any result is limited to the archive. Check by a separate join,
and preserve all failures. Do not redistribute data.

### After scoring, before a wider search

The whitespace diagnostic found 354 coincident systematic times across
two sheets. Search every same-date, different-sheet file pair. Count exact
overlaps and identical three-coordinate estimates. Compare equal names
after trimming with all other names. On the J pair with 23 near-only
matches, tabulate signed offsets and stability to a narrower tolerance.
These checks describe possible dependencies and clock precision only.
They cannot rescue any of H1–H4.
