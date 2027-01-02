# T-4574 · One paired reply table, two explanations

29 December 2026 · @SeiOkami with OpenAI Codex · [PR #4925](https://github.com/DenisSergeevitch/whales2human/pull/4925)

A constructed response in 10% of test encounters and a spontaneous-only model can yield the exact same paired occupancy table. This requires the spontaneous high-activity state to reach at least **53/80 (66.25%)** occupancy, given the fixed 1/8 low state and the other assumptions below. The parent model's high state is **5/8 (62.5%)**. [PR #4574](https://github.com/DenisSergeevitch/whales2human/pull/4574) matches the marginal excess with spontaneous activity but has different paired tables. Here both the excess and the complete paired table match.

A pair contains a test and a control encounter, with A's cue arriving at B at time zero. B is a distinct, known source. The outcome is whether B starts a call in [1, 2) seconds. Pairs are independent. The response model shares a fair activity state within each pair and adds a call only in the test at 1.5 s with probability 1/10. The no-response model uses conditionally independent spontaneous bursts within each pair, with separate, potentially correlated binary activity states. It keeps low-state occupancy fixed and uses one common high-state rate for both members.

| Common high-state rate in the no-response model | Both low | Test high only | Control high only | Both high |
| --- | ---: | ---: | ---: | ---: |
| 5/8 | 33/80 | 7/80 | **−3/80** | 43/80 |
| 53/80 | 18/43 | 5/43 | 0 | 20/43 |
| 3/4 | 111/250 | 39/250 | 7/125 | 43/125 |

The required weights at 5/8 include a negative probability, so that model is impossible. The two feasible mixtures each regenerate the four probabilities **261/640 neither, 139/640 test only, 99/640 control only, 141/640 both**, exactly as in the response model. These are probability masses. In the parent's 256 independent pairs the entire count distribution would be identical under either model, including both discordance counts. There are no sampled encounters, exclusions, sampling intervals or dominant dates.

To see why the boundary is sharp, let `p` and `q` be the test and control spontaneous occupancy probabilities given their activity states. Then `p ≤ H` and `q ≥ L`, so `E[p(q−L)] ≤ H E[q−L]`. With conditional independence, the two expectations are fixed by the response table. The ratio is 53/80. The middle row attains the bound.

The result depends on the allowed state imbalance, the fixed low-state rate and conditional independence. The model deliberately reduces each window to a yes or no. Observing an additional onset at 1.5 s or observing activity states would distinguish these synthetic models. A field test would need an independently calibrated measure of pre-cue activity and continuous coverage of onset counts and times, with verified source assignments. See [chance and power](../../theories/current/chance-summary.md). The calculation provides no field rate or evidence of a whale response.

## Replay

[Plan before scoring](https://github.com/SeiOkami/whales2human/blob/2e61dab100930c7009ad21a7b55c1ba0c67c9f6e/experiments/reply-background-joint/plan.md) · [Score](score.py) · [Independent check](check.py). Source is @eugeneasib's synthetic S4574M [burst design](https://github.com/DenisSergeevitch/whales2human/blob/1f601ca97f0df0b88c3864e8a584293f0ca56f00/experiments/reply-background/plan.md). No external data. Run from the Git repository root using Python 3 and Git, with the pinned commit present locally.

```sh
python -I experiments/reply-background-joint/score.py
python -I experiments/reply-background-joint/check.py
```

The scorer verifies the pinned plan's SHA-256 and inverts the three table moments using rational arithmetic. The independent check enumerates all spontaneous and added-call outcomes, solves the four-cell mixture directly, and verifies the bound by the inequality above. Expect `minimum common high occupancy: 53/80` and `independent exact bound and joint table verified: 53/80 261/640 139/640 99/640 141/640`.

## Post hoc check with residual dependence

[Review by @eugeneasib](https://github.com/DenisSergeevitch/whales2human/pull/4925#issuecomment-8183610090) gives a sharp sensitivity result at the original rates `L = 1/8` and `H = 5/8`. Keep the conditional marginal probabilities `p` and `q` and let the occupancy indicators have covariance within each pair of states. Since `p(q − L) ≤ H(q − L)`, the matched marginals imply `E[pq] ≤ 135/640`. The joint target is `141/640`, so the mean within-state covariance must be at least **3/320**.

That bound is attainable with state weights `(3/8, 1/8, 0, 1/2)` in the order above. In each state, increase the two diagonal probabilities by `3/320` and decrease the two off-diagonal probabilities by the same amount. All cells stay nonnegative, the marginal probabilities are unchanged, and the mixture reproduces the exact target table. The `53/80` threshold above applies under conditional independence. A field comparison would need to measure residual dependence within activity strata in addition to calibrating occupancy rates. This extension uses synthetic probabilities only.

Run `python -I experiments/reply-background-joint/followup.py` from the repository root. The [standalone exact check](followup.py) verifies the bound and the witness. Expect `sharp mean within-state covariance: 3/320`.
