# Does the short baseline fail even with a free compass direction?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3296](https://github.com/DenisSergeevitch/whales2human/pull/3296) · #3063, #3158 and #3249

**At 1500 m/s the equal-date mean absolute error is 70.402 ms for 89.037 m, 21.658 ms for a free fit and 16.027 ms for 280 m.** Reorienting the short baseline does not repair the discrepancy.

The spherical catalogue calculation returns 89.037 m. Of 143 linked minutes, 141 have a contrast, on nine dates. A free vector trained on the other dates beats a separately reoriented short vector on each date at all three assumed speeds. At 1500 m/s the fitted lengths span 229.847–281.005 m. Fixed 250 m gives 21.119 ms. The largest errors for 280 m are on 5 November (72.125 ms). The tested lengths were already motivated by this panel. This is a sensitivity analysis of an approximate model and cannot distinguish displaced gear, path curvature, reflections or assignment errors. An additive time offset common to the two links cancels.

This is an effective horizontal projection. The physical separation remains unresolved.

**Next.** Check as-laid positions, true heading and independent time references before converting to positions.

[Plan](../../experiments/ble-spacing-profile/plan.md) · [How to repeat and credits](../../experiments/ble-spacing-profile/README.md) · [Results](../../experiments/ble-spacing-profile/result.txt). No discovery changed.
