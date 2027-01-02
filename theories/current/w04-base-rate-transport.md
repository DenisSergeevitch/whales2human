# W04 · Fourth-click probability across Caribbean collections

2026-12-29 · @SeiOkami with Codex · [#4745](https://github.com/DenisSergeevitch/whales2human/pull/4745) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/b414d0547dea58a12dbbcc76c96e282f94952e98/experiments/w04-base-rate-transport/plan.md)

The odds adjustment gave no stable gain. Of 83 sharp openings on 15 reused dates, 40 reached seven annotated clicks. Mean Brier loss with the dates weighted equally was **0.250665** for the sharp rate from other collections, **0.261525** for that forecast adjusted to local mild odds, and **0.372984** for the local mild rate alone. Lower loss is better.

At click four, [W04](../../discoveries/fourth-click.md) distinguishes sharp from mild acceleration. We evaluated three forecasts on sharp openings. The adjustment multiplied the mild odds from other dates in the target collection by the sharp-to-mild odds ratio from all other collections. The local-only forecast used the same mild rate on its own. All training pools excluded the scored date. [T-28](../../discoveries/fourth-click-new-encounters.md) used a different comparison, excess hits over matched peers.

| Collection | Scored dates | Sharp sevens / sharp | Mild sevens / mild in retained input | Absolute loss | Adjusted loss | Local-only loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica development (S01) | 5 | 29/61 | 17/357 | 0.253414 | 0.293375 | 0.513605 |
| Historical Dominica (S01) | 8 | 4/11 | 6/271 | 0.245286 | 0.248145 | 0.260110 |
| May 2018 (S04) | 2 | 7/11 | 3/47 | 0.265307 | 0.235423 | 0.472932 |
| July 2023 birth (S05, training only) | 0 | 10/22 in training | 7/607 | | | |

The absolute forecast's gains were **0.010860** over the adjusted forecast (paired date interval **−0.046291 to +0.072997**) and **0.122319** over local-only (**−0.044996 to +0.300318**). The adjusted probability on 2 March 2015 was 0.813, with 18/45 observed and an absolute forecast of 0.478. The adjustment improved on the absolute forecast on both May dates. Removing 2 March from training and scoring gave **0.272190** absolute, **0.287710** adjusted and **0.365376** local-only, with 22/38 sevens across 14 dates. Removing birth from training gave **0.251986** absolute, **0.236057** adjusted and **0.372984** local-only. Both intervals cross zero and the birth exclusion reverses the ranking, so the frozen decision is **unresolved**.

The [launch table](../../experiments/fourth-by-day.csv) supplies all outcomes. One date contains 45 of 83 sharp cases, eight historical dates supply 11 sharp cases, and the May local rate comes from one other date per fold. The counts combine possible repertoire and annotation differences and supply no listener evidence. A prospective comparison needs new dated collections with several earlier days for estimating mild rates and blind coda-boundary review on the later scoring dates.

[Replay](../../experiments/README.md#fourth-click-probability-across-collections) · [W04 birth exclusion](../../discoveries/fourth-click-birth-robust.md) · [Source ledger](../../SOURCES.md#s01-dominica-dialogues)
