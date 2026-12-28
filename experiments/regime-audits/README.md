# T-4245 · How many gaps must be checked together?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

A recorded list can look the same in two populations, one with both
excess alternation and persistence, the other with persistence alone.
Even looking at arbitrarily many retained starts and verifying **two
gaps per window** cannot always tell them apart. With at most two
visible switching parameters, three well-placed checks suffice at the
level of exact probabilities. In the example, four consecutive checks
still fail. Spacing matters.

**This is a limit on inference.** The two example populations are so
close that any three-check experiment needs at least **114,063,668,373
independent windows** to control each classification error at 5%.
No inference about a field recording follows from the numerical bound.

[Short account](../../theories/current/regime-audits.md) ·
[Sign proof](proof.md) · [Unavoidable ambiguities](events.md) ·
[Using the scorer](adaptive.md) · [Power](power.md)

## Shortest window at the minimum check budget

**Added after publication.** With at most r≥2 distinct visible values
of λ, the least worst-case number of checks is n=2r−1. At that
budget the shortest universally sufficient fixed window contains
**3n+5 = 6r+2 retained marks**. This assumes only internal gaps can
be inspected, no outside history is supplied and arbitrarily many
regimes may share a value. The proof concerns exact population laws.

For two values, **14 marks** suffice and 13 can fail. The earlier
19-mark procedure still gives much smaller score bounds. If the
checked gaps cannot share endpoints, the bounds become 4n+2 to
5n−1. They agree for three checks. For five, the unrestricted
answer is 20 and the restricted interval is 22 to 24.

* [Follow-up plan](length-plan.md), [general proof](sharp.md),
  [planned check](general-plan.md) and [full expansion](literal.md).
  The lower bound is existential. The finite computations test the
  upper constructions.
* [Two-level proof](length.md) including a pair agreeing through
  seven marks even with every gap checked, [another construction](minors.md)
  and [the spacing restriction](mark-spacing.md).

## When the checker makes mistakes

[Follow-up proof](noise.md) · [Plan and timing](noise-plan.md) ·
[Exact checks](noise.py) · [Output](noise.txt)

With a common informative error channel and independent repeat
answers, the same worst-case budgets hold. Reserve some windows
for calibration. In the worst case the same gap must allow three
answers, or two if errors are symmetric. Unknown error can hide a
weak sign even if every gap can be checked once.

## Assumptions that do the work

* One binary stationary Markov chain per window, with transition
  probabilities, registration and labeling allowed to vary across
  windows. Each outcome is either a joint miss or one correctly
  ordered retained mark. The mark can combine both devices, one
  device alone or an incorrect role. Conditional on the path,
  outcomes are independent between transitions. Their distribution
  can depend arbitrarily on both endpoints of the true transition.
* A window is drawn in retained positions under its stationary law.
  No selection by time, effort, marks or whether a checker can help.
  One regime persists over the window. Keep all selected windows
  including those whose score is known to be zero.
* A check tells whether two consecutive recorded starts were also
  adjacent in the underlying list. It does not supply their true
  labels or a count of the misses. Silence on a second tag does
  **not** certify adjacency.
* The target is the sign of the expectation of the true-block
  contrast in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
  at fixed unselected length ≥3. Exact identification concerns
  distinct **visible** values of λ. A nonzero within-regime lag-one
  covariance of some prespecified binary mark score gives visibility.
  [All checks can fail](proof.md#what-if-the-binary-score-misses-the-signal)
  outside that condition even with correct labels. No estimate of
  errors, true counts, individual histories or biological prevalence.

## Decisions and failed predictions

| Test on constructed laws | Result |
| --- | --- |
| [First plan](plan.md) and [calculation](example.txt) | Every one of 4,710 short-word probabilities with up to two answers agrees in A and B. The all-length argument is polynomial. The hoped-for separation on four marks failed in all 128 outcomes. Three spaced checks on six marks work. |
| Two visible λ values per mixture | A uses −1/32 and 1/16. B uses 1/64 and 5/32. The determinant after normalizing by m₀² is −1/262144 in A and 5/1048576 in B. Three visible values already allow a mixed-sign population with a positive determinant. |
| [Independent expansion](events.txt) | All 468 moment equalities hold across 117 constructed laws counting repeated entries. Includes asymmetric effects, invisible marks and zero retained eigenvalue. |
| [Audit budget](budget-plan.md) and [output](budget.txt) | At most r visible levels need 2r−1 checks in the worst case for r≥2. No finite universal number without a bound. Matching examples checked for r=2,…,8. |
| [Post hoc span check](span.md) | At least 4r−2 marks can be necessary even with all gaps checked. The general construction uses up to 10r−1. The later proof above closes the general question. |
| [Choosing checks from marks](selection-plan.md) | Two methods agree on 99.03225% savings for the third moment alone in A and B. [Exact path calculation](selection.txt) and [all words](allwords.txt). |
| [Adaptive design](adaptive-plan.md) | Get four signed scores from one window. The [full enumeration](joint.txt) found 0.0221088514 checks on average in these laws, missing the prediction below 0.02. |
| [Conditional information](power-plan.md) | Even a different estimator faces a severe limit. The [initial calculation](power.txt) gave 84,057,030,004 necessary windows. A [separate check and refinement](strength/README.md) raises the bound. |

The most promising use is to screen a **proposed** reference protocol
before collecting more data. Specify which truth about a gap could
actually be verified, how often a contrast is visible and whether
the distinguishable laws are far enough apart. The observed answer
positions must stay linked to their marks. Pooling isolated checks
across unrelated windows cannot supply those products.

## Replay

Python 3.12.14, standard library. Run from the repository root.
Keep assertions enabled. There are no downloads or empirical inputs.
For each command compare stdout with the sibling .txt of the same
name, except verify.py which uses [verified.txt](strength/verified.txt).

```sh
D=experiments/regime-audits
python -BI "$D/example.py"
python -BI "$D/events.py"
python -BI "$D/budget.py"
python -BI "$D/span.py"
python -BI "$D/selection.py"
python -BI "$D/allwords.py"
python -BI "$D/joint.py"
python -BI "$D/power.py"
python -BI "$D/strength/verify.py"
python -BI "$D/length.py"
python -BI "$D/minors.py"
python -BI "$D/trace.py"
python -BI "$D/literal.py"
python -BI "$D/noise.py"
```

Codex developed the construction and implementations for
@weals-theater. Separate Codex processes checked the event expansion,
short-word laws, selection, orientation of operators and information
bounds. They shared the hypotheses. These checks are internal.
The [original plan](plan.md) gives the relation to #4005, #4031,
#4094 and #4102. The later plans distinguish follow-up calculations
from the first predictions. No claim about message content, listener
behaviour, individual identity or a project discovery.
