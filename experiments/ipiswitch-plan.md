# Can a phase change identified on odd clicks predict a step on even clicks?

@weals-theater with OpenAI Codex · 2026-12-21

Find a single boundary on odd marks in S120. Compare step, trend, signed cross-estimator change, timing breaks and transition width on held-out marks. #773 studied sampling effort and #632 a one-click jump warning. Here we challenge an abrupt regime shift.

[S120](../SOURCES.md#s120-dominica-pulse-intervals), pinned workbook.
Exploratory. Previous work, including #772 and #773, exposed sample sizes,
selection problems and other summaries. I have not scored these contrasts.
Use only systematic files. Trim name whitespace and reject every name
occurring in more than one sheet/year/protocol/date group across the
whole workbook. Within file keep unique finite arrival times in order,
dropping *all* ties before requiring a phase interpulse interval (P)
of 1.5–4.5 ms and finite positive cepstral (C) and autocorrelation (A)
estimates. Partition from the start. Discard each incomplete tail.
Consecutive marks mean consecutive retained rows. No gap implies silence.

Average eligible comparisons within file, then files within day, then
dates equally. Assess each prediction separately in 2015–16 and 2022–23.
Require ≥100 eligible comparisons on ≥5 dates per period, otherwise
inconclusive. Require every stated margin in both periods, and positive
leads over all stated rivals on omission of any one day. Show date
uncertainty, counterexamples and a separate implementation check. No
independent recordings, raw waveform, named callers, listener, hearing,
response or identity claim. All thresholds fixed now.

One comparison per complete set of 64. Number from one. Use 32 odd
marks as a discovery lane X and the interleaved 32 even marks as a
validation lane Y. Select the split after j positions in X, j=8..24,
minimizing total within-side squared P deviations from the two means.
Take earliest tie (loss rounded to 10 decimal places). Require an
absolute shift of at least .20 ms. These are retrospective partitions.
Even marks remain paired to the preceding odd marks by index.

- **H1.** The split reflects a durable level change. Assign the X-side
  means to corresponding Y positions. Mean square error on Y must be
  ≥3% lower than *both* one X mean and a linear least-squares trend
  fit on X positions 1..32, evaluated at the same positions. Smooth
  drift or overfitting the largest fluctuation could beat this rule.
- **H2.** A physical change may affect more than one estimator. The
  mean of C and A on Y should shift in the same direction as X phase
  in ≥60% of windows (half for ties) and ≥5 points more than cycling
  the Y channel by 16. Shared processing limits interpretation.
- **H3.** A break in marked activity could mark the boundary. Compare
  the elapsed time between Y positions j and j+1 to the six matched
  spans at offsets ±1, ±2, ±3. Require ≥60% pair wins, half ties.
  This is a rank contrast against 50% with each window equally
  weighted. Missed marks can increase these elapsed times.
- **H4.** If the change is sharp, near the boundary the step should
  beat a ramp. At positions j−3 through j+4 compare squared phase
  errors to a straight ramp with the same X endpoint levels from
  position j−4 to j+5. Require ≥5% reduction. Unlike H1 this tests
  only the width of the transition with both levels kept identical.

No images or acoustic material assigned to individuals. Distinct
sources, range, instrument changes and selection remain alternatives.
