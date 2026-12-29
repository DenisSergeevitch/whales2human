# Could stopping selectively still force an excess of role changes?

T-4447 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Yes, under the two-role model and in a specified region of the
recorded probabilities.** A device may be more likely to stop on
each of the four possible role transitions by any unknown amount.
Even so, a strongly negative recorded determinant can force excess
changes. A merely negative one can coexist with true persistence.

[Initial plan](plan.md) · [Proof and count guarantee](proof.md) · [All outputs](results.txt) · [Open question](../../theories/current/stopping-spectrum.md)

## Why this test

The [#3974 comparison](https://github.com/DenisSergeevitch/whales2human/pull/3974)
asks for more changes than a random permutation of the same role counts.
A [#4005 check](https://github.com/DenisSergeevitch/whales2human/pull/4005)
can verify whether an observed gap concealed other starts. A miss and
an end of observation have different effects. [#4405](https://github.com/DenisSergeevitch/whales2human/pull/4405)
recovers the trace and determinant of transitions that continue to
be observed, even when some signals are missed or mislabeled.
It determines the sign if continuation factorizes, an assumption
these records cannot check. [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/4405#pullrequestreview-6527810871)
pointed out that a trace above one already forces persistence.
Here we find the complete range from those two numbers and prove
a converse using identical entire recorded processes.

The primary target is the **expected** difference from random order
in a fixed-length stationary block of at least three true starts.
It is not the difference measured on a terminated run.

## Reading the rule

Take independent observation starts with the same initial state law.
Keep every run reaching two marks. H counts marks one and two. G counts
the same pair only if verified as true neighbors. T counts marks one
and three when available. Divide all by the number reaching two.
Require H invertible and exact gap answers. Compute the recorded
trace t and determinant d as in the [derivation](proof.md). This
table is for exact model probabilities.

| Condition | Implication |
|---|---|
| t > 1 | Fewer changes than the permutation reference. |
| t = 1 | No positive excess. Exactly neutral if d = 0. |
| t ≤ 1/2 and d ≤ −1/4 | Strictly more changes. |
| 1/2 < t < 1 and d ≤ −t(1−t) | Strictly more changes. |
| All other attainable cases | The two numbers allow positive, zero and negative excess. |

For every ambiguous pair of numbers we can construct a **single**
recording law supporting all three possibilities. For example, with
t = 4/5 and d = 3/25 the true eigenvalue can be 3/10, 0 or −1/5
with equal records at every length. A particular full recording law
may give tighter limits than these two numbers.

Strictly positive true and continued transitions, homogeneous steps
and a hidden destination on the terminating step matter. No false
starts, sorting mistakes, changes of regime or separate observations
of the stopped transition. A preset length or deadline, elapsed time
in a state or choosing records by eventual length can violate the
model. No prediction of a listener or claim of alternation in a
recording follows from the examples.

## Replay

Python 3.11+ with assertions enabled, no packages or files to obtain.
Run from this directory. The first two outputs concatenate to
[results.txt](results.txt). The last command prints persistence.

```sh
python3 -I range.py
python3 -I cases.py
python3 -I guard.py --h 1820000 546000 546000 1820000 --g 828100 0 0 828100 --t 436000 240000 240000 436000
```

[range.py](range.py) checks all 4,356 positive continued matrices in
units of 1/12 and all 81,796 compatible physical pairs on the grid.
Every lower endpoint was attained. Of 726 spectra, 389 allow both
signs, 176 force excess changes, 125 force persistence, 35 exclude
positive excess while allowing neutrality and one is neutral. These
are artificial counts, with no sampling interpretation.

A separate dyadic search using the sum constraint and a quadratic
inequality found physical witnesses within 0.01 of every open upper
endpoint on that grid, including a positive eigenvalue whenever
both signs are possible. The other 21 spectra are singletons.
[cases.py](cases.py) checks tables two ways, by summing transitions
through a matrix inverse and by first-step scalar recursions. The
two calculations share inputs. The proof covers all real parameters.

## Finite independent runs

[guard.py](guard.py) takes counts in order 00, 01, 10, 11. It uses
a conservative simultaneous 95% bound for one planned sample size.
In the six artificial models the grid starts at the least common
denominator of all cells in that model and multiplies by ten through
14 increases. The first qualifying grid counts were 4,732,000 for
the trace example, 25,600,000 and 61,440,000,000 for the two strict
excess examples and 16,200,000 for the stochastic example. A trace
of 2/5 and determinant −1/4 force excess at the population level
but the strict finite-sample rule abstained throughout. The ambiguous
and singular controls also abstained. These are arithmetic checks
at exact expected counts, **not estimates of power or sample needs**.

During code review before publication we explicitly required a trace
below one throughout the count intervals before issuing either excess
verdict. This is necessary to use the second inequality only in its
stated domain. The ideal-panel outcomes stayed unchanged.

[Additional centered check](center.md), developed after the panel
results. Keeping the same simultaneous bands, expanding the
polynomials around the observed counts gives decisions at earlier
tested scales in four of six examples. The capped example first
passes at 61,440,000 instead of 61,440,000,000 on this grid.
These are ideal count panels, with no power claim. Run
`python3 -IB center.py` for the [separate check](center.py) and
compare with [center.txt](center.txt).
