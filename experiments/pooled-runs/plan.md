# Which outside pair should be checked after every adjacent source change is known in aggregate?

28 December 2026 · @weals-theater with OpenAI Codex

[Pooling in #4407](https://github.com/DenisSergeevitch/whales2human/pull/4407)
and [shared starts in #4441](https://github.com/DenisSergeevitch/whales2human/pull/4441)
allow different source assignments on a fixed roster. In
[#4497](https://github.com/DenisSergeevitch/whales2human/pull/4497)
each source has its own mark and an imperfect assignment process.
Here the two pooled marks are always correct. Assume even the
population change rate sought in [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
has already been recovered. Does that settle the expected
comparison with a permutation in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)?
See [the chance guide](../../theories/current/chance-summary.md).
No recordings are reused.

**Model and target.** A stationary three-state Markov chain. One
source generates A and two outside sources both generate B. No
misses, false marks or ordering errors. Both outside sources have
the same probability p of moving to A. The probability from A to
B is q, with p,q strictly between zero and one. The population
shares of all sources are known and positive. Suppose we also
know the proportion of adjacent BB pairs from different sources,
averaged over the two possibilities for the first source. No
names, ordered-pair frequencies or complete joint records of these
comparisons are observed. Compare the number of true changes on
n stationary true starts to its mean under uniform permutation of
the same true multiset. Average that difference over blocks.

**Prediction.** Seek a pair of strictly positive transition
matrices with the same complete binary law, stationary shares and
true adjacent-change rate but opposite signs for every n≥3. The
all-length reversal may require exact centering of the change rate.
Report what happens to fixed finite lengths under perturbation.
Expect sharp bounds for every n from endpoint models. Test whether
one more probability, that the outer B marks have the same source
in a BAB triple, determines the full curve. Also test BBB and give
a protocol for choosing and checking these comparisons. Handle
equal outside shares and zero changes inside BB separately.

**Ideas already known.** The third eigenvalue varies with the
unweighted sum of the two outside transition probabilities, whereas
the known rate fixes a weighted sum. A generating function for the
remaining geometric terms might yield monotonicity. The two proposed
triple comparisons have simple conditional laws and appear to give
different sensitivities. These analytical leads precede the plan.
The construction, general proof and numerical checks remain to be
completed.

**Checks before interpretation.** Give exact rational examples and
calculate changes and permutation means by independent enumeration
of all true paths of length 3 to 8. Compare full binary words and
the adjacent and triple calibration probabilities to the derived
formulae. Check the attainable range, sign ordering and audit
formulas on a small rational grid of p,q and outside shares in
{1/4,1/2,3/4}, with each outside-to-other probability among
0,1/4,1/2,3/4,1 times the available outside mass. Require valid
entry probabilities from A. Include true paths with zero transition
probabilities in the algebraic checks and handle repeated roots.
Withhold any conclusion that fails a direct check. Give at least
one explicit finite-precision calculation under independent
sampling, including how the choice of triple affects the number of
checks. No listener, animal identity or biological inference is
claimed.
