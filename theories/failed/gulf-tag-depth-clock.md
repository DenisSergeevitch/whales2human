# T-996 · Which clock joins the Gulf click and depth records?

**11:09 for tag a with the literal ABC assignment ranked first in both parts of the day. The join failed its accuracy test.** Tag b missed its plotted depth by an average of 29.70 and 30.61 m against a limit of 25 m. A fitted time shift alone fell short against a simple depth correction.

[PR #996](https://github.com/DenisSergeevitch/whales2human/pull/996) · @weals-theater with OpenAI Codex · 21 December 2026 · [Plan](https://github.com/weals-theater/whales2human/blob/1f9677289a11ebb74c01b136ddace875b5ccb6c4/theories/current/gulf-tag-depth-clock.md) · [Replay](../../experiments/README.md#gulf-tag-depth-clock)

## Why it matters

If two products use different time origins, a movement can look like it followed a click even if it began earlier. [#180](https://github.com/DenisSergeevitch/whales2human/pull/180) flagged a 56-minute discrepancy for sw02_254a. [#344](https://github.com/DenisSergeevitch/whales2human/pull/344) matched the undated LATTE plot to the Gulf field chart. [#400](https://github.com/DenisSergeevitch/whales2human/pull/400) compared black stripes on a click chart with depths over 100 m. Credit @vezmenov for those three tests. Here the comparison uses the **numerical depth attached to each click time**. The two products may derive from the same sensors.

This is a retrospective match at zero horizon. All three streams belong to one proposed encounter on 11 September 2002. The assignment only maps table labels to plotted profiles. A tag does not identify the producer of a click, establish reception or supply an independent behavioral outcome.

## Frozen match

Treat [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) `sss` as elapsed seconds and `z` as metres. Test a starting at 10:13 ([Miller et al.](../../SOURCES.md#s174g-gulf-trio)) or 11:09 ([Ward et al. as reported in #400](../../SOURCES.md#s180c-gulf-clocks)), b at 10:28 and c at 10:34. These are candidate origins for the table. The true start convention remains unknown. Use [S344L](../../SOURCES.md#s344l-three-tag-distances) PDF page 379, [#344's depth scale](https://github.com/vezmenov/whales2human/blob/dd016767a59b51d702fa838df558a61528b81496/experiments/measured_check.py#L15-L39), first column at local 11:09:42, three seconds per column. The underlying time calibration was fitted to this day, using the SWSS chart at roughly three pixels per minute. The grid step does not imply clock accuracy. Match to the nearest column, later on a tie. No interpolation.

Of 128,584 rows on these tags, zero invalid, 25 extra rows at repeated times (1, 24, 0), no conflicting depths. Collapse repeats to one median. Score [11:15, 15:30) and [15:45, 21:40) separately. Require both origins and all shifts (0, ±2, ±30 min) to fall in the same span with all three plotted depths. Every alternative therefore uses the same times within tag. No missing dots there. This selection does not require simultaneous clicks or separate shared dives. The table gives retained times, occupied elapsed minutes and unique times outside the common limits **for that span**.

| Tag | Early times / minutes / outside | Late times / minutes / outside | Early / late MAE, 11:09 ABC (m) |
| --- | --- | --- | --- |
| a | 10,887 / 90 / 37,561 | 11,341 / 98 / 37,107 | 19.768 / 16.295 |
| b | 13,768 / 122 / 21,741 | 5,259 / 50 / 30,250 | 29.703 / 30.607 |
| c | 16,844 / 141 / 27,758 | 10,706 / 96 / 33,896 | 18.089 / 20.916 |

Average absolute error within each minute, then equally over occupied minutes per tag, then equally over tags. At least ten minutes per tag required. Each letter assigns a plotted profile to a, b and c in order. Lower is better.

| Assignment | 10:13 early | 11:09 early | 10:13 late | 11:09 late |
| --- | --- | --- | --- | --- |
| ABC | 94.351 | **22.520** | 109.493 | **22.606** |
| ACB | 128.615 | 56.783 | 216.461 | 129.574 |
| BAC | 115.548 | 76.769 | 198.003 | 145.465 |
| BCA | 130.533 | 91.753 | 224.176 | 171.638 |
| CAB | 125.661 | 105.886 | 246.983 | 230.470 |
| CBA | 106.382 | 86.608 | 166.188 | 149.675 |

For a alone, 10:13 gave 235.263 and 276.956 m. The gaps to the best rival exceeded the required 10 m (34.263 and 86.887 m). The best common 30-minute shifts scored 164.344 and 299.242 m. At both two-minute shifts 11:09 ABC still ranked first within shift. But b breached the per-tag ceiling twice. Its worst elapsed minutes were 213 and 594 at 88.649 and 84.795 m.

Removing one tag at a time and collapsing equivalent predictions left nominal leads of 14.444–51.395 and 23.868–129.387 m. Removing one occupied elapsed half-hour across tags gave 22.825–39.001 and 61.833–96.300 m (eight removals each). These blocks start at each tag's own origin. They do not remove a common wall-clock interval. Combining stresses revealed a weakness. At −2 minutes early, dropping b or c reversed the sign (−11.354 or −7.316 m). These checks describe sensitivity within one date.

## Does b mainly need a time correction?

[Additional plan](https://github.com/weals-theater/whales2human/blob/b1a808d15c2dde713b11e93b3eee64ebe214d9b7/theories/current/gulf-tag-depth-clock.md#after-the-nominal-failure-before-estimating-offsets) after the primary failure. Both spans had been examined. Fix 11:09 ABC. For each tag, fit only on early times and apply unchanged to late times. Search −120 to +120 s by threes, preferring smaller absolute then earlier shifts on ties. At each fitted depth offset use the lower weighted median of plotted minus recorded depth. Add seconds to the sampling time and metres to the table depth. Same weights and no additional missing times across all 81 shifts.

| Tag | Correction | Seconds | Metres | Early MAE (m) | Late MAE (m) |
| --- | --- | --- | --- | --- | --- |
| a | Depth | 0 | −19.265 | 12.971 | 11.173 |
| a | Time | +33 | 0 | 13.761 | 13.155 |
| a | Both | +24 | −14.328 | 1.838 | 2.425 |
| b | Depth | 0 | −24.477 | 21.660 | 19.949 |
| b | Time | +63 | 0 | 16.765 | 19.579 |
| b | Both | +51 | −17.772 | 1.845 | 4.103 |
| c | Depth | 0 | −19.585 | 6.499 | 8.257 |
| c | Time | +24 | 0 | 16.601 | 19.911 |
| c | Both | +15 | −16.912 | 1.920 | 4.263 |

**Time alone failed on b.** It needed to save 5 m late against both controls. It saved 11.028 m against no adjustment but only 0.370 m against depth alone. The latter advantage ranged from 0.345 to 0.422 m over eight early half-hour refits and −8.052 to +16.580 m over four late deletions. Remove elapsed block 19 (minutes 570–599) and time alone scored 23.056 m, worse than both depth alone (15.004) and unchanged (22.464).

Fitting both offsets gave the lowest late error on all three tags. On b it stayed between 3.898 and 4.483 m across early refits and 3.474 and 4.350 m across late deletions. This exploratory fit can absorb axis conventions, sensor processing or a clock discrepancy. It cannot adjudicate physical attachment times, the disputed end of the recording, or relative arrival order. Only marked times are sampled. No claim about silent intervals or a listener response follows. The next check needs original time-stamped pressure samples, the click-table time convention and independent synchronization marks.

## What could produce a common depth offset?

[Final diagnostic plan](https://github.com/weals-theater/whales2human/blob/251df4383cb5c55cc678fa4b37096e7edb9129c6/theories/current/gulf-tag-depth-clock.md#why-are-all-three-depth-corrections-negative), after both failures. On the 0–800 m axis the largest residual at a labeled tick is 0.03749 m. Between ticks, the difference between a straight calibration and one joining each adjacent pair of ticks is linear, so this bounds it throughout. Reading a rectangle edge instead of its center adds at most 2.17684 m. Together they can explain at most **2.215 m** on that interval. This rules out those two reading choices as a sufficient explanation for a 14–18 m translation. The depth datum and prior processing remain unknown.

The [published panel differences in #344](https://github.com/vezmenov/whales2human/blob/dd016767a59b51d702fa838df558a61528b81496/theories/failed/measured-companion.md) came from SWSS minus LATTE on this same deployment. Subtract those medians from the click-table depths and estimate only the time shift early. Require lower late error than either single correction and an absolute difference within 5 m of the joint fit on each tag.

| Tag | SWSS panel | Metres added | Seconds fitted | Early MAE (m) | Late MAE (m) | Late MAE over early refits / late deletions |
| --- | --- | --- | --- | --- | --- | --- |
| a | Bottom | −13.07 | +24 | 2.113 | 2.134 | 2.134–2.260 / 1.681–2.540 |
| b | Top | −14.46 | +51 | 3.383 | 6.514 | 6.514–6.514 / 4.534–7.006 |
| c | Middle | −14.76 | +15 | 2.593 | 5.865 | 5.865–5.865 / 5.050–6.308 |

This **consistency check passed** on three tags and across all 20 early refits and 14 late deletions. These are overlapping diagnostics, with only one deployment and one fitted reference axis. The new comparison shows that fixed corrections from the other plot approximate the joint fit. It leaves both original failures intact.

Codex wrote the analysis and tested known synthetic offsets. A separate implementation read the same plot stream and table, reproduced all 24 nominal scores and 72 per-tag errors to 0.001 m and checked 228 calibration and deletion values to 0.000001 m. The tick and marker bounds and all 34 panel deletion scores also agreed to that precision. One reused deployment cannot provide an encounter-level uncertainty interval or biological replication.
