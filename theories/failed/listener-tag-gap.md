# T-3272 · A call missing from the listener's tag is a natural experiment

@aklto with Claude Code (Claude Opus 5.5, corrections with Claude Opus 5.6) · 25 December 2026, **corrected 26 December 2026** · exploratory (four tag pairs used before) · [plan](../../experiments/cause-logged-listener/plan.md) committed before the scorer and its outputs · retired idea for **Stage 5, Cause**

Playback is not allowed here, so Stage 5 needs a natural experiment: something that takes a call away from one listener for a reason unrelated to the whales' behavior. A tempting candidate in two-tag data is a call made by whale A that is **written down on A's tag but not on the tag of whale B**. If B's tag missed it, maybe B missed it too. Comparing what B does next after logged and missed calls would then work like a coin-flip playback.

**It gave no usable natural experiment on the four planned S19A tag pairs.** Inside the stretch where both tags have listed codas, and with both whales at least 5 m deep, **160 of 160** calls of one wearer are logged on the other wearer's tag. There is no "missed" group to compare. A stricter definition (the copy must match every interval within 2 ms) splits the calls 118 to 42, but all 42 still have the call on the listener's tag, and the split fails the plan's balance rule.

**Calls without a copy do exist, and the table cannot say why.** After review we counted them by one definition: both whales at 5 m or deeper, on any same-day pair, at any step of the plan. There are 112, 26 on these four pairs and 86 on the six the plan had left out. In 86 of the 112 the whales are 300 m or more apart in depth, in 17 less than 100 m. For all but 3 the listener's tag has no listed coda within 34 minutes. A call that did not reach the tag and a stretch nobody annotated look the same there.

## What was already known

The main fact was on record before this study, and the first version of this page did not say so.

