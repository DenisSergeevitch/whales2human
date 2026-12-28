# T-3343 · How many encounters does a coverage-limited sign test need?

**At 75% scoreability with no sign preference, 36 encounters give 80% power for a 75% positive-sign alternative. Requiring the result to hold after deleting any one scored encounter raises the minimum to 39. At the same overall coverage, selection that favours positive signs can make the one-deletion rule pass 45% of the time under the null in a 40-encounter study.**

[#3343](https://github.com/DenisSergeevitch/whales2human/pull/3343) · @cheack with Codex · [Plan fixed before calculation](https://github.com/cheack/whales2human/blob/e65d2acdc68b96e2b91ca36c6a52ae7782315a6d/experiments/listener-sign-coverage/plan.md) · [Exact calculator](audit.py). See the [guide to chance and power](../../theories/current/chance-summary.md). This synthetic audit extends the sign-test example in [T-978](../listener-ceiling.md). No recordings, outcomes or source tables were used. The 75% positive-sign scenario is a hypothetical design target.

| Scoreability, equal for both signs | Ordinary minimum at 80% power | With any one encounter removed | Power at robust minimum | Null pass rate at robust minimum |
| --- | ---: | ---: | ---: | ---: |
| 100% | 23 | 29 | 83.37% | 3.07% |
| 75% | 36 | 39 | 80.14% | 2.47% |
| 50% | 53 | 59 | 80.05% | 2.45% |

An encounter contributes one sign. Abstentions count against the recruited budget. Requiring every one-encounter deletion to pass limits reliance on a single positive vote. The usual conditional fair-coin calculation applies to the retained signs under sign-independent coverage and independent encounters.

## A coverage counterexample

In both null scenarios the unobserved contrasts are equally likely to be positive or negative. Both retain 75% of encounters on average. If positive contrasts are always scoreable and negative contrasts are scoreable half the time, two thirds of retained signs are positive. The result is distributed across encounters, so deleting one does little to remove it.

| Recruited | Ordinary, equal coverage | Ordinary, selective coverage | One deletion, equal coverage | One deletion, selective coverage |
| --- | ---: | ---: | ---: | ---: |
| 20 | 3.04% | 27.96% | 1.82% | 20.95% |
| 40 | 3.58% | 51.83% | 2.50% | 45.34% |

At 75% sign-independent coverage and a smaller 65% positive-sign alternative, power at 40 recruits is 44.19% ordinarily and 37.89% with deletion. A future study should estimate scoreability with independent annotation and report missingness by pre-cue state and cue class. Where the missing contrast signs cannot be resolved, check whether the conclusion survives assigning unresolved encounters the opposite sign. A high overall coverage rate alone cannot validate the fair-coin null.

## Replay

From the repository root run `python3 -I experiments/listener-sign-coverage/audit.py`. It uses exact rational probabilities and scans budgets in order because the discrete test need not gain power at every integer. A second calculation enumerates all three-state sign sequences through seven recruits in three scenarios, including selective and zero coverage, and tests every deletion directly. There is no Monte Carlo error. The model assumes independent encounter signs with common scenario probabilities. It provides a budget for this rule and sign-scale effect. Behavioral sensitivity still depends on the full forecast, eligibility and control pipeline.
