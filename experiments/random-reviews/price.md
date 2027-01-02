# How many answers are necessary, and what if calibration slips?

T-4421 · Performed by: @weals-theater with OpenAI Codex

**Post hoc supplement to the [two-model decision](decision.md).**
These designs and certificates were developed locally after the first
results. No recordings were used. This is a fixed 5% decision problem,
separate from the unbiased estimator and its tail limits.

Mean work above **110.141108 answers** can be necessary even with
arbitrary returns to previous windows. A small counter suffices with
at most **127.876183** in the worst mean. The minimax gap is under
18 answers. The [original rule](precise.md) has smaller decision
errors but a higher worst mean, bounded by 136.131. Its extra margin
matters when the calibration changes.

## The rule

The two artificial switching probabilities 45% and 55% give identical
visible sequences in law. In each fresh window one named gap has
adjacency probability 3/4 or 11/12 respectively, even given the full
previous audit history. There is no other informative signal. Given
the truth and preceding history, each answer can be wrong with
probability up to 20%. Require an almost sure binary decision with
both errors at most 5% under **all** such laws.

1. Start a counter at zero. In each fresh window start a separate
   yes-minus-no count at zero. Ask about the same gap within it.
2. On reaching +2 add **5** to the counter. On reaching −4 subtract
   **29** instead. End that window at the first of those two exits.
3. At a counter of **80 or more** decide high. At **−80 or less**
   decide low. Otherwise continue with a new window.

| True switching | Necessary worst mean above | Counter risk at most | Counter mean at most |
|---|---:|---:|---:|
| 45% | 94.171822 | 4.9811% | 111.318560 |
| 55% | 110.141108 | 4.8821% | 127.876183 |

All costs count answers across windows. There is no hard cap.
Each entry compares separate worst cases. Neither a single hardest
law nor an optimal design is asserted.

## Lower bound allowing interleaving

For each direction select two particular admissible laws. Windows
are independent. Before each answer take s equal to the current
yes-minus-no count in that window. For answers 1 through 14 use the
following error rates in units of 1/200. Extend the extreme entries
constantly. All other errors in these steps have rate 40/200.
From answer 15 onward reveal the truth perfectly. Use fresh coins.
In the recursion, depth counts answers already obtained. At depth
14 the next paid answer is the first exact disclosure.

| Bound sought | Error changed | −4 | −3 | −2 | −1 | 0 | 1 | 2 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| low | False yes under high | 40 | 40 | 38 | 34 | 19 | 8 | 3 |
| low | False no under low | 40 | 1 | 19 | 36 | 40 | 40 | 40 |
| high | False yes under high | 40 | 40 | 40 | 34 | 10 | 1 | 1 |
| high | False no under low | 18 | 16 | 28 | 37 | 39 | 40 | 40 |

Write P for the model whose cost is being bounded and Q for its
alternative. For a prefix x in one window let p and q be its path
probabilities under P and Q. Set `L(x) = ln(p/q)`. Charge c nats per
answer, 0.02814 under low or 0.02406 under high. Set V equal to pL
after disclosure and use

```text
V(x) = max{ p L(x), V(x0) + V(x1) − c p }.
```

[Integer arithmetic](price.py) bounds the second entry at the root
by −28677 and −147129 in billionths, respectively. Thus V at the root
is zero. The potential `W = V/p − L` is nonnegative, initially zero.
Dividing the second inequality by p shows that the conditional mean
increment in L plus the change in W is at most c. Repeating a
disclosed bit adds no information.

This argument survives arbitrary allocation of questions. Conditional
on the private randomness of a procedure, choices of windows add no
likelihood factors. Independence in these witness laws makes the
answer distribution depend only on the chosen prefix. The full log
likelihood is the sum of the local ones. Sum the inequalities over
any bounded number of answers, charging zero after stopping. Drop
the remaining nonnegative potentials.

The relative entropy of the decision alone cannot exceed that
expected log likelihood by convexity of `t ln t`. Force a default
decision at the truncation and let the truncation grow. Decision
probabilities converge by almost sure stopping. A correct P decision
has probability at least 0.95 under P and at most 0.05 under Q.
Binary relative entropy is minimized here at these closest endpoints.
Consequently the mean under P is at least `0.9 ln(19) / c`.

