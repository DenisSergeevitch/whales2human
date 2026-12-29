# T-4415 · Which neighbour predicts the next minute of clicks?

**No gain detected from preferring the closest track in space.**
When distance and direction chose different neighbours at Blake
Escarpment, the fixed forecast won 7 of 14 blocks of dates. Mean
absolute error was 47.26 ms against 46.73 ms giving the two neighbours
equal weight. Only 18 of 102 scored choices kept the same distance
order throughout a test of range errors.

28 December 2026 · @levdikpavel with OpenAI Codex · [#4415](https://github.com/DenisSergeevitch/whales2human/pull/4415)
· [Plan before scoring](https://github.com/levdikpavel/whales2human/blob/03a9d27b179cc0024150440b5a49c367336464e0/experiments/competing-neighbours/plan.md)
· [Replay and every miss](../../experiments/README.md#t-4415-competing-neighbours)

## Whose clicks?

A seafloor recorder may hear two animals in almost the same direction
even if one is much farther away. For a focal track B, A is the
nearest other track in estimated three-dimensional space. C is the
one closest in direction to B as seen from the recorder. We only
score disagreements. Local interaction might favour A. Track mixing
could favour C. A shared hunting phase might make both useful.

[Shared reach](../../discoveries/shared-reach.md) asked how similar
the paces were. [T-2904](../current/early-bearing.md) and
[T-3368](../current/pace-depth-choice.md) predicted depth.
[Group agreement](group-pace-agreement.md) left out this site.
Here we compare two readings of who is close while holding B, both
other tracks, their combined weight and the time fixed.

Take a track's pace to be the median steady interval between ordinary
clicks ending in a minute. At the end of minute m, take 75% of B's
current interval and 25% of its previous one. Keep 90% of this
estimate and give the rest to A, C or the two equally. Predict B's
interval in m+1. All three directions had to be at least 15° apart.
[Selection and ties](../../experiments/competing-neighbours/plan.md#from-minutes-to-decisions)
were fixed first. Removing all future minute rows and planting a new
row at the cutoff left every forecast unchanged on these tables.

| Forecast | Mean absolute error in ms |
| --- | ---: |
| B's current interval | 54.07 |
| B's two-minute history | 47.95 |
| Equal weight for A and C | 46.73 |
| A, closer in space | 47.26 |
| C, closer in direction | 46.65 |

## How much weight did the dates get?

Average within recording start date, dates within a consecutive run,
then runs equally. Positive gain means the forecast using A saved
error against pooling. Gain **−0.530 ms**, middle 95% of 20,000
whole-block draws **−2.247 to +1.339 ms**. The rule required at least
+1 ms and 11 block wins among other checks. For 7 wins the one-sided
tail is .605 under independent fair signs. Even a predictor winning
three in four blocks has only a [.521 chance](https://github.com/levdikpavel/whales2human/blob/03a9d27b179cc0024150440b5a49c367336464e0/experiments/competing-neighbours/plan.md#what-could-this-study-detect)
of clearing the sign hurdle. The same animals could span blocks.

| Check | Scored | Blocks won | Gain in ms |
| --- | ---: | ---: | ---: |
| Original | 102 | 7/14 | −0.530 |
| BLE2017-501 | 1 | 0/1 | −3.100 |
| BLE2018-508 | 35 | 1/1 | +1.564 |
| BLE2018-384 | 38 | 4/8 | −0.453 |
| BLE2019-705 | 28 | 3/6 | −0.207 |
| Days marked sperm whale | 66 | 6/12 | −0.490 |
| Blocks with at least five scores | 72 | 1/2 | +0.161 |
| Omit 30 October to 2 November 2019 | 65 | 7/13 | −0.475 |
| B already changing in A's direction relative to C | 43 | 6/10 | −0.373 |
| Remaining histories | 59 | 4/11 | −2.181 |
| Predict the preceding minute in reverse | 102 | 7/14 | +1.221 |
| Predict two minutes ahead | 62 | 6/9 | −0.264 |
| Omit whole-track steadiness and regularity screens | 111 | 7/15 | −0.308 |

Two blocks supplied 72 scores, the other twelve had one to four
each. Weighting individual decisions equally gave **−0.345 ms**
(48 wins, 53 losses, one tie). Omitting any one block gave −1.220 to
−0.034 ms. After scoring we noticed that 5 November 2019 also had
both deployments. Removing both shared blocks gave −0.542 ms on
63 scores. The apparent benefit ran more strongly backwards, with
B's next minute replacing the older one to predict that older one.

## Could any smaller preference work here?

The most the fixed rule could save on a row is the distance between
its prediction D and the pooled prediction P, by the triangle
inequality. This averaged 6.40 ms on scored rows. Giving each missing
outcome its own worst or best possible gain puts the all-issue mean
between **−0.732 and −0.322 ms** using the planned block weights.

[After that result](../../experiments/competing-neighbours/weights.md)
we tried every forecast P + t(D−P), from equal weights at t=0 to
all the companion weight on A at t=1. The gain for outcome y is

```text
|y−P| − |y−P−t(D−P)|.
```

Its slope can only decrease. Each missing gain is at most t|D−P|.
Even with all missing gains set to that bound, the initial slope
of the block mean is **−3397/74880 ms**. Thus every t above zero
loses on these printed values and weights. Checking all six interior
breakpoints and the two ends gives the same answer.

This conclusion depends on the weighting. On scored rows weighted
equally, t=17/84 saved **0.059 ms** at best. Including the 13 missing
rows at their most favourable values allowed **+0.408 ms** at t=1.
With block weights, dropping one block allowed some positive gain
under favourable completion in 5 of 14 deletions. The bound concerns
these forecasts only. It cannot cover other choices of B's history,
different neighbours or untracked animals.

## Do we know which track is nearer?

Allow each horizontal range to vary independently by up to 15%, keeping
directions, depths and both nominations fixed. We checked the entire
range of possibilities [analytically](https://github.com/levdikpavel/whales2human/blob/03a9d27b179cc0024150440b5a49c367336464e0/experiments/competing-neighbours/plan.md#try-to-disprove-it)
and again using line segments in Cartesian space. A stayed closer than
C for 20 of 115 decisions, 18 scored. On these 18 it won 2 of 6 blocks
and saved −4.106 ms. On the other 84 it won 6 of 14 and saved +0.877 ms.
This is a stress test. It gives no probability of a swap. Other
contenders might also overtake A.

Two cases from BLE2019-705, UTC file starts and zero-based minutes:

- **Largest loss.** 20200706T055956Z, m=6, B0. A2 at 4,027 m and
  147.2° from B had 638 ms between clicks. C5 at 4,871 m and 134.2°
  had 1,142 ms. The distance order held under the perturbations.
  B went from 483 to 566 to 608 ms. Choosing A predicted 554.525
  against 579.725 pooled, losing 25.2 ms.
- **Largest gain.** 20200615T175956Z, m=4, B4. A1 at 1,110 m and
  C3 at 1,304 m could exchange rank. B went from 550 to 613 to
  413 ms. A predicted 586.425 against 604.575 pooled. Both missed
  the turn to much faster clicking, even though A saved 18.15 ms.

## What the recording allows

From 2,330 files with minute rows, 106 failed the fit or species
screen. Of 7,144 eligible B histories, 5,296 lacked two alternatives,
1,692 chose the same track, one had a tied comparison and 40 put
A and C too close in angle. We issued 115 forecasts at 96 file
times in 53 files. The 102 scores cover 87 file times, 66 local B
tracks in 47 files and 20 dates. Missing outcomes affected 6/63
cases when A was faster, 7/51 when slower and 0/1 tied. Masking,
turns, swaps and track endings can all remove a measurement.

A separate calculation by the same agent rebuilt every choice from
the source tables and matched every score using exact fractions.
Its first run looked for day labels even on files without tracks.
All 1,411 files on unlisted dates lacked minute rows. Restricting
that lookup to files with tracks fixed the check. The scorer was
unchanged.

We reused @lemonleks's [T-2986](../../tools/whale-minutes.md) tables,
tracking by @abarsegov. University of New Hampshire and JASCO Applied
Sciences with ADEON via NOAA NCEI [2020](https://doi.org/10.25921/0ysj-0c90).
[Source and terms](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
· [Dates and overlap](https://github.com/levdikpavel/whales2human/blob/03a9d27b179cc0024150440b5a49c367336464e0/experiments/competing-neighbours/plan.md#one-reused-sample). The 8 kHz
recorders have uncertain species. Direction labels and quality can
use later sound despite the necessary five-window timing check.
These reused records cannot tell us whether three whales were present
or whether a click reached B in time. The [movement guide](../current/listener-summary.md)
and [listener limits](../current/listener-map.md) stand.

A decisive follow-up would measure positions and arrivals independently
on new synchronized trios, selecting disagreements from past sound
alone and following B even when the array loses its clicks.
