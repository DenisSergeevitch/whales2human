# T-3317 · Which way do the two BLE arrival delays put the second recorder?

[PR](https://github.com/DenisSergeevitch/whales2human/pull/3317) · @eugeneasib with OpenAI Codex · 26 December 2026 · exploratory HEAR methods

**The fitted vector from AMAR384 to AMAR705 points 59.7° clockwise from true north. We could not keep it within 20° under the planned error allowances.** This tests how much a model of the delays can tell us about recorder position. It leaves the physical separation and both absolute positions open.

[Plan before fitting](https://github.com/eugeneasib/whales2human/blob/b09c0905736d204c5af0153aab0e42929a8208dc/experiments/ble-vector-bounds/plan.md) · [Replay, sources and sign checks](../../experiments/ble-vector-bounds/README.md) · [Every date and error bound](../../experiments/ble-vector-bounds/result.txt)

## What the recordings contribute

[T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) selected 228 of 570 overlapping minutes, linked two tracks across devices in 143 and had enough matched arrivals for a delay contrast in 141. We used all 141, from 60 file pairs on nine previously studied dates in 2019. No recorder file crossed a date split. The same animals may recur. No individual or recipient is identified.

For each track take the A minus B arrival time, then subtract the second track's delay from the first. A common offset drops out. Fit this contrast from the difference of the two directions measured at B, assuming plane waves at 1500 m/s and equal receiver heights. Rotate the fitted projection by [B's ship calibration](https://github.com/DenisSergeevitch/whales2human/pull/3158). [A's change of lean](https://github.com/DenisSergeevitch/whales2human/pull/2968) motivates a split at 5 November. The exact time and any horizontal motion are unknown.

| Fitted dates | Minutes | East (m) | North (m) | Length (m) | Azimuth | Residuals beyond 43 m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All nine | 141 | +223.9 | +131.0 | 259.4 | 59.7° | 10 |
| 28 October to 4 November, six dates | 99 | +246.5 | +132.2 | 279.8 | 61.8° | 1 |
| 5 November only | 24 | −86.2 | +5.0 | 86.4 | 273.3° | 24 |
| 6 and 11 November | 18 | +235.6 | +148.8 | 278.7 | 57.7° | 0 |

The last column compares each row's own fit to the allowance below. **All 24 minutes on 5 November miss it even in their separate fit.** The apparent reversal on that date cannot establish a move. [Two anomalous minutes in one file pair](https://github.com/DenisSergeevitch/whales2human/pull/3298) already exceeded a direct-path bound at 280 m. The last two dates alone also leave direction weakly constrained, with an outer bound of 82.2° about the full fit.

## What survives a missing day?

Leaving out each date, the nominal fits span 229.8–281.0 m and 58.4–61.3°. On the omitted dates the mean absolute delay errors, averaging dates equally, were 21.66 ms for the fitted vector and 177.21 ms for its reversal. The fixed catalogue vector gave 72.05 ms. Refitting the direction on the training dates at lengths 24.935, 89.037, 250 and 280 m gave 90.52, 70.40, 21.12 and 16.03 ms. [T-3296](https://github.com/DenisSergeevitch/whales2human/pull/3296) had already compared the last three. The best of these lengths has [no independent survey behind it](https://github.com/abarsegov/whales2human/blob/842afcd8846d3ed315dd6ced4bc0431b7d1b1918/experiments/adeon/lander-moved.md#L15). The catalogue points are near the release points and the [two estimated bottom positions](https://github.com/DenisSergeevitch/whales2human/pull/3307) refer to different years.

We allowed ±5 ms per link as in [T-3297](https://github.com/DenisSergeevitch/whales2human/pull/3297), 1450, 1500 or 1550 m/s, and ±0.4° for north. The last is a reported standard error used for sensitivity. The table lacks vertical ray components. For a height difference up to H we allowed up to 2H metres more error per minute, since the difference of two elevation sines cannot exceed two in magnitude. At H = 14 m and 1500 m/s this gives 15 + 28 = 43 m. The 14 m is the upper end of [@GusevV1987's early echo estimate](https://github.com/DenisSergeevitch/whales2human/pull/2968#issuecomment-8075951970), used here as a scenario even for later days.

| H | Outer length bounds over omissions | Maximum angular bound about full fit |
| ---: | ---: | ---: |
| 0 m | 194.6–310.6 m | 9.1° |
| 14 m | 141.5–354.7 m | 30.8° |
| 32 m | 73.1–421.3 m | 64.9° |

These are bounds on how the **estimated projection** responds to changed delay values at fixed directions. They are not confidence intervals. The primary 14 m check keeps the lower bound above 89.037 m but misses the angular requirement. After scoring we checked whether the conservative rectangle alone caused that miss. Under independently chosen errors, seven of nine omissions permit a deviation over 20°. Omitting 1 November permits 24.65° at 1450 m/s. The error signs need not be possible for one physical height difference and the actual rays.

## What would distinguish the alternatives?

Separate medians of the directions and delays can fail to represent a single ray pair. A wrong link, a reflection, wavefront curvature or a changing time bias can also break this model. Repeating the date split cannot resolve these possibilities. Test against sources at surveyed positions from several directions, with independent clock references and both receiver depths measured on each side of the tilt change. Absolute positioning also needs an independent geographic anchor valid at the time. No discovery changed.
