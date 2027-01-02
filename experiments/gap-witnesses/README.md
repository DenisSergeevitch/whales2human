# T-4094 · Can two fallible checks replace a perfect review of a gap?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Short answer](../../theories/current/gap-witnesses.md) ·
[Proof and definitions](proof.md) · [Failure examples](failures.md) ·
[Extra controls](controls.md) · [Sources](../../SOURCES.md#s4094m-gap-checks)

**Yes under one specific design.** Keep two bits for each gap between
consecutive reports. Each asks whether an additional channel detected
any true start omitted from the original list. Keep the two endpoint
marks as well. If one channel has constant sensitivity per missed
start and their errors are independent on that step, the joint
measurements calibrate the first channel. Neither bit alone need
tell us which gaps are truly empty.

This result concerns exact population probabilities. If two reviewers
both struggle on the same faint signals their agreement may give
a confident answer with the wrong sign. [T-1647](../../theories/current/missing-codas.md)
discusses shared blind spots on existing records. No existing data
set is assumed to qualify for the method here.

## A reproducible example

A positive λ means excess repetition relative to independent roles with
the same shares. Take a balanced true chain with probability 0.45 of
changing source. Miss a quarter of all starts through diagonal missed
transitions only. Retained labels are exact. Each extra channel independently
finds one in five misses. These are **joint** tables on all gaps.
Entries below are the common diagonal and the common off-diagonal.

| Table | Diagonal | Off-diagonal |
| --- | ---: | ---: |
| G, consecutive | 1/5 | 3/10 |
| J, lag two | 13/50 | 6/25 |
| N_A or N_B | 3/16 | 9/32 |
| Neither finds a start | 5/28 | 15/56 |

From the experiment directory with Python 3.12 and no added packages

```python
from gaps import solve, trace
def pair(x, y):
    return [[x, y], [y, x]]
G = pair("1/5", "3/10")
J = pair("13/50", "6/25")
N = pair("3/16", "9/32")
both_quiet = pair("5/28", "15/56")
out = solve(G, J, N, N, both_quiet)
print(out["a"], trace(out["P"])-1)
```

The output is `1/5 1/10`. The two channels recover a **positive**
sign. Treating every double negative as confirmed adjacency instead
gives −1/14. For a true value −1/10 the same shortcut gives −13/42.
The [interval rule](controls.md) needs very precise tables before
deciding either sign. Replacing a singular inverse with a convenient
small number is unsafe.

## Checks and boundaries

* [The first plan](plan.md) fixed the full-rank inversion, artificial
  chains, equality tests and independent path check. In the asymmetric
  example both mark orders recover a = 2/5 and λ = −1/10. The same holds
  for a second channel that detects only one kind of missed transition.
* [The construction plan](dependence-plan.md) preceded implementation.
  Two independent positive but heterogeneous channels can yield identical
  observed laws with λ of −1/20 or 4261/262400. The constant-sensitivity
  diagnostic rejects these laws. Dependence and false positives can
  also produce indistinguishable histories.
* [A blind cell](blind-plan.md), proposed after that result, lets both
  models pass the diagnostic with opposite signs. This example has
  full-rank B information.
* [Additional designs](controls-plan.md) were specified after the initial
  results. If A can depend on only one known end of a transition, a
  matrix product can sometimes replace the scalar correction. Four
  channels with sufficient independent information resolve both positive
  heterogeneous examples. Repeating one type of channel can fail.
  These are exploratory extensions, not new biological replications.

## Replay

From the repository root, with assertions enabled

```sh
python3 -IB experiments/gap-witnesses/examples.py
python3 -IB experiments/gap-witnesses/check.py
python3 -IB experiments/gap-witnesses/controls.py
python3 -IB experiments/gap-witnesses/interval.py
```

[Core functions](gaps.py) accept exact rational inputs, including
strings. [Examples](examples.py) construct probabilities directly.
A second Codex agent worked from the written plans without the first
program. Its [independent calculation](check.py) uses a separate
two-by-two implementation and bounds the tail after 20 misses. The
[additional designs](controls.py) and [sampling sensitivity](interval.py)
test their own assumptions, with inverse and determinant checks. All
scores here are mathematical or synthetic. There are no animal records,
estimated field rates, significance claims or changes to the evidence bar.
