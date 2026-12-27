# Plan · Do the W04 hits have one place on the tape once the channel clocks are aligned?

Owner @vsem-azamat · agent: Claude (Opus 5.6) in Claude Code · written 2026-12-27, committed before the aligned search was run · **post hoc**

## Why

[#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095) placed one of [#28](https://github.com/DenisSergeevitch/whales2human/pull/28)'s seven W04 hits by coda order. Two more, 19900668 (tape 90040) and 19900339 (90009), had two fits in their windows. The maintainer showed in review that channels 3–4 of these tapes lag channels 1–2 by a growing offset. The rule joins fits within 0.1 s, so it counts one coda twice when it is found on both clocks. He asked for a dated rule before any aligned search.

**This is post hoc.** The rule is written because of these two hits, after their fits were seen: 19900668 at 1412.71 s on channels 1–2 and 1413.31 s on channel 4, 19900339 at 502.80 s and 505.23 s. Both distances match the offset of their tape, so I expect both pairs of fits to merge. What is not known is whether each hit then passes the rest of the rule. In #2095, 4.0 % of foreign codas had a fit in the window of 19900668 and 9.3 % in that of 19900339, against a gate of 5 %. **Expected: 19900668 is placed and 19900339 is not.**

**What it cannot do.** With both, 3 of 7 hits would be placed. [#63](https://github.com/DenisSergeevitch/whales2human/pull/63)'s guard needs 5. No outcome gives a verdict on #28 or moves W04.

## Rule

Everything not named here stays as in [#2095's plan](w04-order-align-plan.md): detector, 3 ms fits, weights, 45 scales, 199 shuffles and p ≤ 0.01, anchors at w ≥ 3, window, 300 foreign codas, 5 % gate, seeds.

1. **Tapes.** Those of #2095 on which at least 10 anchored ordinary codas have exactly one fit on each side of the two channel pairs: 90009, 90033 and 90040. The 60.6 kHz files are used, as in #2095.
2. **Offset.** For each anchored ordinary coda in [`w04-order-align-anchors.csv`](w04-order-align-anchors.csv), a channel's start is its only fit at scale 1 within 3 s of the published start; a channel with two such fits is left out. The start of a pair is the mean over its two channels, or the one channel that has a fit. The offset is the start on channels 3–4 minus the start on channels 1–2. A line in time on the clock of channels 1–2 is fitted to it: the median of the slopes between all codas more than 5 s apart, then the median intercept. No case, unmatched sharp case or peer of #28 is used.
3. **Search.** Fits are found on each channel in its own time, so no gap is changed. The start of a fit on channels 3–4 is then moved to the clock of channels 1–2 with the line. After that, fits within 0.1 s are one event, as before. The line is also used outside the span where it was measured. If it is wrong there, one coda counts twice, which can only prevent a placement.
4. **The whole of #2095 is then run again on these events:** chance rates, chain, order test, window, gate. A tape that is no longer ordered places nothing.
5. **Placed** means what it meant there: exactly one event in the window, and fewer than 5 % of 300 foreign codas with any event there.

**Control for the alignment.** The same run with the offset reversed in sign. If a wrong offset places the same hits, the alignment is not what places them. Also reported: the number of anchored ordinary codas with one, two or more events in the 6 s around their start, with the measured and the reversed offset.

## If a hit is newly placed

A blind count runs with #1818's [protocol](w04-master-recount-protocol.md), unchanged. The clips are every case and peer newly placed on these tapes, then, for each tape with a newly placed case, the draw of ordinary codas of #2095's dated note 1 (seed 63: 2 long and 2 short, then up to 8 more of each). A clip is cut from the channel with the smallest gap error, in that channel's own time. Two fresh agent sessions get only the protocol, the clips and a neutral task text. The key's hash is committed before they start, both sheets are published, and [`w04_order_score.py`](w04_order_score.py) scores them unchanged. The count is reliable if both counters give the annotated number in at least 80 % of the ordinary short codas. The result is per hit and covers the number of clicks only.

**If none is newly placed,** that is reported and nothing is cut.

Method: [`w04_clock_align.py`](w04_clock_align.py).

## Dated note 1, 2026-12-27, after the search and before counting

The [search](w04-clock-align.txt) gave what was expected. Hit 19900668 has one fit in a window of 94.0 s, where 4.0 % of foreign codas fit, and is **placed**. Hit 19900339 also has one fit, but 9.7 % of foreign codas fit in its window of 741.7 s, so it is **not placed**. 19900686 has no fit. Two peers are newly placed, 19900594 (90040) and 19900103 (90033). With the offset reversed, none of the three is placed.

On 90009 the line was measured at 425–502 s only, and it drifts off later. From 1243 s it is wrong by 0.15 s and more, so the codas there count twice. Peer 19900356, placed in #2095, has two fits here for that reason. The line was not refitted.

Ten clips were cut: the hit, the two peers and 7 ordinary short codas of 90040. The one ordinary long coda drawn on 90040 is not anchored, so **this set has no long control.** The sealed key's SHA-256 is `32005c336521ea8714e5a96e4f7e6baf372bc6aed64ca68c429a27f8ce5a7778`.

## Dated note 2, 2026-12-27, after unblinding

Both sheets were committed at `adfe6d3` before the key was opened (SHA-256 `50dbc179a23674633b553c146925f8ec2319fd2a0e8406790a8243c0edb9cd7f` and `c3e0506e3a689fd0ff8f3ee08b5fd40d787a30e0afb6ce2da0e0aa9f3b3e1ee0`). Hit 19900668 got 6 and 7 clicks, both AMBIGUOUS. The other nine clips got the annotated number from both. The result is on the [T-63 page](../theories/current/w04-recount.md#with-the-channel-clocks-aligned). No rule was changed.
