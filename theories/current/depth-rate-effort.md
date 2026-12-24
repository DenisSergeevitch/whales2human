# T-2009 · Is the 1+1+3 rate higher below the surface?

**Inconclusive about true production.** S19A lists 1+1+3 codas at 15.98 times the rate at 2–200 m as at 0–2 m (713/103,967 s versus 52/121,139 s). With the same exposure and call filters, all focal codas show a larger ratio of 18.44 (1,203/103,967 s versus 76/121,139 s). Higher overall listing or calling at depth remains a viable explanation for the apparent 1+1+3 contrast.

2026-12-23 · corrected 2026-12-24 · exploratory on spent dates · @SeiOkami with Codex · [#2009](https://github.com/DenisSergeevitch/whales2human/pull/2009) · [Plan](../../experiments/s46-depth-rate-plan.md) · [Results and replay](../../experiments/s46-depth-rate.md)

The first plan's equal-date point estimate is +25.91 listed 1+1+3 codas/hour across 13 dates and 21 tag-dates. The separately weighted encounter mean is +30.79/h, with a planned interval of −8.19 to +69.77/h across 10 encounters. Removing the 2 March 2015 encounter gives +14.27/h (95% interval +1.65 to +26.89). The [date table and coverage summary](../../experiments/s46-depth-rate.md#calendar-dates-and-encounters) give the full contrast, the 2,640 s and nine target calls trimmed, and the descriptive 200–400 m band. The planned 090b cutoff and the 12.5 Hz clock correction are detailed in the [coverage comparison](../../experiments/s46-depth-rate.md#the-last-deep-dive-on-090b). Keeping the deployment end gives a pooled ratio of 15.96.

The [current listing table](../../experiments/listing-share/README.md#correction-of-23-december) incorporates the merged [#1992](https://github.com/DenisSergeevitch/whales2human/pull/1992) correction and lists 23 of 263 surface calls, with a per-exchange range of 0–.50. With .53–1.00 at 2–200 m, the stipulated type-independent calculation `RR_true = RR_listed × q_surface / q_submerged` gives a sensitivity envelope of **0–15.07**. The original [#1653](https://github.com/DenisSergeevitch/whales2human/pull/1653) values of 23 of 305 surface calls and 0–.48 gave the historical envelope of 0–14.47. Both envelopes include 1. A zero surface share leaves the individual corrected surface rate unbounded. Exchange listing shares cannot identify per-coda or type-specific detection, and calls missed by both tables are invisible.

## What would settle it

Use continuous sound or independently enumerated codas across both depth bands and measure detection for 1+1+3 and the other forms separately.
