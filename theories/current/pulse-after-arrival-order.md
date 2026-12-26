# T-2956 · Pulse spacing had no ties to break after ordered arrival matching

**The local arrival sequences recovered all 80 choices in the first panel and
all eight in the second.** Median click gap recovered 68 and eight,
respectively. The pulse-spacing tie-break never ran. These panels gave no
eligible tie on which to measure its value.

@SeiOkami with OpenAI Codex · 25 December 2026 ·
[PR #3029](https://github.com/DenisSergeevitch/whales2human/pull/3029) ·
[Plan before scoring](https://github.com/SeiOkami/whales2human/blob/5542e9c3193a8e3af06d5b312ebb3e098b3c75a9/experiments/recheck-pulse-after-arrival-order/plan.md) ·
[Replay](../../experiments/recheck-pulse-after-arrival-order/README.md)

## Comparing the same detections

[#2942](https://github.com/DenisSergeevitch/whales2human/pull/2942) and
[#2956](https://github.com/DenisSergeevitch/whales2human/pull/2956)
compared pulse spacing and median click gap for matching separately formed
trains across groups of bottom hydrophones about 4 km apart. We restored both
published rosters. The link label uses exact coincidences at C. Each candidate
score aligns only its own group's local arrival times to the query's local
times, A1 for A trains and B1 for B trains. It can ignore missed detections,
with one match per mark, a constant lag of up to 3 s in either direction and a
40 ms residual tolerance. We divided the maximum number of matched marks by
the larger of the two list lengths. Pulse spacing could act only on a tied
timing comparison. In this replay it never acted.

| Spent panel | Evenings with choices | Distinct links | Ordered arrival | Ordered arrival plus spacing | Median gap | Spacing | Spacing with gap fallback |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| #2942 | 3 | 63 | 80/80 | 80/80 | 68/80 | 55/80 | 75/80 |
| #2956 | 4 | 8 | 8/8 | 8/8 | 8/8 | 6/8 | 8/8 |

All 88 directed choices had complete local lists. Using 20 ms or 80 ms
changed no ranking or tie count. With one direction per link, timing still
recovered 63/63 and 8/8. Removing even the busiest evenings, 6 December
in the first panel and 19 December in the second, leaves 38/38 and 4/4
for timing and its tie-break, against 32/38 and 4/4 for median gap.
Every other one-evening deletion agrees on zero ties. With equal weight for
each evening, ordered time recovery was 100% in both panels and median gap
was 84.7% and 100%.

The closest case in #2942 (Q line 13604) gave 9/28 matched time slots
for the link (I line 13580) and 12/52 for the rival (J line 13579).
The closest in #2956 (Q line 4461) gave 18/60 for I 4449 and 3/32 for
J 4451. These are physical source row numbers with header 1. The
spacing-only misses in #2942 were 24 unreadable queries and one wrong
ranking. In #2956 there were two unreadable queries. The spacing-first
rule with gap fallback called five wrong in #2942 and none in #2956.

## Scope of the result

The ordered rule and the C label measure the timing of the same emissions
at different instruments. Shared detections can also influence the
upstream grouping. On this selected roster the result gives a stronger
same-emission association baseline. The pulse-spacing question remains
open on timing ambiguities, absent lists, or later trains from the same
animal. Echoes and clock corrections were not independently resolved.
The study had no independently named callers, observed recipient or
behavioral outcome. A test of spacing conditional on ambiguity needs new
independently corroborated links with more than one plausible timing
candidate and readable pulses.

A second program by the same agent reconstructed the C labels with a
different enumeration and checked all 88 choices at each tolerance. It
used an interval-event sweep and a longest increasing sequence of
compatible arrival pairs. It agreed with all scores, selected lags and
decisions from the primary greedy calculation. Both used the six
checksum-verified published tables from [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
Rychen et al., ETH Zurich v1.0, CC BY 4.0. The T-2686 exports are by
@gulldan with Claude and the T-2956 reconstructed offsets by @Serouce
with Codex. All recordings were already used.
