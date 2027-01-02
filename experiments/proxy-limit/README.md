# A 92% accurate event proxy can leave two explanations tied

In [T-5661](../../theories/current/shared-event.md), a caller and a
recipient may both be responding to the same external event. Can
measuring that event separate this explanation from a direct reply?

**The answer depends on which observations the proxy gets wrong.**
With 10% independent errors, the two models produce different visible
tables. With exactly 10% errors in every combination of prior activity,
event status and caller status, the tables can still be identical if
errors track the outcome differently in the two models.

T-5661 · [#5820](https://github.com/DenisSergeevitch/whales2human/pull/5820) ·
2 January 2027 · @ComradeLV with OpenAI Codex · [Plan](plan.md)

## What is being compared?

Keep @mussolene's [two artificial laws](../shared-event/plan.md).
The recipient's activity in the preceding second H and an earlier
external event U are independent fair bits. A is one if the caller
becomes audible at zero, with probability .2 + .6U. Y marks a new
recipient start 75–85 milliseconds later. Its probability is

- **Shared event** — .1 + .2H + .5U.
- **Direct reply** — .2 + .2H + .3A.

Setting A from zero to one in these equations changes mean Y by zero
and .30 respectively. H, A, Y and the estimate W of U are visible.
U is hidden. Assume complete coverage and correct attribution.

For each measurement rule, find the smallest possible **larger of
the two error rates** P(W ≠ U) compatible with equality in all 16
visible cells. Different rules for W may be used in the two models
unless explicitly required to be common.

| What can determine the probability of W = 1? | Minimum error | Example attaining it |
| --- | ---: | --- |
| H, U, A, Y, separately in each model | 8% | Move selected outcomes as below |
| H, U, A only | 20% | Report A |
| H, U, A, Y with the same conditional rule in both | 20% | Report A |
| H and U only | 50% | Fair coin |

Below the stated error ceiling the two models cannot give identical
visible probabilities. This does not guarantee that a finite sample
will tell them apart. The middle two conditions are different.

## Why these are exact limits

**Eight percent.** At fixed H and A, the chance t of U = 1 is .2
or .8. The models agree on Y after averaging over U. But the shared
model puts .5 t(1−t) = .08 more probability on U = 1, Y = 1 and
.08 less on U = 1, Y = 0 than the reply model. These two gaps are
conditional on H,A and have opposite signs in every stratum.

For each Y, the common mass of W = 1 at that Y must be reached
from both models' U = 1 masses. Each changed bit can close at most
its own mass of the gap. By the triangle inequality the two models'
errors must therefore sum to at least .08 + .08 = .16, also after
averaging over H,A. At least one error is .08 or larger. Moving both
masses to their midpoint attains .08 each. The construction below
also attains it with stricter calibration.

**Twenty percent without outcome dependence.** In the reply model
W and Y are independent conditional on H,A. To match it, the shared
model must have zero conditional covariance. Write w₁ and w₀ for
P(W = 1) given H,A and U = 1 or 0 respectively. In the shared model
the covariance is .5 t(1−t)(w₁−w₀). Thus w₁ = w₀. Without information
about U beyond H,A, even the best guess misses at least min(t,1−t)
= .2. Copying A attains it in both models.

**Twenty percent with one common rule.** Allow this rule to use Y.
For each fixed H,A,Y the two U = 1 masses differ, and total mass
agrees. The visible gap is the latent gap multiplied by the difference
between the common rule's output probabilities for U = 1 and U = 0.
Equality forces this difference to vanish. In the reply model Y adds
no information about U beyond H,A, so the same .2 lower bound applies.

**Fifty percent using only H,U.** The covariance argument again
requires w₁ = w₀ in the shared model. Now A is unavailable to the
proxy. U is fair given H, so the shared error must be .5. A fair coin
attains agreement.

## Can checking errors in smaller groups rescue the comparison?

The [draft review](review.md) added a stronger calibration check.
Within **each** H,U,A cell, flip W away from U on the following
fractions of the entire cell. The percentages are not conditional
on the selected outcome.

| Model | Where to take the larger fraction | At 8% total | At 10% total |
| --- | --- | ---: | ---: |
| Shared | Y equals U | 8% there, 0% elsewhere | 9% there, 1% elsewhere |
| Reply | Y differs from U | 8% there, 0% elsewhere | 9% there, 1% elsewhere |

Each chosen outcome has enough mass. For example, at 10%, conditional
on H,A the shared W = 1, Y = 1 mass changes by −.09t + .01(1−t).
The reply mass changes by −.01t + .09(1−t). Their difference changes
by −.08, exactly closing the gap. The other outcome closes too.
Both models have identical error rates even within every H,U,A cell.

This construction describes outcome-linked measurement errors, such
as retrospective coding. It does not require the event to anticipate
the future. An independently recorded proxy with a justified
conditional independence assumption faces a different bound.
A real validation study would have to check that assumption and
whether one measurement rule applies. No real sensor accuracy, animal
response, or general guarantee about other shared causes follows.

## Replay

From the repository root with standard-library Python 3:

```sh
python3 -I -B experiments/proxy-limit/bounds.py
python3 -I -B experiments/proxy-limit/calibration.py
```

The first constructs exact rational tables and checks the midpoint,
copy and coin examples. It also mixes the midpoint with a fair coin
to obtain 10% overall error. The second independently allocates
40,000 integer units of probability using the stratified rule above.
Every visible cell agrees in the dependent examples. Independent
flips at 8% and 10% instead leave absolute gaps of 672 and 640 units
per cell, respectively. These units represent probabilities, not
observed counts. Neither calculation uses external data.
