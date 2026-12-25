# Does similarity of two opening intervals help predict repetition of a change?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[Screen plan](https://github.com/weals-theater/whales2human/blob/92849d7544da059ff29b9086e06ce9f4912a5601/experiments/cue-tests/continuation.md).
Selected after 50 tests. Cross-archive error on the same rows fell
from .147903 to .138241 in Dominica and .251635 to .188906 in the
Pacific. New controls unseen. Unlike #859 and #873 this is about
a change inside the same coda. No type labels or between-call match.

Use the same S01 DominicaCodas and S02 v2 sources and SHA-256 values
as T-880. Ignore categories. Require valid date, at least six clicks,
positive finite first five intervals. Retain dates with ≥2 eligible
rows. Denote log gaps in seconds by a,b,c,d,e and log time to click
five relative to click one by t. At mark five forecast
y = −abs(abs(a−b)−abs(d−e)) with extra cue −abs(a−d).
The target shares observed inputs with the cue. An apparent gain
might persist without information specific to e. This is conditional
on six marks. No inference of a response, sender identity or endpoint.

Fit on the opposite archive only, for both directions. Use the
screen's ridge on a,b,c,d,t (training population SD, free intercept,
penalty 10). Repeat with abs(a−b), abs(c−d) and abs(b−c) added to
both models. Compare each with and without the extra cue. Score mean
absolute errors by date, dates equally. As a rival predict the median
of 25 targets formed from each case's own a,b,d and donor e values
from the opposite archive. Choose nearest neighbors by squared
Euclidean distance on d,t standardized by the training SD, ties by
earliest row. Compare the stronger cue model to the stronger
baseline and the donor median. For a placebo score the same two
strong models against all 25 surrogate targets per test call. Compare
gain from adding the cue on real vs surrogate outcomes. A donor e can
come from a training row, so this diagnostic need not be unbiased.

Retire the added forecast if it fails to beat either rival on
either collection. Retire specificity if improvement over the
stronger baseline does not exceed the placebo gain on either.
Require ≥1% improvement over both rivals, all date omissions and
95% date bootstrap lower bounds positive for both advantages
and real minus surrogate gain on each archive to advance. Otherwise
open. Use 10,000 bootstrap samples with predictions fixed. Show a
counterexample and check selection, forecasts and donors separately.
