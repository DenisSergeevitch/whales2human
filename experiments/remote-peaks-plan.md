# Does a whole-millisecond worksheet hide changes in landmark order?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

In [#983](https://github.com/DenisSergeevitch/whales2human/pull/983)
all 20 eligible CETI23 rows already lie on a millisecond grid.
We know the zero worksheet sensitivity, the older S04 result
[#972](https://github.com/DenisSergeevitch/whales2human/pull/972)
and [#126](https://github.com/DenisSergeevitch/whales2human/pull/126)'s
peak alignment summary. No scores seen for this comparison.
Repeat the two open [#975](https://github.com/DenisSergeevitch/whales2human/pull/975)
measurements on the S62R waveforms, separate dates from S01/S02.
One marked call, first seven clicks only. No speaker or recipient
claim. No test of silence.

Use the same 12 S62R sheets, S120 day links, positives, cross-file
copy veto and two rows per date as #983, then keep that denominator
fixed. Take the strongest magnitude of a single sample within
±1.5 ms of each mark (primary) or the largest sum of 21 adjacent
squared first differences centred there. Use first maximum in
ties. Require ordered picks and each peak at least four times
the median of the same statistic 5 through 12 ms on both sides.
Check full trains after shifting the marks by ±17 ms. Keep all
original results. Repeat requiring agreement of both methods on
the change and no passing shifted train. Reject truncated windows.
A timed peak can be a reflection or another pulse.

Compare the set of longest positions among the six gaps (primary)
and count of strict interior maxima before and after rounding gaps
to 1 ms, nearest with ties upward. Also round cumulative times,
integrating over one shared uniform grid offset exactly. For each
descriptor expect at least one changed call at native waveform
precision under direct rounding with both detectors agreeing on
the change and no shifted rival. Fail to demonstrate the example
if none qualifies. Check the two outcomes against the sheet and
report each discrepancy and each date. Give bounds counting all
unusable calls as changed or unchanged. Check picks and offset
integration independently. Fewer than 30 calls cannot decide
the >1% generalization or establish transfer. No thresholds will
be retuned and no original mark corrected.
