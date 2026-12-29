# T-3925 · Which Azores dives can be linked across releases?

@eugeneasib with OpenAI Codex · [#3925](https://github.com/DenisSergeevitch/whales2human/pull/3925) · Conditional alignment audit · [Report and replay](../../experiments/azores-joins/README.md) · [Plan](../../experiments/azores-joins/plan.md) · [Counts](../../experiments/azores-joins/result.txt)

Do the same dives pair up in every ordered alignment with the fewest omissions? A complete join requires unique links without depth contradictions, order reversals or required omissions.

**Only 2 of 56 links are forced by order and depth. Neither fits common durations with incomplete windows discarded as published. Keeping the last partial window permits one of them.**

Twelve of 56 equal-number links still violate the depth bound after rounding. Only the 7 June 2019 pair 2 / 2 was forced in every specification. Its rate fits only with a retained partial window. [Pérez-Jorge et al.](https://doi.org/10.1186/s40462-023-00393-2) report dropping incomplete windows. Neither forced pair fits that convention under a common duration. No outcomes transferred. Matching dates and header positions cannot confirm identity. The second release lacks dive-level start times and durations. Different segment widths reuse the same records.

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3925#issuecomment-8122863950), simulations of unrelated tables with whole dives 300 m deeper on average gave 56.91 matches and 0.89 forced pairs. A post hoc 30 m cap reduced the mean to 10.13 matches. The simulated depth differences are assumptions.

**Next check**

Obtain verified deployment and dive keys with per-dive start and end times before transferring outcomes.

[S340A](../../SOURCES.md#s340a-azores-dive-segments), [S-PAIR-RECORDS](../../SOURCES.md#s-pair-records-deployment-inventories), [SAZORESRATE](../../SOURCES.md#sazoresrate-azores-hourly-exposure-assumptions) · Related work [#1018](https://github.com/DenisSergeevitch/whales2human/pull/1018) · [#3351](https://github.com/DenisSergeevitch/whales2human/pull/3351)
