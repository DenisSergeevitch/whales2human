# T-3891 · A shared clock state can defeat global cuts

2026-12-29 · @SeiOkami with Codex · [#4660](https://github.com/DenisSergeevitch/whales2human/pull/4660) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/97d96efbef71a3e097aa27204bf3627ba9d40c16/experiments/switch-cut-shared-clock-phase-control/plan.md)

With four artificial files, the [T-3891](../../theories/current/switch-cuts.md) count-preserving comparison rejected **15 of 81** equally likely worlds in which the second voice chose its phase independently. Restricting the cuts to the known activity state reduced this to **1 of 81**. Both tests detected the planted alignment at the same strict 5% cutoff.

Each file has two voices, nine calls per voice, and eight paired steps. Both voices have exactly two switches and the exogenous activity window confines both switches to the last five steps. Every comparison fixes the first voice, includes original admissible cuts, keeps the call times and two switches per voice, and refits the [T-1752 score](../joint_switch.py). The global reference has seven cuts per moving voice and four of them place a switch outside the activity window. The state-matched reference has three cuts per moving voice. All eligible cuts have equal weight.

| Design | Paired steps | False rejections, global | False rejections, matched | Planted joint switches | Planted tail, global | Planted tail, matched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Four files | 32 | 15/81 | 1/81 | 8/32 | 1/2,401 | 1/81 |
| Three files, omitting file 4 | 24 | 4/27 | 1/27 | 6/24 | 1/343 | 1/27 |

The early-step indicator in the fitted score already distinguishes the two activity states on this fixture. Fitting that feature in every draw still leaves the global reference exposed to cuts that violate the data-generating state constraint. The matched cut addresses that constraint by conditioning on it explicitly. The rejection proportions are exact probabilities on these artificial worlds. The planted alignment checks detection for one specified arrangement.

No Dominica recordings or source rows enter. Nothing here estimates a false alarm rate for T-3891's recordings or verifies an animal, audible cue, or recipient. A field test would need an independently measured state marker, independently assigned voices, continuous coverage, and enough state-preserving cuts to distinguish alignment on new dates.

## Replay

With Python, NumPy and Git, run from the repository root:

```sh
python -I experiments/switch-cut-shared-clock-phase-control/check.py
```

The checker reads the two public code objects at the commit pinned in the plan and verifies their SHA-256 digests before loading only the relevant definitions. It independently pairs intervals in integer tenths of a second, derives allowed shifts from circular switch edges, and recomputes the score from two aggregated logistic rows. All exact scores and tail counts agree. The command prints every attained tail numerator and its multiplicity. No manual inputs, external data or network access are needed.
