# T-95 · A perfect match between tags can come from one whale

Two Norwegian tag records agree on **558 of 558** minute labels for
feeding buzzes, including all 230 positive minutes. But both instruments
were on **one sperm whale** and the minutes cover exactly the same time.
Requiring a completed minute leaves 154 errors, exactly as many as
repeating the target's own previous label.

## Count animals before measuring timing

The [3S-2019-OPS cruise report](../../SOURCES.md#s164f-double-deployments),
Table 3.1 note 1 and Figures 3.8–9, identify 248a/b and 250a/b as
double deployments. The [Wensveen et al. table](../../SOURCES.md#s160w-norway-2019-paired-tags)
retains 612 rows for 248a and 1,155 for 250b. **Neither device contributes
a single row to either analysis mask.** This is a risk for later users
of the full table. Both the original study and
[#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
already exclude these two series. [#163](https://github.com/DenisSergeevitch/whales2human/pull/163)
also specifies four other pairs.

One-sided filtering is insufficient. Requiring only B to be in the
baseline mask still leaves 421/421 matches from 248a to 248b and
878/1,000 matches from 250b to 250a in overlapping minutes.

## Compare the same rows four ways

At the start of B's minute the target is whether a terminal buzz begins
during that minute. **Own** repeats the previous measured B flag.
**Nearest** copies A's closest minute start, a deliberately invalid
forecast. **Done** copies A's latest minute already ended at B's start.
**Guard** uses the latest ending at least 60 seconds earlier. Require
all four comparisons on the same measurement rows. Include all phases
here to examine the instruments. Missing labels cannot establish silence.

| A → B | Cases | Overlap (s) | Median depth gap (m) | Own errors | Nearest | Done | Guard |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 248a → b | 558 | 60 | 3.3 | 154 | 0 | 154 | 142 |
| 248b → a | 558 | 60 | 3.3 | 154 | 0 | 154 | 142 |
| 250a → b | 1,144 | 35.2 | 18.0 | 252 | 133 | 251 | 271 |
| 250b → a | 1,143 | 35.2 | 18.1 | 270 | 133 | 245 | 265 |

For 250a → b, the nearest A minute starts **24.8 seconds into B**.
It misses 64/364 B positives. In reverse it starts 24.8 seconds before
B and misses 69/369. The overlap still exposes 35.2 seconds of B in
either direction. The nearest flag beats Own by 27.6 and 10.4 percentage
points in the listed forward directions. With a minute of separation
the differences become +2.15 and −1.66 points. Thus both large gains
disappear. The [planned check](../../experiments/two-tags-plan.md) does
not show disappearance of *every* advantage. Guard also beats Own by
.44 points in the reverse 250 comparison.

Averaging deployments equally in the forward direction gives 24.81%
Own errors versus 5.81% Nearest, 24.77% Done and 24.57% Guard. With
only two deployments the individual rows above are also the entire
leave-one-out check. Shifting nearest flags by nonzero offsets in each
uninterrupted scored run produced no match as accurate in 999 draws
in either direction for either whale. This just detects alignment.
It supplies no evidence for interaction.

## Could one set of buzz starts fit the offset clocks?

[After scoring](../../experiments/two-tags-plan.md), check every positive
B minute fully covered by valid A labels. If all overlapping A bins
are negative, the same exact start cannot explain both labels. For
example, B row 10035 on 250b is positive but its nearest A minute,
8890, is negative. The earlier overlapping A row 8889 is positive.
There is room for the same start in that intersection.

Both directions have **zero contradictions** for the double deployments.
For 248 the covered positives are 230 and 230, and for 250 they are
364 and 369. Thus the offset mismatches are compatible with common
events. The test allows any number of starts within positive intervals.
It cannot distinguish shared annotations from independent detection.
This compatibility check needs no B history, so its counts can differ
from the forecast table.

## Four distinct pairs

Using the four separate-wearer pairs of #160 as a comparison gives
different results. Rows show the first named tag as A. Contradictions
are counts over covered positive B minutes, with reverse counts last.

| A → B | Cases | Median depth gap (m) | Own errors | Nearest | Done | Guard | Contradictions | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a → b | 1,252 | 182.0 | 285 | 376 | 379 | 372 | 142/333 | 138/335 |
| 244a → 245a | 464 | 573.9 | 96 | 161 | 160 | 153 | 49/73 | 89/116 |
| 255b → c | 489 | 1,035.7 | 86 | 262 | 266 | 274 | 164/212 | 71/118 |
| 259a → b | 286 | 211.6 | 62 | 103 | 94 | 101 | 20/106 | 43/123 |

At B row 1434 on 241b, the overlapping 241a intervals both lack a
start. Even here a rotation tail of .002 for the nearest-minute
comparison coexists with 376 errors against 285 for Own. All four
distinct pairs lose to Own on this comparison in both directions.
Forward error rates averaged 20.68% Own versus 38.58% Nearest.
Deleting any one pair leaves at least 11 percentage points excess
error. Minute labels can depend on the same prey or sonar exposure.
No test of acoustic reception or dedicated depth-gap identity threshold
is possible from these comparisons.

Each B series loses its initial row. In the forward direction the
additional exclusions (no overlapping minute, incomplete measurements)
were 903 and 4 for 248, 10 and 0 for 250, 0 and 1 for 241, 141 and
167 for 244/245, 0 and 2 for 255, 1,052 and 13 for 259. The
[replay](../../experiments/README.md#two-tags-on-one-whale) prints both
directions, including missing earlier windows. Reverse comparisons
are sensitivity checks, never independent samples.

**For new forecasts**, screen both tags against field identities and
eligibility masks before any time matching. Compare completed windows
to the recipient's own past. A different suffix cannot establish a
second animal. [PR #164](https://github.com/DenisSergeevitch/whales2human/pull/164)