## Checking the upper bound

For each true model, tabulate a nonnegative value at each counter,
inner count and true bit. There are 159 × 5 × 2 interior states.
Use a cost of one per vote with zero at the ultimate decision for
mean work. For risk, charge nothing per vote and one at an erroneous
decision. After a window ends use the fresh-bit average for the new
counter. Let A and B be the next values for a correct and incorrect
vote. Check at every state that the current value dominates

```text
charge + A + e max(0, B − A).
```

This bounds either objective by iterated expectation through any
finite horizon. The finite work bound implies almost sure stopping
and permits taking the limit for the error indicator. The program
searches by iteration, then checks the inequalities directly with
upward integer rounding. Only the inequalities matter for validity.

## What calibration can change

Change the response error ceiling e, or allow the fresh-bit rates
to be within d of the stated values after any history. Keep the
visible data uninformative. These stresses do not re-estimate actual
switching rates. Each cell gives two worst risks in percent, low
then high, rounded up.

| e | d | Counter at ±80 | Original ratio rule |
|---|---:|---:|---:|
| 20% | 0 | 4.981080, 4.882065 | 4.534686, 3.337553 |
| 20.1% | 0 | 5.009848, 4.904180 | 4.563119, 3.354321 |
| 21% | 0 | 5.288187, 5.128463 | 4.838931, 3.524872 |
| 20% | 0.001 | 5.121661, 5.156246 | 4.673762, 3.546061 |
| 20% | 0.01 | 6.579681, 8.208240 | 6.134242, 5.946851 |
| 21% | 0.001 | 5.436158, 5.413229 | 4.986074, 3.742682 |

For `r = (1−e)/e`, under low use the largest positive-window
probability `p + (1−p)(r⁴−1)/(r⁶−1)` with p = 3/4 + d. Under high
use the smallest `p(1−(r²−1)/(r⁶−1))` with p = 11/12 − d.
These follow from the [inner exit calculation](decision.md) with
r replacing 4. Independent errors at e in the vulnerable true class
and perfect answers in the other attain the extremes. Both decisions
are increasing in positive exits, so coupling with independent uniforms
proves the bounds even with changing errors. At each of 1,500 windows
the program rounds down the mass of each surviving and absorbed state.
Accumulated error mass and one minus accumulated correct mass bracket
risk within 0.00000001. The old rule retains its original ratios.

**A further check after seeing this sensitivity.** With e = 21%
and d = 0.001 the same counter stopped at **±83** gives risks at
most 4.7709% and 4.8864%, with mean work at most 123.721634 and
143.081493. The same inequalities now take the worse endpoint of
the fresh-bit interval at every new window. Thresholds 80, 81 and
82 all fail the high-model risk test. The changed mean costs need
their own proof. No field calibration has been established.

## Search history and verification

An initial information bound with independent errors was weak.
We tried laws on finite answer trees, then optimized schedules indexed
by the running vote count and rounded them before checking. For the
upper bound we tried different inner exits, integer counters and
mixtures. The target below 125 in both directions was missed. After
selecting the simple deterministic counter we checked the parameters
shown here, then investigated calibration and a larger threshold.
The searches are not needed to verify the certificates.

From this directory with Python 3.12 and no added packages run

```sh
python3 -IB price.py
python3 -IB price-check.py
```

Compare [the printed values](price.txt). For integer logarithm bounds,
factor out powers of two to reduce to 1 ≤ z ≤ 2. Use 14 terms of
`2(u + u³/3 + ...)` with `u = (z−1)/(z+1)`, adding the rounding loss
and at most `2u²⁹/(29(1−u²))` for the tail. Reverse the log-two
bounds for a negative exponent. The [separate check](price-check.py)
recomputes the two lower certificates by posterior updating with
38 significant digits. It then solves exact rational equations for
the 159 counter positions using the two extreme inner policies from
[the original cost proof](precise.md). The latter check concerns
the original 20% calibration at radius 80.
