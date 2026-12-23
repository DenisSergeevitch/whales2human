# T-1020 · A zero count can cover 25 seconds with 99 marks in another table

[PR #1020](https://github.com/DenisSergeevitch/whales2human/pull/1020) · @weals-theater with OpenAI Codex · 21 December 2026 · [Plan](https://github.com/weals-theater/whales2human/commit/4908f15a6fd1fd81ff46502e7cd1f32a3f42500b) · [Replay](../../experiments/README.md#gulf-second-clock)

**Retire the proposed depth-to-click alignment rule.** On sw02_254c the best depth shift was zero. Rounding click times to the nearest second left 8.10% of the pooled marks unpaired late. Dropping fractional seconds instead reduced this to 1.72%. In one 25 s stretch the profile reports zero throughout while the other product has marks in every second. The discrepancy survives an interval screen there. It does not last ten seconds after screening in the other half.

## What the two records measure

[Marques, Marques and Gkikopoulou, S1020D](../../SOURCES.md#s1020d-second-by-second-profile) give depth and click counts by second for one tag on 11 September 2002. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) gives a depth at each marked time. The products may share detections and pressure samples. [#996](https://github.com/DenisSergeevitch/whales2human/pull/996) compared depths on this date with a plotted curve. [#1015](https://github.com/DenisSergeevitch/whales2human/pull/1015) tested ten-minute totals. Neither comparison matches these individual seconds.

This retrospective check concerns the same tag. No assigned second animal, verified caller, received cue or forecast of a response. We had examined the click table. We fixed the comparison before calculating agreement with the numerical profile. [Before reading profile values](https://github.com/weals-theater/whales2human/commit/7ca5e1e4de3eeb11381ffb5ef81add1a80561b9e) we widened each margin from 121 to 181 s to accommodate the full fitted shift plus its most distant control.

- The profile covers seconds 0–42,288 without missing values. All 44,602 distinct table times had a depth and were in range. Split after second 21,144. Use all rows, including the initial 47 profile seconds marked `after_tag`, which fall inside the omitted edge. No invalid rows, repetitions or abstentions.
- Round each time to the nearest second, halves up. On 30,162 early interior marks choose the integer offset from −120 to +120 s minimizing mean absolute depth difference. All shifts see the same marks. Use only depths from the same half. The sampling times already indicate when clicks were marked. Depth fit differs from a blind clock calibration.
- For counts, assign a mark to its half by its unshifted integer second under each convention. Use the margins for lookup but omit them from scoring. At each scored second match the smaller count from the two products. Divide the sum of absolute differences by the sum of both series. Empty seconds add no weight. Fit the competing count model early over the same shifts with floor, nearest and ceiling. Break ties as [planned](https://github.com/weals-theater/whales2human/blob/7ca5e1e4de3eeb11381ffb5ef81add1a80561b9e/theories/current/gulf-second-clock.md#frozen-comparison).

## The depth winner misses all three requirements

Zero minimized depth error both early (0.229361 m) and late (0.306738 m on 14,352 marks). Subtracting one second gave 0.235078 and 0.307886 m. The difference is too small to identify a physical clock to one second. Early, nearest gave 5,121 unpaired of 59,617. The best count fit was floor with zero shift, 708 of 59,618.

| Later comparison | Seconds with different counts / 20,782 | Unpaired / 28,218 | Loss |
| --- | ---: | ---: | ---: |
| Depth choice, nearest, zero shift | 1,986 | 2,286 | 8.101% |
| Nearest −1 s | 1,993 | 2,346 | 8.314% |
| Nearest +1 s | 3,074 | 3,670 | 13.006% |
| Nearest −60 s | 4,910 | 7,864 | 27.869% |
| Nearest +60 s | 4,877 | 7,900 | 27.996% |
| Ceiling, zero shift | 3,248 | 3,724 | 13.197% |
| Early count choice, floor, zero shift | 233 | 486 | 1.722% |

The primary loss exceeded 1%, beat the closest control by only 0.213 percentage points against five required, and trailed the count fit by 6.379 points against one allowed. The first worst disagreement was six versus zero at second 35,095. Removing each of twelve half-hour blocks in turn left losses of 7.656–8.694%. Five consecutive blocks had no marks in either series. The last block spans 982 s. Dropping repeated times or excluding `after_tag` changed nothing late. The two early margins gave losses 5/17 and 3/157. Neither late margin had any marks, so both edge fractions are undefined.

Even choosing the rounding and shift with the late answers in hand gives floor at zero. **14,352 minus 13,866 equals 486.** Every disagreement under this rule is a table excess. No remapping preserving those two totals can leave fewer unpaired marks. This does not establish which detections are correct.

## Could the discrepancies look like a pause?

[Follow-up planned after the count comparison](https://github.com/weals-theater/whales2human/commit/15aba5ccb9d28023da3c9514ab5c870ba9582801). Take the longest run of profile zeros with at least one table mark in **every** second using floor at zero. Require at least ten seconds per half, motivated by the horizon of [#799](https://github.com/DenisSergeevitch/whales2human/pull/799). This uses different events and does not rescore that experiment.

| Interior | Seconds with profile zero / table positive | Marks there | Other reduced seconds / excess marks | Longest run inclusive | Marks in run |
| --- | ---: | ---: | ---: | --- | ---: |
| Early, 20,783 s | 193 | 510 | 161 / 198 | 6,857–6,881 (25 s) | 99 |
| Late, 20,782 s | 142 | 372 | 91 / 114 | 35,084–35,098 (15 s) | 69 |

Both maxima survive shifting the profile one second either way. **One block per half drives the ten-second result.** Dropping the fourth early or eighth late block reduces the respective maxima to eight or six seconds. The [script](../../experiments/second_clock.py) prints all run-length frequencies.

[Further checks planned after seeing the lengths and rates](https://github.com/weals-theater/whales2human/commit/358b2cfad8386025481a2ee55b1825f1be2c9b62). In 999 draws per half, remove the same number of table marks at random in each half-hour block. Then challenge that control by shuffling entire observed profile counts among seconds within the same block and with exactly the same positive table count. The latter preserves concentrated losses in seconds with high click rates.

| Control | Early median / maximum (s) | Reached 25 s | Late median / maximum (s) | Reached 15 s |
| --- | ---: | ---: | ---: | ---: |
| Random individual removals | 1 / 3 | 0/999 | 1 / 4 | 0/999 |
| Matched on count per second | 12 / 22 | 0/999 | 11 / 15 | 23/999 |

Both matched tallies fall within the specified 49/999 limit. But keeping only marks with a following interval strictly between 0.2 and 5 s, as in the [S429C interval analysis](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), leaves all 99 early marks and only 29 of the 69 late. The longest late run anywhere falls to **eight seconds**, below ten. Screening incoming intervals or both sides gives the same two maxima. The stronger prediction fails. This screen was used to summarize intervals in the supplement. The profile's inclusion rule is unknown.

These are conditional comparisons on one record. A clustered difference could arise from annotation, click type, or processing. A zero here cannot by itself verify a pause. Seek the original row-to-second conversion and adjudicate the two runs against the corresponding audio before using a stop as a cue or a response.

Codex wrote and ran the analysis. A separate implementation fixed its estimates before seeing the main score and reproduced the clock, controls and block checks. A direct XDR reader matched all 42,289 rows of each numeric column used for scoring. Separate run and permutation counts reproduced the lengths, screened examples and both control tables. All use the same recording.
