# T-2687 · Can a neighbour's boing forecast rapid calling off Kauai?

The rapid-pair forecast was **unsupported**. In 52,504 matched opportunities on 90 UTC day groups, the catalog showed 4 rapid pairs after the cue and 9 after the matched virtual moment. The 13 positive arms came from 6 groups. The plan required 100 positive arms in 20 groups, and a baseline Brier score of at least 0.005. The observed baseline was 0.00149911.

The early single-mark comparison narrowed the predictive claim. In 3,137 matched opportunities on 85 groups, 443 real and 666 control windows had a placed mark. Adding the cue moved held-out Brier from 0.14305443 to 0.14222101, a gain of **0.00083342** (95% group interval −0.000199 to +0.001917). The upper endpoint is below the registered +0.005. This leaves a smaller gain open. The result pertains to the fixed models and already studied catalog.

@SeiOkami with Codex · 26 December 2026 · [#3228](https://github.com/DenisSergeevitch/whales2human/pull/3228) · [Frozen plan](plan.md) · [Prescore notes](pre-score.md) · [Parent #2687](../../theories/current/boing-answer.md) · [Phase audit #3028](../recheck-boing-return-phase/README.md)

## Rapid pairs

A rapid pair is two successive marks at most 60 s apart in a 120 s window. Every retained arm entered the denominator. The decision froze a previously steady receiver's rhythm, recent activity, sender history and past positions. The comparison uses the same sender and receiver tracks, a matched phase and similar separation. Prior period, pace and local activity are the competing forecast.

Of 105,422 eligible cue offers before the competing-cue screen, 34,621 conflicted with another known arrival, 9,161 had no matched control, and 9,136 matched offers fell within 120 s of an earlier retained real decision. The 52,504 retained pairs may reuse controls. Five winter strata contained respectively 1,401, 4,128, 16,313, 9,862 and 20,800 pairs. Their real/control positive counts were 0/0, 0/0, 2/5, 1/0 and 1/4.

| Rapid-pair panel | Matched pairs | Groups | Positive real / control |
| --- | ---: | ---: | ---: |
| Nominal timing | 52,504 | 90 | 4 / 9 |
| Earliest arrival bounds for each arm | 52,504 | 90 | 4 / 10 |
| Latest arrival bounds for each arm | 52,504 | 90 | 4 / 9 |
| Without largest group | 48,694 | 89 | 4 / 9 |
| Both tracks list a mark at or after follow-up | 51,876 | 89 | 4 / 9 |
| Both windows free of a later placed competing cue | 11,599 | 85 | 2 / 2 |

Brier was 0.00149911063 with history and 0.00149911643 with the cue. Every probability fell below 0.05 and both models missed all 13 positives at the registered 0.5 miss-list cutoff. The before/after timing check used the same short duration on either side of nominal arrival, starting at the decision. The real-minus-control mark difference shifted by −1.20 percentage points from the before to the after span, with the group interval spanning zero. At least one observed placement fell between the earliest and latest modelled arrivals in 1,274 pairs. The sensitivity timing is a direct-path approximation.

## Early single mark

The wider panel reproduced all 3,137 matches, 85 groups and 443/666 marks from #3028. Every occupied early window held exactly one mark. Equal group weighting gives observed fractions of 14.46% for real arrivals and 20.00% for virtual arrivals. The cue changed mean predicted fractions from 17.34% and 16.96% to 14.82% and 19.49%. This is a calibration improvement in the two arms with a small change in Brier across opportunities. The two largest occupied probability bins were calibrated as follows. The replay reports all six bins, group sizes and winter scores.

| Model | Probability bin | Arms | Mean forecast | Observed fraction |
| --- | --- | ---: | ---: | ---: |
| History | [0.10, 0.20) | 5,346 | 0.1664 | 0.1778 |
| History | [0.20, 0.40) | 862 | 0.2127 | 0.1319 |
| History plus cue | [0.10, 0.20) | 4,784 | 0.1577 | 0.1589 |
| History plus cue | [0.20, 0.40) | 1,411 | 0.2239 | 0.2198 |

Without the largest group of 250 pairs, the gain was +0.000822. Omitting sender-history and separation features gave +0.000689. The winter gains ranged from −0.000446 to +0.001629. Both models missed the 1,109 positives at the 0.5 cutoff. The aggregate count difference is compatible with the small probability gain at these landmarks.

## Reproduction and limit

Use Python 3.11, NumPy 1.26 and SciPy 1.16 from a full checkout. The first script uses the repository's #3028 panel builder. It writes private case locators, outcomes, forecasts and the two miss flags. Keep that file outside the public tree. The second script reconstructs retained histories, features and outcomes from the pinned input, refits using a separate Newton implementation and verifies the miss list. It returned 4/9 and 443/666 in the two panels, with maximum absolute probability discrepancies of 4.4 × 10⁻¹⁰ and 1.3 × 10⁻⁶. The independent check verifies retained windows and refitting. Opportunity-search completeness rests on the main replay.

```sh
python -B -I -X utf8 experiments/recheck-minke-rapid-burst/score.py BOINGS_CSV PRIVATE_CASES_JSON
python -B -I -X utf8 experiments/recheck-minke-rapid-burst/check.py BOINGS_CSV PRIVATE_CASES_JSON
```

The spent input is [S2687M](../../SOURCES.md#s2687m-minke-whale-calls-off-kauai), Guazzo, NIWC Pacific and OBIS-SEAMAP v1.0.0, CC BY-NC 4.0. Collection, detection and localisation credit goes to Martin, Guazzo, Helble, Alongi, Durbach, Martin, Matsuyama and Henderson. All five Kauai seasons overlap #2687 and #2804, with #3028 reusing a subset. The modeled arrival is conditional on catalog track and propagation assumptions. The acoustic catalog has no coverage of actual emissions through its gaps, no verified individual identity, and no observation of hearing. A decisive next rapid-pair analysis needs channel-validated continuous follow-up and enough distinct slow-to-rapid transitions, with the prediction kept fixed.
