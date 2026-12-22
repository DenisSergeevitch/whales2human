# Do four early timing patterns survive new transfer tests?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [screen](https://github.com/weals-theater/whales2human/tree/aa0997dc77bf27d6026db6554f929beee4d34ee8/experiments/response-screen/regions)
left four questions open. All beat the linear baseline on Dominica
and Pacific data but lost to a training constant in at least one
direction. We have seen [other outcomes](https://github.com/DenisSergeevitch/whales2human/pull/915)
and sample sizes on all four archives. We have not seen the new
scores. Do these features add useful information over a smoother
description of the same opening, including on the Mediterranean
and Galápagos data?

At mark five of a call with eight or more marks use known gaps
A,B,C,D only. Forecast the property of E,F,G corresponding to
the same property of B,C,D. Use the four locked formulas for turn,
compression, threshold and grid from the screen. Use source decimals
for strict comparisons. A remains the threshold in both triples.
Expect positive coefficients. There is no assigned second caller.
This tests timing within a call and assumes the marked continuation.

Use [T-915 eligibility](https://github.com/weals-theater/whales2human/blob/50d920e0085c6fa5164f0ad835d8891e366e531e/experiments/trio-majority-plan.md)
and split, including a repeat with the 10 ms floor. Train separately
on S01 and S02. Evaluate on the other plus S782M and S03 (excluding
all S02 dates from S03). Keep dates with two or more eligible calls.
Use the screen's log-gap baseline, adding the squares and six pair
products of the four log gaps centered by training means. Compare
with and without each feature, training prevalence or median, and
the cue displaced by floor(n/2) within a test date in source order.
Use training population scaling, ridge 10, free intercept, Brier
with clipping for turn and threshold, absolute error otherwise.
Average within dates, then over dates. Reproduce the original two
directions without the added polynomial terms. Independently check
all transfers. Show misses, date omissions and 95% limits using
9,999 resamples of scored dates, seed 41915.

Require 30 calls, five dates, at least eight of each binary outcome.
Retire a broad transfer if, on a supported Mediterranean or Galápagos
test, the slope is nonpositive or the augmented model ties or loses
to any comparison. Advance only with both destinations supported,
at least 1% lower loss than each control in all four new transfers,
positive lower bounds, all omissions positive and wins in each
supported floor repeat. Otherwise keep open. None of the old
training or test records is reserved for confirmation.