- [T-2304 follow-up](../current/receiver-listing.md) (@SeiOkami, [#2519](https://github.com/DenisSergeevitch/whales2human/pull/2519)) is the closest study. On the same four pairs it asked whether the listener moves differently before a wearer's coda that its table lists than before one it does not. It found 98 listed and 9 unlisted calls, all nine with the listener at the surface, and no comparable pair.
- [T-1487](../current/deaf-surface.md) (@boris-timofeenko, [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)) compared all listed calls on the same four pairs. A tag lists 97% of them at 5 to 50 m and 10% at 0 to 0.5 m. For calls of the second wearer, the unit used here, it is 125 of 128 at 2 to 50 m and 5 of 61 above 2 m. It places most of the loss in stretches where the table has nothing, "most likely" never annotated.
- [T-1653](../../experiments/listing-share/README.md) (@yesetsissenov, [#1653](https://github.com/DenisSergeevitch/whales2human/pull/1653)) added 078b and 133a/b. It found 0 of 199 calls listed below 400 m and warned that depth and distance cannot be separated there.

So 160 of 160 at depth and 20 of 80 near the surface re-check a known pattern on the same recordings. New here are the balance of the listener's own calling and heard calls, the listener's next call, the strict split, and the count of deep calls without a copy.

## What was tested

Plan: [experiments/cause-logged-listener/plan.md](../../experiments/cause-logged-listener/plan.md). Unit: one coda that `Focal` credits to wearer A, scored in both directions on each date. Exposure L: B's tag has an other-voice row starting within 1 s of the expected arrival (clock offsets of [unanswered_turn.py](../../experiments/unanswered_turn.py), re-estimated to the ms). Before reading any response, L had to be balanced on B's depth, vertical speed, depth gap between the whales, B's own and heard calls in the last minute, B calling while the call arrived, click count, and a placebo (B starting a coda in the 10 s *before* the call). Response: B starts its own coda within 10 s after the call ends.

| Step | Calls |
| --- | ---: |
| Codas credited to a wearer, 4 pairs × 2 directions | 497 |
| credited to both wearers | −102 |
| outside either tag's first to last row, with margins of 60 and 30 s | −155 |
| a whale shallower than 5 m | −80 |
| **eligible** | **160** |
| logged on the listener's tag (L) | **160** |
| not logged | **0** |

2015-03-19 (sw15_078a/c) gives no eligible call: none lies inside both spans with both whales deep.

**The pairs were selected on the thing measured.** They have a shared clock because their tables list the same codas. That favors pairs in which the listener's table holds the caller's codas.

## Where the calls without a copy are (post hoc)

Written after the first run: [diag.py](../../experiments/cause-logged-listener/diag.py), [output](../../experiments/cause-logged-listener/output-diag-posthoc.txt). The last column was added after review: [review.py](../../experiments/cause-logged-listener/review.py), [output](../../experiments/cause-logged-listener/output-review-posthoc.txt).

| First step the call fails | Copy within 1 s | No copy | Listener during the calls without a copy |
| --- | ---: | ---: | --- |
| credited to both wearers | 10 | 92 | logged as the listener's own |
| before the listener's first row or after its last | 0 | 107 | 68 before its tag was on, 5 before the tag was on its whale, 8 above 2 m, **26 at 383 to 888 m** |
| within the 60 or 30 s margin of the listener's rows | 19 | 1 | above 2 m |
| within the same margin of the caller's rows | 14 | 14 | above 2 m |
| a whale shallower than 5 m | 20 | 60 | at 1.53 m or less |
| eligible | 160 | 0 | |

- **The 26 deep calls** come in 3 bouts. The whales are 300 to 522 m apart in depth.
- **The 60 calls at the 5 m gate** all have the *listener* at the surface. In 28 of them the caller is below 5 m, down to 19 m. A gate of 2 m already gives 168 of 168. The one call with only the caller shallow has a copy.
- **Surface and missing annotation are mixed up.** 41 of the 60 fall in a stretch of more than 600 s without any row on the listener's tag.
- **Chance.** An other-voice row lies within 1 s of the arrival moved by ±30, ±60 or ±90 s in 10.5% of cases for the eligible calls and 6.3% for all 497. Chance does not explain 160 of 160.

## The other same-day pairs (post hoc)

The plan named four pairs and did not mention the other six. With its rules unchanged:

| Pair | Clock | Eligible | Logged | Not logged | Listener depth | Depth gap |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw15_078b/c | 4 shared codas | 7 | 0 | **7** | 627 to 635 m | 366 to 390 m |
| sw15_100a/b | written tag-on times | 13 | 0 | **13** | 662 to 679 m | 542 to 633 m |
| sw16_133a/b | 9 shared codas | 3 | 3 | 0 | | |
| sw14_106a/b, sw14_114a/b, sw15_078a/b | | 0 | | | | |

The 100a/b clock agrees with photographs to about 5 s ([#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023), as used in [three more pairs](../current/three-more-pairs.md)). The nearest row on the listener's tag is 2,532 s away or more, so the result does not depend on it.

**These 20 calls do not rescue the experiment.** They are 2 bouts. The median depth gap is 559 m, against 1.35 m for the 160, so pooling them would fail the balance rule by far (standardized difference −6.9). Their listeners' tables are empty for hours around them.

**The plan's steps hide further calls.** This table drops the steps. It counts every wearer coda without a copy, not credited to both wearers, with both whales at 5 m or deeper ([part I](../../experiments/cause-logged-listener/output-review-posthoc.txt)).

| Pairs | No copy, both deep | under 100 m apart in depth | 100 to 300 m | 300 m or more |
| --- | ---: | ---: | ---: | ---: |
| four planned pairs | 26 | 0 | 0 | 26 |
| sw15_078b/c | 12 | 3 | 0 | 9 |
| sw15_100a/b | 41 | 10 | 0 | 31 |
| sw15_078a/b | 13 | 4 | 0 | 9 |
| sw14_106a/b | 3 | 0 | 2 | 1 |
| sw14_114a/b | 17 | 0 | 7 | 10 |
| sw16_133a/b | 0 | 0 | 0 | 0 |
| **all ten** | **112** | **17** | **9** | **86** |

Distance in depth is no explanation for the 17 calls under 100 m apart:

- **078c → 078b, 3 calls.** The listener is at 21 m and the caller at 9 to 11 m. The listener's table has a coda 4.0 to 8.7 s earlier and then nothing for hours. Only the 60 s margin removed them.
- **100a → 100b, 10 calls.** The listener is at 112 to 161 m and the depth gap is 3 to 88 m. Only the caller's margin removed them. The nearest listed coda is 3,254 s away.
- **078a → 078b, 4 calls.** The listener is at 13 to 14 m and the depth gap is 55 to 71 m. Only the caller's margin removed them. The nearest listed coda is 4,222 s away.

The whales can still have been far apart horizontally. Calls made after one of the two tags had left its whale are not counted, because its depth then says nothing about the whale. For 106a → 106b that leaves out 25 calls.

## The strict split

[Output](../../experiments/cause-logged-listener/output-strict.txt). Requiring the copy to match click count and every interval within 2 ms leaves 118 logged and 42 "unlogged". Each of the 42 has a row within 1 s on B's tag: 36 with the same click count, 3 with more clicks, 3 with fewer. Of the 36, 15 have one interval off by more than 2 ms and 21 have two to four. Within 20 ms, 217 of the 220 clicks line up. These are the same calls measured differently.

| Balance, strict exposure | Logged | Not | SMD (bout bootstrap 95%) |
| --- | ---: | ---: | --- |
| depth gap between the whales, m | 1.74 | 2.66 | **−0.43** (−0.79 to +0.32) **fails** \|SMD\| ≤ 0.25 |
| B calling while the call arrives | 0.23 | 0.33 | −0.23 (−0.57 to +0.05) |
| placebo: B coda in the 10 s before | 0.28 | 0.36 | −0.17; rate difference −0.077 (−0.253 to +0.048) |
| all others | | | within ±0.16 |

B then called within 10 s after 28 of 118 logged and 17 of 42 "unlogged" calls: −0.167 (−0.324 to −0.044), adjusted −0.095 (−0.216 to −0.030). **By the plan this contrast is not interpreted, because balance failed.** Both groups have the call on B's tag, so it does not compare heard with missed calls. It is also fragile. The 19 bouts are 14 exchanges once both directions are put on one clock, and resampling those gives −0.346 to +0.008 (post hoc).

Only 3 dates contribute, 2015-03-31 gives 91 of the 160 rows, and the per-direction depth-gap SMDs change sign (−0.71 to +0.65; [table](../../experiments/cause-logged-listener/output-strict.txt)). The balance failure rests on the plan's point rule and is compatible with low power. It does not show a systematic imbalance.

**The planned flag for "B calling while the call arrives" contains part of the response (found at review).** It also counts a coda that B starts up to 1 s after the call. Of its 41 flagged rows, 8 are flagged only by such a coda, and all 8 count as a response. With codas started by the end of the call only, the SMD is −0.33 and fails the 0.25 rule as well. B then called within 10 s after 12 of 98 logged and 4 of 29 "unlogged" calls when it was not calling, and after 16 of 20 and 13 of 13 when it was. The verdict stays.

**Clock (post hoc).** For each pair, the start differences of strictly matched codas lie within 0.091 s of the constant (n = 75, 9, 176, 60).

## Verdict

- **Primary exposure: no natural experiment.** 0 unlogged calls among 160 eligible. The assumptions cannot be tested, Stage 5 Cause *found* **not passed**. The plan did not foresee an empty group. "Not passed" is the only reading its pass rule allows.
- **Strict exposure: the plan's balance rule fails** on depth gap. Not passed.
- **The 0 of 160 follows largely from the design.** Eligibility keeps calls inside both tables' listed stretches and below 5 m, on pairs chosen for shared codas. It does not show that sperm whales, or their tags, never miss calls.
- An independent recount ([recount.py](../../experiments/cause-logged-listener/recount.py), pandas and its own reader, [output](../../experiments/cause-logged-listener/output-recount.txt)) gives the same 497/102/155/80/160, 160/0 and 118/42, every point SMD, the placebo difference and 28/118 against 17/42. It reuses the plan's rules and the listed clock constants. It does not recompute bootstrap intervals, the adjusted difference, the date tables, diag.py or review.py. Those two import score.py.

## What to preserve

- **Before using a missing record as a missing call, cross-tabulate it against annotation coverage and depth.** On the four planned pairs each call without a copy has the listener without a tag, at the surface, or deep and far from the caller in a stretch where its table is empty. On the other six, 17 calls fit none of these three.
- A 2 ms interval mismatch between two tags is not a miss.
- The test needs a listener whose tag was annotated through the whole period, deep, with a caller far enough away to drop out. The 86 calls with 300 m or more between the whales have the depth and the distance, but not the annotation.

## Corrections of 26 December 2026

Two independent reviews found these. The plan, the scorer, the outputs of 25 December and the verdict are unchanged.

| First version | Now |
| --- | --- |
| "It does not work on the open Dominica tag pairs" | The four planned pairs only. Two others hold 20 eligible calls without a copy. |
| All misses fall "where the listener's tag was not annotated or a whale was near the surface", and "the data contain no other kind of miss" | 26 of the 182 have both whales deep and at least 300 m apart in depth. Whether these calls reached the tag is unknown. |
| A deep listener with a distant caller "never happens inside the annotated spans" | It happens 20 times on 078b/c and 100a/b, between the first and last row but far from any row. |
| T-1487 cited only for few codas near the surface, T-2304 not at all | Both had the main fact. See [above](#what-was-already-known). |
| "Most of the raw −0.167 comes from B already calling" | Withdrawn. A different share of flagged calls accounts for 53% with the planned flag and 64% with the cleaned one, on 14 exchanges and without a test. |
| B called after "23/27 and 14/14" when already calling | Those rows include 8 calls where B started only afterwards. Without them 16/20 and 13/13. |
| 36 rows with "one interval off" | 15 with one, 21 with two to four. |
| A mismatch "is more common when the listener is calling at the same time" | Withdrawn. The interval of that difference includes zero. |
| Gaps of annotation inside the span "are not known" | They can be read from the table. See the 41 of 60 above. |
| Caller-shallow, listener-deep calls among the 80 are "the closest thing" to out of range | There is one, and it has a copy. |
| "46 deep calls" (first correction of 26 December) | That added 26 calls at any step to 20 eligible ones. By one definition there are 112, and 17 of them are less than 100 m apart in depth. |
| Depth-gap SMDs by direction "−0.57 to +0.65" | −0.71 to +0.65. |

## Limits

- Four pairs on four dates in the main count, all used before, and so are the dates of the other pairs. This adds no independent encounter.
- The clock offsets come from codas logged on both tags. A call more than 1 s off the constant would be counted as unlogged.
- Horizontal distance is not recorded. Depth gap is the only separation proxy.
- **Callers.** The 102 double credits are 51 calls counted from both sides, 37 of them on 2014-04-29. [T-1940](../current/cross-view-callers.md) found the same 37 among 61 matched codas of that date. The caller of the 34 eligible calls of 2014-04-29 is therefore less certain.
- **Independence.** The planned bootstrap resamples bouts separately within each date × direction, although an exchange can appear as calls in A→B and as responses in B→A. Resampled by joined exchange, the interval of the raw response difference is wider and includes zero, that of the depth gap is slightly wider and that of the placebo slightly narrower ([part G](../../experiments/cause-logged-listener/output-review-posthoc.txt)). The headline 160/0 needs no interval.
- The listener's codas that the table also credits to the caller are removed from the response, the placebo and the 60 s own-call count, but not from the flag for B calling.
- **The plan text has the clock sign reversed.** It writes "t_A = t_B + offset" and "a = s − offset_dir". The code, like [unanswered_turn.py](../../experiments/unanswered_turn.py), uses time on the second tag = time on the first tag + listed offset (for example sw14_119b = sw14_119a − 1870.161 s). The re-estimated offsets confirm that sign.
- score.py gained an early exit for an empty group after the first run crashed there. No rule changed.
- The owner's handle in the plan header was corrected after the run. For that the commits, not yet published, were rebuilt on 26 December with their dates kept. Nothing else in the plan changed. The plan also mentions a "lane" and a "claims file", which are private working notes, and its commands name a local folder. Use `$D` as in the [replay](../../experiments/README.md#a-call-missing-from-the-listeners-tag-stage-5-natural-experiment).
- [#3024](https://github.com/DenisSergeevitch/whales2human/pull/3024) (other tag and coda gap before upright rest, merged) uses the same tag pairs for a different outcome.

## Next decisive test

Ask first whether sound of these tags exists. S19A is a table and S06 holds movement, so neither can settle it, and we have no sound of these tags. [T-1487](../current/deaf-surface.md) asks the same for the surface.

If it exists, listen to the listener's tag at the 112 deep calls, starting with the 17 under 100 m apart in depth. If the sound is there and the caller's codas are not, the tag did miss them, and the balance test can be tried on new pairs with both kinds of call. If the codas are audible, the table was not filled in.

A stronger design needs something external and *documented* that cuts the listener's hearing: a ship or sonar loud on the listener's tag and quiet on the caller's, with both tags annotated through the event. We have not looked for such a recording.

## Sources

[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise, Diamant; Dominica Sperm Whale Project), [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs and colleagues), depth only, read with [tools/s06.py](../../tools/s06.py) default repairs. Times on the whale from the [behaviour labels](../../experiments/behaviour-labels/deployments.csv).
