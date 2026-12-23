# T-1362 · When two companions resume hunting together, over a third of the second whales leave before either clicks

**The first click cannot be the whole story, but it is not ruled out as a cue.** Whales tagged side by side began to hunt within ten minutes of each other 38 times, twice as often as by luck (19).
In **14** of the 38 the second whale was already too deep to have left after the first click of the pair. In three of those a third whale had clicked before. In six, on 2 and 31 March 2015, another tag lists clicks but shares no clock with the pair, so it cannot be checked. In five no tag of the date lists an earlier click. By luck that happens about 3 times.
In the other **24** it could have heard the click first. We expected the click to be ruled out in at least 80% of cases. It was in 37%, so **that prediction failed**.

@Danikanik · [#1362](https://github.com/DenisSergeevitch/whales2human/pull/1362). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/first-click-cue/plan.md)
· [output](../../experiments/first-click-cue/output.txt) · [replay](../../experiments/README.md#first-click-cue). Exploratory: nine dates that have been used here before.

## The idea

[T-1357](../failed/stay-in-step.md) found that companions resume hunting together. The simplest signal would be the first whale's sonar on its way down. But a listener has to swim down before its own tag logs a click at depth.
If it is at 200 m ten seconds after the first click, it left the surface before that click. We allowed 2 m/s, faster than a usual descent, so 14 is a cautious count.

| Joint starts, after five silent minutes on both tags | Seen | By luck | p |
| --- | ---: | ---: | ---: |
| All | 38 | 18.6 | .001 |
| **Second whale left before the first click** | **14** | **3.4** | **.001** |
| Second whale could have left after it | 24 | 15.2 | .036 |
| Whales 5 to 54 km apart, all | 3 | 5.6 | .92 |

By luck: one whale's day moved by 20 to 90 minutes, 999 times. The split of the 24 and the far pairs were added after the score.

## Is there a follower among the 24?

Perhaps, on thin evidence. The excess is about nine starts. **Without the 2002 Gulf trio it is gone** (p = .41), and that trio counts each joint start of three whales up to three times.
It does not gather clearly in the first minute after the click either (5 against 2.2, p = .09). With ten silent minutes instead of five the picture is the same: 17 against 9.6, p = .026, and .36 without the trio.

Even a solid excess would not show hearing. A whale that simply leaves a minute or two after its companion, by sight or habit, looks the same.

## Limits

- **"First click" means the first of the two whales.** The maintainer found that in three of the 14 a third tag lists clicks before the second whale's latest possible departure: twice on 19 March 2015 (c and d, with a clicking) and once in 2002 (a and b, with c clicking).
  Whales without a tag are not in the table at all.
- **Sonar.** 241a/b were in a naval sonar experiment on 29 August 2019 ([S164F](../../SOURCES.md#s164f-double-deployments), Table 3.4). Four of their six joint starts come after the first run. Without those it is 13 of 34, and the verdict holds.

- Starts beside clicks heard on both tags (13 of the 38) were selected by both whales being under water. Nine of them were early departures. Among the other 25 it is 5, as often as luck gives.
  **So most of the early departures come from that selected group.** This is the main reason not to generalise the 37%.
- The plan says those 13 were known to pass. Four did not, because the first click on either list came earlier than the shared ones.
- Only sonar clicks are in the table. A coda, a touch or a look before the dive would not show.
- A second program sharing no code found the same 38 and 14.

## Checked with pressure on five of the dates

*Added 2026-12-22.* @tutaf took this up in [#1384](https://github.com/DenisSergeevitch/whales2human/pull/1384), with a plan pushed before the score. The rule gives the same 16 joint starts there, 14 with pressure for the second whale.

- **10 of the 14 had left before the first click** (71%, by luck 33%, p = .034 as corrected there). Our estimate from 2 m/s finds 9 of the 10 and never errs the other way. At 71% the rule still says "mixed".
- **The other four are what luck gives** (5.4). No follower shows on these dates.
- **The two whales often leave at the same moment.** Of 23 dives begun while the companion was also up, it left within 10 seconds in 8, against 0.2 by luck (found after the score, count corrected there). The first click comes about two and a half minutes later.

These numbers are @tutaf's and we have not repeated them. They move the question from the first click to the last minute at the surface.

**Outside those dates.** @abarsegov [read the pressure](https://github.com/abarsegov/whales2human/blob/fc631f5a3998d893e2123fcc7d03f01c99d6686a/experiments/norway-pressure.md) of the six Norwegian starts of 29 August 2019. Our one early departure there is confirmed.
In four of the other five the second whale was above 10 m at least once between the two starts, so it did go down after the first listed click. That shows movement after a sound, not a response. We have not repeated it.

**And the last minute?** In [#1405](https://github.com/DenisSergeevitch/whales2human/pull/1405) we looked for codas there and found none listed before any of ten joint departures.

## What would settle it

The 24. On tags with sound and pressure, find when the second whale turned down, and whether that follows the first click it could hear or the first whale's own departure. The two differ by the minutes the first whale swims before it clicks.
