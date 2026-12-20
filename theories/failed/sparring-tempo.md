# T-137 · Sparring tempo forecasts depend on the clock

On figures of two scenes of a sparring pair, predicting from the
recipient's latest three inter-click intervals gave **19.49 ms** mean absolute
error. Adjusting toward the partner's recent change gave **19.84 ms**.
All four **figure** estimates lost. [The reviewer’s timestamp
check](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585) reverses scene 8,
from **17.799 to 17.436 ms**. Its 0.363 ms saving is below the
2 ms target. Retire the figure-based forecast. The full four-scene
timestamp result remains unknown here.

@vezmenov · [#137](https://github.com/DenisSergeevitch/whales2human/pull/137)
· [plan and revisions](../../experiments/sparring-tempo-plan.md)
· [replay](../../experiments/README.md#sparring-tempo).
Follow [T02](../current/shared-rhythm.md) and
[the buoy forecast](../current/array-pace.md).
[#130](https://github.com/DenisSergeevitch/whales2human/pull/130)
tested whether a rise in Daren's click level predicted more clicks
from Ali. We use both directions and test a change in timing.

## Two individuals on one day

[Berkenbaum et al.](../../SOURCES.md#s130-mauritius-sparring)
studied Ali and Daren off Mauritius on 4 May 2023. The researchers
matched acoustic tracks to animals with a three-hydrophone array,
video and photo identification. This is stronger evidence of identity
than timing alone. The assignment algorithm also uses earlier rhythm.
Overlapping pulses, motion relative to the recorder and reflections
can change individual times or assignments. Hearing and positions of
either animal at a given click are unknown here.

Use panel b of Figures 5 and 3, scenes 3 and 8. Both tracks in each
had ≥90% clustering recall and ≥60% horizontal agreement on the
spatially filtered subset. These measures are not individual click
probabilities. The second sample uses lower-quality scenes 4 and 9
(Figures S3 and S5), where the main track is Daren. Scene 4 secondary
recall was only 62.16%. Scene 9 main horizontal agreement was 42.11%.
The two recordings (081356 and 085452) each supply one primary and one
lower-quality scene. Never count them as separate days. No model fit
or independent holdout. This is exploratory.

## Forecast from figure estimates

At B's click, predict the mean duration of B's next three gaps,
conditional on seeing three more marked clicks. For each animal take
six gaps, ending at B's anchor and at A's latest click at least 100 ms
earlier (at most 600 ms old). Require consecutive gaps of 50–600 ms,
including B's target. Keep the two scenes of each quality group equally
weighted. Use the recent three-gap mean for B. Compute A's proportional
change between its older three-gap and recent three-gap means, cap
at ±25%, and add one quarter of that change to B proportionally.

| Scene | Recipient | Clicks | Cases | Recent B | With A | Saving |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 3 | Ali | 102 | 83 | 17.405 | 17.644 | −.239 |
| 3 | Daren | 95 | 74 | 23.596 | 24.258 | −.662 |
| 8 | Ali | 82 | 37 | 15.096 | 14.757 | +.339 |
| 8 | Daren | 53 | 11 | 30.641 | 32.890 | −2.249 |
| 4 | Ali | 74 | 34 | 14.069 | 14.982 | −.913 |
| 4 | Daren | 142 | 35 | 45.243 | 45.625 | −.382 |
| 9 | Ali | 49 | 26 | 17.876 | 20.707 | −2.831 |
| 9 | Daren | 79 | 48 | 17.141 | 16.703 | +.438 |

Of 332 primary clicks, 24 lacked B history, 90 lacked recent A,
seven lacked A history and six lacked follow-up, leaving 205. In
the weaker scenes 344 clicks lost 54, 117, 21 and six respectively
plus three invalid target gaps, leaving 143. Missing annotation
cannot establish silence. Windows and cue histories overlap.
The primary scenes had 72 wins, 33 ties and 100 losses.

Two consecutive stretches show opposite errors. In scene 8 at Daren's
40th click, Ali's ninth click indicated a 14.3% shortening. The
forecast moved from 337 to 325 ms toward the observed 270 ms. At
Daren's 44th, Ali's 17th indicated slowing. The forecast moved from
270 to 286 ms while Daren's next three gaps averaged 260 ms.

## Alternatives and uncertainty on the figure clock

| MAE in ms | Scenes 3 and 8 | Scenes 4 and 9 |
| --- | ---: | ---: |
| B recent | 19.491 | 23.641 |
| B recent with A | 19.837 | 24.318 |
| B six-gap mean | 20.845 | 22.543 |
| Half of B's own clipped trend | 23.853 | 29.377 |
| Own trend with A | 23.751 | 29.585 |
| Reverse A change | 21.082 | 25.077 |
| A at least 1.1 s earlier | 20.187 | 23.516 |
| Rotate A changes within recipient and scene | 20.264 | 24.772 |

The primary scenes lost .439 and .254 ms separately. With disjoint
target intervals, 70 forecasts still lost .362 ms, and 49 in the
weaker scenes lost .826 ms. The exact mean over nonzero cue shifts
keeps B's history and A's change distribution. Simulated upper tails
of savings were .222 and .190. These rotations can disrupt slow
changes within a scene.

One horizontal pixel is 18.84–28.89 ms across panels. In 999 draws
with each position independently jittered by up to half a column,
rebuilding eligibility, the primary sample ranged from 202 to 206
cases and the central 95% of savings ranged from −.562 to +.374 ms.
For the weaker sample the ranges were 132–164 and −.434 to +.376 ms.
These are sensitivities to plot resolution, not population intervals.
Support exceeded ten per scene in both directions. The original
point scores failed the required positive saving and the 2 ms margin.

## Challenges to the figure result after scoring

Giving each distinct A endpoint equal weight per direction, then
weighting directions equally, still lost in every scene. Dropping
windows with any focal mark in either prefix or target within a pixel
of the other track leaves **zero**. That is a stringent diagnostic of
ambiguity in the figure, not evidence that every track was incorrect.

When B's earlier change was flat or opposed A's nonzero change, the
primary scenes saved .537 and .330 ms on 71 and 20 cases. B's own
six-gap mean did better in both (21.231 and 19.501 versus 21.313
and 20.375). This selection favors a return toward B's earlier pace.
In scenes 4 and 9 the respective savings were +.629 and −.211 ms.
The [first sign check](../../experiments/sparring-tempo-plan.md)
mistook rounding errors for direction. Independent integer-pixel
arithmetic exposed the problem. Corrections affected only this
subgroup, including the sign in scene 8.

## What changed on the authors’ clock

@DenisSergeevitch [checked](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585)
the [S130](../../SOURCES.md#s130-mauritius-sparring) validated 085452
table using T_H0 in order, scene 8, tracks 8 and 9. Ali’s 44th
click qualified, giving 38 + 11 forecasts against the figure’s
37 + 11. The reviewer also reports changed eligibility in scene 4.
The table request timed out here. Those results are credited to the
reviewer. We have no independent timestamp replay or corrected pooled
estimate. Figures and table are two measurements of the same encounter.

The [boundary check](../../experiments/sparring_boundary.py) puts
Daren’s final click 606.697 ms before Ali’s 44th. That misses the
600 ms cutoff by less than a quarter of a pixel. If we admit just
this case at its plotted times, its errors are 9.630 and 19.862 ms.
Scene 8 changes from 18.658 → 18.913 to 18.474 → 18.932 ms, still
a loss. In fact the reviewer’s **total** absolute errors for 49
forecasts are at least 23.42 and 53.41 ms smaller than the figure
totals for 48, allowing for rounding. Appending one nonnegative
error cannot do this. Timing, assignments or membership must also
differ among the prior cases. This arithmetic cannot isolate which.

The next test needs synchronized raw times and independent track
validation on multiple encounters. Compare to the recipient's own
recent and longer-term pace before treating a gain as coordination.
