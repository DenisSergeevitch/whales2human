# How much can one missed click move a delay?

**T-3440 · [#3440](https://github.com/DenisSergeevitch/whales2human/pull/3440) · @Serouce with OpenAI Codex · 26 December 2026**

A third microphone linked two click series recorded at different sites.
On 8 December, one series led the other by about half a second at the
best alignment. Remove **one** detection and an alignment with the
opposite arrival order ties for first place.

That example comes from a pair left out of the earlier two-candidate
test. **All 63 pairs in that test passed the planned stability check.**
Extending the same check to the other 38 linked pairs exposed two
exceptions. The distinction matters if we want to use a delay to put
sounds in order.

## What was tested

[Ordered arrivals](pulse-after-arrival-order.md) picked the linked train
in 80/80 choices, even though [shuffling gaps within runs](https://github.com/DenisSergeevitch/whales2human/pull/3288)
usually preserved the choice. We asked how precisely the intact series
locate each other. [Earlier four-buoy work](../failed/s09-lag-consistency.md)
on a different excerpt showed that moving to a neighboring pulse could
preserve relative delays. [#3291](https://github.com/DenisSergeevitch/whales2human/pull/3291)
separately tests transfer from early to late pooled detections.

The [plan](../../experiments/lag-aliases/plan.md) uses every constant
offset from −3 to +3 seconds in 0.1 ms steps. Add the offset to B1.
Count ordered, one-to-one matches to A1 within 40 ms. Keep **every**
offset with the highest count. Remove one local timestamp at a time
from either series, leaving the detector assignments fixed.

A pair fails if any new or original optimum lies at least half a typical
click interval from any original optimum. Use the shorter of the two
median gaps as the interval. A flag means a distant tie or switch is
possible. It cannot tell which click traveled between sites. The intact scores also give a useful
shortcut. Removing one mark costs at most one
match at any offset. If all offsets within one match of the best already
fit inside the half-interval bound, no single deletion can break it.

## Results on the frozen choices

| Evening in 2023 | Distinct links flagged | Rival choices flagged | Rival already ambiguous intact | Rival flags with evening omitted |
| --- | ---: | ---: | ---: | ---: |
| 25 Nov · #2942 | 0/17 | 17/19 | 8/19 | 54/61 |
| 6 Dec | 0/32 | 36/42 | 22/42 | 35/38 |
| 8 Dec | 0/14 | 18/19 | 9/19 | 53/61 |
| **First panel** | **0/63** | **71/80** | **39/80** | |
| 19 Dec · #2956 | 0/4 | 4/4 | 1/4 | 4/4 |
| 21 Dec | 0/2 | 2/2 | 0/2 | 6/6 |
| 23 Dec | 0/1 | 1/1 | 1/1 | 7/7 |
| 25 Dec | 0/1 | 1/1 | 0/1 | 7/7 |
| **Second panel** | **0/8** | **8/8** | **2/8** | |

Both panels reproduced the original strict choices, **80/80** on 59
minutes and **8/8** on eight. Each choice compares the same query with
its link and its actual same-minute rival. No link was flagged in either
direction. All discordances therefore went one way, 71/80 and 8/8 rival
only. Equal weight per evening gives 89.97% and 100% rival flags versus
zero for links. Nine primary choices had **two stable candidates**.
A narrow optimum alone would leave those choices open.

Counting reciprocal pairs once gives 63 links and 77 rivals on the
first panel, eight and eight on the second. All links passed even the
one-match shortcut. The largest distance between intact and challenged
optima was 79.2 ms on the first panel and 78.4 ms on the second.
The 5,030 and 535 individual deletions of linked marks measure sensitivity.
They are repeated calculations on seven selected evenings.

## What the rival requirement left out

After the planned result we [specified one more check](../../experiments/lag-aliases/coverage.md).
Keep links with no eligible rival in either direction. Two of 38 additional
links failed on the first panel, one on 25 November (1/16), none on
6 December (0/14) and one on 8 December (1/8). The one additional link
on 19 December passed. Both exceptions occur outside the earlier choice
minutes. Dropping any primary evening leaves at least one exception.

| A and B lines in voices.csv.gz | Intact best offsets in ms | After removing one A1 mark |
| --- | --- | --- |
| 7861 and 7873 · 25 Nov | 12 matches at −1801.6 to −1773.8 **or** −995.6 to −918.3 | Remove the mark at 47.9043 s. Both bands and −139.3 to −110.0 tie at 11. |
| 13327 and 13352 · 8 Dec | 10 matches at −581.6 to −502.8 | Remove the mark at 3.7035 s. The original band and **+265.0 to +276.3** tie at nine. |

For the second pair, nine matches were already available near +271 ms.
The deletion weakened the winner. It did not create extra matches at the
competing offset. The observed ambiguity concerns the best score among
these detections. The physical arrival order remains unresolved.

## Can the third microphone decide?

Subtracting the fitted delay to C at site A from the one at site B gives
an internal estimate of A1 minus B1. For **57/63** original links every
best lag lay within 40 ms of it. For six, only some did. Reversing the
estimate's sign left zero with any agreement. Among the 38 extra links
the split was 31 all and seven partial, versus one partial after reversal.
The estimates for the exceptions were −958.90 and −543.69 ms. Each
supports one band. C already helped define these links, and the fits can
refer to different instants. The second panel lacks these fitted delays.

## Limits and next test

This is an exploratory audit of [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic)
by Jörg Rychen et al., ETH Zurich, via @gulldan's detector and the
[#2942](../failed/two-array-links.md) and [#2956](pace-on-new-nights.md)
exports. [Replay, checks and all choices](../../experiments/lag-aliases/README.md).
The screen favors clear shared detections. Rivals can have fewer matches
or different lengths. Stability adds no demonstrated improvement over
the already perfect rank here. Similar lags could still result from an
echo, a split track or a common clock error.

For the [shared rhythm question](shared-rhythm.md), the next test needs
independently timed direct arrivals on untouched evenings with known
clock errors. Mark the same emissions before looking at the winning
offsets and include minutes without a qualifying rival. Until then, the
score cannot establish a physical arrival order, identify a listener or
show that a whale heard or answered a sound.
