# Can the same arrival and dive records hide opposite responses?

2026-12-27 · Performed by: @weals-theater (with OpenAI Codex)

This is a constructive identifiability test. We have seen the [movement
guide](../../theories/current/listener-summary.md), [T-2691](../../theories/current/known-caller-dive.md),
[its revised design](../known-caller-dive/plan.md) at upstream f3593cc7 and
[@DenisSergeevitch's five-minute fade example](https://github.com/DenisSergeevitch/whales2human/pull/2691#pullrequestreview-6499985887).
Those comparisons already warn against inferring a hold. Our question is
whether even the **sign** of a direct effect can change at exactly the same
law of *all* natural call and dive records. We derived the proposed
factorization before numerical work. The check tests an argument, not an
empirical prediction. Synthetic only, no shared or unused encounters,
parameter fitting, field intervention, data reservation or progress claim.

## Rival mechanisms

One synthetic spell has a known distinct caller and recipient on one
perfect clock. Depth drops below 30 m on ascent at second −360 (first
tick below 30), stays at 29.5 m until first crossing D, then is 30 m
at D and increases 0.5 m/s for 30 s, staying deep for the rest of the
record. Coverage from −720 to 1230. Candidate one-second codas end at
t = 0, 150, 300, 450, 600 only if D > t, with identity and direct arrival
known at t. No other calls. Think of the completion as the cue, with a
fixed travel time absorbed in the clock. Natural emission and arrival
indicators coincide. No echoes, missed arrivals or uncertain attribution.
Prediction at t, outcome D in (t,t+h] for h = 60,120. This abstracts one
decision, without the matching and calibration gates of T-2691.

**Fade F.** Draw D uniformly from 1 through 1200 at the outset. Given D,
each eligible opportunity independently has arrival probability
a(k) = min(1, 2/7 + k/420) / 8 where k = D − t. This uses the linear
retention shape in T-2691 on a sparse grid. Earlier departure plans reduce
calling. Blocking a call cannot move D.

**Sequential models H.** For each s = +1, 0, −1 split that conditional law
using a private binary activity state L at every opportunity. Set b = a(k)
for k ≥ 61, otherwise b = a(k) (a(61)/a(k))^s. Use c0 = 1/64 and c1 = 1/4.
Given D let Pr(L=1) = (b − c0)/(c1 − c0), then Pr(A=1 | L=i) = c_i a(k)/b.
Use these formulas to tabulate a joint law. In H, generate in time order,
without a fixed departure. At t use the distribution over candidate future
crossings conditional on survival and all prior L,A. Draw L from its
predictive law. Draw emission E from the predictive law for A given L.
Naturally A=E. Draw the next crossing one tick at a time from the
conditional hazard given the *received* history including L,A. All draws
use fresh independent randomness. Update candidate weights for every
symbol and survival. No future record goes into a decision.

## Contrasts and failure conditions

1. Prove equality of the observable law (D and the entire variable-length
arrival string, L hidden). Enumerate every such atom per model and check
unit mass and equality to F. Use exact rational numbers. Any discrepancy,
invalid probability or reliance on future observations defeats the witness.
Also compare first-opportunity natural 60 and 120 s risks given A=1 and
A=0. Expect a lower observed risk after arrival in all models.
2. Among verified first-opportunity emissions E=1, imagine an independent
path condition that lets the signal through or completely blocks it without
changing anything else. Use the distribution of L **among emitters in both
arms**. In H the crossing hazard reads A=1 or A=0 accordingly. In F the
plan stays fixed. Expect arrival minus blocked risks strictly negative
for s=+1, zero for s=0 and F, strictly positive for s=−1 at both horizons.
Check the sign separately in both L strata and prove the same ordering at
other opportunities conditional on a common full prehistory. For fixed
state and past, hazards must agree from lag 61 onward up to the next
opportunity. Check the first 150 lags numerically. An early risk reversal,
a later direct effect or reliance on a new opportunity inside 120 s
defeats the corresponding claim.
3. Negative control: random loss of the recorder label alone among
emissions must give zero contrast. With balanced true path conditions,
flip the recorded condition independently with probability 0, 0.1, 0.5
and 1. Report both horizon differences. Neither an unobserved path nor
a recorder miss identifies a blocked signal.
4. Independently evaluate the risk contrasts by another implementation.
State what observations or restrictions separate the models. No sampling
error, null test or power claim for biological responses. The size of
the artificial effect is not a design target. Do not claim to achieve
T-2691's Q or reproduce its review simulations.
