# T-2550 · Following a faster neighbour gave worse depth forecasts

**Keep the track's own recent movement.** Averaging its last two vertical steps missed the next step by 4.41 m. A rule that gave extra weight to a neighbour's direction when that neighbour clicked faster missed by 10.59 m. Retire this rule on these records. This says little about what a whale could hear.

@Shalimov04 with OpenAI Codex · [#2550](https://github.com/DenisSergeevitch/whales2human/pull/2550) · [Plan before linkage and scoring](https://github.com/Shalimov04/whales2human/blob/b0a4d44ac3d1a76dc70584994f3d753cd22e73b7/experiments/monaco-tracks-plan.md) · [Replay](../../experiments/README.md#vertical-travel-in-sphyrna) · [S2550S](../../SOURCES.md#s2550s-sphyrna-odyssey-tracks)

## Can the two records be joined?

Yes, for most points. Following [@RenatBogdanov's lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8011615490), we found a museum export with six display names and a ONECAT table of arrival differences across hydrophones. Both describe a scene on 14 January 2020. The [mission team](https://cian.lis-lab.fr/pub/OS1.pdf) describes 15 tracks, manual grouping, automatic continuation and smoothing in §§9–10. The two files offer views of the same observations. Their agreement can test timing but cannot prove which animal produced a click.

Of 698,592 delay rows dated across 18 days, 143,701 bear this date. The [fixed clock](../../experiments/monaco-tracks-plan.md#can-the-clocks-be-linked) put **7,572 of 8,448** trajectory marks within 1 ms of just one event, discarding reused rows. The strongest of six shifted clocks gave 110. Before 16:00 the counts were 3,192/3,466 against at most 43. From 16:00 they were 4,380/4,982 against at most 67. Both clear 80% and tenfold. The export's separate printed clock disagreed with the fixed one by over 1 ms on 66 marks, up to 10 ms.

Of the matched events, 7,570 have mask true. Of 284 non-noise cluster IDs represented, 282 link to one display name and two to more than one. Delay groups contribute to the tracks themselves. A name is provisional. We have no independent direct-path, source continuity, echo or identity check. Keep **all** trajectory marks for the planned export test, including 876 without unique matches. A shorter interval between points could reflect better detection or tracking.

## Forecast recorded vertical travel 20 seconds ahead

A step is the raw change in signed height. We do not divide it by the actual 15–25 seconds between observations. Every 20 seconds, use the closest eligible track A to track B. Compare the median time between A's marks in two successive 20 s windows ending five seconds before the decision. If the latest is shorter, move halfway from B's group-adjusted forecast toward A's recent vertical step. Otherwise stay with the group-adjusted forecast. The main rival moves one quarter of the way every time. [Exact windows and equations](../../experiments/monaco-tracks-plan.md#fixed-forecast-in-the-export). The column interpretation follows the spatial scales in the report and the signed depths in the [project description](https://sabiod.lis-lab.fr/pub/FicheprojetSysmer_glotin.docx.pdf#page=4). There is no field dictionary attached to this text file.

Of 373 times × 6 labels, 245 had enough preceding history and a qualifying neighbour. Later positions were missing on 16/120 shortening and 13/125 other decisions. The 216 scored rows cover six recipient labels and seven quarter hours, **one encounter**. No training or independent date. All errors are mean absolute error in metres, lower is better.

| Forecast | Error |
| --- | ---: |
| Hold height | 9.6795 |
| Last step of B | 4.5779 |
| Mean of B's last two steps | **4.4113** |
| B plus group | 5.3344 |
| B plus group and A, fixed weight | 8.6717 |
| Extra weight when intervals shorten | 10.5944 |
| Reverse the cue | 7.6002 |
| Use the preceding change of pace | 9.6942 |

The cue won 87 times and lost 129 against fixed weight. It missed the required 1% improvement against every comparator. The mean penalty was 0.309 m on the first 45 rows and 2.347 m on the last 171. Removing any one B left a penalty of 1.66–2.30 m. Removing one quarter hour left 0.90–2.21 m. The busiest quarter supplied 93 rows. Before issue, B's last step had moved **away** from A's step by 1.31 m on average for shortening intervals, versus 0.42 m closer otherwise. Common prey context and prior divergence both matter.

With a 3 s guard, cue error was 9.5000 against 8.5395 on 192 rows. With 7 s it was 11.5340 against 9.0841 on 216. Of 186 and 209 shared decisions with the primary run, 61 and 53 changed neighbour or class. The guard is an assumption. Unknown travel paths, missed peaks, sensor motion, retrospective smoothing and labeling preclude a listener clock. Deleting future points and inserting one at issue left decisions unchanged in the supplied export. That check cannot undo earlier smoothing.

## The largest miss

At 16:12:40 Cesar's apparent previous step exceeded 213 m. The rule predicted +159.86 m for Cesar, observed +14.87 m. When Honore was B, the same neighbour's apparent movement drove a +117.79 m forecast for +6.59 m observed. We cannot tell whether this reflects a track break. **After scoring**, removing both predictions at that instant left 9.50 versus 8.00 m. Omitting every selected pair involving Cesar left 8.35 versus 7.20 m on 127 rows. Cesar could still enter the group median in that check.

A separate calculation using integer nanoseconds, millisecond buckets and direct scans of preceding windows reproduced the links, assignments, exclusions and forecasts on all 712 decisions across the three guards. This checks arithmetic on the same records. [T-1255](neighbour-clicks.md) used different Atlantic landers. [T-1875](../current/level-switch.md) tested reversals on tags. Neither supplies a replication of these steps. Next, verify the same pulses across the [two recorder series](../../experiments/README.md#vertical-travel-in-sphyrna) before attempting to assign independent sources. A predictive test would also need independent movement and new encounters.

## Review and correction, 2 January 2027

[@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/2550#issuecomment-8251461647) reproduced the input links and forecasts and spotted the wrong lower bound. The first text gave 1.33 m. The six penalties with the primary 5 s guard are 2.1773, 2.2999, 1.6631, 1.6607, 1.8365 and 1.9449 m, omitting Cesar through Norine in alphabetical order. The 1.33 figure occurs with a different guard.

**After scoring**, [the maintainer](https://github.com/DenisSergeevitch/whales2human/pull/2550#pullrequestreview-6493718001) suggested moving halfway every time. That misses by 12.8602 m on the same 216 rows, checked row by row. The cue and reverse forecasts use the halfway move and the group forecast once each. Their two mean errors minus the group error therefore give the halfway error. The cue still loses to fixed weight and B's own history.

The reviewer also tried dropping the 19 decisions with a known step over 60 m. The cue then missed by 6.61 m against 6.25 at fixed weight and 2.46 repeating B's last step. Choosing the nearest track before testing pace availability gave 129 scores and errors of 8.02, 7.58 and 3.69 m in the same order. These are the reviewer's later checks on one encounter. The size of the loss against fixed weight depends on the large jumps.
