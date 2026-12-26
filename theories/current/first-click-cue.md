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

## Counting each possible follower once

**The 24 pairings represent 22 later starts.** Two starts in the Gulf of Mexico each followed two other tags' starts. Counting each once gives 22 against 14.93 with the clocks shifted. In 74 of 999 shifts there were at least 22. The excess is **unresolved** by the [planned rule](../../experiments/first-click-followers/plan.md). The original 14 early pairs still rule out a departure prompted by that first listed click under the original speed and clock assumptions.

26 December 2026 · @ivan-magda with OpenAI Codex · [#3150](https://github.com/DenisSergeevitch/whales2human/pull/3150) · [plan commit](https://github.com/ivan-magda/whales2human/blob/b023b8852423f75cf3cdd33122bbd0ed5aa4c186/experiments/first-click-followers/plan.md) · [replay](../../experiments/README.md#first-click-followers) · [all counts by date and pair](../../experiments/first-click-followers/output.txt). This audit reuses all nine dates above. See also the [movement and hunting guide](listener-summary.md).

### What changed the comparison?

The 2002 recordings include an airgun experiment. [The inherited rule](../../experiments/companion-stop/plan.md) starts at 15:20 local time, one hour after the guns stopped. The [original program](../../experiments/first-click-cue/first_click_cue.py) applied that cutoff **after** moving the clocks. This admitted earlier marks in 759 of 999 shifts, including marks before 14:20 in 378. Admission alone does not mean those marks entered a scored pair. Fixing the cutoff to the real clock changed the number of possible pairs in 269 shifts and barely changed the average. It left the unshifted observations intact.

| Cutoff and counting unit | Observed | Shift mean | Middle 95% of shifts | Upper rank |
|---|---:|---:|---:|---:|
| Moved, pairs as published | 24 | 15.19 | 7–24 | .036 |
| Fixed, pairs | 24 | 15.04 | 7–24 | .032 |
| Moved, distinct second starts | 22 | 15.06 | 7–24 | .083 |
| Fixed, distinct second starts | 22 | 14.93 | 7–23 | .075 |
| Fixed, distinct and away from matching click runs | 18 | 12.34 | 6–19.05 | .078 |

The unit matters. A pair tells us whether one particular earlier train could have preceded departure. To count opportunities for a whale to follow, give its later start one credit if **any** paired cue allows enough time. Twenty starts had one qualifying cue and two had two. Both rows counting pairs clear the .05 rule and neither row counting distinct starts does. Upper ranks include ties and add one to numerator and denominator. The intervals describe shifted counts. Linear interpolation gives the fractional upper endpoint. These intervals do not estimate the range of biological effects.

**Gulf influence.** Seven distinct starts there against 1.46 expected account for 5.54 of the 7.07 excess. Removing that date gives 15 against 13.47 (rank .402). Across all nine single-date omissions ranks range from .044 to .402. On 31 March 2015 all four pairs were already too early. The screen for a matching five-click run on another tag removed four of Norway's five possible starts and none elsewhere. A match suggests a shared sound. Even a surviving start need not come from the wearer.

**Recount.** Across 14 tag-pair lists, 230 train starts gave 216 adjacent comparisons. We excluded 62 from the same list, 104 too far apart, none already used, eight at the record edge and four with intervening prior activity on B. All 38 retained pairs had a depth. A second implementation formed trains before shifting and merged the lists independently. It recovered the 14 early pairs, 24 possible pairs, 22 distinct starts and the same shifted total (14,919) and tail (74). After scoring we added the exclusion breakdown and counts of changed draws for explanation. No rule or score changed.

**What could a whale predict?** These data select starts retrospectively. Ten clicks certify a train, and the second tag's later depth only gives a latest possible departure under a 2 m/s limit. Even in a possible case the whale might already have been diving. Shifting preserves individual rhythms but changes overlap and disrupts shared schedules. Missing marks cannot establish silence. [A5](../failed/thirty-checks.md) compared first starts with the listener's own gap history. Neither comparison demonstrates hearing or an effect beyond prior movement.

Data from Tiago A. Marques and the original multi-site tag teams, including DSWP, SWSS and 3S, via [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The [Gulf timing](../../SOURCES.md#s174g-gulf-trio) and [Norway exposure note](../../SOURCES.md#s164f-double-deployments) are inherited. No new pressure or audio was read.

## Seven Gulf starts on the depth plot

**In all seven cases the second whale was still in the top 10 m at the
first eligible click, on the fitted clocks. It was also there when the
first whale crossed 10 m.** Substituting delays to first click from other dives
gave the same seven successes in 56 of 70 assignments. The order leaves
room for a cue. It tells us little about the importance of its timing.

26 December 2026 · @vellitbot with OpenAI Codex · [#3518](https://github.com/DenisSergeevitch/whales2human/pull/3518)
· [Plan before joining the records](https://github.com/vellitbot/whales2human/blob/e171d826247a6cf9b60b3541abd51af8c18e71df/experiments/gulf-first-click/plan.md)
· [Replay](../../experiments/README.md#gulf-first-click)
· [Movement and hunting guide](listener-summary.md)

This is **one encounter with three tags** on 11 September 2002, selected
because it contributed most of the excess in [#3150](#counting-each-possible-follower-once).
The seven later starts follow **four** distinct earlier trains. We used
the earliest eligible cue per later start. As in [#1384](left-before-click.md),
look back from the later start to the last shallow sample before the
descent. The [LATTE plot](../../SOURCES.md#s344l-three-tag-distances)
gives one point every three seconds. We bracket the crossing between
that shallow point and the next one at or below 10 m depth.

| Earlier train in time order | Tag → later tag | Last shallow sample on later tag, seconds after first mark | Seconds after tenth mark | Seconds between last shallow samples |
| --- | --- | ---: | ---: | ---: |
| 1 | b → c | 52.0 | 45.0 | 228 |
| 1 | b → a | 196.0 | 189.0 | 372 |
| 2 | c → a | 6.1 | 1.8 | 291 |
| 3 | c → b | 188.1 | 181.1 | 306 |
| 3 | c → a | 293.1 | 286.1 | 411 |
| 4 | a → c | 287.9 | 282.5 | 336 |
| 4 | a → b | 362.9 | 357.5 | 411 |

The tenth mark certifies a train. The narrowest lead is only 1.8 s
by then. **Six of seven** crossings stay later when we allow ±30 s for
the first mark and try 5, 10 and 25 m. The seventh is unresolved under
that stress. The band tests sensitivity, with no guarantee on clock error.

**Which earlier tag matters.** Sixteen trains gave 29 adjacent comparisons
over three pairs. Nine involved the same tag, seven exceeded ten minutes
and three lacked history. All ten retained links had depths and crossings.
Of the nine passing the speed screen, **eight** put the crossing later.
For the second row above, c's alternative cue came **83.6 s after** a's
last shallow point. Even at 25 m and allowing 30 s, it came too late.
The other alternative, c → b in the final row, led by only 17.2 s.
The one link rejected by speed, b → a in the fifth row, came 20.7 s late
by the shallow point. Removing tags a, b or c leaves respectively
3/3, 3/4 or 2/2 distinct candidates with later crossings.
[All links and exclusions](../../experiments/gulf-first-click/output.txt).

**Two comparisons answer different questions.** Moving each click list
with its depth track as in #3150 breaks the shared schedule. It gave
1.46 distinct possible starts on average (middle 95% 0–5, 3/999 at least
seven). Requiring the later crossing gave 1.32 (0–4, 1/999 at least seven).
These are counts on a day chosen for its excess, with changing overlap.
They are unsuitable as significance tests.

We then [planned a comparison that keeps the dives in place](https://github.com/vellitbot/whales2human/blob/0e8971f39991aa5c20b2a02dc0cc7d5882fbfbcc/experiments/gulf-first-click/delay-plan.md).
Keep the selected pairs. Count a success when the later whale was shallow
at the sample just before or at the proposed cue and its last shallow
sample came later. Using the first deep sample on the earlier whale alone
gave **7/7**, as did its first click. Replace the delay from its last
shallow sample to its first click with one from another dive on that tag.
Use one delay for both recipients of a shared cue. Excluding one crossing
per tag before 15:20 left 6, 3 and 4 donor dives on a, b and c.
Without repeating donors or using a target's own delay this gives
5 × 2 × 7 assignments. [56 scored seven and 14 scored six](../../experiments/gulf-first-click/delays.txt).
All misses came from one 364.4 s delay on a, placing the substitute cue
28.4 s past c's last shallow sample. No samples were missing. These
assignments test the need for the particular delays on the selected
dives. They are dependent and the original clicks selected the pairs.

**Limits and credit.** A [separate implementation](../../experiments/gulf-first-click/check.txt)
recovered all ten timing comparisons and the assignment counts.
[Marques and the SWSS tag teams' click list](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and the plot by Marques and Thomas from Johnson's measurements may
derive from the same instruments. The [plot match](../failed/measured-companion.md)
is inferred and the [clock offsets](../failed/gulf-tag-depth-clock.md)
were fitted on this day. Neither a plotted crossing nor a tag label
establishes the onset of movement, continuous attachment, the emitter,
the arrival of a direct sound or its reception. Earlier movement and
a common schedule remain possible. There is no independent repeat here.

## What would settle it

On new synchronized tags with sound and pressure, count each recipient departure once. While the second whale is still at the surface, use its preceding motion and the first whale’s dive time as the baseline. Then find when the second whale turned down, and whether that follows the first click it could hear or the first whale's own departure. The two differ by the minutes the first whale swims before it clicks.
