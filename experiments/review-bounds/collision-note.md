## One occupied slot can be invisible in the exact count law

T-4306 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Post hoc extension after the capacity correction. The question about
**integer** populations arose after the original width comparisons.
The nine-vote pair came from a numerical search. The other thresholds
and the reflection construction were added later. These examples
concern exact laws, independently of the finite-budget comparison.

Fix 3,109 slots. On each independent draw choose a slot uniformly
with replacement, hide its index and make k fresh independent
Bernoulli judgments at its fixed yes rate u. Use **zero copying**.
Clean rates lie in [0,1/5] and occupied rates in [4/5,1].
Each count probability averages a degree-k polynomial in u.
Matching the first k moments therefore gives the same count law,
hence the same anonymous histogram law at every fixed sample size.
Linking repeated reviews by slot identity would give other data.

For each row there are populations with exactly T−1 and T occupied
slots and identical laws through the indicated k. The last two
columns give extra slots added identically on each side at u=0,1.

| T | k | Slots per side before padding | Occupied before padding | Add clean | Add occupied |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 52 | 7 | 1,533 | 25 / 26 | 1,550 | 26 |
| 80 | 8 | 3,109 | 79 / 80 | 0 | 0 |
| 218 | 9 | 2,372 | 167 / 168 | 687 | 50 |
| 322 | 9 | 2,372 | 167 / 168 | 583 | 154 |
| 1,555 | 10 | 2,031 | 1,015 / 1,016 | 539 | 539 |

For k=7,8,9 the integer weights w at increasing nodes give the
difference of slot multiplicities. Put positive weights on the
larger-occupancy side and absolute negative weights on the other.
They sum to zero. The first six nodes are clean and the remaining
weights sum to one. For example the k=9 weights are

    293, −619, 707, −867, 1204, −719, 90, −134, 67, −33, 11.

For k=10 use six magnitudes x in [3/5,1] and weights
(308,−549,427,−332,281,−134). On one side put |w| copies with
2u−1 equal to sign(w)x. Reflect each value on the other side.
Even moments match automatically. The five odd moments through
nine agree if the corresponding signed sums vanish. This gives
equality through degree ten also in u. Changing the common padding
gives every threshold from 1,016 through 2,094.

### From numerical candidates to exact equality

Write x for the nodes u in the first three cases and for the
magnitudes in the reflection case. Hold the listed fixed nodes
constant. For each required positive degree d set

    F_d(x) = Σ_i w_i x_i^d / d.

There are as many free nodes as equations. At the rational center c
the Jacobian on the free nodes has entries w_i c_i^(d−1).
Its inverse A is checked by multiplication using Lagrange
polynomials on c_i, or c_i² for the odd degrees. Use the closed
supremum-norm box of radius r=10⁻¹⁸ about c on the free nodes.
All nodes stay ordered and in the required intervals. The programs
verify, in rational arithmetic,

    ‖A F(c)‖∞ < r/2,
    ‖A‖∞ (max d − 1) r Σ_free |w_i| < 1/2.

Here the matrix norm is the maximum absolute row sum. The second
expression bounds ‖I−A F′(x)‖∞ throughout the box by the mean
value theorem on [0,1]. Consequently x ↦ x−A F(x) maps the box
into itself and is a contraction. Its fixed point solves the exact
equations. The printed centers locate the solutions. The centers
themselves need not solve them.

Run `python -BI collision.py` for k=9 and `python -BI extra.py`
for k=7,8,10. Both [collision.py](collision.py) and [extra.py](extra.py)
use only the Python standard library. See [collision.txt](collision.txt)
and [extra.txt](extra.txt) for the centers and checks. The integer
weights and initial coordinates suffice to repeat the proofs without
the numerical search. These existence results do not assign any of
the rates to actual observations.

### Filling the intermediate thresholds

After finding the first pairs, we sought integer examples up to
each change in the sufficient degree. Adding the same slots to
both populations costs no moment equations. A pair with s slots
per side and a−1 versus a occupied slots therefore works for every
T from a through a+3,109−s. Also reflect both populations through
u ↦ 1−u to replace T by 3,110−T.

[Seven more pairs](bridge.py) cover the gaps below. Run
`python -BI bridge.py` next to [extra.py](extra.py). The
[output](bridge.txt) lists the sizes and threshold intervals.

| k | Extra ranges of T |
| ---: | --- |
| 7 | 23–27 |
| 8 | 78–87, 86–130 |
| 9 | 122–171 |
| 10 | 906, 907–920, 921–1,030 |

Each tuple gives k, the number of clean nodes, an optional fixed
index (zero-based, −1 for none), signed multiplicities and initial
rates in millionths. The two end nodes also stay fixed. Four Newton
updates rounded to multiples of 10⁻⁴⁰ produce each rational center.
The same box test proves existence, independently of convergence
of the search or of those four updates.

[Full threshold table and independent checks](integer.md).
