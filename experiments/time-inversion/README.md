# Which end of a gap controls recovery of true switching?

[T-4472](https://github.com/DenisSergeevitch/whales2human/pull/4472)
· 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**In a two-state model, keeping the average elapsed time for each
pair of recording marks can replace independent detection.** This
works if the mean time on a true step depends on just one end and
we know which end. With both ends contributing, even exact timing
distributions and known 50% coverage can conceal **66.67% versus
0.20%** true changes. These are constructed processes.

[Initial plan](plan.md) · [Further checks](limits-plan.md) ·
[Inversion](proof.md) · [Indistinguishable laws](separation.md) ·
[Clock precision](rounding.md) · [Results](results.txt)

## What is the question?

Two observers process the same sequence of starts. Their errors
can be dependent. A start may be on the left list only, the right
only, both or neither. Match and time the union. A mark records the
first three outcomes without naming a caller. How often does an
unobserved binary role change at successive **true** starts, including
starts absent on both lists?

[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
uses order and independent detection within each role to recover this
fraction. Here keep the detector assumptions across starts, allow
arbitrary dependence within a start, and add elapsed times.
[#4102](https://github.com/DenisSergeevitch/whales2human/pull/4102)
asks about opposite signs in mixtures without observed marks.
[#4444](https://github.com/DenisSergeevitch/whales2human/pull/4444)
instead proposes additional searches for missing events, including
a more general model of which transitions are reported. This test
needs no extra search, but reporting here depends only on the current
state and the mean delay must have special structure.

There are two distinct questions. The sign of the comparison against
independent roles at the same true shares, related to
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974),
is already fixed by marked order under this model. The share of
**all true transitions that change role** can remain very uncertain.
An apparent rate below one half can still exceed the independent
reference if one role is rare.

## What to retain

* Use stationary windows with a fixed number of consecutive retained
  starts. Select without regard to duration, states or outcomes.
  Assume strictly positive, full-rank Markov transitions between
  two roles. The two retained-mark distributions must differ.
  Retention probabilities must be positive in both roles.
* Given the true path, decisions are independent across starts and
  independent of waiting times. Waits are positive, independent
  conditional on the path and depend only on their two endpoint
  states. All required means are finite. There is one regime.
* Keep all 27 probabilities for three successive marks. Also keep
  the nine average durations between consecutive marks, multiplied
  by the respective ordered pair probabilities. No role labels are
  needed. Missed steps contribute elapsed time just like the final
  step into the next recorded event.

The [proof](proof.md) first recovers the retained transition Q and
a time-weighted transition H. Let A = Q⁻¹ and B = A H A. For i ≠ j
the ratio B_ij/A_ij gives the mean true time from j to i if the
means are additive. When only the origin matters this also gives
the mean from j to j. When only the destination matters it gives
the mean from i to i. Once those two same-role means are known,
both retentions and the true transition matrix follow.

## Which assumption buys which answer?

| True step means | Also know pooled coverage? | What exact measurements identify |
| --- | --- | --- |
| Depend on a specified endpoint | No | One true transition matrix up to role exchange |
| Depend on just one end, direction unknown | No | At most two rates, sometimes two |
| Depend on just one end, direction unknown | Yes | One change rate |
| Origin plus destination effects | Yes | At most two rates, sometimes two even given all times |

The first result needs only the one-end restriction on **means**.
Distributions may vary across transitions. Additive means require
the sum of same-role means to equal the sum of cross-role means.
These are substantive assumptions about true events. Passing a fit
check does not verify them.

In the unknown-direction example the same entire recorded process
gives change probabilities **8/21 and 220/357**. The first clock
depends on the preceding role and the second on the next role.
Their pooled coverages differ, so that one extra number resolves
this particular uncertainty.

With additive means and known half coverage the largest possible
separation in true change rates has **supremum 2/3**. The bound
uses only marked order and coverage. It remains sharp even requiring
the same entire joint law of all consecutive recorded times and
marks. Both roles have positive retention, and every duration is
drawn from an exponential law or a mixture of two.

| Family parameter | First change rate | Second change rate | Difference |
| ---: | ---: | ---: | ---: |
| 1/10 | 2/3 | 18/91 | 0.46886447 |
| 1/100 | 2/3 | 198/9901 | 0.64666869 |
| 1/1000 | 2/3 | 1998/999001 | 0.66466667 |

Near the limit, one role is very rarely recorded in the first
process and has very small true share in the second. The example
does not say that common and equally visible roles permit this
separation. [Two less extreme cases](separation.md) give differences
of 0.3853 and 0.1702 with known coverage on opposite sides of the
eigenvalue sign comparison. Each pair keeps its own sign.

The [coverage extension](proof-coverage.md) sharpens this limit
when the measured pooled fraction C exceeds one half. Below and
at one half the supremum is still 2/3. Above one half it falls to
**2 C (1−C) / [1−C (1−C)]**. At 90% coverage this is about 0.198.
At full coverage the rate is known from order. These are worst-case
separations over all models sharing a coverage value.

## Why an exact answer can be a poor measurement

A common time scale cancels from the estimated retentions. Conditional
mean-zero timestamp errors that preserve ordering and eligibility
can cancel from the weighted means. Deterministic rounding can behave
differently. In a [tick sensitivity](rounding.md) at a true change
fraction 0.24, ticks of 0.001 time units permit a conservative
enclosure from 0.205991 to 0.278615, whereas ticks of 0.01 widen that
enclosure to 0.049163 to 0.590545.

Even under a single common mean, with exact timestamps, known half
coverage and **one million** consecutive retained marks, ±0.1 error
cannot be guaranteed with probability 0.8 uniformly over the model.
On one of two constructed processes the success probability of any
procedure is at most 0.502. [The coupling](separation.md#one-million-observations-can-still-be-insufficient)
uses very rare, very long waits, a limitation of assuming only
finite means. It gives no evidence that such waits occur in nature.

For recordings, first check timing precision and dependence of
detection on actual gaps, obtain independent bounds on the duration
tails and validate the claimed timing direction outside the fitted
lists. False starts, reviewer memory, mixed regimes, duration-biased
sampling or timing-dependent detection can invalidate the formulas.
No verified caller, response or biological finding follows.

## Reproduce

From this directory use Python 3.11 or later with the standard library,
assertions enabled. Checked with 3.12.14. No data downloads.

~~~sh
python3 -I check.py
python3 -I independent.py
python3 -I check-coverage.py
~~~

Compare [results.txt](results.txt). [infer.py](infer.py) implements
the rational examples. Its square-root routine rejects irrational
roots instead of silently rounding them. [check.py](check.py) builds
the measured tables by first-step recursion, verifies recovery,
exchanges role names and compares the full matrix-polynomial
coefficients. [independent.py](independent.py) solves separate scalar
renewal equations for both endpoints and checks nine frequencies.
Each rational function has numerator and denominator degrees at most
four, so these points check the polynomial identity after cross
multiplication. The second program was written knowing the results.

The [public initial plan](https://github.com/weals-theater/whales2human/blob/146b5c085e0b07b89d27ae194a94be644b60c5f2/experiments/time-inversion/plan.md)
preceded the example calculations. The [additional plan](limits-plan.md)
records the hand-derived candidate family, bound and stability
questions before computational checks, locally on 28 December 2026
at 09:09:02 UTC. A second Codex agent independently audited the
first examples and generalized the bound to [other coverages](coverage-plan.md).
Both additions are exploratory and published with results.
