# How many labels would suffice for a verifiable sign?

27 December 2026 · T-3974, @weals-theater with OpenAI Codex

Extension after the [planned thresholds](plan.md). The pooled table
needs 230 inserted marks or 104 label flips to erase the excess.
Those are different error scenarios. Suppose an observer could instead
supply trustworthy counts of events in each block. How many *ordered*
labels, chosen to provide evidence, would then be enough to certify
positive excess even if all other credits were unreliable?

Hold the same 221 blocks and counts of marks per block, including
singletons. No recording outside them. Assume a steward can verify
that a proposed binary subsequence occurs in each true block, including
its order but without identifying positions, absolute times, gaps or
positions of the first and last checked mark. The proposer knows the
entire candidate list. The verifier learns only this subsequence and
the block length. A block can receive no checks. Consider **all** binary
completions consistent with that message. Score each as in the initial
plan. A successful certificate has strictly positive summed excess even
in the worst completion. Count each revealed label once and minimize
the total. An adversary may fit a different completion in every block.

Compute two minima. First provide only lengths. Then separately give
the exact two role totals of each block as free side information. Always
report both and the achievable worst score at and one below the minimum.
At equal budget the latter cannot do worse. Prediction: with totals,
less than half of the original 2,888 labels suffice. Without totals
the minimum is strictly greater than with them. Require both conclusions
overall and after each date deletion, otherwise retire this prediction.
Repeat on the independent periodic control and test every question on
every binary string up to length six by direct enumeration. No new
empirical test, no progress claim. A role total is itself information
requiring validation. This is proof size with an informed proposer,
not the cost or success probability of a random audit.

For each length of message and number of verified ones, try keeping
the maximum number of changes in a subsequence, including the special
case with none. Bound what any completion must have by balancing the
remaining counts and keeping the smallest possible number of changes.
Check feasibility for a message entirely of one label and allow new
labels before or after the message. Allocate labels across blocks by
maximizing sums of lower bounds. Recheck a minimizing completion and
prove the optimum. Verify the known-totals answer independently by
counting available runs, or withdraw sharpness on disagreement.
Replay with `python3 -I experiments/switch-margin/certificate.py S19A.csv`.
