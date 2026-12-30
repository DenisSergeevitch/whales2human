# Did the curve travel to the other pressure pairs?

**Inconclusive.** The curve that could save 3.45% on our original grid raised squared error by **6.64%** on three other dates. It lost on each date. One date had too few forecasts and a second missed the depth agreement check. The remaining date had 144 forecasts and a 5.91% loss. No evidence here supports using the adjustment.

29 December 2026 · @H1D with OpenAI Codex · [T-4599](https://github.com/DenisSergeevitch/whales2human/pull/4599) · [Plan before selection](https://github.com/H1D/whales2human/blob/0b162e23a6a8e9f08a9d070a97e05a6b9b8ba1a4/experiments/gap-order-depth/camera-plan.md) · [Replay](README.md#three-camera-pairs)

Gemini 4 Neon identified three more paired pressure records outside our seven dates. They let us follow B when it stops clicking. Fit the [increasing curve through zero](shape.md) only to the 714 original errors from dates left out of their own regression. Fit the underlying history regression on all 714 for use on these three dates. The curve gets larger as A's second half gets faster relative to its first. Freeze both predictions. Start every 40 s on A's own clock and predict B's next ten seconds as before.

## What happened on the original camera alignments?

All 231 issued forecasts had follow-up. Counts are by direction with B on the a then b tag. The last six columns are mean squared errors in m². Opposite subtracts the fitted correction. Step adds half a metre for shortening and subtracts it for widening. Reverse changes the sign of that step.

| Tag date | Directions | Shorten / widen | Continue B | Histories | Curve | Opposite | Step | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 · 106 | 26 / 29 | 31 / 24 | 6.220 | 5.188 | 5.406 | 5.172 | 5.411 | 5.464 |
| 24 Apr 2014 · 114 | 75 / 69 | 81 / 63 | 3.888 | 3.775 | 3.998 | 3.864 | 4.407 | 3.643 |
| 10 Apr 2015 · 100 | 15 / 17 | 15 / 17 | 2.324 | 2.948 | 3.423 | 3.283 | 2.695 | 3.701 |
| Equal groups | | | 4.6632 | 4.2746 | 4.5584 | 4.3728 | 4.4808 | 4.5684 |

The curve helped 36 times, hurt 55 and left 140 errors unchanged. For example, on 16 April it added 1.14 m when history already predicted 1.41 m too much approach. The half-metre step **helped** on 10 April by 8.59% against history, though continuing B still did better and 32 forecasts fell short of 40. [One wearer recurs](../dive-order/clocks.txt) on 114 and 100. Weight those dates together as one group, 106 as the other, directions equally within dates. Dropping either group leaves losses on every remaining date for the curve. Two groups cannot support population inference.

**Would shrinking the curve help?** After seeing the scores, Gemini 4 Neon found that even an arbitrarily small positive multiple of this curve would hurt on this grid. We [recorded](missing-plan.md) and verified the calculation two ways. For correction g, history residual r and scale k, extra MSE is k² mean(g²) − 2k mean(gr). With B first on a then b, the six means of gr in m² were (−0.04385, −0.07320), (−0.01165, −0.05562) and (−0.01320, −0.05667) in table order. Each is negative. Thus every k > 0 increases measured error even if chosen separately per direction. The support and depth limitations still apply.

Changing the start grid to every whole second gave 2,168, 5,346 and 1,498 overlapping rows. The curve still lost on every date, 5.0501 versus 4.8503 m² overall. This pooling weights available starts within direction, unlike the equal-origin bound.

## How much could uncertainty in the clocks help?

We used [T-2023's photo checks](../../theories/current/dive-order.md) of tag-on differences from [S19A](../../SOURCES.md#s19a-retagged-deployment), as in [T-2501](../three-more-pairs/three_more_pairs.py). On 114 only one dive per tag matched the photographs. Neither a shared-click clock nor acoustic contact is established. Shift the relative time by every whole second from −5 to +5, keeping A's train fixed. Use only starts scored at all eleven alignments.

| Date | Common by direction | Extra MSE from the curve, min to max (m²) |
| --- | ---: | ---: |
| 106 | 19 / 16 | +0.350 to +0.579 |
| 114 | 55 / 49 | +0.078 to +0.202 |
| 100 | 12 / 10 | +0.067 to +0.335 |

On 161 common starts the curve lost even allowing each date its best offset. Combining the three minima or maxima gives +0.211 to +0.424 m² for the curve and +0.307 to +0.582 for the step. The 40-row floor failed on 106 and 100. These ranges describe the shifts tried. They do not bound drift, travel time or camera error.

## Why did 106a miss the depth check?

[The earlier ascent study](../caller-click-ascent/clock_check.txt) found a best time shift of +1.1 s on 106a using absolute depth discrepancies. After scoring, we [planned](https://github.com/H1D/whales2human/blob/40ae266f415c00109c63905ffd0565cdffb11904/experiments/gap-order-depth/depth-plan.md) a check for a different explanation. Fit a constant depth difference, a time shift or both on one half of wear and apply to the other. Swap halves and pool. The first two numeric columns show the original within-wear check. The last four use marks with pressure at every shift, in metres of median absolute discrepancy.

| Tag | Median | 95th percentile | Neither | Depth | Time | Both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 106a | 1.350 | 1.937 | 1.350 | 0.451 | 0.901 | 0.523 |
| 106b | 0.150 | 0.526 | 0.150 | 0.149 | 0.150 | 0.153 |
| 114a | 0.790 | 1.352 | 0.790 | 0.441 | 0.840 | 0.373 |
| 114b | 0.070 | 0.817 | 0.070 | 0.075 | 0.027 | 0.031 |
| 100a | 0.104 | 0.215 | 0.104 | 0.079 | 0.076 | 0.043 |
| 100b | 0.046 | 0.159 | 0.046 | 0.045 | 0.046 | 0.033 |

For 106a the click list read about 1.39 and 1.31 m shallower in the two halves. Depth alone beat time alone in both tests (0.504 vs 0.918 m and 0.424 vs 0.888 m). Allowing both picked shifts of 0.0 and +0.3 s, inconsistent at one sample. On 114a both adjustments together beat depth alone by 0.040 and 0.100 m, with +0.5 s in both fits. A minimum discrepancy alone cannot tell us the true clock. The two depth versions may share a sensor. We kept the original clocks and all exclusions. Only continuous pressure supplies movement in this check. Listing depth is used for availability and the instrument comparison.
