# T-2061 · Was the whale moving toward the companion that buzzed?

**Choosing the deeper companion gave exactly the same five answers.**
On 10 September 2003 in the Mediterranean, three whales carried tags.
Two of them, b and c, made rapid runs of hunting clicks called buzzes.
In [T-2061](towards-buzz.md) the third whale, a, appeared to move
more than expected toward whichever companion buzzed. These were two
of the three strongest directions in the first four dates tested.
The seven-date test did not support the prediction.

Only **5 of 91** comparisons put the two possible targets on opposite
sides of a in depth. The buzzing whale was deeper every time. In four
cases a ended the next minute deeper than its motion model predicted.
It actually swam down in **two**. An upward swim can beat a forecast
of an even steeper ascent.

@ivan-magda with OpenAI Codex · [#3157](https://github.com/DenisSergeevitch/whales2human/pull/3157)
· [Movement guide](../current/listener-summary.md)
· [Plan before scoring](https://github.com/ivan-magda/whales2human/blob/7d73e256ba9431a92f1e3df700aa6ef0b4d9fafc/experiments/buzz-depth-decoy/plan.md)
· [Replay](../../experiments/README.md#which-companion-buzzed)

## Where the apparent pull came from

I kept the [original method](../../experiments/towards-buzz/plan.md).
At the first eligible five-second tick 5 to under 10 seconds after
a buzz ends, take a's depth change in the following minute and subtract
the change fitted from its previous minute, last 20 seconds, depth and
time hunting. Count this difference positively toward the sender, negatively
away. Call that score S. Repeat for the other companion at that same tick.
Both targets must be hunting at least 200 m deep and at least 30 m
vertically from a. The [full rules](../../experiments/buzz-depth-decoy/plan.md)
also require depth coverage, earlier movement and follow-up.
This is retrospective. The model fits a's own hunts including the minutes
scored, and even interpolated depths can use later clicks.

Of 177 b and 134 c buzzes, 126 and 94 respectively lacked an eligible tick.
For the rest, compare S with its average when the buzzes move together
around their sender's list of eligible ticks. Each row's contribution
divides the sum of these differences by **all 91** cases.

| Alternative at that tick | b buzzes | c buzzes | Contribution to excess |
| --- | ---: | ---: | ---: |
| Same direction, identical S | 14 | 24 | +4.439 m |
| No qualifying alternative | 36 | 12 | +1.164 m |
| Opposite directions | 1 | 4 | +0.944 m |
| All | 51 | 40 | +6.548 m |

Rounding affects the sum. Missing comparisons say nothing about where
the alternative actually was. Listed buzzes on a or the alternative
overlapped the screen in 7 same-side and 9 unavailable cases, zero opposite.
The [replay](../../experiments/buzz-depth-decoy/output.txt) averages all
allowed rotations. This gives +5.847 m for b and +7.442 m for c against
[the original](../../experiments/towards-buzz/output.txt) +5.97 and +7.24 m
with 999 sampled rotations. The expected sampling errors of those means
are 0.107 and 0.111 m. These describe simulation noise only.

## Five choices on three hunts

Positive change means down. The case number counts buzzes from the
beginning of that sender's list. The earlier score uses the minute ending
at the actual buzz start. The matched score averages other ticks at least
two minutes away in the same hunt with both depth directions unchanged.

| Case | Hunt of a | Actual change (m) | S (m) | Earlier S (m) | Matched S (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| b47 | 3 | −1.62 | +7.22 | +6.21 | +0.28 |
| c97 | 5 | +26.93 | +46.11 | +48.86 | unavailable |
| c114 | 6 | −34.46 | −13.56 | +38.47 | +23.56 |
| c115 | 6 | −9.15 | +6.18 | −28.24 | +7.03 |
| c116 | 6 | +59.45 | +54.01 | +3.61 | −39.34 |

**The planned descriptive comparisons passed.** Mean S was +19.99 m.
The opposite companion scores −S, so the difference of +39.99 m is
twice the residual, never an estimate of distance actually swum.
The earlier difference was already +27.57 m. On the four matched cases
S averaged +13.46 against −2.12 m. Only 20, 10, 2 and 4 ticks supplied
those controls. Each sender's mean favored the buzzer. Dropping one
hunt at a time left +26.93 to +53.34 m advantage. Shifting each other
clock by ±1 s in all four combinations left the same five decisions and
wins (+39.52 to +40.36 m). Using only the last listed depths preserved
all five directions.

**Two challenges after scoring** ([dated note](../../experiments/buzz-depth-decoy/plan.md),
[separate calculation](../../experiments/buzz-depth-decoy/check.txt)).

1. There were opportunities in both directions. On b's grid it was
   shallower at 57 opposing ticks and deeper at 135. On c's grid the
   counts were 135 and 57. Yet the five eligible buzzes all came from
   below. Giving the deeper animal's direction every time would tie every
   score without using which animal buzzed. That rule still uses the
   selected times and geometry. It does not explain buzz timing.
2. Omit c116 alone and the advantage over the earlier minute goes from
   +12.42 to −9.67 m. The gain in S against matched ticks goes from
   +15.58 to −10.34 m. This last descent and two other cases
   disappear together when dropping hunt 6, hiding that dependence.
   The c114 and c115 outcome minutes overlap.

## What remains open

Codex chose the comparison and rebuilt it twice from the same
[Marques supplement and field teams' S429C lists](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
The [second implementation](../../experiments/buzz-depth-decoy/check.py)
agreed on case counts, rotation means, all five residuals and both
comparisons. The clocks come from [T-1284](../../experiments/sonar-on/clock.txt).
Shared clicks helped align lists, so cannot independently establish
reception. Tag assignments and attachment throughout are assumed.
A copied buzz, missed clicks, echoes and travel time remain unresolved.
No sound was inspected. One selected date gives no between-date precision.

This retires the interpretation that the two positive directions identify
a specific target here. It leaves open whether buzzes matter. On independent
trios with verified arrivals and pressure histories, require the buzzer
both above and below the listener on separate occasions. Compare a frozen
motion forecast plus the buzzer's direction with the same forecast plus
the deeper direction, and check for movement already underway.
