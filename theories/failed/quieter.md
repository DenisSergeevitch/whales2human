# Does a second whale make faster clicks quieter too?

**The forecast failed.** In 196 feeding buzzes on two Norwegian tag
pairs, knowing how one whale adjusted the level of its clicks made
81 forecasts closer and 115 worse. Even the best positive adjustment
chosen after seeing the answers could not save the required 1% on
either deployment.

T-243 · @Waland2 with OpenAI Codex · [PR #243](https://github.com/DenisSergeevitch/whales2human/pull/243)
· [Plan and decisions](../../experiments/quieter-plan.md)
· [Replay and every miss](../../experiments/README.md#click-levels-and-gaps)

## What is a match?

In a rapid series of feeding clicks, take three in a row. Suppose the
first gap lasts 30 milliseconds and the second 25. Is the third click
quieter on the whale's own recorder than the second? Count that as a
match. A longer gap and a louder click also match. Give ties half
credit. **Q** is the fraction matched in the first four seconds.
Measure each whale relative to itself. Tag placement affects absolute
levels.

[Isojunno and Miller](../../SOURCES.md#s243c-individual-buzz-clicks)
studied level and click rate in half-second bins. We used their individual
detections to ask whether a relationship between consecutive gaps and
levels carries from A to B. [#195](https://github.com/DenisSergeevitch/whales2human/pull/195)
tested levels during sparring. [T-119](buzz-peaks.md) and
[#236](https://github.com/DenisSergeevitch/whales2human/pull/236) use
the Norwegian archive for movement questions.

At the marked start of B's buzz predict Q for that buzz. A's most
recent qualifying buzz ended 30–600 seconds earlier. B's previous buzz
P had to end within ten minutes. **History** uses P's Q, click count,
variation in gaps and levels, motion, depth, duration, quality and time
since it ended. **Context** adds corresponding measurements for A
except Q, plus depth difference. A shared prey layer could affect both
hunters. We estimated how much agreement to expect from A under the same
conditions. An extra ten percentage points of agreement in A raised
the forecast for B by one point, and a shortfall lowered it symmetrically.

## A miss followed by a hit

On the July 5 deployment, `sw17_186a_62` had 49 matches out of 69.
The update raised all three forecasts below. Each row refers to another
buzz from the **same** recipient. Only the first was the next marked start.

| B after A ended | Matches + half ties / triples | Actual Q | Context | With A | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| 186b_51, 57.7 s | (26 + ½) / 72 | .368 | .420 | .439 | Worse |
| 186b_52, 206.7 s | (19 + 1½) / 83 | .247 | .431 | .454 | Worse |
| 186b_60, 448.2 s | (45 + ½) / 78 | .583 | .426 | .451 | Closer |

A single A could be used up to 13 times. Counting only the first
eligible B for each A still raised error, .009342 → .009481 on 90.
In a stricter **post hoc** check P ended before A finished and neither
tag had another marked start from A's end until B. The update helped
only **10 of 31** and raised error on both dates, .008327 → .008934
and .013657 → .013749. Missing marks cannot establish silence.

## How much did the cue add?

Fit once on three tags deployed July 18, 2005. The
[frozen scorer](https://github.com/Waland2/whales2human/commit/9ceaa3d694bc4755c5992a8a06bd67e54ed31056)
kept each 2017 pair together through midnight. These dates were reserved
for this exploratory rule and reused from previous studies. Mean squared
error weights buzzes equally within recipient, recipients equally within
deployment and deployments equally. Lower is better.

| Deployment | B / distinct A | 2005 mean | Repeat P | History | Context | With A | Closer / worse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 fit | 315 / 127 | .008221 | .013689 | .007122 | .006650 | .006780 | 135 / 180 |
| July 1 | 62 / 33 | .006865 | .012204 | .008863 | .008962 | .009248 | 26 / 36 |
| July 5 | 134 / 57 | .006388 | .013917 | .008682 | .008801 | .008783 | 55 / 79 |
| Both tests | 196 / 90 | .006627 | .013060 | .008773 | .008881 | .009015 | 81 / 115 |

The constant 2005 mean (.43869) beat all four alternatives on both
dates. Adding A's unexpected agreement raised Context error 3.19% on
July 1 and saved 0.21% on July 5. For a weight w, the saving is
`2w mean(r e) − w² mean(r²)`, where r is A's unexpected Q and e is
actual B minus Context, using the same weights. Even with hindsight the
best nonnegative w was zero on July 1 and .05886 on July 5, saving at
most **0% and 0.4063%** with these inputs and this baseline.

Only 186a improved. Omitting the largest recipient, 186b (98 forecasts),
turned the combined loss into a .000115 saving. Dropping any single
donor buzz or UTC hour left a loss. Rotating A's scores within donor
tag kept all uses of each buzz together. **770/999** rotations did at
least as well as the actual pairing (plus-one tail .771). The central
95% of rotated savings ran from −.000277 to +.000179. This describes
a timing control that can disrupt local conditions. Two test deployments
give little precision about new encounters.

## Attempts to break the result

| Check | B | Context → with A |
| --- | ---: | ---: |
| All three pass authors' fine filter | 36 | .005452 → .005723 |
| No competing tagged buzz within 5 s of any prefix | 123 | .009041 → .009199 |
| P ended at least 30 s earlier | 130 | .011235 → .011347 |
| Shift A clock −15 s / +15 s | 200 / 194 | .008855 → .008926 / .008478 → .008675 |
| Discard gap changes under 1 ms | 144 | .019089 → .018891 |

The small fine-filter gain in training reversed on both test days.
Only five July 5 forecasts passed that filter. Removing small changes
helped the combined score but hurt July 5 (.014004 → .014618).
These checks kept the original failure criteria.

**Order matters inside a buzz.** In the same runs of four clicks,
level changes agreed more often with changes in the two gaps *following*
those clicks (.622) than with those preceding them (.444). This timing
control gave a small combined forecast gain (.010998 → .010902) but
lost on July 1. A level-dependent detection time could shorten one
measured gap and lengthen the next. We cannot infer a physical mechanism.

To check indexing, we reconstructed 25,195 complete half-second maxima
from individual detections across all seven tags. All matched the
[binned release](../../SOURCES.md#s101b-buzz-tables). Where moving levels
one row either way gave three distinct candidates, the stored order won
5,391 of 5,391 times. Both releases could still share an upstream error.

Whole-buzz summaries differed. Of 1,282 marks, 1,032 maxima matched,
236 published peaks occurred below the raw maximum and 14 were unavailable
(12 missing and two negative infinities). Filtering may differ. Only
`sw17_186a_162` among the 278 distinct test prefixes had an unavailable
peak. The individual detections were present. Excluding its two uses,
as P for 186a_163 and as A for 186b_227, erased the small July 5 gain
**post hoc** (.008490 → .008495). We retained both.

## Coverage and limits

| Sequential exclusions | 2005 | July 1 | July 5 |
| --- | ---: | ---: | ---: |
| Audited marks | 586 | 230 | 466 |
| Beyond pair cutoff | 0 | 63 | 29 |
| No recent P | 56 | 44 | 39 |
| No qualifying A | 200 | 45 | 216 |
| Inadequate A or P prefix | 8 | 11 | 33 |
| B under four seconds | 5 | 1 | 11 |
| B under 20 usable triples | 2 | 4 | 4 |
| Scored | 315 | 62 | 134 |

Use [recording origins](../../SOURCES.md#s148m-norwegian-minute-records)
and [2017 cutoffs](../../SOURCES.md#s101t-paired-tag-times) via
[T-119](buzz-peaks.md#which-buzzes-were-actually-in-the-past).
The test prefixes on B contained 21,936 detections and 21,239 overlapping
triples. Keep unclipped triples with both gaps 12–200 ms at 0.1 ms
resolution. A skipped triple never joins separated clicks.

Separate instruments and the authors' audits identify putative sources
independently of agreement. Echoes and clicks from untagged animals can
remain. The 30 s margin allows for clock and travel uncertainty without
establishing reception. Selection requires an audited buzz and usable
follow-up. B may already be pursuing prey at prediction time.

**Next test.** On new pairs with measured separation, record the clicks
arriving at B and the prey layer. Mark individual peaks independently
of level, and forecast B's first adjustment from the pre-arrival record.
The present failure concerns a particular forecast of hunting clicks.
It cannot decide whether the animals communicate.
