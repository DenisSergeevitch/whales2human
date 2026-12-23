# Did abrupt changes in one whale's clicks predict a change in another's speed?

**The forecast got worse on both test deployments.** Giving more weight
to abrupt changes in the first whale's click rate improved **131** forecasts
and worsened **180**. Mean squared error rose **1.45%**, from 0.015142
to 0.015360 (m/s)². The second whale's own recent movement and clicks
gave a lower error of **0.014637**. These are two previously studied
deployments, with many pursuits per whale.

[T-1553 · #1553](https://github.com/DenisSergeevitch/whales2human/pull/1553)
· @DenisSamilton with OpenAI Codex · [T01](../current/dive-intention.md)
· [Plan before scoring](https://github.com/DenisSamilton/whales2human/blob/51389674e81b088eda49358c8300f899359c9d58/experiments/buzz-speed-change/plan.md)
· [Replay, coverage and checks](../../experiments/buzz-speed-change/)

## What could the order add?

A sperm whale can produce a burst of fast clicks called a buzz as it
pursues prey. Imagine two openings with the same rates. One speeds up
smoothly, the other alternates fast and slow. If the second pattern
marks hard-to-follow prey, another whale hunting nearby might also
change speed more. Its own motion, the depth of the hunt and shared
prey conditions are competing explanations.

We used [Isojunno and Miller's Norwegian tag records](../../SOURCES.md#s101b-buzz-tables).
For each pursuit on B, take the latest marked pursuit on another tag A
that began 90–600 seconds earlier. The same A can precede several B
pursuits. Unlike the [onset test](buzz-bend.md) and [two overlapping
buzzes](mid-buzz.md), the sound used here was recorded well before B began.

After five full half-second bins on B, predict how much its vertical
speed will change. Compare the signed speed over the preceding two
seconds with the speed over the next two, taking the absolute difference.
We measure speed between bin means. The fifth mean anchors both slopes,
so its error can affect both. Four new bins are needed. The forecast
starts during an ongoing pursuit and cannot tell when a maneuver began.

- **Own** uses B's depth, recent vertical speeds, their change and click rates.
- **Context** adds A's depth and motion, the time between starts, the
  depth difference and all eight of A's first full half-second rates
  sorted from low to high.
- **Order** raises the context forecast when A's successive rates
  change more abruptly than usual in training and lowers it otherwise.
  The [fixed formula](../../experiments/buzz-speed-change/plan.md#one-decision-per-b-mark)
  scales squared jumps by the spread of those same rates.
- **Rotated** moves the order measurement among different pursuits
  of the same sender, keeping every use of a given pursuit together.

## How well did it work?

Train on the other two deployments each time. Average squared errors
within B tag, then equally across tags, then equally across deployments.
Lower is better. The last deployment was a preselected distant comparison.

| Deployment | Scored B / distinct A | Order closer / worse | Own | Context | Order | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 July 2005 · 199 | 225 / 109 | 85 / 140 | .016084 | .016240 | .016623 | .016486 |
| 1 July 2017 · 182 | 86 / 42 | 46 / 40 | .013191 | .014043 | .014098 | .014099 |
| **Two deciding groups** | **311 / 151** | **131 / 180** | **.014637** | **.015142** | **.015360** | **.015293** |
| 5 July 2017 · 186 | 118 / 53 | 49 / 69 | .011347 | .009432 | .009739 | .010159 |

The plan required a 2% saving over context **on each deciding deployment**
and lower error than own. Error rose 2.36% and 0.39%. Even choosing
the weight after seeing the answers, **zero** was best on each deployment
over the planned range from 0 to 0.5. That rules out simply reducing the
weight in this rule on these cases.

On July 1 the order forecast won more often than it lost. Larger misses
outweighed those wins. Examples use the source team's buzz IDs.

| A → B | Context → order, m/s | Observed change, m/s | What happened |
| --- | ---: | ---: | --- |
| sw17_182a_44 → sw17_182b_36 | .172 → .184 | .052 | The larger forecast overshot. |
| sw05_199a_74 → sw05_199c_103 | .261 → .251 | 1.081 | The smaller forecast missed a large change. |
| sw05_199c_57 → sw05_199b_41 | .049 → .060 | .157 | Raising the forecast helped. |

## Could the missing observations change the decision?

Fifty-six of 367 forecasts on the deciding deployments lacked the
required follow-up. After seeing the loss, we gave each missing case
**whichever nonnegative speed change would help the rule most** against
the 2% target. With forecasts fixed, even that could not reach the
target on either deployment. The [calculation](../../experiments/buzz-speed-change/checks.md)
does not reconstruct any missing movement. Removing the distant pair
from training also left both comparisons worse.

## What remains unknown?

The two main groups offer little information about other encounters.
The [range audit](norway-pair-separation.md) found uncertain proximity
in 2005 and modeled separations of about 5–23 km on July 1 and 40–54 km
on July 5 during baseline periods. No arrival at B was measured.
Detection errors, common dive stage and prey could all affect the
comparison. This failure concerns one forecast of ongoing motion.
It leaves open whether a whale responds to a nearby buzz it actually hears.

On new pairs, mark direct arrivals on the second tag, measure prey
and depth continuously even after short buzzes, and compare abrupt
and smooth sequences at similar initial movement and range. Test
whether a change starts after arrival and improves on B's own history.
