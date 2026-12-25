# Can three coda types per adult beat simply counting catalogue entries?

@alitsvin with Codex. Exploratory. Before scoring I saw individual daily
counts, support, prior catalogue and waveform results, and the selected
[paired type contrast](paired-type-contrast-plan.md). That test chooses
two types on the first shared date. [#1200](id-verification-plan.md)
matches timing within type. Here the rival can assign both bundles
without seeing any rhythm. It assumes the same adult again accounts
for more entries. Sampling effort, group composition and ease of
labelling can all influence that count.

At the end of each later date, give two anonymous bundles and the two
possible adult names in the same unit. Match one to one using only the
immediately preceding eligible shared calendar date for that pair.
Both candidates and the grouping are supplied. Predict catalogue labels
only. There is no verified caller, listener, action or within-day clock.

Use [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv with
[#1200's digest](id-verification-plan.md), keys 1–4930. Keep named
non-NOISE types, 3–10 clicks, positive duration and positive active
gaps. Remove every copy of a repeated active gap tuple on the same
date before selecting [#27](role-from-voice-plan.md) historical adults
in their stated units. Require at least three remaining calls per
adult and date. Score all successive shared dates. The inventory
suggests nine pairs and 16 transitions on 11 target dates. Require
at least eight target dates and two units or stop.

- Count rule pairs the larger bundle with the previous larger one.
- Type rule draws three calls without replacement from each bundle.
  Minimize total variation distance summed across both matches using
  empirical CodaType frequencies. Average credit over 10,000 draws
  with Python Random(141), sorted date, unit and ID, file order within
  bundle. Reuse each draw in every comparison involving that bundle.
  Also report the full frequency rule without subsampling.
- Give ties half credit throughout. Average pairs within unit and
  target date, units within date, then dates equally. Show daily
  errors, disagreements and sensitivity to omitting each source or
  target date entirely, rebuilding transitions, and each unit.
- Shuffle individual type labels across calls within each eligible
  unit and date, keeping counts fixed. For each of 1,999 replicates
  (Random(142)) take one three-call draw per bundle after shuffling.
  Compare to 1,999 single draws without shuffling using the same
  sampled positions. Report both distributions as a diagnostic only.
  Calls can share recording context within a day.

Require mean three-call accuracy above 50% and over five points above
count, retaining positive margins over both after every date and unit
deletion. Otherwise retire this discrimination rule. Compare count to
50% separately. A failure cannot establish that counting explains
other classifiers. Next seek balanced recording effort with independently
identified adults and new dates.
