# What if the wearer's time stays fixed?

T-4398 · 28 December 2026 · @weals-theater with OpenAI Codex

[Review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/4398#pullrequestreview-6529546550)
· [Post-review plan](pin-plan.md) · [Calculations](pins.py)
· [Results](pins.txt) · [Direct enumeration](pin_check.py)

**A one-sided travel allowance changes the conclusion.** After
ending both roles at the disputed cutoff, the smallest excess is
+14.80 if only outside starts may advance 0.2 s. It is −29.19
when either role can advance. Both use the same 28 row corrections
and 141 omitted starts as upper budgets. These are adversarial
possibilities. The clock and error bounds are unmeasured.

The reviewer reported this sensitivity on the original panel before
our calculation. Focal 1 is a wearer credit, not verified source
identity. If the credit is right and only propagation to the tag
matters, little advance is plausible for that source. The original
symmetric stress test also allows unrelated onset errors. Neither
assumption is established by a single tag.

## How much do the budgets matter?

As in the [initial analysis](README.md), S counts changes and U is
their mean after shuffling each corrected block at fixed counts.
D is the maximum advance per eligible listed row. Each wrong label
or spurious row costs one E. Each missed start costs one M.
Allow at most one omission in each surviving internal gap.

| Panel | N | E, M | Symmetric D=.2 | Pinned D=.2 | First M erasing with pinning | Pinned D=.3 |
|---|---:|---:|---:|---:|---:|---:|
| Cut both | 2,829 | 28, 141 | −29.19 | +14.80 | 162 | −8.20 |
| Cut both, omit largest date | 1,563 | 15, 78 | −20.66 | +4.33 | 85 | −5.67 |
| Historical | 2,863 | 28, 143 | −30.63 | +13.37 | 162 | −9.63 |
| Historical, omit largest date | 1,597 | 15, 79 | −21.35 | +3.65 | 85 | −6.35 |

Times are seconds. The first M column fixes D=.2 and the listed E.
Its threshold is a minimum number of hidden starts for nonpositive
S−U in this model. No claim is made about the number actually missed.

For the **symmetric** D=.2 comparison, where can all three faults erase
the excess while every pair still leaves it positive? The following
integer ranges vary **one** allowance at a time with the other fixed
at its value above. They do not describe a rectangle of joint budgets.

| Panel | E at fixed M | M at fixed E |
|---|---:|---:|
| Cut both | 16–54 | 102–195 |
| Cut both, omit largest date | 7–32 | 49–100 |
| Historical | 16–53 | 102–195 |
| Historical, omit largest date | 6–32 | 49–100 |

For example the historical full panel gives +0.835 at E=15 with all
three faults. At E=54 a pair already gives −1.202. Removing the
per-gap limit lets timing and omissions alone erase at M=138 in
the [original calculation](results.txt). These are sensitivity
windows under assumed error budgets from [#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142)
and [#4283](https://github.com/DenisSergeevitch/whales2human/pull/4283).

**What shuffling ignores.** On both full panels 174 of 222 consecutive
pairs strictly under .2 s have different labels. Of those, 85 have
a later listed one, which could no longer advance past the other
mark when ones are pinned. The null ignores opportunities for a single
source to start two calls close together. Splitting at gaps over
10, 5 or 1 s gives uncorrected S−U of +261.45, +301.75 and +0.83.
Changing the cutoff also changes the blocks and the permutation
baseline. None of these contrasts proves a directed response.

## Why pinning before and after role correction agrees here

This argument was found **after** the numerical comparison. Consider
a fixed word of corrected labels, in its corrected order. Whether
we forbid advances of listed ones, corrected ones, or **either**
kind, its smallest flip cost is the same.

Order the original rows by increasing time. A later row j emitted ahead
of an earlier row i makes an inversion. Every inversion must have j
movable and their listed time difference strictly less than D. These
conditions suffice by the [interval criterion](proof.md), since in-order
pairs always satisfy it.

* Suppose listed ones are fixed. If a row j advances past others but
  carries corrected label one, it is a mismatch. Exchange its assigned
  position with the **earliest listed** row i still waiting when j
  was emitted. Leave the corrected labels at their output positions.
  The new position of i crosses no earlier waiting row. Any row k
  that newly passes j must have passed i, so it was movable and the
  new time difference is smaller. All remaining inversions of j
  are a subset of the old ones.
* Suppose corrected ones are fixed. If a listed one j advances past
  others, it is a mismatch. Exchange it with the **last emitted**
  among the earlier listed rows it passed. Now j passes none.
  Its replacement i gets corrected label zero and may advance.
  Any earlier row i now passes was passed by j with a larger time
  difference. Any k newly passing j had passed i.

In each exchange, one mismatched row trades with another row. A
binary comparison shows the pair's mismatch count cannot increase.
Swapping an inverted pair strictly reduces the inversion count.
Repeat until only rows that are zero both before and after correction
pass earlier rows. Remaining rows can be pinned since they pass none.
The costs and positions of inserted labels are unaffected.

As in the original proof, deletions cannot improve on allowing flips
at the same cost. Restore a removed row at its listed time and use a
neighbor's corrected bit. Any occupied such time can first be cleared.
Pinned times are distinct, movable rows with positive timing allowance
can be perturbed inside their intervals while preserving strict order,
and insertions can move in their open slots. Constant blocks can be
used for empty blocks. S is unchanged and U cannot fall. These arguments
assume unit costs, no required minimum spacing and no penalty on how
many rows move.

## Checks and replay

A new calculation by a second Codex agent reuses the hash-checked
[roster](roster.py). Sweep subsets of pending listed rows. A later
candidate must beat the first remaining deadline. Keep the smallest
S at each count of flips and ones and pair of endpoints. With first
and last bits summing to h, n rows and b ones, a=b+(S−h)/2 slots
accept an inserted one without new changes, and c=n−1−b+(S+h)/2
accept a zero. With m insertions choose the number of added ones
closest to balance in [max(0,m−c), min(m,a)]. Outside this interval
each excess costs two changes and can gain less than two in U.
For any fixed inserted counts the smallest completed S is the maximum
of S and the two endpoint-count lower bounds, as in [the proof](proof.md).
Hence keeping only the smallest S is sufficient.

Round each block's minimum **down** at 10⁻¹⁰ after comparing integer
numerators. Minimize the sum over budget splits. The true minimum
lies between this sum and strictly less than one extra rounding unit
per block. The neighboring signs certify the integer boundaries.
An independent enumeration including deletions and insertion choices
agreed on all 15,984 budget comparisons. All three pin rules agreed
on 3,060 target-word costs. [Check output](pin_check.txt).

From the project root, Python 3.12.14 with NumPy 2.3.5, using the
[original pinned inputs](README.md#replay-and-credit). Supply the
directory of the three pinned tables as an optional last argument
to pins.py if the current tools directory has since changed.

```sh
python3 -IB experiments/joint-order/pin_check.py
python3 -IB experiments/joint-order/pins.py S19A.csv
```
