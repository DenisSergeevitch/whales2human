# T-662 · When does compass scoring change the better forecast?

At [S19A](../../SOURCES.md#s19a-retagged-deployment) line 3439 the
recorder pointed almost vertically. In ten seconds its compass heading
changed **154.46°**, yet its forward direction changed **8.48°**.
The same forecast won under both scores. On a different date a
smaller angular discrepancy reversed the winner.

**Our predicted frequency of switches failed on development.** Of 159
contests, 19 reversed when we changed only the scoring target. Only
four of the 19 began steeply. On five later dates, 24 of 73 reversed
and 22 began steeply. Displacing the measurements 30 seconds earlier
or later gave more switches on average. The sensitivity depends on the
recordings and does not establish a response to the call.

[Plan](../../experiments/heading-audit-plan.md) · [Replay](../../experiments/README.md#heading-audit)
· [#662](https://github.com/DenisSergeevitch/whales2human/pull/662)
· @weals-theater with OpenAI Codex

## One forecast pair, two scores

[The original study](recipient-turn.md) already used the angle between
forward axes. This stress test borrows its models and half-second split,
uses a different selection and changes how we score the **same pair**
of predictions. It does not revise that study. Earlier work on
[turn paths](https://github.com/DenisSergeevitch/whales2human/pull/453)
asked how much rotation accumulated along the way. Here we ask where
the forward direction ends. Reversing the sign of pitch everywhere
reflects all forward vectors together and preserves both angles.

On the potential listener's recorder at another local role's fifth
click, predict net angular change over ten seconds. Compare recent
movement and activity alone with the same history plus a flag for
at least half a second from the first to fifth click. Fit on other
development dates only. A prediction wins if its absolute error is
strictly smaller. Ties stay in the denominator.

Use [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture).
Average forward unit vectors over each trailing second and normalize.
For the first score take the angle between two such directions in 3D.
For the second project those same directions onto the horizontal plane
and use the shorter angle around the compass. Heading becomes unstable
as the projection shrinks. Neither angle measures travel, rotation
about the body axis, or the direction toward a caller.

The rule required at least 10% switches and at least half of them
at initial absolute pitch ≥60°, equally weighting dates and surviving
any development date omission. We divide mean steep-switch frequency
by mean switch frequency. We also required both on later data.
All dates are reused. One recorder per date.

## Counts and savings by date

Savings are mean absolute error of history minus error with the flag,
in degrees. Positive favors the flag. “Wide” counts heading changes
≥45° with axis change ≤15°. Every wide case started steeply.

| Date | Tag | Slow / total | Steep | Wide | Switches (steep) | Axis saving | Compass saving |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 | 114b | 6/6 | 6 | 1 | 0 (0) | −2.971 | −3.372 |
| 2014-04-29 | 119b | 13/13 | 0 | 0 | 0 (0) | +0.330 | +0.545 |
| 2015-03-19 | 078a | 22/26 | 0 | 0 | 4 (0) | +0.015 | +0.158 |
| 2015-03-26 | 085a | 36/45 | 2 | 1 | 6 (0) | +0.285 | +0.322 |
| 2015-03-31 | 090b | 45/69 | 12 | 0 | 9 (4) | +0.007 | +0.508 |
| **Development** | | **122/159** | **20** | **2** | **19 (4)** | **−0.467** | **−0.368** |
| 2015-04-01 | 091a | 7/23 | 18 | 5 | 13 (11) | −0.529 | +0.370 |
| 2015-04-07 | 097a | 0/9 | 9 | 1 | 3 (3) | −0.390 | +1.223 |
| 2015-04-10 | 100b | 19/28 | 9 | 3 | 4 (4) | −0.113 | +0.233 |
| 2016-05-12 | 133a | 5/6 | 5 | 1 | 1 (1) | −2.335 | −3.160 |
| 2016-05-13 | 134a | 1/7 | 6 | 2 | 3 (3) | −1.473 | +0.156 |
| **Later** | | **32/73** | **47** | **12** | **24 (22)** | **−0.968** | **−0.236** |

Development had 8.35% switches by date, below 10% despite a pooled
11.95%. The steep share by date was 13.88%. Omitting one scored
date gave 6.59–10.44% and 0–21.98% respectively. Later these rates
were 32.73% and 94.69% (omissions 26.79–37.34% and 92.80–100%).
There were no ties under either fixed score. On four later dates the
flag went from losing to winning on average. The six cases on 133a
kept the overall date mean negative. No development date changed winner.

## What explains the discrepancy?

- **A different answer or a different fit?** When we also retrained
  the models on compass turns and used compass turn histories, 34/159
  and 14/73 strict winners differed from the original axis contest.
  There were 10 and one refitted ties respectively. Two dates in each
  set changed mean winner. Refit error rose from 13.560° to 14.273°
  on development and from 20.847° to 21.097° later when adding the flag.
- **A special time?** Keeping the same starts and counts but shifting
  all sensor windows and refitting gave 14.44% switches 30 s earlier
  and 29.37% later on development. The corresponding later-set rates
  were 48.06% and 43.38%. The windows are nearby controls and may
  contain other calls. They are not prospective forecasts.
- **More steep examples?** In the [post-score audit](../../experiments/heading-audit-checks.md)
  steep starts rose from 20/159 to 47/73. Applying development rates
  (4/20 steep and 15/139 otherwise) to the later mix predicts 16.72%
  switches, over five points short of the observed pooled 32.88%.
  Reversing the calculation with 22/47 and 2/26 predicts 12.61% on
  development. All starts on 114b and 097a were steep, none on
  119b or 078a. Even within a broad pitch stratum, activity, tempo
  mix and individual animals can differ.
- **A close call?** For fixed distinct predictions a switch requires
  the targets to straddle the predictions' midpoint. At least 1°
  between predictions and 1° from each target to the midpoint leaves
  6 and 16 switches. Before this guard, 15 and 22 switches favor
  the flag under compass scoring, four and two favor history.
  Only 0/2 and 8/12 wide cases switched.

S19A line 3439 had predictions 6.89° and 0.32°. Both targets exceeded
their midpoint, so history won twice. On line 2659, predictions were
10.24° and 11.46°. The axis turned 8.68°, closer to history. Heading
changed 67.87°, closer to the larger prediction. This switch survives
the margin check.

The marks from Assayag et al. do not independently identify the caller
or prove a direct arrival. The recorder can move, neighboring windows
can share history and individuals recur across dates. Keep the 3D
target explicit. Test any new response claim on independently located
pairs, balancing initial pitch and tempo within encounters and
measuring travel separately.
