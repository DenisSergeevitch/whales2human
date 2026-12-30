# Why reissuing a pair of forecasts constrains the first forecast

T-5041 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

[Results](README.md) · [Inputs and numerical checks](replay.md) ·
[No new starts](plan.md) · [A new W](repeat-plan.md)

## The extra assumption

Fix the annotated history at an eligible decision s. The training fit
and the definition of the retained stream stay fixed. Use the same
tag, REC, W label, and set C of **all** other starts, even a voice
absent at s. Take the two waiting times X and Y to be the next W and C
on that stream, including the later start when both occur. Delay beyond
15 s includes no recorded return. Assume the forecasts are conditional
on the available annotated history at each eligible decision. Treat
validity, role and dispute flags as metadata supplied at the start as
in the [first plan](plan.md). The requirement is stronger than conditioning
only on a smaller vector of model features. In particular, at a second
decision we still know the first decision, its inputs and its winner.

Use [T-3462](../race-ranks/plan.md) at s. Write F(x) and G(y) for
the two raw return probabilities through delays x and y, w = F(15),
c = G(15), d = w+c−wc. The four probabilities of both starting, W
alone, C alone and neither are wc, w(1−c), (1−w)c and (1−w)(1−c).
A starter's conditional delay law is the same in the solo and joint
cases. Among joint starts the ranks U = F(X)/w and V = G(Y)/c have
uniform margins with joint CDF K. Thus for x,y between 0 and 15,

    J(x,y) = P(X>x, Y>y) = 1−F(x)−G(y)+wc K(F(x)/w,G(y)/c).

## A W start changes the inputs

Let r be the delay of the first subsequent W and set t = s+r+1.
For a W rank bin i let Eᵢ mean that 0<r≤9, W has rank in i, that
same W gives another eligible decision at t and C has yet to start
by t. Allow additional W starts. The first rank is defined whenever
W starts, whether or not C ever starts. All these conditions are
known at t. No future support or resolution screen enters Eᵢ.
Use the same model at **every** such decision, even near a recording
end. This is a condition on what the forecasts describe. A service
that only issues forecasts after checking future coverage would
require a different calculation.

The [fitted clocks](../after-overlap/score.py) use a voice's own age
and preceding gap. On Eᵢ every C voice has kept its preceding gap
and aged by r+1. A voice removed after 30 s already has zero rate
there. Older voices cannot become active without a new start.
The rate for newcomers is a fixed constant on this training fold,
and the first C still includes them. No retained start lacks a label.
The new W and any subsequent W can change the W hazard freely.
Neither W's gaps nor the new cue enter the fitted C rates. Therefore
for any delay set B in (10,15], measured from s, the second C
forecast on Eᵢ must give

    P(Y in B | history at t) = G(B)/(1−G(r+1)),

where G(B) denotes the first raw C probability. This follows by
subtracting cumulative C hazard through r+1 from every later value.
It uses only the common part of the forecast horizons. Retraining,
a shared covariate updated by W or permission to replace the earlier
losing time can break the argument.

## A forbidden set of C times

In the [published construction](../race-ranks/pairing.json) W bin i
allows at most three of the 2,048 C bins. Let Bᵢ consist of the times
in (10,15] whose original C rank lies outside those columns, and put
νᵢ = G(Bᵢ). The second decision occurs by s+10. On Eᵢ it assigns
Bᵢ probability at least

    νᵢ/(1−G(1)) ≥ L = max(0,G(15)−G(10)−3c/2048)/(1−G(1)).

The first forecast puts zero joint mass on W in bin i and C in Bᵢ,
since both would have started by 15 s. Integrating the second forecast
over the eligible histories in Eᵢ gives

    P(Eᵢ) νᵢ/(1−G(1)) ≤ P(Eᵢ and Y in Bᵢ) ≤ 0.

For positive νᵢ this forces P(Eᵢ) = 0. No forecast at any specified
continuous delay of probability zero is needed. This implication holds
at almost every first history under the proposed stream model. The
sets and thresholds are functions of that history. The union over bins
is finite. The observed subset with a later listed onset has probability
at most that of the trigger itself. It plays no part in conditioning
the second forecast.

L tests all bins together. If it is inconclusive one can use the actual
allowed columns to bound νᵢ for a particular bin. With independent
ranks on the same grid every column is available and Bᵢ is empty.
The restriction comes from the specific sparse pairing. Marginal
hazards can themselves vanish in some intervals, checked separately.

## How much independent mass?

Replace K by (1−ε)K + εΠ, with Π independent ranks. If L>0, the
upper bound on the middle probability above becomes ε mᵢ νᵢ where
mᵢ is the first raw W probability of returning within 9 s in bin i.
Cancel νᵢ, then sum over disjoint bins. The probability of a trigger
is at most ε F(9)(1−G(1)). For any replacement law with uniform
margins the corresponding sum before cancellation is at most ε wc,
so the trigger probability is at most ε wc/L. Cap both bounds at one
and use one wherever L is inconclusive. Add these upper bounds over
the fixed list of first histories. Reaching the observed supported
count **in expectation** requires their sum to be at least that count.
This needs no independence across anchors. Feasibility at a larger ε
is open. Any constraint from the two fitted winner fractions applies
only to the independent replacement considered in [mix.py](mix.py).

### What if W changes C's rate?

An implication added after scoring. Keep the first pair as the actual
next starts and still forecast on the full history. For the exact
sparse pairing even strict positivity of the second forecast on Bᵢ
almost surely on Eᵢ suffices when νᵢ>0. If Eᵢ had positive probability,
integrating that strictly positive forecast over Eᵢ would give positive
joint mass, contradicting the first forecast.
A reissued C density positive almost everywhere over the last five
seconds suffices because G has a density. The zero therefore survives
many changes to the rate. The quantitative bounds used the specific
aging rule.

For instance, suppose every reissued probability of Bᵢ when L>0 is
at least κνᵢ/(1−G(1)) for some common 0<κ≤1. With independent
replacement the trigger bound then uses ε/κ in place of ε. To
reach 161 supported triggers in expectation requires ε/κ>0.19449.
Combining this with ε≤0.000014961 gives κ<0.000077. This limits
a **uniform guarantee** over possible histories. It estimates no
individual change in rate.

## Scheduled refreshes without an intervening start

This is a **separate** hypothesis even when no second real decision
exists. At delay δ on the path with no starts, require

    J(x,δ)/J(δ,δ) = (1−F(x))/(1−F(δ))   for δ≤x≤15,

and the reverse marginal condition. Since K(1,v)=v, taking x=15
gives J(15,δ) = (1−w)(1−G(δ)). Here 1−w>0, so substituting forces

    J(δ,δ) = (1−F(δ))(1−G(δ)),
    J(x,δ) = (1−F(x))(1−G(δ)).

The reverse condition gives the other half of this cross. For any
two scheduled times a<b, including 0 and 15 as endpoints, the event
a<Y≤b and X>b guarantees C first. Every C win in this interval
requires X>a. Subtracting the corresponding joint survivals bounds
the unconditional mass by

    (1−F(b))(G(b)−G(a))   and   (1−F(a))(G(b)−G(a)).

Sum disjoint intervals and divide by d for a C fraction among windows
with a return. This works with different laws in different windows.
Refreshes at every time would force the entire product law through
15 s. A finite grid gives bounds only. A new informative observation
during the silence would invalidate the proposed aging rule.
