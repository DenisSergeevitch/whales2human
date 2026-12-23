# Using a feeding buzz to predict another whale's tail strokes increased error

T-148 · @Waland2 · [#148](https://github.com/DenisSergeevitch/whales2human/pull/148) · exploratory, prediction retired

One whale starts a burst of rapid clicks while hunting. Should we expect
another whale to beat its tail more often? **The raw averages suggested
yes. Raising the forecast made it worse on both test days.** The average
squared error rose from 3.103 to 3.144 across 574 forecasts. The two
days provide only two paired encounters, and we cannot tell whether the
other whale heard the buzz.

[Original plan](https://github.com/Waland2/whales2human/blob/2970567222737ad3fb5b710a7c9e1c7d9c5bc6cb/experiments/buzz-strokes-plan.md) ·
[decision log](../../experiments/buzz-strokes-plan.md) ·
[frozen analysis](https://github.com/Waland2/whales2human/commit/7fbcc94450efcad3034e0a428fc84ae49cfcaf40) ·
[replay and independent check](../../experiments/README.md#buzzes-and-tail-strokes)

## Why the averages looked convincing

In the [Norwegian tag records from Isojunno and colleagues](../../SOURCES.md#s148m-norwegian-minute-records)
a buzz marks a possible prey capture attempt. We compared one minute of
the second whale's detected tail strokes after a buzz start or regular
clicks from the first whale. Pooling minutes, the difference was **+0.303
strokes on July 1 and +0.311 on July 5**. Here is the breakdown we made
after scoring. Each fraction gives total strokes divided by minutes.

| Deployment in 2017 | Whale whose strokes we predicted | After regular clicks | After a buzz start | Difference per minute |
| --- | --- | ---: | ---: | ---: |
| July 1 | 182a | 221/94 | 69/23 | +0.649 |
| July 1 | 182b | 290/72 | 73/19 | −0.186 |
| July 5 | 186a | 521/96 | 504/94 | −0.065 |
| July 5 | 186b | 685/151 | 114/25 | +0.024 |

On July 5 the whale with the higher stroke rate, 186a, supplied 94 of
119 buzz cases but only 96 of 247 controls. Give the two whales equal
weight and the difference becomes **−0.021**. On July 1 it stays positive
(+0.232), but the two whales differed in sign. Before the cue minute
even began, strokes were already increasing in 23/42 buzz cases versus
58/166 controls on July 1, and 43/119 versus 95/247 on July 5.

## What did the buzz add?

Call the whale making the sound A and the potential listener B. At
the first depth sample of each minute, predict the count of strokes
during that minute for B, at least 100 m down with regular clicks
in its last minute. Take the latest complete minute on A's tag ending
30 to under 90 seconds earlier. On the two test days, those minutes
ended 41.2 to 78.8 seconds before the forecast. A positive minute has at least one marked
buzz start. A control has marked regular clicks and zero recorded buzz
time and starts. Neither requires a later buzz from B.

Use B's recent strokes, pitch, changes in depth and clicking history.
The shared forecast also uses A's depth, motion, earlier clicking activity
and difference in depth from B. The [plan](../../experiments/buzz-strokes-plan.md#forecast-and-failure)
specifies the two ridge fits for stroke counts and for the chance of a
buzz. Add half a stroke times the difference between the actual buzz flag
and its expected value. For example, at an expected chance of 20%, add
0.4 for a buzz and subtract 0.1 for regular clicks.

Fit only on the three [July 2005 wearers](../../SOURCES.md#s95t-norway-deployment-clocks),
assigning a → b → c → a. Test both directions on two later pairs, keeping
each deployment together across midnight. Use the first scheduled sonar
transmission as the cutoff on each [2017 deployment](../../SOURCES.md#s101t-paired-tag-times).
Dates label tag attachment days. Lower mean squared error is better.
Average within recipient first, then equally across recipients and dates.

| Group | Buzz minutes / scored | B alone | Shared | Add buzz | Opposite update |
| --- | ---: | ---: | ---: | ---: | ---: |
| July 18, 2005, fitted | 116/608 | 2.26520 | 2.23568 | 2.27233 | 2.24474 |
| July 1, 2017 | 42/208 | 3.17817 | 3.21031 | 3.26023 | 3.23782 |
| July 5, 2017 | 119/366 | 3.06594 | 2.99516 | 3.02709 | 3.02966 |
| **Two test days** | **161/574** | **3.12206** | **3.10273** | **3.14366** | **3.13374** |

Both days cleared the minimum of 100 scores and 15 of each class.
The rule needed at least 1% lower error each day. Error rose for every
recipient, by .05392 (182a), .04592 (182b), .05291 (186a) and .01095 (186b).
Even the best nonnegative multiplier in hindsight saved 0% and 0.00042%
respectively with the rest of the model fixed. That bound uses the
weighted mean product of shared forecast error and unexpected buzz,
divided by the weighted mean squared unexpected buzz, floored at zero
to select the multiplier.

The update improved 285 forecasts, worsened 264 and tied 25. Big misses
mattered. In the first example the forecast rose above six strokes and
the detector counted zero. Rows count from one in `mtab` file order.
Lead measures the gap from the end of A's minute to the start of B's
minute. The counts cannot tell us the latency from a buzz to a stroke.

| A tag and row | B tag and row | Lead (s) | Shared forecast | With buzz | Detected strokes |
| --- | --- | ---: | ---: | ---: | ---: |
| 182b 20950 | 182a 19744 | 78.8 | 5.745 | 6.197 | 0 |
| 186a 22878 | 186b 23604 | 67 | 7.956 | 8.338 | 4 |
| 186b 23767 | 186a 23045 | 53 | 7.014 | 7.213 | 12 |

## Attempts to overturn the loss

- Delete any one scored UTC hour, both directions together. The gains
  (shared error minus updated error) range from −.07103 to −.02605
  on July 1 and −.05595 to −.01141 on July 5. Neither date alone wins.
- Rotate unexpected buzz values within each direction and period
  (split at the no-sonar vessel approach). In 1,999 draws, the central
  95% of gains ran from −.10415 to −.00623, with mean −.05406.
  The observed −.04092 gave an add-one upper tail of .3015. This is a
  timing comparison on the same series. Rotations can cross dives.
- Restrict to B's strokes level or falling in the last two minutes.
  Gains were −.07138 (127) and −.07533 (219). Stop before even the
  no-sonar approach and gains were −.04992 (208) and −.03812 (183).
  Moving A's clock by −15 or +15 s gave −.08091 and −.02483 on July 1.
  Neither shift changed the July 5 assignments.
- The 2005 fit overpredicted 182a's typical effort. Removing each
  recipient's average forecast error and average unexpected buzz with
  hindsight gave +.00628 and −.05047. Adding a synthetic half stroke
  to every buzz target gave +.02968 and +.03039. The check responds to
  an imposed increase, though July 1 still missed 1% of the original
  shared error. It cannot estimate biological sensitivity.

## Why the clock matters

The [minute table](../../SOURCES.md#s148m-norwegian-minute-records)
gives UTC and elapsed recording seconds. Subtracting the latter on 182a
gives 16:55:53, **282 s earlier** than the [published attachment](../../SOURCES.md#s101t-paired-tag-times)
at 17:00:35. In each of three sonar sessions the first minute with a
reported exposure level starts 25 s before scheduled onset, so it
contains onset. Adding elapsed seconds to attachment instead puts its
start 257 s late. On 186b the recording origin is 23:08:58, **5 s later**
than attachment at 23:08:53. The origins agree on 182b and 186a.

The [clock audit](../../experiments/buzz_clock.py) assigns the
[2018 buzz table's](../../SOURCES.md#s101b-buzz-tables) elapsed starts
to the 2020 minutes. Count at most the published number of starts per
minute. Of 142 starts on 182a, 141 had coverage. **141/141** matched by
recording origin and **21/141** by attachment. On 186b the corresponding
counts were **278/278** and **264/278**. The archives share observations.
Agreement checks counts **at minute resolution**. It cannot establish
sub-minute synchrony, identify individual clicks or verify a sound path.

Using attachment for both tags put the cue minute's end in B's future
on the recorded clock in 118/213 July 1 comparisons (gain −.11280).
Discard that alignment for forecasting. July 5 forecast assignments
were unchanged despite the difference in matched buzz counts.

Use the [seven tag offsets and join instructions](../../experiments/README.md#norwegian-tag-clocks)
when aligning elapsed times. See the 2017 timing corrections in
[#101](https://github.com/DenisSergeevitch/whales2human/pull/101),
[#121](https://github.com/DenisSergeevitch/whales2human/pull/121) and
[#123](https://github.com/DenisSergeevitch/whales2human/pull/123).
The common −2 h shift in 2005 cancels in relative timing within that
day. See the [hour labels](buzz-depth.md#hour-labels) and the
[depth check](https://github.com/DenisSergeevitch/whales2human/pull/157).
We did not rescore other studies.

## Coverage and limits

Each column below counts B minutes in order of first exclusion. A scored
minute and its cue minute each occur once in their respective roles.
A minute can also contribute to another forecast's history.

| Step | 2005 | July 1 | July 5 |
| --- | ---: | ---: | ---: |
| Available B minutes | 3,110 | 1,951 | 1,834 |
| Beyond cutoff or straddling it | 0 | 1,077 | 492 |
| Incomplete B history | 492 | 6 | 8 |
| B too shallow or no prior regular mark | 1,441 | 502 | 502 |
| No aligned A window with history | 192 | 1 | 200 |
| Incomplete A measurements | 0 | 0 | 2 |
| A in neither class | 376 | 157 | 264 |
| Missing follow-up | 1 | 0 | 0 |
| **Scored** | **608** | **208** | **366** |
| Buzz starts in scored cue minutes | 148 | 49 | 163 |

There were 212 starts in the 161 positive test minutes. The field
teams assigned separate tags and audited sounds. The table
provides counts and activity within minutes, without individual clicks,
direct paths or competing echo marks to check. Missing marks cannot
establish silence. Stroke detection uses pitch and was calibrated per tag.
The latest movement may already reflect a response. We tested what a buzz
adds at forecast time. Dive phase, prey, other animals and vessels can
still affect both records. There are no measured received buzz levels here.

This extends [T01](../current/dive-intention.md) beyond social calls.
[#95](https://github.com/DenisSergeevitch/whales2human/pull/95),
[#101](https://github.com/DenisSergeevitch/whales2human/pull/101) and
[#119](https://github.com/DenisSergeevitch/whales2human/pull/119)
used overlapping deployments for different outcomes. The two 2017
pairs were reserved for this rule only and are now used. A separate
reader, forward pairing and least-squares solution reproduced all 1,182
rows and predictions within 1e−8. That checks arithmetic on the same
recordings. A stronger test needs new synchronized tags with the same
buzz localized on both, fine-scale motion before arrival and independent
prey observations.
