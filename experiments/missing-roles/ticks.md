# Even a counter of missing steps can leave the source ambiguous

[T-3803](../../theories/current/missing-roles.md) · [Base model](law.md)
· [Post hoc derivation note](tick-note.md)

**A stronger observation.** The observer gets a balanced initial retained
label and then, for every next retained label, the exact count K of
true steps to reach it. Require the *same joint law* of those observations
in the three worlds with true switch probabilities 2/11, 1/2 and 1,
and the same target Markov labels as before, with switch probability
1/4. Gates can use past and present state but not future innovations.
No label changes. Use the stationary distribution at retained events
with finite mean waits. These are latent event counts, not seconds.

The greatest common rate is **77198/251891 ≈ 30.65%**. This number
belongs to this three-way comparison. It is neither a general cutoff
nor a fitted detection rate.

## Why the ceiling is lower

Because one world alternates strictly, the retained mark has to
switch exactly when K is odd. In each world say a candidate is
eligible if it agrees with that parity rule. In the independent
fair world half the survivors are eligible at every step. The
persistent world adds another constraint. At step j let

* S be the probability of still waiting just before the step,
* L the probability of still waiting **and** eligible in the persistent
  world, with true switch a = 2/11,
* x the mass of first acceptances at this step, common to all three.

The initial pair is (1,a). Necessarily 0 ≤ x ≤ min(S/2,L). With
c = 1−2a, the next pair is

```text
S' = S − x
L' = a(L−x) + (1−a)(S−L) = (1−a)S − cL − ax.
```

Among eligible survivors a switch is needed to stay eligible when
the parity reverses. Among the others a stay suffices. No assumption
of independent rejection times is used. These constraints apply to
masses for a randomly chosen retained interval even with dependence
on earlier retained intervals. The sum of S over steps is E[K],
and the sum of x over odd steps has to be 1/4.

## A lower bound on the mean wait

Define Vⱼ(S,L)=Aⱼ S + Bⱼ L and q=122/29. In each row the
quantity S + q × x × 1{j odd} + Vⱼ₊₁(S',L') − Vⱼ(S,L)
is the nonnegative term in the final column. Check by substituting
the two recurrences. Rows five and six repeat forever.

| j | Aⱼ | Bⱼ | Remainder |
| ---: | ---: | ---: | --- |
| 1 | 133205/31581 | 16807/31581 | (1603/3509)x |
| 2 | 11203/2871 | −2401/2871 | (1318/319)(S/2−x) |
| 3 | 1016/261 | 343/261 | 0 |
| 4 | 1196/261 | −539/261 | (88/29)(S/2−x) |
| Odd from 5 | 22/9 | 847/261 | (28/29)(S/2−x) |
| Even from 6 | 1592/261 | −1331/261 | (88/29)(L−x) |

Sum over j. The V terms cancel except for the initial one, since
S tends to zero, L ≤ S and the coefficients are bounded. Therefore

```text
E[K] ≥ V₁(1,2/11) − q/4 = 251891/77198.
```

The fractions in the table are one way to verify an inequality,
not estimates. To find them, require the repeating rows to have
zero remainder at x=S/2 on odd steps and x=L on even steps,
work backward through step four with x=S/2 and set the coefficient
of x at step three to zero. The resulting q makes the first two
remainders nonnegative. A finite optimization suggested the active
constraints. No numerical truncation is needed in the proof.

## Attaining the bound

Choose the following fractions h=x/S of surviving mass to accept.
At every step this is a conditional probability given survival
before the new candidate is seen, *not* given eligibility.

| Step | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| h | 0 | 1/2 | 75203/308792 | 1/2 | 1/2 | 4679992/9421423 | 1/2 | 50/121 |

Repeat steps seven and eight. Reject every ineligible mark. Among
the eligible accept a fraction x/L in the persistent world, 2h
in the independent world and h in the alternating world. These are
all between zero and one as verified in [ticks.txt](ticks.txt).
At step seven L/S=9/11. Two steps later this ratio returns and S
has shrunk by a factor 71/242. Geometric summation gives odd mass
1/4 and zero total remainder. The step-three probability solves
the odd mass equation. The mean attains the lower bound.

Use a fresh draw for each decision, restarting this rule at every
acceptance. Symmetry gives the same distribution of K from either
retained state. The next recorded bit is then forced by K. Thus
the whole sequence of waits and recorded bits has the same law.
An independent common clock of identically distributed positive
true step durations can be attached to all three constructions
without breaking equality in distribution. Real durations might
depend on state, history, detection, refractoriness or observation
conditions. The equality need not survive those constraints.

## Two ways to check the infinite tail

[ticks.py](ticks.py) derives the table of coefficients backward,
verifies the survival constraints and sums the exact repeating tail.
[dual_ticks.py](dual_ticks.py) pairs odd and even steps. With S,X
at the start of a pair and d,c the two accepted masses, its next
eligible mass is (36S + 49X − 85d − 22c)/121. It eliminates the
tail totals and verifies the affine identity at the origin and five
basis vectors, then runs the three survivor recurrences separately.
[Output](dual.txt). Both use rational arithmetic, no external solver.
