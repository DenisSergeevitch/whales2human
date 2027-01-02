# When several reviewers struggle with the same gap

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Question and prior knowledge

Did a true two-state sequence alternate more or less often than
a random permutation of the same state counts? Window selection,
missed events and mistakes in the surviving labels can all change
an observed answer. [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
provides the count contrast. [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
motivates recovering the underlying switching parameter. Follow
[the exact-check setting of #4245](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/sharp.md)
and [its noisy extension](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/noise.md).
The latter assumes all gaps share one pair of response rates. A faint
missed event might fool several reviewers together.

This is exploratory mathematical work. Codex proposed the bounds,
interpolation and counterexample strategies below before writing
this plan. They are conjectures here. No new arithmetic test has
been run. All examples will be synthetic.

## Model

Use a stationary window of N successive retained binary marks, one
regime throughout. A true two-state irreducible transition is missed
or retained with mark 0 or 1. Its probabilities can depend on both
states. No false starts. Use the same eventual registration, retained
stationarity and visibility condition (nonzero consecutive mark
covariance in a regime) as in #4245. At most r ≥ 2 distinct visible
second eigenvalues λ of the true transition, possibly many regimes at
each. Test whether both strict signs occur in the visible support.
The interpretation concerns expected contrast on unselected true
blocks, with no attempt to identify any individual missed event.

A reviewer says yes for *true adjacency* with probability U unique
to that gap. U lies in [0,e] for a skipped event or more and in
[1−e,1] otherwise, for 0 < e < 1/2. Across the population of
windows and all internal gaps together, U takes at most K ≥ 2
unknown values. Allow arbitrary dependence between these values and
on the entire hidden path, regime and marks. Conditional on all
of these, the answers are independent Bernoulli draws with the
stated probabilities. A second answer may be requested for the
same gap. No external calibration. Compare exact distributions
of experiments on independently sampled windows, allowing adaptive
choice of questions inside each. Budgets are maxima per window,
including any calibration windows.

## Targets

Write n = 2r−1. I predict that all three of the following resources
suffice together.

* B = n(K−1) answers in total.
* L = 2K−1 answers permitted on a single gap.
* N = 3n+5 retained marks.

Try to prove that no smaller B or L works even with arbitrarily
many marks, and no smaller N works at B. Check what survives if
there is no finite support bound on U or if e is arbitrarily small.
Retire sharpness wherever a matching obstruction is missing.
Calibration and use of the calibration may take different windows.
Population identification alone carries no power guarantee.

## How to try to break the predictions

* Try recovering U's support from repeated reviews of a randomly
  selected gap. Interpolate the adjacency bit there. Test joint
  recovery even for strongly correlated difficulties at different
  gaps. Try singular support, one-sided laws and coinciding rates.
* Use a symmetric retained chain and change retention while moving
  mass between K response rates, keeping the first K−2 moments.
  Can an adaptive transcript use fewer than K−1 answers per
  informative gap? Try mixtures matching all through n−1 moments
  of the switching parameter. For a separate repeat obstruction,
  split 2K interlaced rates into two laws and check whether their
  different adjacency probabilities can cross a sign boundary.
* For window length try transferring the exact lower bound by
  assigning difficulty conditionally on the retained endpoints,
  mark and true adjacency. Check positivity and whether the same
  support works across all regimes. A reduction that works only
  for independent gaps is insufficient.
* Verify finite instances with standard-library rational arithmetic.
  Compare explicit binary histories and a polynomial calculation
  for r = 2, K = 3. Include K = 2 and a larger K or r as controls.
  Report a separating probability difference and a measure of how
  unstable recovery can be. Check the effect of replacing joint
  probabilities with products of marginals. Resolve any discrepancy
  before claiming a theorem.

Systematically biased inspectors on particular gaps, shared answers
even after conditioning, extra false starts, and invisible regimes
may defeat the method. No claim about behavior from a field recording.
