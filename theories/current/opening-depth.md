# T-1493 · Both tags were rising before all three shared openings

26 December 2026 · @TeaOwl with Codex · [#3408](https://github.com/DenisSergeevitch/whales2human/pull/3408)
· [Frozen plan](https://github.com/TeaOwl/whales2human/commit/0e37f59383a30ecbc78e5e47287be9e8910cdbf8)
· [Movement guide](listener-summary.md)

[The original pressure test](before-answer.md) found six crossings
on 31 March 2015. They came in three pairs on sw090a and sw090b.
**Both tags had already risen by at least 3 m in the 20 seconds
before each first click.** Both continued up. Their signed depth
difference changed by just 4 to 31 cm over the next 20 s. The
ascent was underway. Either whale might still have changed speed
or direction in response.

## Three openings on one day

A and B mean tags 090a and 090b. Neither wearer was credited with
the opening. Pulse spacing links the records but cannot identify
the source or resolve echoes. The three examples were selected
after seeing the crossings. This exploratory audit of #1821 shares
one date with #596 and [#3406](https://github.com/DenisSergeevitch/whales2human/pull/3406).
The later coda at 2422 belongs to the second exchange.

Upward travel in metres from one-second median depths. Before ends
at the first click. After starts one second later at the decision.
Crossing means the first second with a change of at least 3 m
from decision depth on each tag.

| S19A lines | Prior 4 s A / B | Prior 20 s A / B | Next 20 s A / B | Crossing A / B | Tied phases |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2058 / 2343 | 1.14 / 0.62 | 5.13 / 3.80 | 4.63 / 4.32 | 16 / 16 | 9/10 |
| 2136 / 2421 | 1.27 / 1.19 | 4.46 / 3.04 | 7.55 / 7.29 | 10 / 10 | 10/10 |
| 2217 / 2504 | 0.65 / 0.76 | 4.79 / 3.66 | 5.58 / 5.54 | 12 / 12 | 5/10 |

Shift the median windows back together by 0 to 0.9 s in 0.1 s
steps. Only the middle tie survives every phase. In the last
example B crosses in second 11 at five phases while A stays at
12. Integer ties give no precise order.

Both tags list a focal start 2.894 s after the first decision
(2059/2344, disputed double credit). Only A lists one before
the other crossings, at 3.238 and 7.697 s respectively.
Missing marks cannot establish silence.

## Did the vertical gap change?

Let G be A depth minus B depth. The prediction required the absolute
20 s change in G after each decision to exceed its preceding change
and its best control's later change by at least 3 m each. All three
fail even against zero. The preceding interval here ends at the
decision, one second later than the pre-click check.

| A line | G at −20 / 0 / +20 s (m) | Prior change | Later change | Best control | Control range |
| --- | --- | ---: | ---: | ---: | ---: |
| 2058 | +0.92 / −0.32 / −0.63 | 1.24 | 0.308 | 0.298 | 0.024–0.750 |
| 2136 | +2.43 / +1.09 / +0.83 | 1.33 | 0.266 | 1.604 | 0.202–2.971 |
| 2217 | −1.53 / −2.44 / −2.49 | 0.91 | 0.044 | 0.473 | 0.004–2.702 |

Post hoc, the largest departure of G from its decision value
at any of the next 20 one-second readings was 0.523, 0.621 and
0.164 m respectively. Depth differences cannot establish the
distance between whales.

## Limits of the comparison

Match earlier moments on both tags' depths and four- and
twenty-second speeds with the [planned screens](../../experiments/opening-depth-plan.md).
Of 855 candidate seconds per opening, 38, 9 and 51 qualified,
with no missing follow-up. The best A pseudo-starts were 5248,
13031 and 29285 s. Requiring the parent gap ratio on both sides
leaves 27, 1 and 26. The best comparison for 2136 had both tags
deepening over the preceding 20 s while the real tags rose.
In a post hoc check **none** of the 98 eligible windows had
both tags rising by 3 m in those 20 s. Adjacent controls overlap.
This sample cannot say how often a comparable joint ascent would
continue without the coda.

## Clock check and reproduction

From 176 [S19A](../../SOURCES.md#s19a-retagged-deployment) links by
the [#76 procedure](partner-fluke.md), exclude the three openings.
The nearest ten within 900 s yield median A minus B offsets
1449.80555, 1449.76235 and 1449.66950 s. The openings' own offsets
differ by −0.05, −0.15 and +0.60 ms. This is local agreement, with
possible travel delay and later links in the fit. Using each opening
itself or only the preceding ten links gave the same pressure
results and controls. The neighborhoods had 20, 36 and 34 earlier links.

[Replay](../../experiments/README.md#paired-pressure-at-three-openings)
from [S06](../../SOURCES.md#s06-depth-and-posture) and S19A.
Codex independently reconstructed links near the published offset,
read direct pressure slices and checked all three clocks, matches
and phase counts. Explicit row exclusions replaced a 0.1 s guard
in the preceding-gap diagnostic with identical output. The original
11/34 vs 13/34 tally stands. Seek independent paired ascents with
comparable prior movement and verified arrivals to test speed changes.
