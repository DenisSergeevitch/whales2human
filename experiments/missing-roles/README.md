# T-3803 · How much can an observation rule hide?

Performed by: @weals-theater with OpenAI Codex

[Result](../../theories/current/missing-roles.md) · [Plan](plan.md)
· [Observation law](law.md) · [True step counts](ticks.md)
· [Reset audit](boundary-plan.md)

## A calculator with no field data

Specify a binary Markov chain by two switch probabilities, out of
state zero then out of state one. Give the true pair first and
the desired recorded pair second. Optional last argument sets
the desired retained fraction. This allows arbitrary causal
omissions with no label changes or lookahead. It is an upper
bound for that problem, not a fit to a series. Use decimal strings
or rational fractions, all strictly positive and at most one.

```bash
E=experiments/missing-roles
python3 -IB "$E/flow.py" 1 1 1/4 1/4
python3 -IB "$E/flow.py" 1/2 1/2 1/4 1/4 4/7
python3 -IB "$E/flow.py" 2/11 2/11 1/4 1/4 4/7
```

The ceilings are 4/7, 2/3 and 8/11 respectively. At the requested
4/7, the output gives probabilities of accepting a candidate when it
matches or differs from the last retained state, and a mean wait of
7/4. Use the acceptance rule to construct a rival for a label-based
test. A detection mechanism with known constraints should be checked
against those constraints too.

## Inputs for the finite example

Obtain [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica
Sperm Whale Project field recordings as retagged by Maor Assayag,
Shane Gero, Orr Paradise and Roee Diamant, [Exploring statistical
relations between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665),
2026. Save the [original file at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
unchanged outside the repository and set CSV to that file's path.
Separate data terms are unclear. We publish aggregate values only.
The source hash and deployment roster are in [heard-call.sha256](../heard-call.sha256).
No S06 files required. No independent data from other tags, S01 or
retaggings. Source roles may be composite and coverage selective.

## Reproduce the checks

Run from repository root with Bash. Tested on Linux, CPython 3.12.16
and NumPy 2.3.5 for order.py and boundary.py. The other checks use
only the standard library. Leave assertions enabled.

```bash
set -eo pipefail
E=experiments/missing-roles
python3 -IB "$E/verify_flow.py" | diff -u "$E/flow_check.txt" -
python3 -IB "$E/ticks.py" | diff -u "$E/ticks.txt" -
python3 -IB "$E/dual_ticks.py" | diff -u "$E/dual.txt" -
python3 -IB "$E/order.py" "$CSV" | diff -u "$E/orders.txt" -
python3 -IB "$E/verify_finite.py" "$CSV" | diff -u "$E/finite.txt" -
python3 -IB "$E/boundary.py" "$CSV" | diff -u "$E/boundary.txt" -
```

[verify_flow.py](verify_flow.py) checks the analytic construction
using rational solutions of absorbing chains. The two exact step
count checks are explained in [ticks.md](ticks.md), following
a [post hoc note](tick-note.md).

## A finite bound requiring no stochastic law

A *block* is a sequence with a free initial role. At an equal pair
insert the opposite, at an unequal pair do nothing. Thus the number
M of missing marks needed is exactly the number of equal adjacencies
after edits. For example 00011 needs three insertions. Relabel its
middle zero to one, obtaining 01011, and one insertion suffices.
No single edit can do better since it affects at most two old edges.
Adjacent swaps are a separate sensitivity.

With D false rows discarded, the stipulated retention is
(N−D)/(N−D+M). A score of 3M+D at most N meets the 75% requirement.
At given edit budget, minimizing this score is a threshold test,
not always the same as maximizing retention. Here at ten seconds
the score solution also attains the upper retention bound because
it achieves the lowest possible M with no discards.

[order.py](order.py) keeps the smallest pair (3M+D,D) for each
exact edit count and last retained state, including an empty state.
Append the observed label or its opposite, charging one edit for
the latter. Add three when it matches the previous retained label.
Or discard the current row for one edit and add one without changing
state. A permitted swap advances two rows in reverse order from
the state before either row, never reusing a row. At each block end
minimize over final labels and reset only the label. These alternatives
partition all reconstructions by last operation. A zero-cost solution
needs no more than the sum of half-block lengths rounded down since
one of two alternating strings suffices in every block. Mark and
label errors cannot be treated as measured counts.

The independent [verify_finite.py](verify_finite.py) builds a list of
nondominated costs for each block and combines lists by minimizing
over ways to apportion edits. The two programs include separate exhaustive
tests ([orders.txt](orders.txt), [finite.txt](finite.txt)). In the
ten-second panel, a further shortcut proves the 214-edit boundary.
In a run of length r, flip positions 2,4,… strictly before the last.
Each such edit removes two equal edges. Summing floor((r−1)/2)
over constant runs gives 515 sites, enough to attain the lower
bound 3 × 1,389 − 6 × edits both at 144 and at 214.

[boundary.py](boundary.py) holds the rows fixed and increases the
permitted gap h. Joining two blocks cannot reduce the optimal score.
Every repair in a joined block works in the separated ones after
removing any cross-boundary obligation. Binary search the ordered
observed gaps. Where enough run interiors exist use the exact
shortcut, otherwise use the full score. The second denominator
in [boundary.txt](boundary.txt) omits the first retained row of
each block. Maximize the number of retained internal transitions
minus three times M. A retained successor adds +1 on a change,
−2 otherwise. A first row or discard adds zero. Exhaustive checks
include a second block boundary and every budget through length six.
