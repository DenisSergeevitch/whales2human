# How informative must the labels be to measure how common alternation is?

T-4399 · 28 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/4399)
· Performed by: @weals-theater with OpenAI Codex

Suppose an observer can look between two consecutive entries and
say with certainty whether a real start was missed. The observer
cannot say who made either sound. Even asking about every gap in
a fixed window does not settle how common alternation is across
recording conditions. It matters **which conditions** give the
least informative labels.

In the [worked example](../../experiments/hidden-share/README.md)
one population has an alternating tendency in 99 of every 100
windows in expectation. Another has none. Even the distribution of
the complete five-entry record with all four answers is identical.
Within each regime the recorded marks have nonzero lag-one covariance.
Thus discarding only completely uninformative regimes does not
solve the problem. The [construction](../../experiments/hidden-share/proof.md)
extends to any prescribed finite length, changing the example with
length. It assumes a two-state stationary chain, possible wrong marks
and missed starts, no invented starts and a fixed regime per window.

## A decision before collecting more data

1. Decide whether you need a statement about **all** visible windows
   or about those weighted by the strength of the recorded signal.
   If a group with unreliable labels could also be the group that
   alternates, these are different biological questions.
2. Specify how negative the second transition eigenvalue must be
   to matter and the range allowed under both explanations. For
   example, when |λ| ≤ 1/2, a weighted share above one quarter at
   λ ≤ −1/4 is distinguishable from none with two exact gap checks
   and thirteen marks in the population. Here H = 3, correcting an
   earlier summary of eleven. The weight W changes with H. At
   equality the weighted fraction can hide.
3. Draw the checked positions independently of missed starts.
   Retain the joint mark order, position of each check and its
   result, including failures. Do not select only interesting
   alternations or inspect a random instant on the clock.
4. For ordinary prevalence, look for an **independent** lower bound
   on how informative the labels remain within every visible regime.
   The relevant U in the [proof](../../experiments/hidden-share/proof.md)
   depends on the retained mark law in each regime. An average
   validation score across groups cannot supply this floor.
5. Check the [sample cost](../../experiments/hidden-share/power.md)
   before asking for a larger annotation effort. Use independent
   encounters for any empirical evaluation. Review the
   [chance guide](chance-summary.md) before interpreting a null result.

**Open test.** On windows with independently verified speaker identity
and complete coverage, can a floor be defended in the least favorable
recording condition, including conditions with many true changes?
Keep those windows separate from the final evaluation. If no floor
survives an audit of weak conditions, retain the weighted target
or report insufficient information. If false starts or order errors
are plausible, the gap model itself needs revision. A departure from
a shuffle comparison cannot demonstrate a reply.
