# Are there additional crossings on other tags?

T-887 · 21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Can intervening A predict a property of a returning wearer's third
gap, at B mark three given a fourth? We know 8/72 [median crossings](../theories/current/fourth-cross.md),
3/72 [strict maxima](https://github.com/DenisSergeevitch/whales2human/pull/894)
and sparse May results. T-897 and preliminary eligibility checks
indicate 18 alternate triples on five dates before the date floor.
We have not scored these alternate outcomes. Recording on another
animal on a previously seen day does not add an independent date.

Keep [the S19A gates](fourth-cross-plan.md) but take every other
tag per date in turn. Keep the competing credit veto against all
original tags. Form local P–A–B triples before exclusions. Train
on primary cases on other dates, preserving the earlier two-case
training date floor. No May data. Keep singleton test dates in
the main forecast, skip them for the same-day substitution and
repeat restricted to dates with two or more cases. Separately
veto any of P,A,B with an equal-length copy within 2 ms at every
gap on another tag regardless of role. Never pool clocks.

Test median crossing (third gap above the median of P's first three)
and strict maximum (third exceeds both preceding gaps in its own
call). Add the analogous category of A. Reuse the stronger baselines
from T-887 (19 predictors) and T-894 (20), ridge 10, training scaling,
free intercept and clipped Brier. Compare training prevalence and
substitute each other A on the same date into the cue, keeping P,B
and baseline fixed. Average substitute losses. Weight dates equally.
Report misses, date omissions, 9,999 resamples of scored dates (seed
40887) and independent verification.

Keep the 30-case, five-date and eight-per-class floors to decide,
plus five switchable cues to interpret substitution. Retire in
supported data for failing to beat baseline, prevalence or supported
substitution. Require ≥1% gain over all, positive omissions and lower
95% bounds and supported gains in both restrictions to advance.
Otherwise open. Sparse data already preclude confirmation. The aim
is to find out how many usable events these views add. No inference
of hearing or intention. Prior results stand.
