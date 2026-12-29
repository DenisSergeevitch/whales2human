# Can checks on hidden starts tell us how well we find real misses?

T-4547 · 28 December 2026 · Performed by @weals-theater with OpenAI Codex

**Two search procedures can measure the discrepancy without a
gold standard under a conditional independence assumption.** They
must sometimes search the *same* ordinary gap. The two passes can
even use the same procedure if the second is an independent draw.
One pairing alone can leave the wrong sign at every depth of hiding.

[Initial plan](plan.md) · [Proof](proof.md) · [Checks](check.txt) ·
[Counterexamples](witness.txt) · [Shared failures](blind.md)

## Design

Suppose primary annotation misses some starts and confuses two
roles on others. Retain ordered marks 0 and 1. Use the
[ordinary and enlarged gaps of #4506](https://github.com/DenisSergeevitch/whales2human/pull/4506).
Ask whether the search finds **anything** inside a specified gap.
Keep both endpoint marks. Randomize independently, with positive
probability for every selected arm and every assignment counted.

| Assignment | Additional information to retain |
|---|---|
| A or B alone between consecutive retained starts | Single binary answer |
| A or B alone across two consecutive gaps | Hide the middle annotation before review. Keep its label linked to the binary answer. Do not remove the underlying signal. |
| Choose any two types among AA, AB and BB on ordinary gaps | Two separate answers on the same gap. For example randomize gaps between AA and AB. |

The last row means two **arm types**, each used on different gaps.
An AA pass and a BB pass need never meet on a gap. A new A pass
means a fresh blinded draw from the same conditional law. A second
look at one's own decision or a deterministic copy is unsuitable.

This model assumes a stationary binary Markov chain. Each transition
can give a miss or either primary label. A search can detect a
missed event or a deliberately hidden event with probabilities that
depend on the true transition, the search and the event's status.
There are 16 sensitivities, all unknown. Another two probabilities
describe independent false alarms, one chance per pass per interval.
They do not vary with gap type. Procedures do not see whether a
primary mark has been suppressed. Conditional on the underlying
events and primary reporting, responses are independent across
passes and starts. No spurious primary events, reordered starts,
durations, missed follow-up or changing regimes are modeled.

Use exact joint probabilities. Require the invertibility, direction
and diagonal tests in the [proof](proof.md). Recover the sensitivity
to each kind of event, each alarm probability, the miss and mark
matrices and the true transition up to a common swap of role names.
The comparison of the two sensitivity arrays **tests transfer in
this model**. It no longer assumes it. A third pair type can be
held out for a check. Under unknown dependence even perfect fit can
be misleading. Exact rank tests on these population examples are
unsuitable as significance tests on sampled frequencies.

## What is resolved

* In [#4496](https://github.com/DenisSergeevitch/whales2human/pull/4496)
  three distinct procedures supply ordinary pairings without hidden
  labels. Here one artificially hidden label identifies directions
  in the equations. The extra ordinary pairings separate false
  alarms from the two different kinds of event sensitivity.
* For two given ordinary pair types, 252 exact reconstructions
  succeeded, including 36 at zero determinant. Half the inputs
  changed every planted sensitivity by a factor of two. The solver
  used neither the true sensitivities nor the hidden coordinates.
* Each single pair type by itself permits indistinguishable laws
  with opposite expected excess of true changes over a shuffle.
  Hiding many events at once, keeping every hidden label and using
  all past answers to choose later disjoint intervals cannot
  eliminate these examples.
* Even all three types can fail when the two natural diagonal
  sensitivity profiles are proportional. The recovery test then
  abstains. In a separate check, copying the first A response in
  one eighth of AA assignments increases its held-out joint quiet
  probability by about 0.015 while preserving each marginal.
* [A post hoc result](blind.md) after the [added plan](blind-plan.md)
  takes the opposite case. A shared class of permanently missed
  repetitions fools even the held-out checks. A known 10% fraction
  of those repetitions and the same true change rate 199/400 can
  coexist with opposite signs at every length of at least three.

For instance compare AB as the only paired arm. The following two
mechanisms agree on all allowed observations. One has exact transfer.
In the other B's sensitivity on a planted start differs from its
natural sensitivity by as much as 5625/61771, about nine percentage
points. The values below are from [witness.py](witness.py).

| Model | True change rate | Excess sign | Both quiet AB | Both quiet AA | Both quiet BB |
|---|---:|---:|---:|---:|---:|
| Same sensitivities | 0.501445 | positive | 0.562249583 | 0.647518472 | 0.503860405 |
| Different sensitivities | 0.498552 | negative | 0.562249583 | 0.648041371 | 0.503254810 |

AA and BB are predictions for the missing additional arms. The
differences are small, even though the discrepancy between B's two
sensitivities can be much larger. No sample size or field suitability
follows from exact identification.

## Replay

From this folder run Python 3.12 with the standard library.

~~~text
python3 -IB check.py
python3 -IB witness.py
python3 -IB blind.py
~~~

[model.py](model.py) generates all-quiet operators and uses
inclusion-exclusion to obtain the remaining answers. [absorb.py](absorb.py)
instead keeps the role and each answer flag in a finite system.
Sum over natural misses until the next retained event. For a hidden
mark require that specific label before continuing to the next stage.
A wrong label discards the path. A visible right endpoint terminates
it. Weight the left endpoint by stationary true-step flow to that
mark and draw independent alarms once in the starting flags.
The full input to [recover.py](recover.py) in the main check is
generated by this second method.

[check.py](check.py) uses the two synthetic examples and the
boundary shifts of #4506 as specified in [the plan](plan.md).
Seven base settings times six ordered choices of procedures times
two sensitivity patterns give 84 models. For each, compare 16
ordinary and 32 enlarged single-pass cells and 48 ordinary two-pass
cells, including both answers. That gives 8,064 comparisons.
Each of three two-pair menus recovers the model and predicts all
16 cells for the withheld pair. The 4,032 held-out comparisons
reuse those cells. No sampled trials are counted.

For the first six pairs of mechanisms in [witness.txt](witness.txt),
vary A's reciprocal alarm survival for AA and AB, B's for BB.
Use ±1/1000 at the unshifted boundary. To start from a model with
transfer and nonzero sign, first use the +1/1000 benchmark.
Decrease the selected reciprocal by 1/1000 for AA and BB. For
AB use 2/1000 since a change of 1/1000 in A here returns to
zero. The proportional case sets B's natural diagonal equal to A's
and moves both reciprocals proportionally. For common invisibility
insert a mass 1/100 of permanently missed repeats into each row.
[blind.py](blind.py) and [blind.txt](blind.txt) give the stronger
fixed-rate check. No biological recordings or measured reviewers
are used. The models describe possible observation processes.
They identify no listener or response.
