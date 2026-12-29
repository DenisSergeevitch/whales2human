# How often must a vocal-choice study open its second block?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Prospective mathematical calculation on published counts.** The closest
result is [T-3315](../../theories/failed/choice-information.md) by
@astandrik, including @abarsegov's [release comparison](../choice-information/study.md#which-ends-start-the-wait).
It bounds the total on **every** path on the same spent Dominica material.
The reservation count can be too small, yet the first-eligible immediate
release schedule reaches 642. If a new study could buy that many usable
answers in two batches, the chance of actually needing the second one
would distinguish a genuine saving from substituting a mean for a cap.
[T-944](../tempo-rounding.md#what-this-does-not-exclude) already warns
against that substitution. See [coda choice](../../theories/current/coda-choice-summary.md)
and [power](../../theories/current/chance-summary.md).

## What was already known

Read the [published schedule](../choice-information/study.md) and
[power calculation](../choice-information/bounds.md), including the
614 hard-cap and 617 independent benchmark counts. Use only
[expected.json](../choice-information/expected.json),
SHA-256 `fa75384fb330fedba21f7f6278eaf7d9d9db3f47b90a7b23c842450d97f8d80d`.
Under `earlier_end["primary/donor/active"]` take entries 3 and 10
(zero-based) for immediate release and the same screen without the largest
block. Check `renewal_details` for its date. The published split is 642
in 974 forecasts, of which 405 in 615 remain without 2 March 2015.
Use *sizes* 405 and 237, never the actual forms.

This reuses summaries of [S19A](../../SOURCES.md#s19a-retagged-deployment)
(Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project) and
[S04](../../SOURCES.md#s04-may-recordings) (Gubnitsky, Mevorach, Gero,
Gruber and Diamant, DSWP and Project CETI). The source groups hold
2014 April 16, 24, 29, 2015 March 2, 19, 26, 31 and April 1, 7, 10,
2016 April 12, 24, May 12, 13 and 2018 May 20, 23. The earlier audit
joins 31 March with 1 April. No S01 addition, tag as independent unit,
training, testing, scoring of forms or new reservation. The two artificial
blocks are not a chronological split. The sizes are inputs to a design
problem, not evidence that independent responses or usable calls exist.

## Experiment given every advantage

Adopt the balanced benchmark in T-3315. After an A cue with an earlier
same-count nonfocal comparison in the same bout, issue one second after
the final click's assumed arrival, excluding a B active at issue. Use
the first B start in the next ten seconds, releasing the reservation at
that call's end or after ten seconds without a start. The published counts
stand in for the available answers. Nothing here recovers a true arrival,
speaker, listener, detection latency, action or verified absence.

Given a distinct answer, count a match if the known direction of A's
rhythm correctly favors B's binary form (five clicks versus other).
Under P matches are independent with probability 1/2. Under Q force a
match one time in ten, for 11/20 overall. All other observations have
the same conditional laws at the same past. Give the test the right
direction, risks and perfect labels. Neither schedule nor chance of
getting an answer changes with form. A shared calling state, selective
annotation, repeated animals, uncertain clocks, training, unknown direction
or other opportunities to declare success would need a different design.

## Primary question and decision

Read the first 405 answers. At that checkpoint, stop with or without
rejecting P, or open the entire remaining 237. One last decision after
both blocks. Allow randomization independent of the laws at any decision,
no mid-block stops. Require rejection probability under P at most 1/20
and under Q at least 4/5. Minimize the larger of the probabilities of
opening block two under P and Q. Can it be **at most half**? This would
avoid requiring the second block in a majority of trials under either
law. Report a constructive upper bound and a bound valid against every
rule. An upper bound ≤1/2 supports the saving in this model. A lower
bound >1/2 rules it out. Otherwise leave unresolved. Target a bracket of
width ≤0.0001. Also report expected answers under each law. Repeat with
237 first and 405 second as a comparison, not another chance to pass.

Use exact binomial probabilities. For a construction it suffices to mix
policies that, after the first count i, stop for failure below l, stop
for success at or above h and otherwise continue, rejecting if total
count ≥r. Include constant actions and always reading both. Search by
linear programming over mixtures with the error and cost constraints.
Allow adding policies picked by dual prices. If the search falls short,
report the gap. Do not infer impossibility just from a numerical optimizer.

For the lower bound let a,b be size and power and u,v the two continuation
rates. For nonnegative x,y and 0 ≤ w ≤ 1, maximize
x b − y a − w u − (1−w) v over all policies. At each first count take
the largest contribution of immediate failure, immediate success and the
price of continuing subtracted from the sum over second counts of positive
parts of x times Q mass minus y times P mass. A rule using the order or a
private coin cannot exceed that maximum. Call the sum H. Then the worst
continuation rate is at least .8 x − .05 y − H. Choose prices for a tight
bound, verify with integer or rational arithmetic. Independently recompute
attainable probabilities and check the optimization on a small example.

## Further checks on the budget

* Compute the optimal fixed-count power by the randomized binomial upper
  tail at 5% for counts 342, 366, 405, 416, 533, 567, 577, 585, 602, 614,
  617, 619 and 642 from the previous work. These are examples of caps, not
  all valid under one schedule. A complete 642 block must be feasible for
  the primary comparison. Losing its largest component leaves 405.
* Separately, bound the mean number of answers under **each** law for
  any almost surely terminating rule, even with no hard cap. Use the
  divergence of its final decision divided by the largest divergence
  per answer. Report the known 1/2 versus 11/20 pair and T-3315's
  history-dependent 11/9 conditional odds cap with common non-form
  transitions. Maximize the latter over both risks at each past. Contrast
  366 and 405 as putative means, pathwise caps and realized counts.
* Replay from the repository root with
  `python3 -I experiments/answer-budget/check.py`. Supply the policy search,
  numerical certificates and an independent check. No Monte Carlo or
  inference about absent listener responses. All error rates refer to
  one predeclared comparison. Real studies still need the
  [family and sensitivity checks](../../tools/listener-family.md).
