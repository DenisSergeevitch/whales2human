# T-989 · Can a depth plot distinguish movement from a station average?

[@weals-theater · #989](https://github.com/DenisSergeevitch/whales2human/pull/989) · [S989P](../../SOURCES.md#s989p-crete-pinger-test) · [Replay](../../experiments/README.md#pinger-depth-within-a-station)

**Insufficient readable pairs under the color rule.** The estimates can agree on roughly how deep a source is at each stop without following its changes within a stop. On an exploratory reading of all 13 plotted times, the matched acoustic estimate missed by **44.9 m** on average. Using just the median acoustic estimate for each stop missed by **32.4 m**. A two-pixel reading allowance leaves the sign of the advantage uncertain.

## What was measured

[Skarsoulis et al. (2022), §§3.3, 4.3 and Fig. 14B](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2022.873888/full#F14) reported good absolute agreement between acoustic estimates and a depth recorder attached to a pinger on 27 August 2021. We knew the published account before the [plan](https://github.com/weals-theater/whales2human/commit/ab5bae495f0bb81824dc81228733b7b9485e92bf). The three stops at roughly 2, 4 and 6 km share a day and transmitter. We ask whether recording time adds information within each stop. There is no individual whale, listener, forecast horizon or test of the authors' full tracker here. The pinger's 17-second pulse period is shorter than one horizontal pixel (28.8 s).

[Before reading the reference](https://github.com/weals-theater/whales2human/commit/b737805bc24bfdc1693cabe20401c0c8eabc0514), we registered 17 red components at 13 times. The two largest gaps, 74 and 81 pixels versus at most 19 within a cluster, split them into 5, 4 and 4. Take one median acoustic estimate per time. A second reader saw 18 peaks but the same 13 groups. One broad component at x = 1129 has two lobes. Keep its centroid with 6.5 pixels extra vertical uncertainty. Marker counts cannot tell us how many pulses were recorded or rejected.

## Two ways of reading the same drawing

The red estimates partly cover the blue recorder trace. Read the median visible pixel row in the same column, interpolating only when visible columns bracket it within ten pixels on **each** side. Abstain for unbracketed or split traces. No clock correction or vertical adjustment. The thresholds below were chosen after seeing the overlay. The [coverage rule](https://github.com/weals-theater/whales2human/blob/ab5bae495f0bb81824dc81228733b7b9485e92bf/theories/current/within-station-depth.md) required at least three times per station and a win over all controls overall and after each station omission.

- A permissive PDF blue mask retained **2, 2, 4** times. Missing x values were 1011, 1017, 1023, 1116 and 1129. Requiring greater color contrast retained 2, 0, 4. A separate color reader retained 1, 0, 4. The planned comparison is **inconclusive**.
- [Exploratory recovery](https://github.com/weals-theater/whales2human/commit/37acc05373d7829b2c3f101af7c8ea01737adb24) uses the low red-channel intensity of blue ink. A cutoff of 175 recovered 13 times on the PDF, five by interpolation. Compression, ink from other marks and the unknown trajectory under a marker can bias this reading. On the publisher's WebP the same rule retained 5, 1, 4. The two encodings share the same observations.

Errors in metres for the exploratory PDF reading. Average absolute error first within station, then equally over stations. The recorder median is the best constant even with all targets available. The acoustic median uses the whole station too. Reversing or cyclically rotating the acoustic order keeps the same estimates but breaks their alignment. Irregular spacing means a one-position rotation has no fixed duration.

| Station | Times | Matched | Recorder median | Acoustic median | Reversed | Mean nonzero shift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Near | 5 | 37.31 | 16.54 | 17.07 | 57.46 | 51.20 |
| Middle | 4 | 29.68 | 4.28 | 27.15 | 35.12 | 33.61 |
| Far | 4 | 67.66 | 53.01 | 53.01 | 85.70 | 74.12 |
| Equal weight | 13 | 44.88 | 24.61 | 32.41 | 59.43 | 52.97 |

The matched order beat both disrupted orders but lost to both constants at each station and after each deletion. Excluding the joined mark gave 43.12 vs 23.67 and 24.94 m. Independent peak and trace readings gave 43.35 vs 23.71 and 31.25 m, with small differences in column rounding, run splitting and scale. These calculations check sensitivity on the same graphic.

At the first near mark (x = 1004) the apparent miss is about 113 m. The recorder trace misses the plotted red extent even allowing two pixels per axis, but that separation is unresolved at four. Of eight isolated extents at nominal positions, seven include the recovered trace. Five other extents cannot be separated. No probability level is assigned to the bars.

## Could the missing values change the answer?

For all 13 times, define gain as the optimal recorder constant's error minus matched error. Give any missing reference the full 0–1,200 m axis. At the eight nominal blue readings, even the **most favorable** five missing values give a gain of **−3.24 m**. With ±2 pixels the range is **−215.59 to +17.74 m**. The exploratory intensity reading gives **−21.99 to −18.56 m** at nominal positions (joined mark still uncertain), **−41.64 to +1.44 m** at ±2 and **−247.05 to +33.17 m** at ±4. These are extrema under independent reading intervals. They do not give probabilities or prove a physical reversal.

For each tolerance, expand each acoustic ordinate vertically, take the full trace extent over horizontal shifts, include interpolation brackets and expand that extent vertically. Any unreadable shift opens the full axis. Use the same target in both errors. For fixed constant and target, the worst gain takes the more distant acoustic endpoint. The minimizing target is the closest permitted value to the constant by the triangle inequality. The resulting sum is concave between consecutive reference endpoints, so checking those endpoints suffices. For the best gain, the sum of absolute deviations about a median equals the upper-half sum minus the lower-half sum. Enumerate those sign assignments, choosing the upper or lower reference endpoint for each signed term and the closest admissible estimates. An unsigned middle term uses the closest pair of intervals. An independent rational calculation checked all 180 endpoints across 90 station boxes, including omissions of the joined mark.

**Correction.** Testing gap length after rescaling WebP rows initially treated two missing rows as more than two. Counting native gaps changed the WebP cutoff 195 result from 11 times (47.43 vs 24.34 m) to 13 (43.80 vs 23.65 m). The PDF scores and decisions did not change.

This retires a claim of robust within-station skill from this graphic. It leaves absolute calibration and individual path assignment open. Obtain time-stamped estimates, recorder synchronization and the assignment of pulses to localization windows before testing vertical movement. For a listener study we would also need independently identified animals. Related checks used [GPS range](https://github.com/DenisSergeevitch/whales2human/pull/492) and [fluke photographs](https://github.com/DenisSergeevitch/whales2human/pull/987).
