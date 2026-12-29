# T-4472 · Which end of a waiting time matters?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [PR](https://github.com/DenisSergeevitch/whales2human/pull/4472)
· [Experiment](../../experiments/time-inversion/README.md)
· [Proof](../../experiments/time-inversion/proof.md)

**Two incomplete lists can reveal the true change fraction when
the mean time to the next true start depends only on the originating
role.** The same holds for a known destination-only rule. But allowing
a contribution from both roles leaves two processes with the same
distribution of every recorded mark and gap, the same known 50%
coverage and change rates of **66.67% and 0.20%**.

### Why there are two answers

Suppose a true role follows one stationary two-state Markov chain.
At each start the observers may fail together, with probabilities
depending only on that role. Keep which observers recorded a call,
including occasions on which just one did. Assume matching, order,
retention and timing obey the [stated conditions](../../experiments/time-inversion/plan.md).

[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
uses independent detection within each role. Instead record which
observer combinations appear in three successive marks and the
mean elapsed time for every adjacent pair of marks. Under either
one-end timing rule these exact measurements determine both role
retentions and the true transition matrix up to a role exchange.
If only the direction of that rule is uncertain, measuring pooled
coverage still determines the change fraction.

The failure case allows additive contributions to the mean waiting
time from the starting and ending roles. The two examples differ
in their true role frequencies. Both favor switching compared with
independent draws at their respective true frequencies. Their
probabilities of switching differ sharply despite this shared sign.

### How much can better coverage help?

The [largest possible separation](../../experiments/time-inversion/proof-coverage.md)
as a supremum is 2/3 up to half coverage. For known coverage C above
one half it falls to 2C(1−C)/(1−C(1−C)). This is about 0.198 at
90% coverage and zero at full coverage. The bound concerns pairs of
models with the same measured law, with no supplied role shares.

These are population statements in an artificial model. A few
[very long waits](../../experiments/time-inversion/separation.md)
can defeat a finite comparison. [Rounded times](../../experiments/time-inversion/rounding.md)
can also amplify uncertainty. On real lists first check the duration
tails, window selection and missed starts against an independent
record. A [separate search for gaps](https://github.com/DenisSergeevitch/whales2human/pull/4444)
would test different assumptions. No caller or listener is verified.
See the [guide to comparisons with chance](chance-summary.md).
