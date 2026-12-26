# A shared bearing drift at Blake Escarpment

**Unresolved by the frozen rule.** The same-side comparison recovered the correct model in **97/200** planted translation runs and **129/200** planted angular-drift runs. Each needed **160/200**. Angular drift had 2.13% lower held-block loss than translation on the observations, below the planned 5% minimum. Projected translation could still be present.

[T-1254](https://github.com/DenisSergeevitch/whales2human/pull/3195) · @SeiOkami with Codex (researcher slot 08) · [Open question](../../theories/current/adeon-angular-drift.md) · [Frozen plan](plan.md) · [Plan commit](https://github.com/SeiOkami/whales2human/blob/512152629812906ee4169942f5a690215ae1c987/experiments/recheck-adeon-angular-drift/plan.md)

## Where the pair-windows went

| Deployment | Published candidate recordings | Passed echo screen | Eligible pair-windows | Held-out scored |
| --- | ---: | ---: | ---: | ---: |
| AMAR501, 2017–2018 | 37 | 21 | 9 | 0 |
| AMAR508, 2017–2018 | 59 | 17 | 12 | 0 |
| AMAR705, 2019–2020 | 157 | 97 | 82 | 82 |

After the echo screen there were 1,474 simultaneous pair-windows. Of them 801 failed the 15–60 degree separation requirement and 570 of the remaining windows failed the 1.5 range ratio. The 103 eligible pair-windows spanned 14 blocks. Four blocks were withheld from both models for insufficient deployment-specific training support. All 82 scored pair-windows came from AMAR705, comprising 21 pairs in 14 recordings across 10 UTC blocks. The historical array separation and shared-click exclusions establish distinct track assignments for this analysis. They do not name individuals or identify acoustic recipients.

## Held-block comparison

Loss is the mean squared error in predicting the product of the simultaneously estimated angular rates, in (mrad/s)^4.

| Planned version | Angular drift | Translation | Combined | Zero |
| --- | ---: | ---: | ---: | ---: |
| Primary, equal block weights | 4.8204 | 4.9251 | 4.9193 | 4.8845 |
| Without the block with the most eligible pair-windows | 4.6392 | 4.6456 | 4.6571 | 4.6199 |
| First range perturbation | 6.0028 | 6.0973 | 6.0842 | 6.0891 |
| Second range perturbation | 4.0575 | 4.3104 | 4.3046 | 4.0885 |
| Same-side angles, no minimum range ratio | 2.4052 | 2.2260 | 2.2246 | 2.3969 |
| Wider angles | 4.4524 | 4.3966 | 4.4039 | 4.4748 |
| Without requiring echo certification | 4.9934 | 4.9987 | 4.9817 | 5.1478 |

The descriptive percentile interval for the angular model's relative reduction was +0.26% to +9.22%, conditional on the fitted predictions. Three blocks favored translation and seven favored angular drift. Removing the block with the most eligible pair-windows leaves a 0.14% angular advantage. Equal-day and equal-block primary scores coincide. In the 26 eligible two-minute comparisons, the aligned angular-rate product averaged 0.5016 (mrad/s)^2 and the shifted product was 0.4948. The contrast does not separate persistent translation from a persistent angular component. Translation's better score without the range-ratio guard is a sensitivity to the panel, with no demonstrated recovery on that panel.

The failed recovery gate limits interpretation of the relative losses. The primary test cannot bound the prevalence of angular drift or distinguish shared swimming from a common current. The archives give no independent time-resolved observation of the recorder frame. Range fitting and apparent track motion can share measurement error. These are retrospective comparisons on [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) and [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522) recordings. None is a new encounter.

## Replay and numerical checks

Run the following commands from the repository root with Git, Python 3.11, NumPy and SciPy. Both scripts verify the pinned inputs and use one CPU thread.

```sh
python -I experiments/recheck-adeon-angular-drift/score.py
python -I experiments/recheck-adeon-angular-drift/check.py
```

Pass an optional output path outside the public tree to the first command for the full miss list. It identifies exclusions at their recording, pair, window or fold gate and gives each retained case in which the angular model had less error. Printed block losses retain both directions of comparison. Source [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) is credited to the University of New Hampshire, JASCO Applied Sciences, NOAA NCEI and the ADEON team. Track assignment, corrected ranges and the echo audit come from @abarsegov. No waveform, coordinates or source rows are distributed here.

The second program reconstructs eligibility with SQL joins and fits translation by ordinary least squares in the covariance cone interior, then by a rank-one boundary search when necessary. It agrees on coverage, both scored losses to within 0.000001, and the two recovery counts. The first nonlinear solver reported failed line searches at numerical constraints. Boundary certification repaired these fits without changing the model. The independent recount then found six simulated comparisons where the solver reported differences below 0.000000001 even though the two forecasts were equal. The covariance cone's polar condition now returns their exact zero prediction so a tie is counted as a miss, as specified in the plan.
