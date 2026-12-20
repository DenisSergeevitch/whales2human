# T02 · Does another voice forecast the wearer's next five-click pace?

**Repeating the tag wearer's previous pace gave the smallest error on all
seven dates.** In 114 turns, the model given the other voice's opening beat
the same model without it by **1.69 ms**, short of the planned **5 ms**.
Its error was **98.11 ms**, against **51.12 ms** for simply repeating the
wearer's last opening. Retire this forecast. Whether one whale can predict
when another will change rhythm remains [open](../current/shared-rhythm.md).

**Follow-up:** [five turns passed the two-tag checks](#can-we-check-who-made-all-three-calls).
All came from one 22-second stretch on a previously used date. The
[test on other dates](#does-the-forecast-travel) fell short of the planned
sample size.

## What counted as a turn?

Take the time from the first to the fifth click as the opening, even for
longer calls. At click five of an incoming call, predict that a longer opening
goes with a longer one on the wearer's **next marked call**. Its start must
fall within the following 16 seconds. We score duration conditional on a
measurable return. We cannot predict silence from these partial annotations.

For example, on 2015-03-26 the wearer took 1,178.30 ms for five clicks.
The other voice took just 171.20 ms. The wearer came back with **1,178.43 ms**.
At this turn the cue pushed the fitted forecast away from the answer.

| [S01](../../SOURCES.md#s01-dominica-dialogues) rows: last / incoming / next | Next opening | Repeat error | History error | History + cue error |
| --- | ---: | ---: | ---: | ---: |
| 1759 / 1760 / 1761 | 1,178.43 | 0.13 | 68.58 | 133.40 |
| 1865 / 1867 / 1869 | 1,287.44 | 37.26 | 27.54 | 2.76 |
| 326 / 327 / 328 | 198.28 | 939.68 | 973.59 | 974.31 |

All values in ms. Row 1760 eventually had 19 clicks; the forecast used only
five. Row 1867 helped, though another call intervened before the return.
Rows 326 and 327 had similar openings; all three forecasts missed the abrupt
change on 328.
The two Dominica examples featured in [W03](../../discoveries/paired-starts.md)
were already underway at our cutoff: wearer clicks overlapped both 1784 and
1918. Our test cannot explain those joint starts.

## Where the forecasts failed

The [first commit](https://github.com/aumkara/whales2human/blob/5896accd5e1d42191a97fcb0b686843aa717a97d/experiments/recipient-pace-plan.md)
fixed the forecast before scoring. On each date, fit on the other six. Predict
the change from the last wearer opening using its recent pace, time since
onset, local activity, previous other opening, depth, pitch and their changes
from [Jacobs et al. (S06)](../../SOURCES.md#s06-depth-and-posture). Add only
the new incoming span. Each row has equal weight in fitting; each date has
equal weight in the final mean absolute error. Positive savings favor the cue.

| Held-out date | Turns | Repeat | History | History + cue | Saving | Saving after removing date and refitting |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | 10.25 | 161.59 | 155.61 | +5.99 | +1.28 |
| 2014-04-24 | 4 | 36.94 | 114.33 | 110.98 | +3.35 | +0.83 |
| 2014-04-29 | 3 | 6.83 | 15.76 | 17.35 | −1.59 | +2.23 |
| 2015-03-02 | 57 | 122.72 | 132.17 | 131.62 | +0.55 | **−0.62** |
| 2015-03-19 | 11 | 53.48 | 71.95 | 67.99 | +3.95 | +1.47 |
| 2015-03-26 | 23 | 44.46 | 80.63 | 85.39 | −4.75 | +5.57 |
| 2015-03-31 | 13 | 83.16 | 122.18 | 117.86 | +4.32 | +1.93 |
| Equal-date mean | 114 | **51.12** | 99.80 | 98.11 | **+1.69** | |

The cue slope was positive in every primary fit. It improved 68 predictions
and worsened 46 against history; repeating the last opening beat the cue model
on 78/114 turns. Dropping 2015-03-02, half the turns, reversed the gain.
Of 128 ways to flip whole-date gains, 19 were at least as favorable. This
is a sensitivity summary: folds share training data, and dates may share
animals. Three dates contributed only three or four turns each.

**Could nearby calls do as well?** Rotate incoming spans within the same
recording, local role and minute, keeping the sequence cyclic and all other
inputs fixed. Only 67 turns in 22 blocks could move; 47 were singletons.
The 999 refits saved **1.61 ms** on average. Including the real assignment,
**492/1,000** reached the observed gain. The control preserves local repertoire
but can mix phases of activity and cannot break the link in singletons.

| Prespecified challenge | Turns | Repeat | History | History + cue | Saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| Require more than 250 ms before return | 99 | 50.37 | 97.95 | 95.97 | +1.98 |
| Exclude other calls interleaved with incoming clicks 1–5 | 102 | 46.48 | 93.67 | 94.16 | **−0.49** |
| Last eligible instrument per date | 91 | 54.38 | 118.83 | 112.16 | +6.67 |

The alternate view clears 5 ms against history, still loses to repetition,
and retains **84 of the same triples**. The four dates with changed tags
supply just seven alternate turns. These checks reuse the same dates.

## Did the fitted models hide a simpler effect?

After seeing those losses we [specified a sensitivity check](../../experiments/recipient-pace-check.md).
Start with the wearer's previous span and move a fixed fraction of the way
toward the other voice. Even choosing the fraction **after seeing the answers**
saved at most **0.77 ms** over repetition. Allowing a different fraction per
date raised that ceiling to **2.05 ms**. Copying the other opening in full gave
156.91 ms error. The bound is exact for these cases: mean absolute error is
linear between successive fractions at which a prediction hits its target.

Across single-date deletions the common-fraction ceiling was 0.44–1.30 ms;
with the lag and interleaving restrictions it was 0.59 and 1.01 ms. On alternate
tags it was 1.83 ms, or **5.89 ms** fitting each date separately, including two
single-turn dates. These are optimistic in-sample bounds. They say little about
more selective responses, such as a change confined to one kind of call.

## Who could have heard what?

[Sharma et al. (S01)](../../SOURCES.md#s01-dominica-dialogues) describe manual
grouping with arrival angle, channel delay, centroid frequency and inter-pulse
interval to distinguish the wearer from other sources. We use the
[W02](../../discoveries/dive.md) role-1 convention within an exact recording.
Other role numbers can pool animals. We did not reassign sources by synchrony
or check direct paths on audio. A common activity or preparation before click
five could shape both calls. The original model lacks sender movement.

- Screened 3,030 annotations on seven development dates. Flagged 92 wearer
  rows whose four gaps each matched a wearer on another tag that day within
  2 ms. This conservative attribution screen can remove real similarities.
  We kept one instrument per date; the six [spent dates](dive-state.md)
  were excluded.
- Primary: 13,973 marked clicks in 2,491 calls across 103 recording labels;
  966 wearer calls and 1,525 other starts. In order, 268 short cues, 123
  competing marks, 310 active wearer cases, 545 missing or incomplete histories,
  29 ambiguous histories, 8 missing motion windows and 86 repeat opportunities
  left **156 forecast opportunities**. The forecast used the first eligible
  fifth per prior wearer start. The next wearer call need not be the next
  call in the group. In 39 scored cases another call started in between.
- **21** lacked a marked return within 16 s, **2** returns were short and
  **19** ambiguous. For cue 532, click two of row 534 and click three of 533
  are marked only about 0.03 ms apart. They could be the same click. The
  [replay](../../experiments/README.md#recipient-pace) reports every exclusion.
- **114 scored** in 35 recording labels: 303 distinct rows with 1,783 marked
  clicks. A return served as history again 39 times. The shortest lead was
  45.12 ms. Timestamp digits indicate CSV resolution only; a positive lead at
  one tag cannot establish arrival at the animal or time to react.

## Can we check who made all three calls?

**No complete two-wearer sequence survived on the original dates.** In
the [follow-up plan](https://github.com/aumkara/whales2human/blob/b3b5d1ff2f61b8fec6c23b109e3e42f9d47e00c5/experiments/recipient-pace-transfer.md)
we kept the scores above fixed. We searched for second views in S01 after
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14) linked calls
across tags and [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
showed why a role number alone can mislead.

Match a call to itself on two recorders by its four gaps (each within
2 ms) and a common clock offset, without using roles. Count a turn once.
The offset is the most populated one-second bin, unique with at least five
matches. Require a unique partner in each direction. On the original dates
273 pairs fell in the three winning bins, against two matches in total in
60 neighboring bins. On the later dates the counts were 69 and three in
40 neighboring bins. We chose the peaks on these data.

| [S01](../../SOURCES.md#s01-dominica-dialogues) turns remaining | Original | Later |
| --- | ---: | ---: |
| Scored on the designated tag | 114 | 24 |
| Incoming opening linked on a second tag | 6 | 10 |
| Credited to that wearer without a disputed prefix | 2 | 9 |
| All three openings linked on that same tag | 0 | 9 |
| Same other role on both sides, in order in one segment | 0 | 9 |
| No competing marks on either tag | 0 | 9 |
| Prior depth and pitch available on both | 0 | 9 |
| Arrival margin above 2 ms | **0** | **5** |

For example, the roles for lines 2284/2286/2288 are 1/2/1. Their matches
2572/2574/2576 are 3/2/2. The second view does not identify its wearer
as the sender, and the two flanking labels disagree. The dispute screen
can also discard a coincidence: line 2740 matches wearer line 2735 on
gaps alone, but their 9,320 s offset is far from the 2,000 s peak.

For each linked call subtract the onset time at the proposed sender's tag
from the onset at the recipient's tag. Subtract the interpolated offset
between the two flanking calls from the incoming call's offset. This
cancels a constant clock difference and linear drift. With direct paths
and tags at the emitters the result should be positive, since sound
travels the other way on the flanks. Tag position, motion, annotation
error and reflected paths could change the result. The 2 ms guard is
a design choice, not a measured error bar.

All five candidates are **one sequence on 2015-04-01**, spanning less
than 22 seconds from the first prior start to the last return start.
Four returns serve again as history. Both [S06](../../SOURCES.md#s06-depth-and-posture)
depths were already increasing by about 6 m per five seconds. Across
these five, repeating the previous opening had **6.76 ms** mean error,
history **181.30 ms** and history plus cue **181.81 ms**. Repetition won
all five. These are descriptive errors within one shared descent.

| Recipient tag lines | Other tag lines | First-click margin | Lead to return | Repeat error | History + cue error |
| --- | --- | ---: | ---: | ---: | ---: |
| 2720 / 2722 / 2723 | 2790 / 2792 / 2793 | 2.31 | 115.29 | 13.18 | 186.58 |
| 2723 / 2724 / 2725 | 2793 / 2794 / 2795 | 4.77 | 353.15 | 2.56 | 170.34 |
| 2725 / 2726 / 2727 | 2795 / 2796 / 2797 | 5.09 | 248.52 | 4.07 | 168.47 |
| 2727 / 2728 / 2729 | 2797 / 2798 / 2799 | 4.91 | 265.63 | 9.48 | 196.79 |
| 2729 / 2730 / 2731 | 2799 / 2800 / 2801 | 4.60 | 231.36 | 4.50 | 186.85 |

All times in ms. The two sets of lines describe the same 11 openings
(55 clicks) on `sw091a003_15145` and `sw091b002_13142`. The lead runs
from incoming click five to the next start on the first tag. In three
turns it is under 250 ms. The wearer may have prepared its call earlier.

**Could the result depend on marking click one?** Cue 2722 barely cleared
the guard; one gap differed by 1.9653 ms across tags. We then
[specified a measurement check](https://github.com/aumkara/whales2human/blob/acbc8bca8b27e49acc3beb3e9970dfef4870b358/theories/failed/recipient-pace.md#measurement-check-planned-after-seeing-the-margins).
Using click two, three, four or five throughout each triple gave the same
split each time. The five above stayed at 2.31–5.10 ms across all positions;
the four earlier turns (cues 2704/2706/2708/2710) stayed at 0.23–1.01 ms.
This checks sensitivity to the mark. The gaps also helped select matches.
No independent synchronization, audio or direct-path validation was available
in these inputs.

## Does the forecast travel?

**Inconclusive: 24 returns, below the minimum of 30 across four dates.**
We fitted both models once on the 114 original returns, then applied them
unchanged. The six [previously scored dates](dive-state.md) in S01 were
used here only as a stress test. Five supplied a measurable return.
The five paired turns above are part of the 24. This table preserves
the original S01 time lookup. **Use the [clock check](#may-12-clock-check)
below for the revised movement comparison.**

| Date | Turns | Repeat | History | History + cue | Saving vs history | Saving omitting date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-04-01 | 15 | 14.17 | 125.95 | 119.51 | +6.43 | +7.50 |
| 2015-04-07 | 4 | 32.85 | 109.47 | 109.79 | −0.32 | +9.19 |
| 2015-04-10 | 1 | 3.77 | 129.16 | 119.61 | +9.55 | +6.72 |
| 2016-04-24 | 0 | — | — | — | — | — |
| 2016-05-12 | 1 | 10.31 | 52.93 | 56.67 | −3.73 | +10.04 |
| 2016-05-13 | 3 | 30.50 | 95.44 | 70.94 | +24.50 | +2.98 |
| Equal-date mean | 24 | **18.32** | 102.59 | 95.30 | **+7.29** | |

The cue saved more than 5 ms against history, improving 18/24 forecasts;
4/32 whole-date flips did at least as well. Removing the three turns on
2016-05-13 cut the saving to 2.98 ms. Repetition beat the cue model on
23/24 turns. The exception was lines 2866/2867/2868: errors of 104.22 ms
for repetition, 18.15 with the cue and just 8.28 for history alone.

Across 810 annotations on all later S01 instruments, 19 wearer rows were
disputed. The chosen tags had 349 calls (2,053 clicks, 36 segments). Of
198 incoming starts, we excluded 3 short, 20 competing, 38 with wearer activity,
89 without usable history, 4 with ambiguous history and 10 repeat opportunities.
Of 34 forecasts, 8 returns were missing and 2 ambiguous, leaving 24 in
11 segments (60 distinct calls, 389 clicks).

**Separate one-tag check.** [Assayag et al. (S19A)](../../SOURCES.md#s19a-retagged-deployment)
include `sw103a`, 2016-04-12, absent from S01 dialogues. The frozen plan
and replay call the same table `S14`. Of 134 calls
(659 clicks, 14 segments), 87 were incoming. We excluded 38 short calls,
1 with a competing mark, 10 with wearer activity, 30 without usable history
and 2 repeat opportunities.
Of six forecasts, four lacked a marked return and one return was short.
The only scored triple (S19A lines 3209/3211/3212) gave **49.34 ms** error
repeating, **78.33** using history and **111.75** adding the cue. We count
this date as used. One return cannot establish generalization.

### May 12 clock check

**One return carries an entire date.** Changing which movement samples
we read for that return raised the cue model's mean error from 95.30 to
128.13 ms. Repeating the previous opening still gave 18.32 ms.

After scoring, [@antonakulov in #295](https://github.com/DenisSergeevitch/whales2human/pull/295)
and [@HiGal's earlier #79](https://github.com/DenisSergeevitch/whales2human/pull/79)
alerted us to two clocks for `sw133a`. Following our
[check plan](../../experiments/recipient-pace-transfer.md#clock-check-for-2016-05-12--2026-12-21),
we matched all 52 [S01](../../SOURCES.md#s01-dominica-dialogues) calls in
eight segments one-to-one with [S19A](../../SOURCES.md#s19a-retagged-deployment)
by recording, click count and every gap within 1 ms. Every S01 start
was **7,446.3355 s later**. Starts minus the segment name's numerical
suffix ranged from 7,450.13 to 7,503.66 s in S01 and 3.80 to 57.32 s in S19A.
The last [S06](../../SOURCES.md#s06-depth-and-posture) sample deeper than
20 m was at 23,709.3 s. On S01 time 45 starts came later; on S19A time
none did. This favors S19A for movement. Neither check establishes the
release time or exact synchronization.

For S01 lines 3620/3622/3624 (S19A 3714/3716/3718), look up movement
at cue time **20,279.5839** instead of **27,725.9194** s, using the
same trailing windows. Depth and pitch are in metres and radians;
changes span five seconds. The observed opening lasted 308.8333 ms.

| Clock | Depth | Pitch | Depth change | Pitch change | History forecast (error), ms | With cue (error), ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 | −0.10 | +1.108 | −0.02 | −0.0005 | 361.77 (52.93) | 365.50 (56.67) |
| S19A | 99.74 | −1.361 | +5.23 | −0.0384 | 514.68 (205.85) | 529.63 (220.80) |

Repetition predicted 319.14 ms (error 10.31) on both clocks. S01 roles,
acoustic intervals, all exclusions, the other 23 returns, the `sw103a`
check and both training fits stayed fixed. Equal-date history error rose
from 102.59 to 133.17 ms; adding the cue saved **5.04 ms** (8/32 flips).
Omitting 2016-05-12 still saves 10.04 ms; omitting 2016-05-13 now saves
only 0.18 ms. The same 23/24 turns favor repetition. This sensitivity
check on a spent date leaves the transfer inconclusive.

**Next test:** on new encounters with synchronized tags and independently
tracked callers, freeze a forecast before the second start. Test separately
whether the wearer changes pace and when it enters. Include both animals'
motion, direct-path arrival uncertainty and a last-opening baseline.

[Plan](../../experiments/recipient-pace-plan.md) · [Code](../../experiments/recipient_pace.py) · [PR #6](https://github.com/DenisSergeevitch/whales2human/pull/6)
