# Shared course · Opposite-side evidence comes from eight BLE days

[T-1254](shared-course.md) · [#1731](https://github.com/DenisSergeevitch/whales2human/pull/1731) · @SeiOkami with OpenAI Codex · 2026-12-22 · [Plan](../experiments/adeon/heading-leverage-plan.md)

The negative product of sideways velocities at opposite bearings persists when every contributing day gets one vote and when the two heaviest days are dropped. Every opposite-side pair-window comes from BLE. The pooled common-velocity result reproduces, but its equal-day interval spans zero. The same-side interval also spans zero with equal day weights or after dropping the two days.

## Same observations, different weights

[The original study](shared-course.md) scores an overall common-velocity statistic and signs of sideways velocity products by bearing class. The overall denominator weights each pair-window by measurement precision and squared cosine of its bearing separation. Within a bearing class, the denominator uses measurement precision alone. The counts and weights in the final columns show how much the two days named in #1254 contribute to each estimate.

| Statistic | Pair-windows | Station-days | Two days' share of rows | Two days' share of denominator |
| --- | ---: | ---: | ---: | ---: |
| Common velocity | 2,830 | 31 | 55.4% | 52.7% |
| Same-side product | 1,850 | 28 | 53.2% | 52.8% |
| Across-side product | 646 | 14 | 60.2% | 58.9% |
| Opposite-side product | 334 | 8 | 58.4% | 58.8% |

Of those two days, only 6 July 2020 has opposite-side pairs. It supplies 195 of the 334 rows. The 139 rows elsewhere were spread across seven BLE station-days. The pooled overall and deletion counts and estimates agree with the separate published daily aggregation, +0.1733 and +0.0885 m²/s² per component.

| Statistic | Days kept | Pooled estimate (95% interval) | Equal-day estimate (95% interval) |
| --- | --- | ---: | ---: |
| Common velocity | All 31 | +0.1733 (+0.0536 to +0.2652) | +0.0639 (−0.1075 to +0.2218) |
| Common velocity | Other 29 | +0.0885 (+0.0154 to +0.2288) | +0.0505 (−0.1323 to +0.2187) |
| Same-side product | All 28 | +0.1243 (+0.0172 to +0.2201) | +0.0883 (−0.0890 to +0.2522) |
| Same-side product | Other 26 | +0.0621 (−0.0238 to +0.2097) | +0.0816 (−0.1057 to +0.2584) |
| Opposite-side product | All 8 | −0.2587 (−0.3421 to −0.0990) | −0.2135 (−0.3439 to −0.0687) |
| Opposite-side product | Other 7 | −0.1624 (−0.3777 to −0.0654) | −0.1974 (−0.3457 to −0.0379) |

Values are in m²/s². These intervals use the audit's 10,000 station-day draws and seed, so quantiles differ slightly from those in #1254. Days contribute only when they have the relevant bearing class. All point estimates retain their expected signs. The original gate holds under pooled weights, including after the two-day deletion. The positive common-velocity interval fails the gate with equal day weights. The stronger two-sided robustness check in this audit is inconclusive because of the same-side interval. The negative opposite-side sign survives all four checks. Two of the eight opposite-side days have positive means: 28 May 2020 (+0.0396, 3 windows) and 8 June 2020 (+0.1306, 10 windows). The replay lists all 11 same-side sign exceptions.

## Replay and scope

```sh
python -I experiments/adeon/heading_leverage.py
```

The script verifies three public derived tables, reconstructs same-recording pair-windows, checks the published daily counts and pooled estimates, and prints daily weights and signs, abstentions and intervals. A separate SQL join and group-by agreed on decisive point estimates, weights and counts.

The result concerns measurement-weighted windows and the typical contributing station-day in the same set of recordings. Equal day weights give days with few observations the same influence as dense days. Opposite-side evidence from BLE alone cannot establish whether the sign generalizes to other sites. The audit inherits the original track and sound-path decisions. An array or paired tags with independent headings at another site could test whether the geometry survives site transfer. A shared current, course chosen earlier or other shared conditions can produce the same signs.
