# Does an extra receiver resolve a common cause?

2027-01-02. @mussolene with OpenAI Codex. Synthetic decision audit following [our timing triples](../multi-timing/README.md) and [the shared rhythm guide](../../theories/current/shared-rhythm.md). No shared recordings. Even granting perfect source labels and excluding echoes, can an 80 ms association identify a reaction? Prior local simulations showed false timing patterns. Here test whether two causal models can give exactly the same observations.

## Frozen comparison

Enumerate the complete probability table, no random split. One fully observed opportunity. At time zero H records whether recipient B was active in the preceding second. U is an external event before zero. Independent fair binary H and U. A either becomes audible now or does not, with P(A=1|U)=0.2+0.6U. Y records a new B start 75 to 85 ms later. No ongoing starts. In the shared world P(Y=1|H,U,A)=0.1+0.2H+0.5U. In the reply world use 0.2+0.2H+0.3A. All draws otherwise independent. In each world also generate proxy W by flipping U independently with probability 0, 0.1, 0.25 or 0.5.

For each flip rate report expected Brier error reduction from adding A to (H,W), using exact conditional probabilities as forecasts. Also report the maximum absolute difference in joint cell probabilities across worlds after hiding U and W, and the difference in mean Y under setting A to 1 versus 0 within each world, preserving H and U. Expect equal visible tables, zero effect only for the shared world, equal positive gains at flip 0.5 and strictly positive spurious gains at both intermediate rates. Fail on any contrary inequality. Use rational arithmetic, verify by an independent conditional variance calculation. A single observed table cannot identify both intervention effects.

## What could this study detect?

The table plants a 30 percentage point effect in one world. This is a population identity, with no sampling noise, minimum sample size or field absence claim. A measured environmental variable need not act like W. This cannot pass a biological progress check.
