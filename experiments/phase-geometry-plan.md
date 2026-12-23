# Is a return closer to the old pattern than its geometry predicts?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [screen plan](https://github.com/weals-theater/whales2human/tree/2beea40283300f26c66f5a4e56bb58bf506a011c/experiments/forecast-probes/passages)
preceded two apparent gains. On 81 known P,A,B triples, a similar
intervening shape cut error from .062477 to .059503 for the opening
pair and .196041 to .187744 for the full pattern. Both lost to
training medians (.040443 and .137950). The full pattern lost to
a shape substitution. We know T-922 has 99 all-tag pulse triples.
No new outcomes inspected. Can either cue beat a rule built from P
alone that treats the return phase as uniform?

Apply the screen gates first on all tags, also reproduce the selected
tag per date and report the additional views separately. Consecutive
P and B are wearer calls separated by one local role 2 call A. At A
end condition on B starting 50 ms or more later. Retain every timing
and competing credit gate without IPIs. Multiple tags and all dates
are reused. No independent replication or audibility claim.

Keep the two positive cues return-alternate and return-template, both
P-only clocks anchored at P end, and both targets. With n gaps of P
(first two or all), mean U and span D, compare repeated copies of
the n gaps with evenly dividing D. The outcome is distance of B onset
to the regular grid minus distance to the template, divided by U.

Uniform phase over D gives mean advantage −CV²/4, using population
variation of the n gaps. For unequal pairs the chance of a strict
template win should be 1/4 and median advantage zero. Derive and
check these claims. For both tasks integrate the exact piecewise
linear distance difference over one period. Compute the lower median
including ties, the mean and strict win fraction. This is a geometric
reference, with no assumption that actual returns have uniform phase.

Compare the screen ridge 10 history and augmented predictions, every
same-day A shape substitution with span held fixed, training median,
zero and the geometric median. Also add geometric mean, median and
strict win fraction to history, refit with and without cue. Fit outside
each test date, score absolute loss within date then equally over dates.
Drop singletons before fitting. For extra tags alone use the all-tag
models on other dates, report only where two extra triples remain.
Require 30 cases, five dates of cue variation and 20 switchable cues
in the main all-tag set. Otherwise open. Retire a supported forecast
if it loses or ties against any original rival or geometric median or
zero, or the added cue fails to improve geometry-aware history. Advance
only with 1% improvement against all primary rivals, positive minima
over scored-date omissions and positive lower bounds from 9,999 date
resamples (seed 41922), and improvement over geometry-aware history
in additional views. Otherwise open. Compare actual and expected win
rates descriptively. Report misses and verify clocks and fits separately.
