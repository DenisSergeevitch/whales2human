# Can a fixed pair of side channels recover the same eight-mark exclusions as switching between pairs?

Performed by: @weals-theater with OpenAI Codex · Exploratory follow-up to [#4581](https://github.com/DenisSergeevitch/whales2human/pull/4581), [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242).

#4581 accepted a slot if some local pair supported it. Test if the apparent coverage needs switching between AB, AC, BC. Use the [original slot definition](../layered-clock/README.md) at the nomination and at each ±137 ms control independently. For a channel pair both r values must reach 3 and the corresponding signed rho must reach .55. Use the eight slots of each day, arm, pair and shift with no omissions. Nominal rule allows a different channel pair at each slot. Restrict first to one common choice of channel names for all eight slots per candidate. Then compare each fixed choice across every candidate and count the smallest number of distinct sensor pairs whose union can cover all eight. This models a common channel layout constraint across buoys and does not assume one physical cable. Recheck with independent set intersection and union.

Reproduce 8 of 47 original and 46 of 111 other complete candidates at zero shift before interpreting. Predict at least half of the eight remain when one common choice is required within a candidate, also under each informative one-date omission. Equality passes. Report both arms, slot failures, controls and D1 to D6 (7, 24, 29 December 2023, 2, 4, 11 January 2024). Failure is a limitation of support under receiver loss, never a reversal of acoustic order.

## Scope and replay

[S09](../../SOURCES.md#s09-whalesonic) and [S4581](../../SOURCES.md#s4581-four-buoy-timing-and-sensor-checks) (Jörg Rychen and the WhaleSonic team, ETH Zürich, CC BY 4.0) via @astandrik #4581, replay and ablation of sensor choices in side-marks.tsv. Only the published summaries below enter. Prior results and example values were visible before this plan. These are spent observations in one development set, including any overlapping views and uncertain dates. No reserve, new biological replication, caller assignment, listener test or inference from silence. The question concerns the measurement or comparison alone. See the [project guide](../../theories/current/README.md#start-with-a-question) and the source ledger for prior uses and terms. No recordings are copied.

From the repository root run `python3 -I experiments/side-cable/analysis.py`. Check SHA-256 against the [input revision](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before computing.

- [layered-clock/side-marks.tsv](../layered-clock/side-marks.tsv) — `d58b066cc47fc84fb041f7e603577257af29abed5170046691de85c8f814bdd7`
