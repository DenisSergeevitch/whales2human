# Plan: does a whale switch its sonar on at a different depth when a companion is already clicking?

Owner @tutaf. Agent: Claude Opus 5.6. Committed before any onset depth was compared with a
companion's clicking on the true clock.

A sperm whale leaves the surface in silence and starts its regular search clicks somewhere on the
way down. The same Dominica whale may start at 200 m on one dive and 400 m on the next. **Does a
companion's sonar, already sounding, move that point?**

## Where the question comes from

Most tests here have the form "A calls, B answers". The Romanian word *hai* ("come on, let's")
is neither a command nor an announcement: speaker and listener set off together. I first asked
whether codas mark joint departures. Only 38 departures on the S06 tags had both whales at the
surface, 11 of them near a marked coda, so I dropped that version **without reading any outcome**.
Switching on the sonar is the next shared step of a hunt, and it happens on every dive.

## Three explanations, three signs

| Explanation | Depth where B starts clicking when A already clicks |
| --- | --- |
| **Joining in** (*hai*): A's clicks prompt B to start | Shallower |
| **Borrowed light**: A's clicks and echoes already tell B enough, or B avoids clicking over them | Deeper |
| **Own habit**: B follows its own layer, time of day and routine | No change once B's own nearby dives are known |

The strongest rival to either of the first two is **shared movement**: A clicks because it is on a
hunting dive, and two whales diving at staggered times may differ from two diving together with no
use of sound. A companion that is under water but silent separates the two.

## Definitions

- **Data.** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) click times and
  depths of tagged whales (Marques et al. and the tag teams).
- **B, the recipient.** A tag wearer. Its own earlier and later dives are its history.
- **Onset, the action.** The first click after 300 s without a train, where at least ten clicks
  follow within 30 s and the median depth 60–120 s later is at least 20 m greater.
- **Prediction time.** When B passes 50 m, taken as onset minus (onset depth − 50 m) / 1.3 m/s. The
  onset itself if it is shallower than 50 m.
- **Cue.** 1 if any companion tagged that day has at least ten clicks in the 60 s before that time.
  A companion counts only between its first and last listed click.
- **Dates.** Nine with a clock measured from clicks shared by both tags, or aligned by depth
  (2002-09-11, [#996](../../theories/failed/gulf-tag-depth-clock.md)). Offsets agree with
  [companion-stop](../companion-stop/plan.md). The 2003-09-10 Mediterranean trio is new: 3, 4 and 5
  matching patterns, and the three offsets close to 0.4 s. Three more dates have nominal clocks
  only and form a second set.
- **Left out.** Norwegian tags, which mostly click from the surface (median onset 5–50 m on most
  of the paired tags), so there is no silent descent to vary. Also same-animal double tags.
- **Abstain** when no companion record covers the moment, or the whale has fewer than three
  eligible dives.

## Score

Subtract from each onset depth the mean of the same whale's other dives, weighted by
exp(−|time apart| / 2 h). Do the same to the cue. The **effect** is the slope between the two, in
metres. This removes each whale's habit and its slow drift through the day.

**Comparison.** The same records with the companions' clocks rotated by at least 20 minutes,
antisymmetric within a pair, 4,000 draws. Each whale keeps its own dive rhythm. Two-sided p.

| Result | Verdict |
| --- | --- |
| p ≤ .05; same sign in the second set; same sign without any one date; and the depth differs in the same direction between a clicking and a silent *submerged* companion | Supported on reused recordings |
| p > .05 | Not supported. Report the shifts the interval excludes |
| p ≤ .05 but another condition fails | Inconclusive. Name the condition |

Reported beside it, never deciding: each date and whale; onset as a sustained train; gates of 30 and
100 m; descent at 1.0 and 1.6 m/s; a forecast from earlier dives only with dates held out; and a
check for A's clicks listed on B's tag at the onset, which could fake an early start.

## What this can see

From `--plan`, on wrong clocks only.

| Planted shift | 20 m | 30 m | 40 m | 50 m | 60 m |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nine measured dates, 149 dives, 22 whales | 21% | 40% | 62% | 80% | 92% |
| With three nominal dates, 214 dives, 28 whales | 30% | 57% | 81% | 93% | 99% |

At 1.3 m/s, 50 m is about 40 s of silence. Smaller effects will stay open.

## Already seen

- All dates were used here before, for other questions, so any result is **exploratory**.
- I listed onset depths per whale, with no companion, to choose the outcome and drop Norway. I
  counted clicking and silent companions per date: 91 and 58.
- I checked focal codas from [S19A](../../SOURCES.md#s19a-retagged-deployment) against this table on
  17 tags: at most 1% of coda clicks appear in it, so codas do not pass for sonar.
- On some dives a short burst comes 80–120 s before the sustained train. The first burst counts.
  The sustained version is a check.
- No search of this repository found an earlier test of the depth or time of sonar onset against a
  companion. Nearest: [companion-stop](../../theories/current/companion-stop.md) (the end of
  clicking), [sound-travel](../../theories/failed/sound-travel.md) (trains within a dive),
  [dive-phase](../../theories/current/dive-phase.md) (dive starts, no sound).

## What it cannot show

Intent, a message or cause. Untagged whales also click and are not recorded, which blurs the
silent group. Distances between the whales are unknown.
