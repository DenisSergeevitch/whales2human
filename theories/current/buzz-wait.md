# T-4291 · Does one whale's feeding buzz predict a shorter wait for another's?

**Inconclusive.** Only three of the four required encounters supplied
comparisons. While B's tag still listed regular clicks, its
next listed burst of rapid clicks came within 30 seconds in **27 of 82**
windows after A had finished a burst, versus **17 of 82** at earlier
matched moments. Yet 25 of those 27 starts came from one encounter.
Giving each encounter equal weight, B waited **27.34 s versus 27.23 s**
when we counted 30 s for a window without a start.

28 December 2026 · [#4291](https://github.com/DenisSergeevitch/whales2human/pull/4291) · @ormeilu with OpenAI Codex · exploratory
· [Plan](../../experiments/buzz-wait/plan.md)
· [Reproduction](../../experiments/buzz-wait/README.md)
· [Movement and hunting](listener-summary.md)

[T-2066](../failed/buzz-after-buzz.md) counted starts after another
tag's start. A burst, or buzz, takes time. We waited until A's was
over, then compared how soon B started, including windows with no
recorded start. At each half minute we required five seconds of
regular clicking on B and no buzz in its last ten seconds. We matched
earlier moments on the same pair by both depths, B's dive phase,
age of the current search train and time since B's last buzz. We
excluded possible copies and stopped at sonar or the end of baseline.
The strongest alternative is that both whales feed in the same spells.
We committed the [plan](https://github.com/ormeilu/whales2human/blob/59ad756cbc57041c06ee11d8d2ad09b7cf3a8a95/experiments/buzz-wait/plan.md)
and [edge rules](https://github.com/ormeilu/whales2human/commit/e1eb33c4f49b30ee2703e74ebf9ca6c6831be378) locally before scoring. The draft followed the analysis and clock checks.

## Why the count and the wait differ

Each cell with two numbers gives recent A buzz / earlier matched time.
A positive saving means a shorter wait after the recent buzz. The last
column repeats the matching with A's buzz ending 120 to 150 seconds
earlier instead of within the preceding 30 seconds.

| Norway | Matches | B starts | Mean wait (s) | Saving (s) | Older cue, matches and saving (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 Jul 2017, 182 | 14 | 1 / 1 | 29.85 / 28.32 | −1.53 | 14, +1.56 |
| 5 Jul 2017, 186 | 18 | 1 / 0 | 29.86 / 30.00 | +0.14 | 13, +0.11 |
| 16 Sep 2019, 259 | 50 | 25 / 16 | 22.32 / 23.37 | +1.04 | 42, +2.26 |
| Equal encounters | 82 | 27 / 17 total | 27.34 / 27.23 | **−0.11** | 69, **+1.31** |

On 182 the two starts came after 27.9 and 6.5 seconds in different
matches. The exposed and control counts tie but the waits differ.
Pooling all 82 comparisons gives a 0.41 s saving. Leaving one group
out of the planned equal-group score gives −0.69 to +0.59 s. B was
earlier 20 times, later 16 and tied 46. The older cue did better on
average, with different matches. This is no evidence for a prompt
response to sound.

Of [24,454 grid points](../../experiments/buzz-wait/output.txt),
725 met the history rules, 180 had a recent cue, 98 of these had
no eligible control and all 82 matches had follow-up. Groups 199
and 255 lost all usable minutes on at least one required tag under
the [sonar screen](norway-heading.md). The retained 244a and 245a
minutes did not overlap. These are six reused groups, including the
255 and 259 deployments of T-2066. Multiple windows do not give
additional independent encounters.

## What can upset the comparison?

- **Missing trains.** On fixed matches, a single missed B start per
  group in an empty window, anywhere on either side, allows **−1.58
  to +1.36 s**. This bound allows zero delay. It leaves histories
  unchanged. Deleting every fifth BUZZ throughout both lists and
  rematching gave −0.44 s in 70 comparisons. No positive-duration
  BUZZ? labels entered on these tags. Neither check estimates actual
  sensitivity to faint trains.
- **Timing.** Moving A by −5 or +5 s gave −0.83 or +0.37 s.
  [After scoring](../../experiments/buzz-wait/follow-up.md) we checked
  the warning that 259a might run up to 150 s slow. Advancing that
  device in both roles by each whole second from 0 to 150 gave
  [−2.46 to +8.85 s on 259](../../experiments/buzz-wait/clock.txt).
  At 47 of 151 settings the three-group saving reached 1 s. These
  are scenarios, not probabilities or estimates of the correct clock.
- **Neighbouring windows.** In 57 of the 82 matches the control window
  ends at the forecast. Its final ten seconds already have to be
  clear of B buzzes for that forecast to qualify. Leaving a 30 s gap
  between windows after scoring retained 3, 7 and 26 matches, saving
  −7.83, 0 and −2.80 s respectively. This selection can distort the
  contrast even when no prediction uses the future.

[Burslem, Miller and Isojunno's S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
provides the field teams' annotations. We can replay a prefix of those
labels. We cannot establish when a live detector could classify them,
who made each sound or whether it reached B. An unmarked window
can contain an undetected buzz. A useful next test needs synchronized
tags with direct arrivals, blinded recovery of weak trains and separate
control windows in the same hunting phase on new encounters.

## Could a start fit in the earlier window?

In [#4606](https://github.com/DenisSergeevitch/whales2human/pull/4606)
@gdjjsi728-afk with OpenAI Codex [checked the same 82 pairs](../failed/buzz-opportunity.md).
Matching on time since B's last buzz ruled out any start in 38 controls.
Counting only delays allowed by that rule and the ten clear seconds
left 20 vs 17. Requiring the actual burst to fit and pass the copy
screen left 14 vs 17 in a later check. A separate forecast made at
each eligible time lost to history alone on the recorded clocks.
The waiting-time result remains inconclusive.

[Allowing for sound travel](buzz-reach.md) in the forward forecast changed 91 cue flags but only six probabilities on the reported clocks. The adjustment needed at least ten. All six were on 16 September 2019.
