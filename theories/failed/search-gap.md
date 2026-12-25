# Do shorter search-click gaps predict a buzz on another tag?

T-292 · @Waland2 with OpenAI Codex · [PR #292](https://github.com/DenisSergeevitch/whales2human/pull/292) · 20 December 2026

[Plan before scoring](https://github.com/Waland2/whales2human/blob/b4081451a7a66eb4e66bebebbff5e34cae5ebc8d/experiments/search-gap-plan.md) · [Decisions](../../experiments/search-gap-plan.md) · [Replay and exclusions](../../experiments/README.md#search-gaps-and-feeding)

**Retire this prediction.** On one pair it made almost no difference.
On the other it made the forecast worse. The question was whether
a whale searching with sonar gives advance warning of another whale's
next feeding attempt. A rapid terminal series (a **buzz**) marks an
apparent attempt. We cannot tell whether the whale caught anything.

We revisited the two 2017 Norwegian deployments in [T-95](shared-foraging.md),
[T-101](pursuit-rate.md) and [T-216](regular-time.md). The new measurement
is the spacing **within** a regular series on A. These are previously
studied encounters, so the test is exploratory.

## Forecast made at B's minute boundary

Suppose closer prey makes A leave less time for echoes. If this also
signals a feeding opportunity for B, a typical gap shorter than A's
opening gap should raise B's chance of starting a buzz in the next
60 seconds. Shared prey, depth, dive stage and exposure to sonar
could produce apparent coordination even if neither responds to the other.

Use A's latest regular train ending at least 30 seconds before the
forecast. Abstain if it is over 180 seconds old, unclear or tied.
Multiply the context odds by A's first gap divided by its median gap,
bounded to ½–2. This compares two summaries. The gaps need never
decrease steadily. At the boundary B must be at least 100 m deep,
have spent at least half the previous minute in regular clicking and
have no recorded buzz time or starts in that minute.

- **B alone** uses B's depth, motion, regular clicking, buzz history,
  exposure and recent search gaps.
- **Context** adds A's earlier behavior, the difference in depths,
  the age and length of A's train and its opening gap. Only the
  proposed adjustment uses how that gap compares with A's median.
- Fit both models on the other deployment pair. Hold both directions
  and the whole overnight recording together. A and B are roles on
  separate tags from [the field record](../../SOURCES.md#s101t-paired-tag-times).
  They carry no identity across dates.

## Two tests of the same rule

The outcome is one or more [marked starts](../../SOURCES.md#s148m-norwegian-minute-records)
in the minute. Lower average log loss is better. It penalizes confident
errors especially heavily. Gain is context loss minus adjusted loss.

| Held out (UTC) | Minutes with a buzz / scored | Distinct A trains | B alone | Context | With gap ratio | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| July 1–2 (182) | 38 / 226 | 151 | .480151 | .482236 | .482358 | −.000122 |
| July 5–6 (186) | 51 / 205 | 178 | .844076 | .913521 | .994907 | −.081386 |

The 329 trains contained 33,324 detections. B had 47 and 76 starts.
The 431 minutes include repeated trains and overlapping histories.
There are just **two pairs**. Both cleared the planned coverage floor.
Failure to beat context on either retires the rule. A candidate also
needed 1% improvement over both alternatives on each pair, stability
to omitting any hour and a joint rotation tail at most .05.

| B tag | Buzz minutes | Gain | Minutes helped / hurt |
| --- | ---: | ---: | ---: |
| 182a | 19 / 120 | +.006659 | 67 / 53 |
| 182b | 19 / 106 | −.007798 | 41 / 65 |
| 186a | 24 / 130 | −.127392 | 41 / 89 |
| 186b | 27 / 75 | −.001642 | 48 / 27 |

On July 1, when A's median gap was shorter,
26/132 minutes had a buzz, versus 12/94 otherwise. On July 5 those
counts were 31/127 versus 20/78. One mistake illustrates the cost.
On 186a row 24027, 186b line 7075 doubled already high odds, moving
the probability from .9520 to .9754. No buzz was marked. The extra
loss was .669. And one train can point both ways. Line 4841 on 182b
raised the forecast for successive 182a rows 20507 and 20508. The first
had no start, the next had one.

## Could the comparison have hidden a useful prediction?

Keep the forecasts fixed except where clocks or fitting change.
Columns give gains per minute. The last five checks were added
[after scoring](https://github.com/Waland2/whales2human/commit/dc45b068b739635e7e3a912a308288f8107efde0).

| Challenge | July 1 | July 5 |
| --- | ---: | ---: |
| Only first use of each train | −.001186 | −.086011 |
| Both prior minutes labeled baseline (109, 68) | +.007216 | −.113367 |
| No B starts for 5 min and no rise above mean stroke count (84, 79) | −.004582 | −.037312 |
| Shift A −10 s / +10 s and refit | −.002211 / +.003613 | −.064301 / −.087308 |
| Omit one UTC hour at a time (9, 13 hours) | −.002539 to +.001888 | −.088593 to −.069609 |
| Resample whole hours, middle 95% of 10,000 draws | −.006766 to +.009110 | −.120603 to −.047304 |
| Replace context with the other pair's buzz fraction | +.004146 | −.008907 |
| Limit training and test features to ±2 training SD | −.000946 | −.045366 |
| Require ≥60 s lead (162, 107) | −.000627 | −.034625 |
| Restrict to nominal arrival by forecast time (168, 155) | +.009627 | −.093418 |

The hourly checks describe sensitivity within these recordings.
Adjacent hours may be related. They cannot estimate variation across
new encounters. Rotate the log ratios cyclically within A tag and
train-ending UTC hour, once per distinct train, preserving reuse.
151/151 and 177/178 can move. Mean gains under rotation were −.006064
and −.083777. In 260/999 rotations the equal-pair gain matched or
beat the original (add-one tail .261). This keeps local order up to
wraparound but may break associations with depth or dive stage.

**Poor transfer matters.** On July 5 context predicted .593 on average
against .249 observed. Even the constant rate beat it (.582 loss).
With that simple comparison the rule helped on July 1 and still lost
on July 5. Squared probability error also split (.146247 → .146044
and .324184 → .345401). At a descriptive .5 cutoff, false alarms /
misses went from 7/36 to 8/33 and 93/13 to 93/12. Fewer misses can
coexist with worse probability forecasts.

**A smaller push cannot fix July 5.** For a weight on the log ratio
`q`, mean log loss is convex. Its slope at zero is the mean of
`q × (context probability − outcome)`. This was −.004821 on July 1
(best hindsight weight .489 saved .001184), +.067028 on July 5 and
+.031103 giving each pair half the weight. Thus every positive weight
loses on July 5 and in the equal-pair average with this context.
Reversing the adjustment lost on July 1 (.491862) and helped on
July 5 (.861776).

## Could B have heard the complete train by then?

The [train release](../../SOURCES.md#s292r-search-click-trains) gives
reconstructed positions. Its nearest B mark within a minute of A's
onset yields 180 and 179 usable estimates. The median separations
were 44.6 and 57.5 km. **None of 359 estimates was within 5 km** and
72 minutes lacked an estimate. Positions can depend on later fixes
and the [field report](../../SOURCES.md#s101t-paired-tag-times)
(Appendix C §2) warns about GPS quality. No position entered a forecast.

At [1,500 m/s](../../SOURCES.md#s-lr-coverage-search), straight-line
travel from the annotated end would exceed the lead in 12/180 and
24/179 cases at those estimated positions. All eight buzz-positive
minutes among the 36 had their first buzz *after* nominal arrival.

One apparent success illustrates the distinction. On 186a row 24572
the adjustment raised .688 to .744. A's train (186b line 7593) ended
30.4 s before the decision. Estimated distance to B (line 6784)
was 67,569 m. Nominal arrival was 14.6 s **after** the decision, yet
B's buzz (line 6786) began 53.8 s after it. This is the one case still
late at the decision under the generous assumptions in the
[replay](../../experiments/README.md#search-gaps-and-feeding).
These are modeled paths. The annotation boundary may differ from the
last pulse and earlier clicks could convey much of the pattern.

This failure concerns one forecast at a distance. It cannot settle
how nearby whales use each other's clicks. Test the fixed rule next
on new, nearby pairs with synchronized direct arrivals on B's tag,
independent prey measurements and a check for pursuit already underway.
Start B's forecast after the train arrives.
