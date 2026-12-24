# Does peak level sort overlapping endings on May mono recordings?

@alitsvin with Codex. Exploratory transfer after #1453 assigned 35/35 by
level on one 2015 stereo deployment. Timing support and role mix in May
were seen before this plan. No new assignment scores yet. #1382 supplied
ends in synthetic mixtures and recovered two type labels. Here hide the
two ending assignments in real overlaps. Persistent level contrast, noise
or annotation practice could explain success without identifying a whale.

Use [S04](../SOURCES.md#s04-may-recordings), all 27 launch files on May 20
and 23, 2018. Verify inputs.sha256 and may-audio.sha256. Exclude overlapping
views sw140b 19, 21, 26. The recordings differ from #1453 but have been
studied here before. Keep each date together. No training. Use Sheet1,
declared count and all numeric arrivals from column five onward. Round
to nearest sample at 60 kHz. Require complete, strictly increasing marks
within the file. Pair rows within one file whose spans intersect.

At the end of both rows supply two labelled prefixes and an unordered
pair of endpoints, exactly one per row. Take each row's last two marks
strictly before the earlier ending minus 3 ms. Require all six marks at
least 3 ms from every other row's marks including incomplete rows, and
at least 12 ms inside the recording. Search ±2 ms inclusive for the
earliest absolute maximum after a fourth-order Butterworth bandpass,
2–22.5 kHz, forward and reverse over the full mono file. The upper limit
preserves #914's fraction of Nyquist. Reject a pair for any shared peak,
raw absolute amplitude ≥0.999 within ±0.5 ms of a peak or a filtered
peak ≤10 times the file median absolute filtered sample. Report losses
in that order. No stereo correlation gate is possible.

Compare two one-to-one assignments by summed squared error. Predict each
row's final log peak by the mean of its two prefix log peaks. For timing,
add the last prefix gap to the second mark. Use sample units. Half credit
on equal costs. No Focal, IPI, duration or worksheet intensity features.
Report hits by date and file, pooled and equally weighted dates, and
after removing each file. Require ≥15 scored pairs on each date, else
inconclusive. Require level accuracy >75% and gain >5 percentage points
over timing on each date plus positive pooled gain after any one file
deletion. Otherwise retire the transfer rule.

Report counts and scores by opposite, both zero, both one or any missing
Focal, and by absolute prefix contrast ≤6 vs >6 dB (20 log10 amplitude).
Recheck after excluding missing roles, then also excluding disputed
sw140b 27 and sw143a 8, and separately on missing roles alone. Unknown
marks may still contaminate peaks. Check a stricter 5 ms isolation rule
against recorded marks, and separately allow weak peaks while retaining
the clipping gate. For a no-row-reuse sensitivity take eligible pairs
greedily per file by earlier end then ascending row numbers. None of
these diagnostics changes the primary test. This evaluates worksheet
agreement only. Independent annotation and localized sources would be
needed to test actual emission or communication.
