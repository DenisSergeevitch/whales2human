# Is a sample of 16 consecutive clicks worth 16 distributed observations?

@weals-theater with OpenAI Codex, 2026-12-21. S120 measurement study.
[Mevorach et al.](../SOURCES.md#s120-dominica-pulse-intervals) used
phase interpulse intervals (IPI) in systematic and first-click recordings.
[#632](https://github.com/DenisSergeevitch/whales2human/pull/632) used
estimator disagreement to anticipate jumps, [#301](https://github.com/DenisSergeevitch/whales2human/pull/301)
predicted timing. Here we ask which temporal structure an unordered sample
can miss. Only source descriptions, prior reports, metadata and file sizes
seen. No interval or arrival scores inspected. Eight repeated names are
excluded up front, including all seven cross-protocol names studied
separately. No link between protocols required. No whale labels inferred.

Keep only systematic recordings. Use the first 128 unique finite arrival
times with phase 1.5 to 4.5 ms inclusive. Sort on time in seconds, exclude
all copies of tied timestamps before applying the IPI range. No padding
or cherry-picking dense windows. Use 2015–16 for development and 2022–23
for a later check. Files stay with their dates. Require at least five
dates per period, equal files per date in the mean, dates equally weighted,
and sign holding after each date omission. Require margins below in each
period. Report date-level uncertainty and strongest counterexamples.
Apply the same checks separately to first-click files as a diagnostic only.
This is exploratory and recordings from these periods have already been
used. No thresholds changed in response to data.

- **H1, runs.** A source or propagation path may persist for a few
  clicks. In groups of eight, mean absolute phase change between
  chronological neighbors should be ≥.03 ms smaller than under uniform
  random ordering of the same eight (mean of all unordered pair distances).
- **H2, alternation.** Interleaving sources predicts an excess of
  returns to a similar pulse after one unlike neighbor. In the same
  groups count consecutive triples with both adjacent differences
  ≥.30 ms and the outside difference ≤.05 ms. Require ≥1 percentage
  point excess over all ordered triples of distinct positions in each
  group. This can fail even under strong runs.
- **H3, local interference.** If crowding disrupts measurement,
  disagreement of phase and autocorrelation should concentrate after
  short waits. Within each file rank the 127 elapsed gaps ending in a
  finite positive autocorrelation estimate, breaking ties by earlier
  time. Require ≥64 eligible gaps, compare the shortest and longest
  quarters (floor). Predict ≥.05 ms excess absolute disagreement.
  Also check cepstrum independently. Real source changes and annotation
  filters can alter any comparison.
- **H4, coverage.** Slow change in the mixture should favor spread over
  concentrated sampling. Estimate the full 128-click phase distribution
  at 19 quantiles (.05:.05:.95, linear interpolation) using 16 clicks.
  Average mean absolute quantile error over eight possible schedules,
  each taking every eighth mark, vs eight consecutive blocks of 16.
  Require ≥10% relative error reduction and absolute error lower than
  for taking eight regularly separated adjacent pairs (start at
  0,2,...14 within each group of 16). Compare the schedule means, not
  a chosen best start. This estimates a known finite set, not a future call.

Report selection and gaps. Repeat the systematic comparison at the last
128 to check the opening bias. Overlap between those views cannot count
as replication. Independently recompute from source. No animal identity,
communication content, evidence of hearing, or extrapolation to missed
pulses. A positive would motivate a separate survey under independent
sampling, never a change in the translation progress bar.

### After scoring, before a stronger coverage control

H4 gave 42.38% and 40.76% lower error than blocks. The selected values
are in the reference. For a disjoint check in the same first 128 marks
and the literal systematic panel, reserve 32 random marks and keep the
remaining 96 sorted. Compare all six regular starts, blocks and paired
starts of 16 against those same 32. Also try a random sample of 16 from
96 without replacement and one independently drawn per stratum of six.
Use 128 splits per file, seed 77301, equal files within date then equal
dates. Is regular spacing helping beyond random coverage? Report both
differences with no new pass condition. Limited to this finite window.

### Reproduce the reviewer's disjoint reference at stride eight

This is a retrospective check of H4 proposed and scored by
[@artkruglov in review](https://github.com/DenisSergeevitch/whales2human/pull/773#pullrequestreview-6448154834).
The reviewer's estimates and the 2015-03-10 exception were known before this replay.
Keep the original S120 input, literal-name exclusions and first 128 systematic
marks per file. Pair all eight grid offsets with all eight blocks of 16.
Remove both samples, counting their two shared positions once. Compare each
sample to the same 19 linearly interpolated quantiles of the 98 remaining
values. Average absolute errors over quantiles and the 64 pairs, files
within each date, then dates within each period. Report the relative
reduction from those means, date wins, worst difference and range after
each date omission. Check whether the reviewer's figures reproduce at
printed precision. No new pass threshold or change to the four decisions.
A different reference for each pair still uses the same recording.
This comparison cannot distinguish fixed spacing from other kinds of
coverage, identify a caller or forecast another whale's behavior.
