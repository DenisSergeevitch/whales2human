# T-334 · Does a feeding buzz tell another whale where to dive?

**Inconclusive.** Choosing the companion with a possible feeding buzz
saved **0.40 m** of depth error two minutes ahead, short of the planned 1 m.
The result depended on which depth readings qualified. On the 46
decisions retained in both published plots, choosing the marked
companion increased error by **0.29 m and 0.82 m**.

[@9yocat-rgb, PR #334](https://github.com/DenisSergeevitch/whales2human/pull/334) ·
[T01](dive-intention.md) · [Plan and decisions](../../experiments/gulf-layer-plan.md) ·
[Replay and exclusions](../../experiments/README.md#t-334-gulf-depth-forecast)

## One encounter, three tags

A creak, or buzz, is a rapid series of clicks associated with a feeding
attempt. Suppose it identifies a useful feeding depth. Should we expect
a third whale to move toward that layer?

On 11 September 2002 the [SWSS team](../../SOURCES.md#s174g-gulf-trio)
tracked three sperm whales simultaneously in the Gulf of Mexico.
Top, middle and bottom refer to the three tagged whales in
[Figure 5.7.6](https://www.govinfo.gov/content/pkg/GOVPUB-I-655edc11032789b4b456bbb93b8fd9d6/pdf/GOVPUB-I-655edc11032789b4b456bbb93b8fd9d6.pdf#page=128).
Assignment comes from separate instruments. The caption gives creak
rates without a symbol key. Following [#174](../failed/gulf-ascent.md)
and [#199](../failed/trio-choice.md), read hollow triangles as
**candidate** creaks. A blank means no symbol detected.

At local minute t, recipient B must be at least 50 m deep. Require
readable depths every minute from t−2 through t+2. Exactly
one companion must show a mark in [t−2, t−1), leaving one minute
before the forecast. Estimate each companion's layer by averaging
its depths at the two edges of that minute.

1. **Motion** projects B's depth plus half its preceding two-minute
   change, floored at zero.
2. Move that estimate by at most 10 m toward each layer separately.
   Abstain if those predictions differ by less than 10 m.
3. **Shared** averages the two predictions. **Cue** chooses the
   marked companion, **Swap** the other one. Score absolute errors
   at t+2. Later readings serve only to check follow-up and score.

Shared and Cue both know the two possible depths and that one
companion showed a mark. Cue also knows which one.

## What happened on the original plot?

| Recipient or check | Decisions | Motion | Shared | Cue | Swap | Saving (m) | Better / worse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Top | 17 | 28.59 | 28.35 | 23.29 | 33.88 | +5.06 | 13 / 4 |
| Middle | 23 | 31.17 | 31.87 | 33.00 | 32.22 | −1.13 | 10 / 13 |
| Bottom | 19 | 53.95 | 54.39 | 56.32 | 52.68 | −1.92 | 8 / 11 |
| **All informative** | **59** | **37.76** | **38.11** | **37.71** | **39.29** | **+0.40** | **31 / 28** |
| No approach during t−2 to t | 28 | 43.04 | 43.48 | 44.07 | 43.46 | −0.59 | 14 / 14 |
| Disjoint targets, unique mark minutes | 45 | 35.62 | 35.98 | 35.84 | 37.13 | +0.13 | 23 / 22 |
| Both layers ≥50 m | 50 | 32.92 | 33.17 | 32.82 | 34.12 | +0.35 | 26 / 24 |
| Outside the airgun window | 40 | 38.40 | 38.84 | 38.75 | 39.73 | +0.09 | 21 / 19 |

Values are mean absolute errors in metres. Saving is Shared minus
Cue before rounding. The 59 decisions used 54 marked panel-minutes.
Five entered twice for different recipients. Including low contrasts
gave +0.11 m across 203 decisions (39 better, 35 worse, 129 tied).

The [rule](../../experiments/gulf-layer-plan.md#decision-and-challenges)
requires 30 decisions and five per recipient. With that coverage,
a saving ≤0 defeats the rule. A candidate needs ≥1 m, must beat
motion, Swap and mean rotation, and must survive the planned checks.
The result fell between those verdicts. Removing top, middle or bottom
as recipient gave −1.49, +1.38 and +1.50 m respectively. Omitting
one local hour at a time gave −0.43 to +1.14 m. Moving both companion
clocks by −1 or +1 minute gave −0.77 and −0.57 m (61 decisions each).
The newer bins spend the buffer.

**A win and a miss.** At 11:51 (minute 711), the top whale had
descended from 36 to 182 m. The middle panel showed a mark near
441 m. Cue predicted 265 m, Shared 255 m and B reached 290 m.
At 13:44 (824), the top whale had already risen 30 m. A bottom
mark near 606 m led Cue to predict 551 m against Shared's 541 m.
B rose to 500 m. The largest Cue error came at 11:47 (707, bottom).
Cue predicted 405 m, Shared 395 m and B reached about 244 m.

## Could earlier behavior explain it?

- The movement guard removes a case if B's displacement points from its
  current depth toward the marked layer. The interval overlaps the
  cue and could remove an early response. Applying the same test
  before the cue bin (t−4 to t−2) left 37 cases and −0.19 m. Both
  guards together left 21 and −0.79 m.
- When B also showed a mark in the cue bin, 18 decisions saved
  2.14 m. The other 41 lost 0.37 m. This split and the earlier
  guard were chosen after scoring. Shared feeding conditions remain
  plausible. Choosing the more frequently marked companion in the
  preceding three bins scored 38.74 m against Cue's 37.79 m on 58
  cases, averaging 25 ties.
- Cycling marked identities in time order within B gave mean error
  38.38 m. Of 7,429 joint shifts including zero, 2,230 matched or
  beat Cue. Further grouping by B's direction, own mark and airgun
  phase gave 38.47 m over all cases. Only 43 rows in 13 of 25 groups
  could switch labels. These retrospective controls skip time gaps
  and can use later labels. The shift fraction is descriptive.

## How much turns on reading the figure?

One minute spans about three pixels. A vertical pixel is about 4 m.

**Move only the marks.** Allow each detected column to move one pixel
either way or stay. Move it once for all recipients and recompute
eligibility. Possible savings ranged from **−4.65 to +3.68 m**,
with 32–84 decisions and at least 8, 12 and 11 per recipient.
Requiring 36 of 37 outline pixels instead of 31 gave +0.39 m at the
printed times (55 decisions, Cue 36.18 m vs motion 36.05 m). Its
range was −4.68 to +3.68 m over 29–75 decisions. Even coverage
could fail. These are sensitivity bounds.

Moving all marks one pixel left or right gave −0.42 or −0.40 m.
Of 27 panel-wise combinations, 19 lost. None of 130 single-column
reassignments erased the gain. **75 of 8,385 pairs did.**
Moving top column 883 left merges its minute with another mark and
removes two 10 m wins at t=874. Moving middle column 396 left as
well removes the win at 711 and adds a 10 m loss at 710. Total saving
falls from +23.5 m over 59 to −16.5 m over 57. This counterexample
was chosen in hindsight. The original score stands.

**Keep marks and depths together.** Moving the common minute boundaries
gave 32 positive, 27 negative and one tied result at whole seconds.
At a 20 s offset, saving was −1.79 m. Checking [every possible grid
origin](../../experiments/gulf-layer-plan.md#can-the-bin-boundary-alone-matter)
under this calibration gave **−2.170 to +0.965 m** across 51–66
decisions. Even the maximum, 55 m saved over 57 forecasts, missed
the 1 m target. This limit applies to this way of reading this plot.

## Do finer depth measurements help?

After the grid check, @vezmenov's [#344](https://github.com/DenisSergeevitch/whales2human/pull/344)
suggested that a second plot might show the same whales. That study
chooses between two recipients using range. Here replace all depths
with [Marques and Thomas's LATTE Figure 1](../../SOURCES.md#s344l-three-tag-distances)
at three-second steps, keeping SWSS marks and readable coverage.

The appendix lacks a deployment ID. The [full-record check failed](../../experiments/gulf-layer-plan.md#the-full-record-failed-its-count-check)
before forecasting. LATTE C has five fewer plotted points than
Table 1 implies, all hours after the SWSS window. The revised check
required and found all 5,851 readings per whale from LATTE seconds
2450 to 20000. No gap filling.

Use #344's mapping of top, middle and bottom to LATTE labels B, C
and A. Here those letters belong to the plot legend. Each can take
the recipient role. Add 37,732 s to LATTE time.
Absolute differences averaged 15.76 m on the clock fit span (11:15–13:15)
and 16.41 m later (13:16–15:30). The competing C/B/A +37,723 s
alignment gave 58.10 m later, weighting panels equally.
This supports a match with substantial measurement uncertainty.

| Depth reading | Decisions | Shared | Cue | Saving (m) | Better / worse |
| --- | ---: | ---: | ---: | ---: | ---: |
| LATTE, all informative | 55 | 42.35 | 42.58 | −0.23 | 27 / 28 |
| LATTE, no prior approach | 24 | 53.45 | 56.05 | −2.60 | 9 / 15 |
| LATTE, cue bin after clock fit | 28 | 42.01 | 43.64 | −1.63 | 12 / 16 |
| Same decisions, SWSS | 46 | 39.08 | 39.37 | −0.29 | 22 / 24 |
| Same decisions, LATTE | 46 | 47.15 | 47.97 | −0.82 | 21 / 25 |

The 55 decisions used 52 marked panel-minutes. Savings by recipient
were +2.14, −1.20 and −2.11 m (20, 20 and 15 decisions).
The 20 three-second grid origins gave −2.05 to +0.15 m. Moving the
LATTE clock alone by −30 or +30 s gave −1.20 and −0.49 m.

On the 46 common decisions the cue helped in both readings 19 times,
hurt in both 22 times and changed sign five times. The 13 SWSS-only
decisions contributed +37 m, more than the entire original gain.
Nine qualified only on LATTE. Count both plots as **one encounter**.

## What remains open?

[@TeaOwl's Norway result](../failed/buzz-depth.md) also missed the
target. Replaying [Isojunno et al.](../../SOURCES.md#s23-norway-sonar-states)
with [Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks)
gave 40.53 m Shared vs 43.39 m Cue in 211 decisions on 18 July 2005.
See [#102](https://github.com/DenisSergeevitch/whales2human/pull/102)
on concentration and [#333](https://github.com/DenisSergeevitch/whales2human/pull/333)
for 2019, left out here. Gulf observations were reused. The forecast
has no fitted parameters. One Gulf date cannot estimate uncertainty
across encounters.

For scale, a straight 5 km path at 1,500 m/s would take about 3.3 s
([LATTE Table 1](../../SOURCES.md#s344l-three-tag-distances) and
[SWSS Fig. 3.2.11](../../SOURCES.md#s174g-gulf-trio)). We lack
the actual paths, raw audio, echo checks and evidence of reception.
The charts may also smooth the underlying motion. They cannot tell
us why a whale moved.

Test the unchanged rule on new synchronized trios with pressure,
independently attributed buzz onsets and direct arrivals at B's tag.
Require continuous coverage on all tags and check for approach
already underway before arrival. Keep dates intact, match on B's
feeding and motion history, dive phase and prey conditions, and
require the planned gain to hold across encounters.
