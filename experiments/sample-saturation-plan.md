# Can rare labels predict the yield of the second week?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

[Hersh et al. S02](../SOURCES.md#s02-pacific-codas) v2.
[#782](https://github.com/DenisSergeevitch/whales2human/pull/782)
asked which type repeats. Here the target is the count of distinct
(length, supplied type) labels added in the second week. An earlier
coverage audit found seven clan × area × year strata with observations
in both weeks, only two with two days each. No yields scored.

Require complete dates matching year, known clan and type, lengths
3–10, positive intervals. In file order remove later copies within
strictly 2 ms on every interval at the same date and length. Also run
without this screen. Anchor each stratum at its first eligible date.
Use days 0–6 and 7–13. Let n be the smaller call count. To obtain
the same effort across forecasts cap n at the largest equal-week
sample size available in at least two other calendar years (one
other stratum per year suffices). Skip if zero. This conditions on
sample sizes, not future labels.

Use the first n rows per week in file order. Let a and b count types
seen exactly once and twice in week one. Predict
k(1−exp(−a/k)), with smoothed k=a(a+1)/(2(b+1)), or zero for a=0.
Compare resampling observed labels (zero new) and the median actual
gain over other years at that same n (one median per year before
pooling). Other years can be later. Average absolute errors by
stratum then equally by calendar year. Require ≥6 years, ≥3 areas,
strict gains against both controls, surviving any one year omission.
A supported miss retires the prediction, less coverage leaves it open.

Show errors, paired uncertainty, an independent calculation and
sensitivity to using the last n rows and to evaluating only strata
with two dates in each week against unchanged training data.
Recorded forms reflect survey and assignment choices. Counts cannot
establish the biological repertoire or a caller's intentions.
