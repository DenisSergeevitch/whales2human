# Which two gap searches should work together?

T-4496 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Rotate the pairs.** With AB and AC only, two strictly positive
mechanisms can agree exactly on every mark and every search result,
for any record length, while the true sources change more often
than shuffled in one mechanism and less often in the other.
Adding BC can separate them. It need never be ABC on one gap.

[Initial plan](plan.md) · [Question](../../theories/current/pair-rotation.md)
· [Indistinguishability proof](proof.md) · [Recovery proof](recovery.md)
· [Independent check](independent/check.md) · [One BC number](independent/one-cell.md)

## How to try the design

For each gap between recorded starts, randomly assign AB, AC or BC
with positive probabilities independent of the gap. Do not inspect
only suspicious gaps. Each assigned search gives one answer, whether
it found anything. Keep the two answers, both primary labels and
the assigned pair. Preserve the primary sequence as well. Use
[these tables](recovery.md#what-to-retain). The lag-two statistic
ignores the **middle primary label**, not an auxiliary search answer.

This is a population design under [explicit assumptions](proof.md).
Two true roles, stationary transitions, arbitrary transition-specific
primary misses, primary label errors and search sensitivities.
Independent detection on each miss and a separate independent false
alarm opportunity per search per gap. One assignment per gap. No
spurious primary starts, clock information or selective stopping.
Searches using the same echo or the same unreliable click screen
could violate these assumptions. The judgment of one annotator
repeated three times need not supply three independent searches.

The gap issue in [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and the shuffle comparison of [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
are distinct. A changing recorded label can reflect a real change,
one or more missing starts, a label error, or a combination. We
recover a population mechanism when the sufficient checks pass,
without attributing individual switches or claiming a response.

## A difference hidden in records of every length

Use the primary setting in [#4474](https://github.com/DenisSergeevitch/whales2human/pull/4474)
with each true transition probability now 1/2. Keep the miss matrix,
conditional primary label probabilities and sensitivities. Initially
the three alarm probabilities are 0.1, 0.2, 0.25. Vary the reciprocal
of A's chance of no false alarm by δ. Adjust the reporting mechanism
as in the [proof](proof.md). This was the first construction tried.

| δ | True det P | True excess per 6-start block | BC both quiet |
|---:|---:|---:|---:|
| −0.001 | +81/28000 | −0.004815825 | 0.473958574 |
| 0 | 0 | 0 | 0.474360931 |
| +0.001 | −81/28000 | +0.004826983 | 0.474855305 |

All three give det Q = 16/303 on retained roles and det G =
4335952/1039908625 for adjacent primary marks. **Both corresponding
contrasts stay negative** while the true one ranges over all three
signs. The admissible δ interval within this transformation is
[−1/9, 1/558), giving det P in (−9/1736, 9/28]. At the included
endpoint A has no false alarms. This interval follows from
probability constraints, not uncertainty due to sampling.

[The replay](replay.py) verifies the permitted silence operators
entrywise, solves an absorbing chain with positive answers, starts
alternatively from the stationary true-step flux and enumerates
32, 512 and 8192 assignment and response words at one, two and
three gaps. True paths at lengths 3 through 6 give the expected
signs. The operator identity handles unbounded lengths and adaptive
choice of permitted pairs. A change of time scale or information on
observation duration would require a different argument.

## What the additional pair buys

An exploratory calculation before this plan suggested that the
three pair types suffice without the full joint distribution on ABC.
We rechecked both examples of #4474, with and without alarms, under
all six channel orders. [Recovery](recover.py) returned all parameters
up to role exchange on 24 of 24, then on all three new mechanisms.
It uses seven silence tables including G, plus primary triples 000
and 010. Only the sum of those triple probabilities is needed for P.
The algebra gives explicit conditions and shows that the exceptions
are contained in a proper algebraic set. Equal sensitivities everywhere
fail our sufficient test. Failure alone gives no verdict.

A separate Codex calculation uses [quadratic resultants](independent/check.md),
recovers from the sum alone and constructs a compatible positive
split. All 54 runs agree, including two additional settings and
channel permutations. Two degenerate controls are rejected. A
[post hoc refinement](independent/axes-plan.md) tests whether keeping
just the frequency of BC silence, without the endpoint labels in
that group, can suffice. The [certificate](independent/one-cell.md)
works on the three new mechanisms, the original primary example and
one further example. On two others the same screening leaves multiple
candidate directions. In practice keep all BC cells if available.

## A detectable difference may be too small to use

Post hoc, consider only a single binary summary per independent
stationary BC window, whether both were quiet. Compare the two
nonzero shifts in the table as *known simple alternatives*. For
both error probabilities at most 5%, [limits.py](limits.py) gives
at least **2,059,847** independent windows, with **7,450,887**
sufficient by a conservative bound. These are bounds for this
restricted decision, not costs for fitting the model or for using
the endpoint labels. Reused or overlapping gaps are not independent
windows.

Indeed for success rates p < q the affinity is
A = √(pq)+√((1−p)(1−q)). For N independent observations, factoring
the difference of the two probabilities as a difference of square
roots times their sum and using Cauchy–Schwarz bounds total variation
by √(1−A^(2N)). The test requires at least 0.90 total variation.
Conversely, threshold the sample fraction at the midpoint. Hoeffding's
inequality bounds each error by exp(−N(q−p)²/2). Only these final
logarithms and the displayed decimals are rounded.

Pair-only data cannot verify a pure three-way dependence. An explicit
perturbation [changes joint silence by a factor 541/540](recovery.md#what-pairs-cannot-test)
without changing any pair. Validation would benefit from occasional
three-search assignments and an external audit of detection and
false alarms. No field data, power claim for a field study, listener,
causal or semantic conclusion. No discovery or progress change.

## Reproduce

Python 3.12 with NumPy. Assertions enabled. Run from this directory.

```sh
python -B replay.py
python -B recover.py
python -B limits.py
```

[Expected output](results.txt). The first two scripts use rational
arithmetic. The third also uses 60-digit decimal arithmetic. The
[separate implementation](independent/check.md) uses only the standard
library. All inputs appear in the code. No downloaded files.
