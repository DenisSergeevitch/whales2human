# Can an audit of every disagreement miss a broken error bound?

28 December 2026 · [T-4464](https://github.com/DenisSergeevitch/whales2human/pull/4464)
· Performed by: @weals-theater with OpenAI Codex

**Yes if the true class proportions are unknown.** On a fixed
two-answer example all disputes can be verified and the remaining
labels can still hide a violation. If the auditor knows the
assignment probability was one half, the same data **rule out**
the claimed accuracy. The initial forecast needs that distinction.

[Initial plan](plan.md) · [Known-prevalence follow-up](prior-plan.md)
· [Proofs](proof.md) · [All results](results.txt)
· [Field limits](../../theories/current/hidden-audits.md)

## Which claim is under test?

Each answer must err at most 20% given the truth and each reached
previous answer, as in [#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421).
A binary ground truth may be disclosed selectively after the reviews.
For the null we require every supplied label to be exact. A refusal
or unavailable check remains in the total. Selection can depend
on the truth itself. The test allows dependent review errors.

Our example uses **the original, fixed binary decisions** on
[artificial additions in #4446](https://github.com/weals-theater/whales2human/blob/85365d93eab2439dc26a647af81c08c9c6919b6e/experiments/shared-review/results.txt).
Take the first pair of histograms, split each count at three hits,
and normalize each truth class as in [the plan](plan.md#what-is-already-known).
Energy answers first and template second. A plant means an added
train. A sham means no addition. Give each class probability one half.
At this truth the template misses 64.35% of plants missed by energy.
We already knew this table. It specifies a design problem, with
no p-value or new observations attached to these old counts.

## What is actually learned from checking the disputes?

Let − mean no addition and + mean addition. If only −+ and +−
receive exact labels, the [completion test](proof.md#the-population-model)
allows positive prevalence **46.8925% to 47.4861%** under the null
(rounded). Every point in the exact interval can explain the
observations if the remaining truth is unknown. A known 50%
probability lies outside. With no labels at all the interval
widens to about 44.96% to 52.34%, which includes it.

This difference matters even with more recordings. If the design
does not identify the prevalence, more data on disputes alone need
not distinguish the violating law from a compatible one. Once
assignment is externally established, the upper endpoint itself
gives a way to challenge the error cap.

### The least disclosure that can separate the population laws

Choose one verification probability per answer pair, used equally
for both true classes in the proposed design. For protection against
selective unavailability **the null need not preserve those sampling
probabilities**. It sees only the total at each pair and the masses
verified as true or false. Percentages below are fractions of *all*
questions, rounded. They give boundaries. Equality is compatible
in this table. Cross the boundary in the indicated direction.

| Permitted audits | Unknown prevalence | Known probability 1/2 |
| --- | ---: | ---: |
| Disputes only | Cannot refute | 2.8041% |
| Double negatives only | 19.3249% | 14.4217% |
| Double positives only | 13.0648% | 13.0648% |
| Any transcript | 12.1868% | 2.8041% |

* With unknown prevalence the cheapest boundary verifies every
  −+ and fraction 1329/9596 of −−. Increase the latter slightly.
* With known balance it verifies every +− and fraction 5228/12275
  of −+. Again increase the fractional part.
* The findings are order-specific. Reversing the fixed decisions
  lowers the unrestricted boundary to about 0.599% even with
  unknown prevalence. This tests a different conditional claim.
* The [full sensitivity](results.txt) includes two more prevalences.
  With plant probability 4/5 known, even the answer totals without
  any disclosure rule out the proposed accuracy in this example.
  There zero is an attained cost.

These are population statements. If **known independent random
disclosure** can be imposed in both the design and null, any positive
probability of audit on all four transcripts identifies the complete
table in the population. Then the infimum is zero. Small samples and
rare histories remain a different problem.

## Prospective power with a verification budget

[The planned rule](plan.md#prospective-sequential-check) checks
double negatives. Score +2 for a verified plant among them,
−1 for *every* −+ and zero otherwise. Reject on reaching or
crossing eight. Under the null given the entire past between
questions, the chance of any false alarm is at most 256/6561
(3.91% rounded up), even with stopping. Exchanging both signs
gives the separate comparison below. No combined error claim.

Power assumes independent draws with replacement from the specified
balanced law and no limit on unverified reviews. A paid verification
at the stopping boundary counts. These numbers compare two hypothetical
tests, each fixed before drawing a new stream.

| Paid limit | Audit −− | Audit ++ |
| ---: | ---: | ---: |
| 100 | 31.96% | 0.83% |
| 250 | 65.38% | 8.48% |
| 500 | 84.91% | 29.63% |
| 1,000 | 95.63% | 62.61% |

The double-negative rule first reaches 80% at **407** paid checks
(0.80000197, versus 0.79936714 at 406). Collecting that quota
without early stopping takes about 830.5 questions in expectation.
The double-positive rule needs more than 1,000 paid checks for
80%. Its cheaper population boundary for a single agreement type
did not make it the better finite-budget choice.

### A different test if the challenge is known to be fair

The [follow-up](prior-plan.md) requires probability one half
**conditional on all earlier questions**, a stronger assumption than
the overall population proportion. It pays only on disagreements.
A [prospective betting rule](proof.md#prospective-dispute-test-with-known-balance)
has at most 5% chance of ever rejecting under that null. At the
balanced replay the following are rigorous lower bounds rounded down.
They subtract the probability of reaching the payment cap from
the terminal rejection probability without a cap.

| Question limit | Paid limit | Expected charges at full horizon without stopping | Certified power at least |
| ---: | ---: | ---: | ---: |
| 2,500 | 200 | 147.6 | 33.72% |
| 5,000 | 350 | 295.2 | 66.91% |
| 7,500 | 500 | 442.8 | 82.82% |

The rules use different assumptions, numbers of questions and
test statistics. Their power numbers do not isolate the effect of
knowing prevalence. None estimates performance on natural gaps.

## Replay and credit

Python 3.12 standard library, no data download. From the project root

```sh
for check in budget known power disputes check
do
    python3 -I -B "experiments/hidden-audits/$check.py"
done
```

Compare with [results.txt](results.txt). [tree.py](tree.py)
computes exact intervals or a separating linear inequality.
[budget.py](budget.py) independently reduces two reviews to 24
inequalities. [known.py](known.py) checks the general expansion
and a second optimization by cube edges. [power.py](power.py)
bounds rounding error below one millionth and checks small budgets
by exact forward recursion. [disputes.py](disputes.py) sums exact
binomial tails. [check.py](check.py) uses seed 4464 for 240 trees
and 4421 for 500 two-review cases. An additional command
`python3 -I -B experiments/hidden-audits/check.py --lp` with
SciPy 1.16.2 checked the same 161 feasible trees and 79 rejected
ones against direct linear programs. These are separate checks
by the same author.

The [original plan](https://github.com/weals-theater/whales2human/blob/9ed8e4162cadae1c48edfbd65a2601e53e4c6062/experiments/hidden-audits/plan.md)
was public before the new computations. It did not explicitly fix
the prevalence in the null. The [additional plan](prior-plan.md)
was committed locally after seeing that the dispute interval
excluded the design value, before calculating the revised costs
and the additional sequential test. Publication followed those
checks.

Only aggregate artificial results from [#4446](https://github.com/DenisSergeevitch/whales2human/pull/4446)
are reused. Its [S07](../../SOURCES.md#s07-wham-clips) backgrounds
are credited to the Dominica Sperm Whale Project and Paradise
et al. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
One reused panel, with possible overlapping crops. No audio,
individual records, identified callers or listener outcomes.
For general background on time-uniform bounds see
[Howard, Ramdas, McAuliffe and Sekhon (2020)](https://doi.org/10.1214/18-PS321).
The proof here derives the needed stopping bound directly.
