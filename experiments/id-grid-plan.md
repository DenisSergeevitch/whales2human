# Does a parabolic lag survive a change of sample rate?

@alitsvin with Codex. Exploratory after #1430 on S07 and the published
S04 checks. [#615](../theories/failed/raw-ipi.md) tested worksheet
agreement, [#748](../theories/current/audio-ipi.md) refined envelope
lags, #1119 interpolated spectral peaks and #1140 planted stereo paths.
Here test the strongest raw autocorrelation delay against a dense reading
of the same band-limited sound. A wrong local maximum can dominate a
small rounding gain. This is a measurement check only. No known emitter,
recipient, behavior, propagation delay or biological IPI is assumed.

## Frozen material

Use [S04](../SOURCES.md#s04-may-recordings), Gubnitsky et al., 60 kHz
mono FLACs and Sheet1, verified against inputs.sha256, may-audio.sha256
and sensor-shape.sha256. Use all locally paired files below. No fit or
reserved dates. Treat each date as one encounter.

- May 20 2018: sw140a 2, 3, 15, 16 and sw140b 11, 12, 13, 14, 25.
- May 23 2018: sw143a 1 through 7 and 9.
- Only for a channel diagnostic use sw140b 19 and 21, simultaneous
  with a15 and a16 respectively. No May 23 second tag is available.

Use the first four strictly increasing marked arrivals per row, regardless
of role and worksheet IPI. Round cues to native samples. Exclude another
mark within 10 ms of any chosen cue, incomplete windows, constant windows
and any absolute signed 16-bit value ≥32735 in the padded windows.
Count exclusions by file. Never select by proximity to a reference.

## Measurement

For each cue take [−2,8) ms plus 10 ms padding on each side.
Low-pass the padded signal once at 18 kHz with a 121-tap symmetric
Hann FIR, centered convolution. From this common native signal generate
44.1 kHz (147/200) and 1.2 MHz (20/1) using SciPy resample_poly defaults.
Crop the central 10 ms on each grid, also at native rate. At window end
subtract each click mean and average four absolute linear autocorrelations,
each divided by its zero-lag value. Search 2–5 ms inclusive on each grid.
Take the earliest maximum. Reference is the dense integer maximum.
At both lower rates compare integer and three-point parabolic maxima
on the same peak, offset capped at half a sample, zero at boundaries
or flat curvature. No refinement of the dense reference.

Report absolute errors in microseconds per row, means and medians per
file and date and counts above 50 µs and 100 µs as proxies for selecting
another peak. These thresholds cannot establish a full physical cycle.
Primary criterion at 44.1 kHz: reduce mean absolute error by ≥1 µs on
each date with equal file weights, maintain positive gain after deleting
each file in turn within its date, and do not increase the pooled count
above 100 µs on either date. Otherwise retire. Require ≥20 rows across
≥2 nonempty files per date or call inconclusive. Include all gross errors.
Report native results as a control, plus 44.1 kHz with the parabolic
offset sign reversed to test whether its direction matters.

## Checks

Generate a 60 kHz analytic pulse cos(2π·8000t) exp(−0.5(t/0.00006)²)
centered at the cue and a 0.6-scale replica delayed by 3100 + 5j µs
for j=0..19, with each polarity. Repeat four times per case. Compare
all grids to the known delay. Require smaller 44.1 kHz mean error after
interpolation and dense mean error below 1 µs before interpreting audio.

For the overlapping pairs require unique reciprocal worksheet matches
within the file pair with the first three inter-click gaps each within
2 ms and both rows eligible. Only if ≥20 pairs total and ≥5 per window,
compare 44.1 kHz integer and refined lags to the other receiver's dense
lag in both directions. Report otherwise only support. This one-date
diagnostic mixes channel, noise and path effects. A positive primary
result still needs independent instruments and calibrated known pulses.

Replay with `python3 -IB experiments/id_grid.py ../inputs`.

## Post-score screen for ambiguous peaks

Exploratory after seeing the 22 refined errors above 50 µs and four
above 100 µs in b4418061c. Adapt the competing-peak idea of
[#1140](../theories/failed/coda-1140.md) to the same 216 measured
rows. This offline screen ranks a completed file. The primary cohort's
native clipping and mark exclusions remain fixed. Neither dense nor
native lag, error, role or worksheet delay can enter a ranking.

On the 44.1 kHz mean absolute normalized autocorrelation alone, use the
same integer maximum in 2–5 ms. Subtract the height of the highest
other local maximum at least 50 µs away (at least three samples).
Include one-sided endpoints and take the first index of a plateau
(strictly above left and at least as high as right). Use zero for
a missing competitor. Compare this absolute difference to the height
of the winning bin alone. Withhold the lowest floor(N/4) in each file
under each rule, breaking ties by withholding earlier sheet rows first.
Small files may retain all rows. No tuning or alternate budgets.

Report support and retained refined errors strictly above 50 and
100 µs by file and date against both full coverage and matched strength.
Require fewer retained errors above 50 µs than strength on each date,
a strict pooled advantage after deleting any one file, and no increase
above 100 µs versus strength on either date. Otherwise retire. Require
the frozen cohort and counts or stop. A similar-looking alternative
peak can reflect channel noise. The outcome is same-waveform numerical
agreement and cannot establish the correct physical delay.

## Additional files after the first two screens

The public folder exposed 11 additional audio files. No outcomes on
these files have been inspected for this study. Keep the exact rules
above on the 10 remaining launch recordings, sw140b 7, 8, 27, 28,
30, 31, 33, 36, 38 and sw143a 8. Exclude b26 from the primary analysis
as an overlapping view. Report support, individual file errors and
results aggregated over new files only. Require positive equal-file
interpolation gain, no increase above 100 µs, and fewer misses over
50 µs with margin than with height, with no increase over 100 µs.
Report date strata separately. Only one new May 23 file is available.
Check all leave-file-out differences. Sparse or empty files stay visible.
These are additional files on the same two dates, not independent days.
Do not alter the original 17-file screen or the paired analysis.

## Post hoc cross-receiver diagnostic at individual click positions

The original four-click gate failed at 4 + 8 paired rows. Leave it
closed. After seeing that support, the numerical results and #1185,
test a different question. On a completed pair of files does a clear
peak on one tag select individual delay measurements that agree better
with the other tag than selection by peak height? Path differences and
echoes may dominate even a numerically unambiguous peak.

Use one spent date, 20 May 2018. Freeze [#1185](caller-anchor-plan.md)
worksheet-only links on a15/b19 and a16/b21, built before waveform
screening. Pair by click index. Keep a position only if both views pass
the original isolation, bounds, constant and rail rules independently
at this position. No role, intensity, worksheet IPI or lag agreement
filter. The support audit saw 42/56 and 43/55 joint positions across
8 and 13 nonempty links. Require these counts. There is no independent
day or verified source.

Apply the original FIR, resampling, lag and margin calculations to
one window at a time. In each direction separately rank eligible
positions within the file by source 44.1 kHz margin or height only.
Drop the lowest floor(N/4), breaking ties by earlier source row then
earlier position. Compare the source parabolic lag with the opposite
tag's dense lag. Report mean absolute disagreement and counts above
50 and 100 µs for all, height and margin in each window and direction.
Rebuild both rankings after removing each nonempty link in turn.

Only flag possible transfer if margin retains fewer disagreements
above 50 µs than height in all four comparisons and every link
deletion, with no increase above 100 µs in the four comparisons.
As a specificity diagnostic on links with at least two usable
positions, compare aligned mean absolute disagreement to the mean
across all nonzero cyclic shifts of the opposite readings within
each link. Keep source selections fixed and weight retained clicks
equally. This diagnostic cannot distinguish stable pulse spacing
within a series from shared channel effects. No events are independent
replications of a receiver change.
