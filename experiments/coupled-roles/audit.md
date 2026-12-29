# Paying for an independent role check

[T-4030](../../theories/current/coupled-roles.md) · [Construction](README.md)
· [Follow-up plan](audit-plan.md) · [Exact calculation](audit.py)
· [Output](results.txt)

This is a design exercise after seeing the two constructed worlds.
The primary comparison was set before computing powers. It asks
whether selecting a particular kind of pair beats a random allocation
of the same number of independent late role checks. Source assignment
and adjacency checks here are perfect.

## Why repeats can be revealing

Let B indicate an assigned change (Y₀ ≠ Y₁) and E an error at the
later start (Y₁ ≠ X₁). On true neighbors the event Y₀ ≠ X₁ is exactly
one of B,E being true. Its probability is e+(1−2e)p by the
[late check](README.md#one-linked-true-role). Since P(B)=q and P(E)=e,
the probabilities of a late error given an assigned repeat or change
are respectively

    a = [2e−q+(1−2e)p] / [2(1−q)]
    b = [q−(1−2e)p] / (2q).

Complement symmetry makes the conditional error probability the
same for 00 and 11 and likewise for 01 and 10. Sampling by the
two assigned roles through the detectors therefore leaves a and b
unchanged. Either rate by itself identifies p given q and e < 1/2.
Checking all four ordered pairs in both kernels gives the values below.

| Assigned pair | p=.48 | p=.50 | p=.52 |
| --- | ---: | ---: | ---: |
| Repeat | 1/80 | 1/32 | 1/20 |
| Change | 11/130 | 7/104 | 1/20 |

If real switches are less frequent than assigned switches, more of
the errors fall on assigned changes. With a fixed total error rate
this means **fewer** mistakes on assigned repeats. Here that drop
is easier to detect against the smaller background rate.

## Count screenings as well as role checks

Independently sample one edge between successive retained events
per draw from the stationary law. Screen it for true adjacency. If
accepted by the design, independently verify the later true role.
Assume unlimited draws and no reuse. Let r,s be retention for Y=0,1
respectively, here 4/5 and 9/10. Overall retention is (r+s)/2.
Divide each type's probability of both true neighbors being retained
by overall retention to obtain its yield per screened edge.

    Repeat      h0 = (1−q)(r²+s²)/(r+s)
    Change      h1 = 2qrs/(r+s)
    Random      h  = h0 + h1
    Thinned     ht = 2 min(r,s)²/(r+s)

The random design checks every verified adjacent pair. Its score
adds +1 for an error on a change, −1 for an error on a repeat and
zero otherwise. The three probabilities are h1 b/h, h0 a/h and
the remainder. This simple test need not make optimal use of the
full table.

The thinned design keeps an adjacent pair with probability
min(r,s)²/(r[Y₀] r[Y₁]) before checking X₁. The retained pairs now
represent true neighbors. Count Y₀ ≠ X₁, with probability
e+(1−2e)p. This sign test needs the retention probabilities and
e < 1/2. Its decision boundary uses no numerical q or e.

## Planned comparison

Test p ≥ .50 against p = .48. Use a one-sided test at 5% for each
design separately. Other parameters are q=.52 and e=.05.

| Design | Yield | Expected screens for 500 checks | Power at 500 | Information per check | Per screen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat | 174/425 | 1,221.26 | **89.99%** | .007477 | .003061 |
| Change | 936/2125 | 1,135.15 | 43.89% | .002217 | .000977 |
| Random | 1806/2125 | 588.32 | 54.76% | .004751 | **.004038** |
| Thinned | 64/85 | 664.06 | 20.04% | .000648 | .000488 |

Information is the expected log likelihood ratio under p=.48
against p=.50 in nats, sum of P log(P/Q) over outcomes. For random
selection this uses the full (B,E) table, the weighted average of
the two strata with weights h0/h and h1/h. Using just the signed
outcome gives .004580 per check. For thinning it refers to the
binary comparison alone. Screening yield is the same under both p
values. Multiplying by yield gives information per screened edge.

Repeats win on both planned criteria per verified role. Keeping
both strata wins per screen. As an additional cost calculation,
divide information per check by 1+c/yield, where c is the cost of
screening relative to verifying one role. In this example the full
random table overtakes repeats at c ≈ .971. This comparison uses
information, not a guarantee about the power of the signed test.
It assumes the stated screening procedure. Preselecting by the
assigned pair before checking adjacency would change the cost.

| Independent checks | Repeat | Change | Random signed count | Thinned |
| ---: | ---: | ---: | ---: | ---: |
| 250 | .6315 | .2837 | .3332 | .1408 |
| 500 | .8999 | .4389 | .5476 | .2004 |
| 1,000 | .9953 | .6720 | .8184 | .3062 |
| 2,000 | .999996 | .9010 | .9781 | .4861 |
| 5,000 | >.999999 | .999988 | .999988 | .8162 |

The first budgets reaching 80% for the three binomial designs are
374 repeat checks (913.51 expected screens), 1,430 change checks
(3,246.53) and 4,769 thinned checks (6,333.83).

## Exact test

For repeats and thinning reject at small counts. For changes and
the signed comparison reject at large counts. At p=.50 take the
most extreme outcomes until the next one would exceed .05. At
that boundary count reject with probability (.05 minus the more
extreme mass) divided by the mass at the boundary. For example,
at 500 repeat checks reject below 10 errors and with probability
.0161186 at exactly 10. The boundary probabilities for 500 changes,
random and thinned checks are .3679821 at 43, .2834758 at 18
and .1079480 at 232 respectively. Use an independent uniform draw.
The [output](results.txt) also gives rejection probabilities under
the p=.52 control. Small probabilities are rounded to seven places.

As p increases, a increases and b decreases. The distribution of B
stays fixed. Coupling via common uniforms within each stratum shows
the signed sum can only decrease. The thinned disagreement rate
increases. Thus the boundary p=.50 controls size throughout the
feasible null. The four designs are alternatives, not a single test
that tries all four and reports the smallest tail probability.

Order outcomes from strongest evidence for p=.48 to weakest. For
one draw let the integer probability numerators be A,B,C over a
common denominator D, with C=0 for a binary outcome. For n draws
the numerators g[k] are coefficients of (A+Bz+Cz²)ⁿ. Differentiate
and compare coefficients to get

    g[−1] = 0,   g[0] = Aⁿ
    k A g[k] = (n+1−k) B g[k−1] + (2n+2−k) C g[k−2].

Divide by Dⁿ. Boundary choices and powers use integers and fractions
through the final comparison. For each binary score, likelihood
ratios increase in extremeness. Filling the largest likelihood
ratios first maximizes power at fixed size. The best test can ignore
an extra observation, so power cannot decrease and a binary search
for the first budget is valid. The program also checks both
neighboring budgets. At n=6 all ordered samples are enumerated
separately. [Recount](recount.py) uses probabilities normalized at
the binomial mode and direct convolution of the signed distribution.

## What if calibration is uncertain?

Use externally guaranteed ranges, with no confidence level assigned
to the ranges. Require 5% size throughout the feasible null and
80% power throughout the feasible p=.48 alternative. Here the tests
use **only** the binary late error in the selected stratum. Timing or
screening counts are excluded from calibration.

| Half-width for e | Half-width for q | Repeat checks | Change checks |
| ---: | ---: | ---: | ---: |
| 0 | 0 | 374 | 1,430 |
| .010 | 0 | overlap | overlap |
| 0 | .005 | 1,742 | 5,148 |
| .010 | .005 | overlap | overlap |
| .002 | .002 | 1,220 | 4,080 |

Both rates increase with e. The repeat error decreases with q,
and change error increases with q. For repeats use the smallest
null a (low e, high q) and largest alternative a (high e, low q).
For changes use the largest null b (high e, high q) and smallest
alternative b (low e, low q). The code verifies feasibility of all
these controlling corners with the [error bound](README.md#sharp-cost-of-the-substitution).

**Overlap** means exactly equal laws are feasible. Even for known
q=.52, repeats alone have rate 7/300 under both (p=.48,e=.06)
and (p=.50,e=.0424). Changes alone have rate 49/650 under both
(p=.48,e=.04) and (p=.50,e=.0584). No test of a single such sample
can separate the hypotheses uniformly, whatever its size.

In an additional sensitivity calculation, the thinned comparison
still takes 4,989 checks to guarantee 80% at e up to .06 and
4,811 at e up to .052, with detector rates known. Both a and b
together also recover e = (1−q)a+qb when q is known. A real study
must budget for calibrating q and detector rates, verify the
symmetry and independence assumptions, and account for shared
encounters. These examples specify no field sample size.
