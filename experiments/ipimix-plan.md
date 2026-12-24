# Do two pulse bands behave like two recurring click streams?

@weals-theater with OpenAI Codex · 2026-12-21

Learn two spacing bands in the first half of each S120 segment. Test predictive density, band continuity, separate timing and adaptive occupancy. #120 and #301 studied timing of upcoming marks. This test conditions on an observed mark and models its interval band.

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

Use 128 consecutive marks per set. On the first 64 fit one normal
component and a two-component model by minimizing within-class sum
of squares over splits of sorted P, requiring ≥12 marks on each side
and no tie across the cut. Take earliest cut on loss rounded to ten
decimals. Require centers ≥.40 ms apart. Use empirical component
weights and population standard deviations floored at .05 ms. Define
band labels for all marks by nearest fitted center, ties to low. There
is no physical assignment. Early and late halves can have different
source mixtures. In the last 64 marks, test the following separately.

- **H1.** Two bands predict P density better than a diffuse background.
  Require a ≥.05 nat per mark gain in mean log density over both a
  single normal and a Gaussian kernel mixture centered at each of
  the first 64 values with fixed .10 ms bandwidth. Use untruncated
  densities. Count marks.
- **H2.** The previous band should predict the current one. Estimate
  transition probabilities from the first 64 adjacent labels with
  one count added per cell. Require ≥.01 mean Brier error reduction
  versus both the training marginal (one added per class) and the
  reversed transition matrix fitted on time-reversed training labels.
  Include last training label as context for first test mark. An
  approximately reversible sequence could foil this directional test.
- **H3.** On seeing a new time, before opening its P, choose the band
  whose elapsed time since its last mark is nearest its own median
  training return interval in absolute log ratio. Require accuracy
  ≥60% and ≥5 percentage points over each of last label and the
  band least recently seen. Use earlier marks available at that
  instant only. Resolve equal errors in favor of the last label.
- **H4.** Occupancy may drift even when a stationary transition rule
  fails. Forecast the high fraction in each of four successive groups
  of 16 test marks using the high fraction of the last 16 observed.
  Require ≥5% lower mean absolute error than both the training
  fraction and the high fraction over all preceding marks of the set.
  Count groups of 16. No smoothing for this aggregate target.

H2–H3 count marks. The two-state reversal control in H2 can be very
strong because in a finite binary sequence the off-diagonal counts
differ by at most one. Quantify that limitation. Never count a passed
density or fraction check as evidence for multiple callers.
