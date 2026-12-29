# A common failure can leave even the correct switch rate ambiguous in sign

T-4547 · @weals-theater with OpenAI Codex ·
[Post hoc plan](blind-plan.md) · [Program](blind.py) · [Output](blind.txt)

This extension followed the [first counterexamples](witness.txt).
It breaks conditional independence over searches **given just
the true path and primary decisions**. All procedures on the same
gap share a possible blind spot. The ordinary, detectable class
still obeys the [initial model](plan.md).

Suppose a true step from role i has probability tᵢ of a repeated
role, missed by the primary detector and inaccessible to **all**
searches. Otherwise generate a true transition with an effective
model using matrices P*, F*, D*ₓ. Put T=diag(t₀,t₁), L=I−T.
Then

~~~text
P = T + L P*,      F = T + L F*,      Dₓ = L D*ₓ.
~~~

A naturally missed repetition can have either origin. The probability
of finding it, averaged over them, is still strictly positive when
the effective sensitivities and F* are positive and tᵢ<1. But
two failed searches are now informative about the same hidden cause.

## All depths and any number of passes

In the notation of the [main proof](proof.md), use the effective
model's e for accessible failures and keep all alarm probabilities.
The actual quiet operators are

~~~text
K_S = b_S (I−T) − (L F*) ⊙ e_S = L K*_S,
J_Sₓ = L J*_Sₓ.
~~~

Cancellation in every product proves equality for every hidden
label sequence and any number of simultaneous passes. All subsets
of quiet passes are included. Even if alarm rates are known exactly,
the reported law cannot tell how many such invisible repetitions
occur. This is equality of observed marks, planted labels and
answers, without the durations or true miss counts of individual gaps.
An independent external audit can still measure the overall miss rate.

## Add an exact total

Assume the effective law is recovered under the sufficient conditions.
Suppose we also know the proportion u of **all true steps** that
were invisible repetitions. This is stronger than merely admitting
that searches may share errors. Given the effective miss rate m*,
the full primary miss rate is u+(1−u)m*, so its exact population
value would also supply u.

With π the true stationary row, πL is invariant for P*. It sums
to 1−u. Thus if π* is stationary for P* and sᵢ=πᵢtᵢ,

~~~text
πᵢ = (1−u)π*ᵢ+sᵢ,       s₀+s₁ = u,
r  = (1−u)r*,           λ = 1 − r/(2π₀π₁).
~~~

Here r and r* are the respective stationary change probabilities.
Every change uses an effective step. The identity for λ=det P
follows from the balance of changes in both directions.

The attainable π₀ fill the interval from (1−u)π*₀ to (1−u)π*₀+u.
Indeed choose any s₀ from 0 to u and set tᵢ=sᵢ/πᵢ. These values
are in [0,1) for u<1. The smallest determinant occurs at the end
farthest from one half. The largest occurs at the point closest
to one half. Continuity gives all intermediate values. This bound
is exact for the stated class with invisible **repetitions** only.
An independent true role share or the split of invisible mass by
role would close it.

## Two roles suffice

Start with the unshifted boundary inputs in [model.py](model.py).
Change the two true off-diagonals of P* to 199/360 each, keeping
the miss matrix and mark split. Set u=1/10. The change rate becomes
199/400. The full primary miss rate is 1417/4000. The attainable
determinants fill [−1/198, 1/200].

| Fraction of invisible steps from role 0 | True share of role 0 | Determinant | Expected excess at eight true events |
|---:|---:|---:|---:|
| 1/2 | 1/2 | 1/200 | −0.013106172 |
| 1/20 | 91/200 | −31/9919 | +0.008144747 |

The two strict signs hold at every true block length at least
three. This mechanism requires no pooling of outside sources
as in [#4508](https://github.com/DenisSergeevitch/whales2human/pull/4508).
The difference comes from the unobserved **composition** of the
repeated events. The change rate and the mean after permuting
the same roles are different questions.

The check sums all true sequences at lengths 3 to 8 and all 448
endpoint, hidden-label and answer cells through two planted starts
for A, B, AA, AB and BB by direct absorption. All six two-pair
fits return the effective law. Agreement of the paired searches
does not diagnose this shared failure.
