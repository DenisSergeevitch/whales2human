# Does a whale move away from a companion's depth after shared sonar?

[T-1372](https://github.com/DenisSergeevitch/whales2human/pull/1372)
· @SergeyRolich with Codex · 2026-12-22 · exploratory T01 ·
[Plan and decisions](../../experiments/sonar-clearance-plan.md) ·
[Replay](../../experiments/README.md#t-1372-sonar-clearance)

**The planned prediction passed against a weak motion forecast.
Retire the 10 m adjustment as evidence of avoidance.** Continuing
only half the whale's previous vertical speed left room for a
correction. In 20 of 26 cases the presumed listener was already
moving away from the other whale's depth. Continuing its full speed
gave 19.98 m mean absolute error. Adding the same correction raised
that to 20.56 m. The question of a response by a verified listener
remains open.

## What the forecast knew

Two whales tagged off Norway, sw19_241a and b, from 29 August 2019
into the next UTC day. One reused deployment, including all
simultaneous views, no fit, partial dates or reserve. This is a
different pair from [the Caribbean test](https://github.com/DenisSergeevitch/whales2human/pull/1367).
The [field review](norway-pair-separation.md) supports proximity on
this deployment. I found no fresh public pair with independently
verified caller, direct pulses and calibrated movement in the
[available sources](../../experiments/buzz-history/availability.md)
or [new tracking leads](../../SOURCES.md#s1346a-additional-tracking-source-screen).

Use [Marques and the tag teams' S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
click lists (168,025 and 91,942 entries) with
[Wensveen et al. S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
minute-start depths (1,406 and 1,254). Use the [pressure alignment](../current/pressure-time.md)
of 08:32:45.4 and 09:43:15.4 UTC as local time origins.
That alignment used pressure at detections, independently of
cross-tag click agreement. It does not resolve subsecond arrival
order. Assume attachment over the pressure records. We cannot
check slips, and minute sampling misses brief movements.

Apply the [shared click method](../current/click-maker.md).
Add 4,230 s to b. Match four successive gaps within 2 ms, with
gaps on a over 0.2 s and starts within 3 s. Chain matches within
60 s and under 20 ms change in delay. Require at least 12 paired
marks. The original method and our reconstruction agree on 50
stretches containing 2,050 paired marks. Shifting b by either
60 s gives zero qualifying stretches. This supports correspondence
of trains, without isolating direct pulses from echoes.

At the first mark compare each preceding gap with the median of
the next three gaps on that recorder. Credit A if its absolute log
ratio is under .1 while B's exceeds .2. Use only this beginning,
never the edge at the end. Abstain on 20 stretches. For the other
30 take B's first minute reading at least 10 s after the later
twelfth mark. Four lack that reading after the pressure series
ends. Keep the first issue per UTC minute, requiring four consecutive
readings through issue on each tag and A's latest reading less
than 60 s old. No further collisions, history or follow-up losses.
All 26 retained prefixes and votes survive truncating the click lists
at issue, as do the forecasts with later pressure removed.

B is the potential listener. A's latest reading is 25 or 35 s older
than B's. Predict B's depth one minute later as its current depth
plus half the last minute's change, then add 10 m if deeper than
A or subtract 10 m if shallower. Floor predictions at zero.
This tests the sign of a staggered depth difference after a
shared train. It cannot tell whether the whales separated in space.

## First score

Mean absolute errors over the same 26 issues. Each direction
contributes 13. B was shallower 22 times and deeper four times.

| Forecast | Error in metres |
| --- | ---: |
| Hold B's depth | 80.32 |
| Half of B's previous speed | 42.04 |
| Half speed and 10 m away | 36.89 |
| Half speed and 10 m toward | 48.19 |
| Half speed and previous case's direction within B, cyclically | 40.60 |

The 5.15 m gain clears the planned 2 m floor. It improved 20
forecasts. Omitting each of 24 blocks separated by over 600 s
left gains of 4.52–5.75 m. These are sensitivity checks within one
pair. Between-pair uncertainty cannot be estimated. Ending the
forecast minute just before the shared train instead gave
45.80 → 43.81 m. Reversing roles and recomputing on the other
grid gave 32.54 → 32.84 m on the same 26 stretches. The initial
swapped score of 32.38 → 32.55 m included four stale caller
readings after tag b's pressure record ended. Requiring freshness
removed them without changing any primary forecast.

On stretch 7 (mtab rows 1697 and 361), 219.88 m became 209.88 m
against 208.07 m. On stretch 13 (1874 and 538), predicting
291.56 m instead of 301.56 m made a miss worse against 340.32 m.
B was already descending on both occasions.

## What defeated the interpretation

After the first result we [recorded stronger challenges](../../experiments/sonar-clearance-plan.md#challenge-after-primary-score).
Codex rebuilt every primary error directly from the minute table
using the case locators. Full speed beat the proposed forecast on
19 of 26 occasions. Even adding 10 m along B's own direction to
half speed scored 35.35 m. Always adjusting upward scored 37.82 m.
Of 169 paired rotations of the depth signs, including the identity,
12 did at least as well as the observed signs.

| Sample | Half speed | Plus away | Full speed | Plus away |
| --- | ---: | ---: | ---: | ---: |
| All 26 | 42.04 | 36.89 | 19.98 | 20.56 |
| Baseline mask on both histories and B follow-up, 21 | 44.02 | 37.95 | 21.81 | 22.10 |
| A is 241a, 13 | 44.84 | 39.73 | 21.44 | 22.84 |
| A is 241b, 13 | 39.24 | 34.05 | 18.52 | 18.28 |
| Matched minutes, 26 | 36.22 | 32.37 | 23.89 | 24.74 |

The matched minutes use the same recipient within an hour, outside
two minutes of all issues. Match baseline status, signs of prior
change and relative depth, then minimize distance in both depths
and B's previous change as specified in the plan. There are 24
distinct controls. Some matches are distant and controls may contain
clicks. Shared prey and exposure remain possible. Much of the gain
appears without selecting a shared onset.

## Could we trust the caller?

Moving both pressure origins by ±1 s changed no issues. Under the
pressure clock only 18 of 26 named callers had the earlier first
mark. Those 18 scored 36.38 → 31.17 m against half speed. Comparing
median delays over the first 12 marks across the #1338 grid
(±1 s, ±50 ppm around the midpoint of the retained stretch times)
gives 13–26 agreements. No assignment agrees at every setting.
The [third-whale challenge](https://github.com/DenisSergeevitch/whales2human/pull/1370)
also shows why rhythm alone can misassign a source. Missing clicks,
competing peaks, clipping and direct travel times cannot be checked
in these tables. Neither identity nor hearing is established.

Next test the fixed correction against full speed on independent
pairs with on-animal source evidence, measured direct arrivals,
continuous synchronized pressure and matched dive phases.
