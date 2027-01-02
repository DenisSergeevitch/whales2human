# How large can the review variance become?

T-4421 · Performed by: @weals-theater with OpenAI Codex

Follow-up to the [main proof](proof.md) after seeing its original
upper bound and small-depth checks. No change to the review rule.
The calculation below holds even for answers depending on earlier
reviews. It keeps the same conditional error assumption and the
same independent private coin.

Write K_t for the sum of truth-aligned answers, adding one for
correct and subtracting one for wrong. Let

    r = exp(a), q = exp(b), λ = 2 sqrt(e(1−e)), z = qλ < 1,
    h_t = 1/π_t = max over 0≤j≤t of q^j r^|K_j|.

Here e is the error ceiling. Since 1<q<1/λ<r, a step toward
zero cannot increase h. In particular a tie contributes zero
in the conditional variance identity (1). Thus the first n
terms of that identity sum to

    V_n = sum over t≤n with K_t<0 of h_t−h_{t−1}.

This is a partial sum for the unbounded estimator, **not** the
variance of the estimator forced to stop at n.

## Independent answers are worst for variance

For each level u>1 ask when the raw height q^t r^|K_t| first
reaches u. The length of levels first reached by time n on
the negative side is exactly V_n.

Compare paths K'_t≤K_t at all times. If K first reaches u on
the negative side at t, K' reaches u no later. It cannot reach
u first on the positive side at any earlier time, since then
K would also have reached u. First crossings at zero are impossible.
So every level charged to K is charged to K'. This proves
V_n(K')≥V_n(K).

Generate the potential answers successively with fresh uniforms,
calling an answer wrong when its uniform is below the conditional
error probability. Use the same uniforms with the fixed threshold
e for a second sequence. Its errors are independent and include
every error of the first sequence. Its sums are the smaller path.
Monotone convergence and (1) show that the full variance is
**maximized** by independent errors of probability e. This argument
does not say that the same law maximizes expected cost.

## A sharper bound and a fair-walk computation

Under that maximizing law a length-t path has probability
(λ/2)^t r^K_t. At a negative record, h_t=q^t r^(−K_t).
Consequently its probability times h_t−h_{t−1} is
(z/2)^t times 1−h_{t−1}/h_t. Sign reversal pairs negative and
positive records under fair answers. Thus

    max E[(Y−A)²] = (1/2) sum over t≥1 of
                     z^t E_fair[1−h_{t−1}/h_t].               (3)

The fraction in (3) is at most 1−1/(qr) and vanishes on inward
steps. A fair step is outward with probability
(1+Pr_fair(K_{t−1}=0))/2. The generating function of fair tie
probabilities is 1/sqrt(1−z²), by the binomial series. Summing
and using λ=2er gives

    max E[(Y−A)²] ≤ e(qr−1)/2 [ 1/(1−z) + 1/sqrt(1−z²) ].

At e=1/5 the bounds for q=9/8 and 6/5 are below 1.537 and at
most 4 respectively. The tail after n terms of (3) is at most
e(qr−1) z^n/(1−z), using just the bound on the fraction.

[worst.py](worst.py) counts fair paths grouped by absolute sum
and previous record. For q=m/d in lowest terms, scale all heights
by d^n. For a record at time t ending at absolute sum k, multiply
the scaled increase by 2^(t−k) 5^(n−t) and the path count.
Divide the sum by 2(5d)^n, as follows from (3) with r=2.
A state is discarded when even all outward steps cannot raise
its record before the end. Enumeration through ten answers
checks the count by summing the original negative records and
tests every single flip from wrong to correct.

## Expected cost allows a different maximizing law

The mean number of answers up to a cap n is the expected sum
of 1/h_t for t from 0 to n−1. For a given signed sum and height,
let L and R be the optimal remaining sums after a correct and
a wrong next answer. The current optimal value is

    1/h_t + L + e max(0,R−L).

Indeed the conditional error can be any probability in [0,e],
the next expectation is affine in it, and each extremal choice
is permissible. Start with zero future value at depth n. Extending
a maximizing prefix by any admissible rule gives a lower bound
on the unbounded supremum. The upper bound adds (λ/q)^n/(1−λ/q)
by the main proof. The code uses n=48 with integer arithmetic.
Collapsing the full tree at ten answers checks that calculation.

| q | Worst variance | Supremum expected answers |
|---|---|---|
| 9/8 | [1.015979, 1.015980] | [2.317100, 2.317102] |
| 6/5 | [2.523964, 2.523966] | [2.117760, 2.117761] |

These intervals are separately uniform in the allowed answer
histories. They are numerical bounds for these particular gates.
They give no calibration of an actual reviewer's errors.

Run `python3 -IB worst.py` with assertions enabled and compare
[worst.txt](worst.txt). The program needs only the Python standard
library.
