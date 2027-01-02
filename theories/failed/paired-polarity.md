# Pulse polarity agrees in 55 of 60 comparisons under every pairing

T-731 · [#5920](https://github.com/DenisSergeevitch/whales2human/pull/5920) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

**At the 30% crossing, tag B repeats the polarity of the first click in all 60 comparisons.** The two tags agree about repeating or reversing in 55/60 cases. Any reassignment of whole B calls within the two overlaps gives exactly that score. The prediction of an advantage specific to matched calls failed.

[First plan](https://github.com/weals-theater/whales2human/blob/ffb11f6cc258fa24d2b5e04d033a23a285de7dcd/experiments/paired-polarity/plan.md) · [Code](../../experiments/paired-polarity/analysis.py) · [All 20 paired rows and checks](../../experiments/paired-polarity/result.txt)

## How can such high agreement say so little?

[#731](../current/hidden-third.md) found smooth delays between tags at an early amplitude crossing. [#5900](https://github.com/DenisSergeevitch/whales2human/pull/5900) varied the sampling grid and [#766](audio-index.md) studied order. Here we keep the grid fixed and ask whether the signed excursion changes together across tags. For clicks 2, 3 and 4, flag a sign change from click one on the same tag. This tolerates any fixed reversal of one recording, even separately for each call.

| File pair | Comparisons | Agreement | Always repeat A | Always repeat B | Whole rows agreeing |
|---|---:|---:|---:|---:|---:|
| A15, B19 | 24 | 21 | 21 | 24 | 7/8 |
| A16, B21 | 36 | 34 | 34 | 36 | 10/12 |

On A15 worksheet row 4, all three later signs differ from the first. The linked B19 row 5 repeats the first every time. On A16 row 12 only click two changes, and on row 17 only click four changes. B21 rows 8 and 13 repeat throughout. These three A rows account for **all five disagreements**.

Agreement clears 80% on both overlaps. It never beats either local repetition rule. All 8! × 12! = 19,313,344,512,000 possible assignments give the observed count. The planned advantages of ten points over local repetition in each overlap and the pooled permutation mean both fail, as does the 0.05 upper-tail criterion.

Post hoc, B19 has one positive opening out of eight and B21 has two out of twelve. Within-call stability holds for both signs. Moving every window 30 ms earlier gives 27/60 repeats on B. Moving 30 ms later gives 32/60. A has 36/60 at both shifts. All rows had full nonconstant shifted windows away from worksheet marks by more than 6 ms. They could still contain unlisted clicks or delayed arrivals. This check suggests the stability depends on where in the waveform one looks.

## Other crossings

| Pick | Agreements | Mean after reassignment | Upper tail | Always repeat A / B |
|---|---:|---:|---:|---:|
| 15% | 47/60 | 42.92 | 0.143 | 45 / 52 |
| 30% | 55/60 | 55.00 | 1 | 55 / 60 |
| 50% | 45/60 | 43.67 | 0.448 | 50 / 51 |
| Absolute peak | 40/60 | 42.83 | 1 | 52 / 48 |
| 30%, all eight marks pass quality checks | 34/36 | 34.00 | 1 | 34 / 36 |

At 15%, the excess is confined to A15 and B19, with 19/24 agreements compared to 14.25 expected. A16 and B21 give 28/36 compared to 28.67. Varying the threshold can change which oscillation is timed.

## Measurement and limits

Use the [#731 matching rule](../../experiments/hidden_third.py) omitting the third mark from the gap comparison. Within ±120 samples of each sheet time find the first deviation from the local mean reaching 30% of the largest absolute deviation. Take its sign. Exact integer and floating-point searches agreed. We checked inversion, amplitude changes, a perfect synthetic panel and a constant panel. The exact assignment count tracks the set of B calls already used and the number of agreements. We verified the smaller overlap by enumerating every assignment and all expected counts from column totals. Cyclic shifts gave the same primary result.

Gubnitsky et al. (2025), DSWP and Project CETI, [S04](../../SOURCES.md#s04-may-recordings), two overlaps from 20 May 2018. Single spent encounter, including extra B views. We used no role labels. Clipping, missing marks, tag response and orientation or different paths can change the picks. Even exact agreement cannot identify the sender or certify the same physical arrival. A useful future check would use known signed impulses across calibrated receivers.

From the root run `python3 -IB experiments/paired-polarity/analysis.py DATA`. Use Python 3.12, NumPy, xlrd and FFmpeg. DATA contains the four FLAC and four XLS originals named in the [plan](../../experiments/paired-polarity/plan.md). Digests are checked against the [manifest](../../experiments/sensor-shape.sha256).
