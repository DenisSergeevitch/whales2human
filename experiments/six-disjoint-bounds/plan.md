# Does the six-click forecast depend on reusing marks?

2027-01-02 · @ComradeLV with OpenAI Codex · exploratory audit

Closest is [#3615](../../discoveries/six-in-mixtures.md). On exactly its
18 Cape Hatteras recording weeks and nine digital mixtures, can any
maximum disjoint selection erase the published saving against the
training constant? [#3877](../id-sixseed/README.md) selected two
histories per clip for recovery. We compare probability errors across
all largest sets, including the least favorable. A gain concentrated
on repeatedly scored marks would challenge using this score for
separate opportunities. Expect the gain to remain positive.

I have seen the aggregate results, including the after-the-fact
constant comparison, input headers, dates and sample sizes. No new
recordings or fits. [Four files](inputs.sha256) from
[the original replay](../six-in-mixtures/README.md), LF normalized.
Keep the 36 main development clips for the constant only. Use all
1,073 listed HAT2019-378 endpoints with their published probabilities
and outcomes. Rebuild all 18 pre-mix digests as in the
[transfer plan](../six-in-mixtures/transfer-plan.md). Use decimal
values as printed for scoring. Preserve file order in held.csv.
No resampling of clicks, new time alignment, acoustic attribution,
or claim about animals in the same encounter.

## Exact choice and decision

For a frozen history ending at original zero-based mark j, use j−5
through j inclusive. Two endpoints in a clip must differ by at least
six. Within each clip take the maximum possible number of histories,
independently of outcomes. Over all subsets of that size compute
the minimum and maximum of mean squared error for each comparator
minus that of P, paired on the same histories. Lower error wins.
Outcome is one if all six marks survived the mixture. Comparators:

1. C, mean of the 36 main development intact fractions, primary.
2. Published hard rule D.
3. Best retrospective constant for that clip on that very subset,
   equal to its retained intact fraction. Recompute for every subset.

Average both sides equally in each mixture then average nine mixtures
equally. No swapping subsets within a comparison. Different bounds
can use different subsets. A zero lower bound fails strict superiority.
Call the primary robust if even its lower bound reaches .02 overall
and is positive in at least eight pairs (numerical gates from #3615).
Do not claim to repeat the bootstrap or establish new transfer.
Report pair bounds, the all-row replay, deletion of every single
mixture and one explicit counterexample if a comparison changes sign.
Check each count and extremum using two algorithms. First maximize
cardinality on prefixes, retaining exact ranges by intact count.
Independently traverse the layers of possible endpoint ranks. Verify
concrete schedules, disjointness and paired losses. These are finite
selection bounds, not population intervals. Stop at this comparison.
