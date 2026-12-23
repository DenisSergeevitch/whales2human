# T02 · Does the later voice follow the first voice's click intervals?

**Retire the one-fifth adjustment.** During overlapping codas,
using the earlier voice's latest interval cut the later voice's
forecast error by only **0.098 ms** on seven later dates. It helped
on two and hurt on five. In a separate count the two voices sped up
or slowed down together 115 times in 189 comparisons. Reassigning
the first voice's changes gave 114.67. Smaller or more selective
adjustments remain possible.

@artkruglov with OpenAI Codex · [#1513](https://github.com/DenisSergeevitch/whales2human/pull/1513)
· [Shared rhythm](../current/shared-rhythm.md) · [Plan before scoring](https://github.com/artkruglov/whales2human/blob/63ff0674b6334668fbd46a5aa79e32c384aeb66f/experiments/follow-gap-plan.md)
· [Additional checks](../../experiments/follow-gap-checks.md) · [Reproduce](../../experiments/README.md#following-an-interval-during-overlap)

## What would following sound like?

A coda is a series of clicks. [#1413](../current/yield-turn.md)
found frequent overlap when two voices were due together. Here we
use **all qualifying overlaps**, without selecting on predicted
starts. [#11](overlap.md) tested disruption of an ongoing series.
[#435](overlap-tempo.md) asked about overall slowing and
[#451](../current/click-avoidance.md) about avoiding a collision.
Here a short interval should pull the next gap shorter and a long
one should pull it longer.

Call the first local role A and the next distinct role B. From
B's third click on, forecast its very next interval. Stop before
a third series starts. Take the latest A gap that ended at least
50 ms before this B click, at most 350 ms earlier and after B
started. A must also have a preceding interval. This lead refers
to arrivals on one recorder. It does not measure reaction time.

- **B alone.** Find the 21 most similar openings at the same click
  number on the early dates, excluding the entire date being scored.
  Compare all log intervals so far by Euclidean distance. Take
  the median next gap, using fewer neighbors if necessary and B's
  last gap if none. No final count or coda type enters the forecast.
- **Fresh.** Move that prediction one fifth of the distance toward
  A's latest eligible gap, up to 10 ms in either direction.
- **Older.** Apply the same move using the immediately preceding
  A gap. Shared pace or similar rhythmic patterns might make
  an earlier interval equally useful.

## Two examples with the same correction

On 12 April 2016, B's second interval was 283.2 ms. The opening
forecast was just 166.8 ms. A's latest interval was 298.2 ms.
Moving up 10 ms helped, yet the actual next interval was **297.4 ms**.
Simply repeating B's own last interval did far better. An apparent
gain can reflect a poor starting forecast (S19A lines 3123–3124).

On 12 May 2016, B and A had nearly identical gaps of 440.3 and
441.5 ms. B then shortened its gap to **180.9 ms**. Adding 10 ms
to the opening forecast of 205.3 ms made the error worse. Those
are local roles 3 and 2, with no focal credit (lines 3785–3786).

## Where did the forecasts work?

All [Assayag et al. and DSWP S19A](../../SOURCES.md#s19a-retagged-deployment)
dates were used previously. This is exploratory. The first seven
follow the [development split](../../experiments/README.md#which-recordings-count).
They supply the reference library. All tags of a date stay together.
Early forecasts leave that date out. Later ones use the full early
library. Absolute errors in ms are averaged within a pair of codas,
then across pairs on a date, then equally across dates. Lower is better.

| Date | Gaps | Pairs | B alone | Older | Fresh |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 48 | 24 | 42.797 | 42.761 | 43.184 |
| 2014-04-24 | 5 | 4 | 29.662 | 39.662 | 29.900 |
| 2014-04-29 | 13 | 9 | 21.093 | 16.649 | 14.837 |
| 2015-03-02 | 206 | 149 | 37.361 | 42.105 | 39.406 |
| 2015-03-19 | 53 | 29 | 22.103 | 22.859 | 22.798 |
| 2015-03-26 | 121 | 64 | 20.979 | 25.051 | 23.916 |
| 2015-03-31 | 149 | 78 | 16.915 | 20.044 | 18.823 |
| **Early** | **595** | **357** | **27.273** | **29.876** | **27.552** |
| 2015-04-01 | 57 | 20 | 16.577 | 16.012 | 15.198 |
| 2015-04-07 | 4 | 3 | 3.490 | 3.958 | 4.234 |
| 2015-04-10 | 47 | 29 | 14.525 | 16.443 | 14.713 |
| 2016-04-12 | 31 | 23 | 129.931 | 122.328 | 122.080 |
| 2016-04-24 | 2 | 2 | 6.298 | 4.432 | 6.438 |
| 2016-05-12 | 44 | 24 | 11.683 | 17.516 | 15.567 |
| 2016-05-13 | 4 | 3 | 10.795 | 17.462 | 14.386 |
| **Later** | **189** | **104** | **27.614** | **28.307** | **27.517** |

The later sample cleared the minimum of 50 pairs and five dates.
We required at least 0.5 ms gain over each rival, positive early
and after each date deletion, with one-sided date sign flips
at most .05 for each. Against B alone, the gain ranged from
**−1.195 to +0.761 ms** on dropping a date (negative without
12 April), with 60/128 flips at least as large. Against older,
the gain was 0.791 ms (+0.410 to +1.257), 18/128 flips.
The update also lost to B alone on the early dates. Even though
it helped on 108/189 individual later intervals, those intervals
are clustered and their errors differ in size.


## How did the controls change the answer?

Of 3,933 marks in 235 sections, 3,698 adjacent pairs were possible.
Set aside 25 invalid or unknown pairs, 1,403 same-role pairs,
1,350 without ordered overlap and one tied start. In 919 remaining
pairs, 136 positions were at or after another start and 1,188 lacked
a usable A gap. Of 1,977 forecasts, 502 had no next marked B click,
including 90 where A continued. For another 691 A had already
ended. That leaves **784 gaps in 461 pairs**. Scoring requires
a marked continuation of B and an A click after issue. Both
conditions are retrospective. Missing clicks cannot establish silence.

| Later check | Gaps | Pairs | B alone | Older | Fresh |
| --- | ---: | ---: | ---: | ---: | ---: |
| A continues through B's next click | 111 | 62 | 30.565 | 29.694 | 29.852 |
| No requirement for A to continue | 341 | 160 | 27.955 | 27.472 | 27.330 |
| Both cue clicks after B starts | 161 | 89 | 28.265 | 28.264 | 27.205 |
| First eligible position per pair | 104 | 104 | 26.845 | 27.042 | 26.658 |
| Starts over 50 ms apart | 171 | 93 | 28.078 | 29.251 | 28.560 |
| First eligible tag name per date | 97 | 49 | 27.899 | 28.539 | 28.125 |
| Strict labels and separation | 83 | 55 | 23.583 | 24.154 | 23.621 |
| A moves 50 ms earlier | 177 | 94 | 30.447 | 30.893 | 29.720 |
| A moves 50 ms later | 173 | 94 | 26.304 | 27.244 | 26.586 |

The full-interval check was added after scoring. It gained 1.060 ms
later yet lost 0.941 ms early. Requiring overlap through the target
also reversed across groups. Moving A within the original adjacent
pairs changed which A gap was available at 160 retained positions
for −50 ms and 163 for +50 ms across all dates. The two shifts
lost 146 and 182 positions and added 86 and 144 respectively.
In 71/784 positions the starts were within 50 ms, so even the
role order is sensitive. These shifts illustrate sensitivity. They
are not estimated bounds on propagation.

- Rotate A gaps within section, ordered roles and B click number.
  Across all cyclic shifts including identity, 111 later positions
  could move. Mean error was 27.630 ms vs 27.517 recorded.
  Only 43 later positions on four dates allowed a control gap
  of A starting after B's target ended. Errors were 59.130 alone,
  58.823 fresh and 59.796 using that future gap. On 61 early
  positions, 27.637, 30.759 and 30.717 respectively.
- Trying weights 0 to 0.50 by .05 with the same cap on early dates
  selected zero. In a sensitivity check, shift each target 5 ms
  in the direction of A's gap relative to B's forecast, holding
  all features fixed. The fresh gain over B rises to 0.884 ms early
  and 1.442 later. This checks the score's response to a planted
  shift. It gives no biological detection limit.

### Did the two voices at least change in the same direction?

**Post hoc.** Compare A's latest eligible gap to its previous one,
and B's next gap to B's last. Both got longer or both got shorter
in 338/595 early cases vs 342.70 expected by rotating A changes
as above. Later this was 115/189 vs 114.67. With pair and date
weighting the rates were 67.06% vs 67.82% early and 51.84% vs
51.55% later. Changes in B completed before A's cue ended
also matched 26/42 times vs 25 expected later. These signs ignore
the size of changes and are sensitive to very small timing errors.

On 12 April 2016 the median B forecast was 176.3 ms, the median
actual gap 296.9 ms. We therefore tried other comparisons after
seeing the miss. Using five neighbors gave 25.570 vs 25.403 ms
later. Adding completed earlier series of B in the same section
before A began gave **25.193 vs 25.344**. Repeating B's last
interval gave 36.522 vs 36.019. Moving by one fifth of the *change*
between A's last two intervals gave 26.356 vs 27.273 alone early
and 28.164 vs 27.614 alone later. No change to the original decision.

## Which voices and recordings?

The strict check drops missing focal fields, competing role-1
credits on another tag, A and B clicks within 2 ms and any other
series intersecting the pair. Look for both codas on another tag
that day using equal click counts and all gaps within 2 ms,
requiring unique matches in both directions and the same order
and overlap. Of 24 pair views with a match, only four had opposite
focal credits for both series with no disputed or missing credit.
These are **two possible exchanges on 1 April 2015**, S19A lines
2675–76 and 2745–46, then 2684–85 and 2754–55. Six positions
across both views gave 5.647 ms alone, 2.221 older and 2.512 fresh.
Matching timing cannot independently establish two sources.

With B credited as focal and undisputed, we checked the 23
[Jacobs et al. S06 files](../../SOURCES.md#s06-depth-and-posture)
using the [same clocks and release buffers](own-start.md).
For the 80 usable later gaps, median RMS change between successive
three-axis acceleration samples over one second rose from .0108
before A started to .0227 before the forecast. Split at the early
median before A (.02056 among 167 gaps). Fresh vs B alone gave
22.998 vs 22.287 ms on 66 lower-activity positions, 52.034 vs
53.414 on 14 higher ones. Both early subgroups lost. Samples at
10 or 12.5 Hz, possible filtering delays and uncertain attachment
limit the comparison. Movement can include the clicks themselves.

[Sharma et al., CETI and DSWP S01](../../SOURCES.md#s01-dominica-dialogues)
gave 755 gaps in 440 pairs. On 155 later gaps the error rose
from 9.771 to 11.027 ms. [Gero and DSWP S81A](../../SOURCES.md#s81a-april-annotations)
reproduced the S19A scores. Both reuse encounters. Do not pool.
Individuals may also recur across dates.

For [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
we read all 30 May 2018 sheets and matching file lengths (847 marks).
Drop repeated sw140b 19, 21 and 26 (89 marks). Of 94 overlaps,
40 pairs gave 64 gaps. On 20 May the fresh move helped (22.657
to 20.141 ms, 53 gaps), on 23 May it hurt (76.468 to 80.666,
11 gaps). The mean rose from 49.563 to 50.404. Also removing
140b 27 and 143a 8 left 48 gaps, 56.066 to 59.565.
The nonfocal category can include several animals.

For both endpoints of A's latest and B's next interval, nine
positions had a competing mark within 8 ms. Of the rest, 21 passed
the [local peak check](../../experiments/before_final_audio.py)
at all four clicks vs zero 24 ms earlier and five 24 ms later.
Use unclipped 60 kHz mono samples, peak first difference within
±4 ms at least three times the local median across 12 nearby
windows at offsets ±16 to ±56 ms by 8 ms. Only two positions
on 23 May survived. Equal-date errors were 116.915 alone,
112.757 older and 116.244 fresh. Peaks cannot rule out echoes,
masking or misattribution.

[Remote S62R](../../SOURCES.md#s62r-remote-codas) has 1,184 anonymous
marks in 33 clips. The 1,501 [WhAM S07 clips](../../SOURCES.md#s07-wham-clips)
also lack the required paired role histories. We used the
[earlier coverage audit](../current/yield-turn.md#which-recordings-could-answer-this)
for the remaining catalogs and reports. [Foraging trains](../current/side-by-side.md)
are a different signal class.

Codex implemented the plan and an independent reconstruction using
the same CSVs. The second calculation recovered all 784 forecasts
from truncated histories and verified their targets separately. Changing later marks left the forecasts fixed. A clean
replay matched the output and private logs byte for byte.

**Next test.** On new synchronized recordings with both animals
localized, find openings where A departs unexpectedly from its own
typical pattern. Require the direct arrival at B to precede the
tested interval by a measured margin. Match B's earlier rhythm,
movement and social context and test whether the same change was
already underway before that arrival.
