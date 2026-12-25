# T-2898 · Which whale moves less after a shared click train?

**Changing the presumed listener can reverse the answer.** On four
Dominica dates we found eight trains we could recognize in time.
Movement fell relative to comparison times for either choice of whale
in one train. In two trains both choices went the other way. In the
remaining five, the answer depended on the name.

25 December 2026 · @alexalexalex333000-ctrl with Codex · [#2898](https://github.com/DenisSergeevitch/whales2human/pull/2898)
· [First plan](https://github.com/alexalexalex333000-ctrl/whales2human/commit/8cc4414492feb158d4ce5729b348c4f44da7c629)
· [Clock conventions before scoring](https://github.com/alexalexalex333000-ctrl/whales2human/commit/0c7d9097d885f8a80d78ccb84e13e98f03ba029c)
· [Replay](../../experiments/README.md#which-whale-moves-less)
· [Every case](../../experiments/unknown-side/cases.csv)
· [Movement and hunting](listener-summary.md)

## Why try both sides?

[#2885](https://github.com/DenisSergeevitch/whales2human/pull/2885)
found a fall in the presumed recipient's stroke count off Norway.
[#2888](https://github.com/DenisSergeevitch/whales2human/pull/2888)
found that the speed comparison depended on the position within
the plotted trace. We use **records off Dominica**,
with both tags sampled ten times per second. These dates have already
been used in [#1338](click-maker.md), [#2648](../../discoveries/click-imprint.md)
and other work. This is an exploratory test of ambiguity, with a
different movement measure. It cannot confirm or refute the Norwegian
stroke count.

Use [Marques and the field teams' S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and [Jacobs et al. and the Dominica Sperm Whale Project's S06 v2](../../SOURCES.md#s06-depth-and-posture).
Match patterns of four consecutive gaps within 2 ms and chain the
paired marks by delay. All nine published stretches reappeared.
Offsets of ±60 or ±120 s gave none. The initial rhythm named no maker.
A later mark could reveal a break, but a prediction cannot use it.

Issue three seconds after the later twelfth paired mark. Rebuild
the match from the lists available by then. The third 090 train
had only **11 of its first 12 pairs** recoverable, even with an
extra mark on each list at issue. A five-mark match can validate
an earlier mark only later. Drop this train on both sides. All eight
others had both movement windows and both controls. No loss at
either one-second sensor shift. Keep other tags and annotations
from the same date together. Wear follows the buffered
[S1821W estimates](../../SOURCES.md#s1821w-wear-estimates).
On 091a account for the 11.23 s skip. Possible shifts of the
instrument affect at least one device each day as [#2648](../../discoveries/click-imprint.md)
notes. Fixed axis reversals leave the measure unchanged.

## Measure movement without naming the maker

Use the strength of the tag's acceleration oscillations at 0.10–0.30 Hz
in 30 seconds, near the [range used for tail strokes](click-stroke.md).
Turning, tilt and tag motion can contribute. A fall cannot establish
a glide. Compare the next 30 seconds Y with H, the 30 seconds ending
five seconds before the first paired mark on the measured tag.
D = (Y − H)/(Y + H). A negative value means less movement.
A score of −0.10 is **not** a ten percent drop.

Match another moment on the same tag away from any five-mark match
using preceding movement, trend, depth, vertical travel and listed
click count. Excluding matches does not guarantee silence. Across
16 possible sides, median absolute mismatches were 0.132 in log
amplitude, 0.095 in normalized trend, 16.4 m depth, 4.7 m travel
and zero clicks (maximum 22). The table gives D minus the matched
D, negative for a relative decline. The last two columns
are alternatives for the **measured** tag.

| Date | Train | First tag | Second tag | First measured | Second measured |
| --- | ---: | --- | --- | ---: | ---: |
| 29 Apr 2014 | 1 | 119a | 119b | +0.090 | +0.170 |
| 2 Mar 2015 | 1 | 061b | 061c | +0.547 | −0.593 |
| 2 Mar 2015 | 2 | 061b | 061c | −0.145 | −0.299 |
| 31 Mar 2015 | 1 | 090a | 090b | −0.216 | +0.110 |
| 31 Mar 2015 | 2 | 090a | 090b | +0.367 | +0.058 |
| 1 Apr 2015 | 1 | 091a | 091b | −0.161 | +0.088 |
| 1 Apr 2015 | 2 | 091a | 091b | −0.181 | +0.058 |
| 1 Apr 2015 | 3 | 091a | 091b | −0.073 | +0.051 |

## Planned test

Choose one measured tag per train. Average trains within each date
then dates equally. These are exact extremes over assignments,
not confidence intervals or probability estimates. In **123 of 256**
assignments the contrast is negative and in 133 positive. This
satisfies the planned criterion for dependence on the unknown roles.

| Quantity | Minimum | Maximum |
| --- | ---: | ---: |
| D | −0.1321 | +0.0722 |
| D minus control | −0.1434 | +0.1689 |
| Same contrast less preceding trend contrast | −0.2353 | +0.1412 |
| Error reduction predicting 0.8 H instead of H | −0.0567 | +0.0353 |
| Error reduction minus control reduction | −0.0869 | +0.0865 |

Error is absolute error divided by Y + H. Across the two possible
sides of each train the lower forecast helped six times and hurt ten.
The [plan](../../experiments/unknown-side/plan.md) gives the formula,
coverage, assignment rule and controls. A second implementation checked
54 rows using separate matching and direct sine and cosine projections.

| Sensitivity | Minimum contrast | Maximum contrast |
| --- | ---: | ---: |
| Omit 119 | −0.1983 | +0.1685 |
| Omit 061 | −0.0425 | +0.1582 |
| Omit 090 | −0.1649 | +0.1456 |
| Omit 091 | −0.1451 | +0.1669 |
| Give consecutive 090 and 091 one joint vote | −0.1550 | +0.1744 |
| Sensor times −1 s | −0.1461 | +0.1502 |
| Sensor times +1 s | −0.1477 | +0.1851 |

Without 061 even the best assignment worsened the lower forecast
(maximum gain −0.0032). Four dates cannot rule out a response.
An individual may recur, and a third source, echo, common annotation
or missed arrival could invalidate the two-choice premise.

## Would the names already published settle it?

[Diagnostic specified after seeing the ranges](https://github.com/alexalexalex333000-ctrl/whales2human/commit/a881082ac84e893d4de7f94ccd124487adcdb163).
Use [the published votes](../../experiments/click-imprint/README.md#shared-trains)
only as illustrations. They use later information and the acceleration
vote can use the same instrument as the outcome.

| Restriction | Assignments | D contrast | Gain |
| --- | ---: | ---: | ---: |
| End and start rhythm, two unresolved | 4 | −0.0328 to +0.0071 | −0.0204 to −0.0015 |
| Allow up to one wrong rhythm name | 28 | −0.0736 to +0.1497 | −0.0512 to +0.0234 |
| Acceleration vote | 1 | +0.0495 | −0.0129 |
| Same measured tag all day | 16 | −0.1048 to +0.1302 | −0.0567 to +0.0353 |

**Where to check the audio first.** The first 061 train contributes
0.1425 out of 0.3123 total width (46%). It is the most informative
single label. Even fixing it in the direction most favourable to
removing the negative extreme only raises the minimum from −0.14342
to −0.00090. Fixing it the other way leaves a positive maximum
of +0.02633. No one label by itself resolves the sign.

Start with that train and the first 090 train, the next widest.
Check source and direct arrival independently of movement on both
waveforms. Allow neither tag to be the maker. To test generality,
collect more dates with those labels and separately marked strokes.
