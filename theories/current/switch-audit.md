# What would distinguish a real change of role from a missing call?

T-4031 · [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Keep both ends of each independently checked gap.** For example,
two assigned A calls can be consecutive repeats or have a B call
between them. The assignments themselves can be wrong. Under the
model below, one bit saying whether a call was missed, paired with
the two original marks, can settle the *direction* of excess switching.
An aggregate by the first mark alone can leave it undetermined.

## Which question can this record answer?

| Evidence | Answer | When to stop |
| --- | --- | --- |
| Fixed roster, partial credit and order constraints | Bound the number of changes above the within-block shuffle over all permitted completions. | If both signs remain, say which measurements are missing. Both lists may miss starts. |
| A stationary sequence and representative independent checks for true adjacency, linked to both reported marks | In the binary model, recover the sign relative to independent draws at the true role proportions. With sufficient rank also recover probabilities for counts of misses. | Stop for an uninformative contrast, unsupported registration model or selected gaps. A small estimated contrast can be unstable. |
| A positive excess of either kind | A property of order at the specified reference. | Independent repeating sources can give an excess. A reply, an addressee and even the number of individual callers require separate evidence. |

### A worked example without a recording

Suppose a matched pair of lists permits two completions of the
same block, AABB and ABAB. Both have shuffle expectation 2. They
score −1 and +1 respectively. If the second record appears only on
one list, the order may also need checking. Even with perfect
roles, inserting one missing B between two adjacent A records adds
two changes and alters the reference. A role constraint alone is
no substitute for independent coverage.

### What a new measurement could buy

[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
asks how editing a finite block affects a shuffle contrast.
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
asks what two incomplete lists can identify in a population.
[Here](../../experiments/switch-audit/README.md) we show when their
signs agree in expectation. Selection using the roles can break the link.

Allow the two recorders to make correlated mistakes that depend on
the true transition. Require a stationary first-order binary Markov
chain, independent reporting across steps conditional on that chain,
eventual recording and an ordered union with correct matches.
[Two constructed worlds](../../experiments/switch-audit/model/README.md)
have identical recorded sequences in law, 50% coverage and identical
gap counts in distribution. Even gap checks linked to the first mark
agree. True change rates are 37.5% and 68.75%, bracketing a 50%
independent baseline. Linking the bit to **both** marks separates them.
The [operator calculation](../../experiments/switch-audit/model/operators.md)
shows why the full change rate need not be identified even then.

**Next test.** Select gaps from the entire ordered union before viewing
the verification evidence. Retain the original joint assignments at
each end, detector pattern, verification failures and the independent
count of intervening starts where known. On a separate calibration
sample test whether errors persist across true transitions.
[#4030](https://github.com/DenisSergeevitch/whales2human/pull/4030)
shows how a persistent reporting cue defeats this inference. See also the [chance guide](chance-summary.md).
