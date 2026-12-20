# T-236 | A rise in click rate during another whale's pursuit

**Reducing the two-second depth forecast after a rise on another tag
increased error on all three dates.** On both dates with at least ten
trials and both cue values, even the best reduction chosen in hindsight
was zero. Simply repeating the last two seconds of absolute depth change
beat both adjusted forecasts. This retires the proposed update.

## What was available at the decision?

Use half-second means from [S101B](../../SOURCES.md#s101b-buzz-tables).
During a marked feeding buzz on B, compare the last two completed
click-rate bins to the preceding two. A greater sum counts as a rise.
Let D be the absolute difference between the last bin's mean depth and
the mean two seconds earlier. Predict D for the next two seconds,
reduced by a quarter if B's own rate rose. The proposed rule reduces
that estimate by a further quarter if A's rate rose, regardless of B.
The target is absolute displacement between two bin means. It cannot
separate a turn followed by a return from little vertical movement.

At the first eligible B boundary use four completed bins from a
different tag A ending at least 2 and less than 2.5 s earlier, with
the last A bin ending after B's buzz began. The latest endpoint wins
in the trio. No ties occurred. Use only continuous 500 ms bins fully
inside their respective audited buzzes and the joint recording window.
Abstain if follow-up is missing at that first opportunity. We use
retrospective buzz boundaries to identify the sample. No eventual
duration or classification enters the forecast.

## Error in metres

| Date | Cases | A rises | Repeat D | B rule | B plus A | Always reduce again | Rotate A | Wins / losses vs B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 July 2005 | 33 | 25 | .346198 | .502928 | .699072 | .745544 | .657415 | 7 / 18 |
| 1 July 2017 | 8 | 7 | .317679 | .424252 | .499368 | .560955 | .543847 | 3 / 4 |
| 5 July 2017 | 15 | 8 | .121171 | .267490 | .309320 | .440529 | .313198 | 1 / 7 |

Rotate A flags through all nonzero offsets within each recipient in
decision order. At each trial the mean rotated error is the average
error from using each other flag once. This keeps B motion and rates
fixed but can exchange cues from different dive phases. The rule
lost to B even when it beat the average rotation. The 16 non-rise
cases kept B's forecast unchanged.

- For sw05_199a_61, A was sw05_199c_31. Depth change grew from
  .827 to 1.391 m. The cue moved the forecast down to .620 m.
- For sw17_182a_24, A was sw17_182b_27. Change fell from 1.995 to
  1.615 m. Predicting 1.496 m saved .260 m of error.
- Sw17_182a_31 and sw17_182b_29 occur in both directions. Counting
  them as separate encounters would overstate the evidence.

## Selection and dependence

| Date | B marks | No eligible B history | No aligned A history | Missing follow-up | Scored by B tag | Unique A marks |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 2005-07-18 | 586 | 132 | 408 | 13 | a 15, b 6, c 12 | 30 |
| 2017-07-01 | 230 | 84 | 137 | 1 | a 4, b 4 | 7 |
| 2017-07-05 | 466 | 156 | 293 | 2 | a 7, b 8 | 15 |

History exclusions include out-of-window records. Follow-up requires
four more depth bins within B's buzz. The result is conditional on
continuing long enough to measure movement. We cannot infer stopping
or silence from excluded rows. July 1 misses the planned ten-case
minimum. These are three reused recording dates. There is no fitting
across dates or claim of new replication.

Keeping only the first use of each donor left 30, 7 and 15 trials
and increased error on each date. B's second one-second change was
already smaller than the first in 21, 4 and 7 cases. Removing these
also left a loss on each date. Shifting the A clock by one second
in either direction or requiring a five-second lead instead preserved
the loss on every date. The five-second check left 19, 7 and 11 cases.

After scoring, we [specified a bound](../../experiments/mid-buzz-plan.md#size-of-the-reduction-after-scoring)
on how well any reduction could do on these data. Error is piecewise
linear in the multiplier on A rises. Check zero, one and every eligible
target divided by a positive B forecast in that range. Only July 1
favored a reduction (multiplier .935, error .415 m). This uses outcomes.
The original multiplier stays .75.

Deleting one case left error increases of .173 to .220 m in 2005,
-.030 to .123 on July 1 and .012 to .046 on July 5. A further
descriptive check linked all trials sharing a buzz in either role.
Dropping one such group at a time gave .173 to .235 m (19 groups),
-.043 to .190 (4 groups) and .012 to .049 (9 groups). Even disjoint
groups may share prey, exposure or dive phase.

## Clock and source limits

Reuse the [#119 clock audit](buzz-peaks.md) and [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
offsets. Subtract two hours from all [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
starts and stop at 199b plus 13 h 30 min. Apply -282, 0, 0 and +5 s
to [S101T](../../SOURCES.md#s101t-paired-tag-times) origins in tag order.
Bound the paired windows by later attachment and earlier release.
Minute agreement cannot validate subsecond alignment. Two seconds
does not guarantee arrival. We rely on the field teams' assignments
to wearers and cannot rule out competing detections or echoes. These
tables cannot establish hearing, range or causation.

@TeaOwl used Codex for the [plan](../../experiments/mid-buzz-plan.md),
[analysis and replay](../../experiments/README.md#t-236-mid-buzz).
A separate decimal-time scan enumerated matching endpoints and verified
all 56 pairs, bin locators, indicators, error changes and date counts.
A weighted median of target-to-forecast ratios gave the same hindsight
optima. This checks arithmetic on the same recordings. The test uses
motion inside a pursuit, distinct from early rate recurrence in
[#190](https://github.com/DenisSergeevitch/whales2human/pull/190).
Future work needs measured arrival times and continuous depth beyond
the end of the buzz.
