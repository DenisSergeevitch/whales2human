# T-1574 · Blue whale B-call pitch, measured again from the sound

25 December 2026 · @GusevV1987 with Claude Code (Opus 5.6) · [#2917](https://github.com/DenisSergeevitch/whales2human/pull/2917) · a recalculation of [@crimeacs's result](../../../discoveries/other-whales.md) on the same recordings. An agent did this work. No person has checked it.

**What was seen.** The whole recount is exploratory: we had read @crimeacs's results before we measured. B calls are long, low, slowly falling tones, part of the blue whale's song. In @crimeacs's detector table their pitch in Monterey Bay falls by 0.24 Hz a year. We read 652 random hours from MBARI's original files, found the calls with another program and measured their pitch without a list of allowed pitches. Measured in several other ways the pitch also comes out falling, by **0.20 to 0.27 Hz a year** between autumn 2015 and autumn 2026. Every 95% range in the first table below stays under zero.

**The verdict by our own plan is "undecided".** The plan first asks whether blind readers confirm at least 85% of the calls that *our* finder lists. They confirmed 79.5%. When this mark is missed, no later step can change the verdict. So by this plan the check settles none of three things: whether the pitch really falls, how fast, and how much of the published number comes from the detector. The plan did not say exactly which answers of the readers confirm a call. [We say below](#the-verdict-step-by-step) how we counted and what the other way of counting gives.

**The 33 published sample calls.** In 32 of them blind readers saw a B call starting within 4 s of the marked moment. The [last one](#the-33-sample-calls) starts earlier. The readers were AI agents. The independent human verification that the parent page asks for is still open.

The recordings are the same as in the published table, so this is not new evidence that the fall happens. It says nothing about other places, the cause, or whether whales listen to the pitch.

**Added later** marks every comparison, measure and limit on this page that our plans did not name. Unless the place says otherwise, it was chosen after its results, or results close to them, had been seen. Rates cited from other authors are context and carry no label.

## The answers side by side

Hz a year, straight line through 11 autumns (2024 has no September or October sound), with 95% ranges.

| Way of measuring | Hours | Change per year | 2015 | 2026 |
| --- | ---: | ---: | ---: | ---: |
| Published: @crimeacs's table, all 638 days | | −0.240 (−0.262 to −0.218) | 45.57 | 43.10 |
| Published table, in our random hours | 411 | −0.238 (−0.260 to −0.215) | 45.48 | 42.91 |
| Our finder, 1 s after the start, looser list | 570 | −0.233 (−0.271 to −0.194) | 44.95 | 42.67 |
| Our finder, middle of the call, looser list | 570 | −0.199 (−0.235 to −0.162) | 43.64 | 41.66 |
| Our finder, 1 s after the start, strict list | 408 | −0.270 (−0.299 to −0.240) | 45.14 | 42.30 |
| Our finder, middle of the call, strict list | 408 | −0.232 (−0.256 to −0.208) | 43.71 | 41.25 |
| No finder: the hump that the calls leave in the average spectrum | 638 | −0.235 (−0.267 to −0.202) | 43.67 | 41.21 |
| Added later: read off the pictures by three blind readers, 1 s after the start | | −0.270 (−0.285 to −0.255) | 45.56 | 42.58 |

"Hours" counts those with 3 or more calls, of 638 that could be used. Our finder gives every call a score. The looser list holds 26,069 calls, the strict one the clearest 11,139 of them. The pictures were planned, but not this line through the pitches read off them. It stood in a counting program of ours before our tables existed. It uses 380 confirmed pictures of both lists, which show 378 different calls. Two calls were drawn from both lists.

In the same hours our middle pitch and the published pitch move together: the difference between them changes by +0.009 Hz a year (−0.011 to +0.028) on the looser list and by +0.001 (−0.014 to +0.017) on the strict one. The published pitch and our pitch 1 s after the start drift apart a little: −0.025 (−0.049 to −0.001) and −0.035 (−0.058 to −0.012).

## The verdict, step by step

[Plan v2](plan-v2.md) has one verdict and a fixed order. The first step that applies decides.

| Step | It applies when | What we found |
| --- | --- | --- |
| 1. **Undecided** | the error of our finder on added calls of known pitch drifts by year, and the range of this drift is not inside ±0.02 Hz a year for the pitch used, **or** readers confirm fewer than 85% of our own calls | Error, one value for each hour (added later): start +0.003 ± 0.008, middle −0.001 ± 0.002, inside. From every call, as we counted first: +0.002 ± 0.007 and −0.001 ± 0.002, inside too. Readers: 79.5%, below 85% (added later: its 95% range is about 74 to 85). **The step applies. The verdict is "undecided".** |
| 2. Cannot be reproduced | our own slope is not below zero with its whole range, for the start **and** for the middle pitch, **or** the slope of (ours minus published) in the same hours lies wholly outside ±0.05 for both pitches | Neither: all four own slopes lie below zero, no difference lies wholly outside |
| 3. The fall is there, its rate is not settled | neither of the two differences lies wholly inside ±0.05, **or** our slope is more than 0.05 from −0.240, **or** that of the published calls in our hours is | None: on the looser list both differences lie inside, on the strict list the one for the middle. Our slopes are −0.199 to −0.270, the published calls give −0.238 |
| 4. Reproduced | none of the above. One named reservation for each of these: | |
| | (a) equal weight for four classes of level moves the slope by more than 0.05 | no: 0.028 or less against our yearly values. Plan v2 does not say which plain slope it means. Against all calls pooled, its second yearly value, it is 0.001 or less |
| | (b) 2017 to 2023, one hydrophone: not below zero, or more than 0.05 away | no: −0.209 and −0.177, strict list −0.232 and −0.200, at most 0.037 from our own slope for all years. Plan v2 does not say away from what. The −0.177 is 0.063 away from the published −0.240, where 0.05 is allowed |
| | (c) hump in the average spectrum: not falling, or more than 0.08 from our middle pitch | no: 0.036 away, strict list 0.003 |
| | (d) day of the year held constant: more than 0.05 away | no: 0.001 or less |
| | (e) gaps or jumps in the files that could hide a wrong clock | **yes**: 8 of 36 joins at midnight look unusual |
| | (f) yearly differences scatter by more than 0.15 Hz after one constant | looser list no (0.14 and 0.09), strict list **yes** at the start (0.16), no in the middle (0.07) |

Steps 2 to 4 are filled in so that a reader can see the numbers. They have no vote here.

**What counts as confirmed.** This rule decides the verdict, and the plan does not spell it out. The readers could answer "a B call starts here" or "a B call, but starting elsewhere". We count only the first. No plan says so. The program that counts the answers, [check.py](check.py), had this rule when we saved it at 02:51:41 UTC. The pictures were drawn by then, and we had opened one sheet with six of them. Two of the six are calls of ours that later got the answer "elsewhere". The first of the readers answered at 02:52:00. An earlier counting program, which we did not use, gives both shares and does not say which one the 85% is about. Of our 220 pictures 179 are confirmed. Of the other 41, 37 have the answer "elsewhere", 2 "another whale", 1 "nothing", and 1 had no majority. If "elsewhere" confirmed a call too, the share would be 99% (strict list 108 of 110) and step 1 would not apply. We do not use that reading: the readers also saw a B call elsewhere in 8 of the 22 moments that we had chosen because no list has a call there.

**Which list counts.** The strict list was meant to be the main one. Readers confirm 91% of it (100 of 110 pictures; 92.4% when weighted by the calls of each year). But the plan says: if a year has fewer than 15 hours with 3 or more calls, take the looser list for all years. 2023 has 11 on the strict list, and 37 on the looser one. This rule was written before the sampled hours were opened. It was applied with both sets of slopes in view, before the first picture of a sampled hour was drawn ([note](plan-v2-note.md)). The note says "before any picture was drawn". That is not exact: the readers' example sheet, from pilot sound, was drawn before it.

Other marks set in advance, with no vote in v2's verdict:

| Mark | Looser list | Strict list |
| --- | --- | --- |
| Single calls: the published pitch within 0.5 Hz of ours in 90% of pairs, after one constant (v1 for the start, v2 for both) | middle met, 91%; start **missed**, 71% | middle met, 92%; start **missed**, 72% |
| Single calls agree more often than calls of the same hour mixed up (v2; the way of mixing was changed, [both ways](#added-later-what-the-published-start-pitch-may-follow) are given) | met: 71% against 58%, 91% against 71% | met: 72.4% against 60.3%, 91.6% against 72.5% |
| One constant for the whole table of at most 0.5 Hz (v2) | **missed**: start 0.52, middle 1.85 | **missed**: start 0.52, middle 1.85 |
| 80% of the published detections are B calls (v1) | met: 89% have one starting there | the same |
| Error on added calls: at most 0.02 Hz for every Hz of true pitch (v1) | met: −0.004 ± 0.006 and 0.000 ± 0.002 | met: +0.004 ± 0.006 and +0.002 ± 0.001 |
| The other tones of the call fall in proportion (v1) | near 29 Hz met: −0.135 (−0.171 to −0.098), where two thirds of the main tone's fall would be −0.16. Near 15 Hz **missed**: +0.072 (−0.077 to +0.221) | the same |

**What plan v1 would have said.** v1 pools all calls of a year, in hours where both lists have a call, and asks that every year agrees within 0.25 Hz after one constant.

| v1, start pitch | Looser list, 478 hours | Strict list, 454 hours |
| --- | --- | --- |
| Slope of (ours minus published), to lie inside ±0.05 | −0.021 (−0.044 to +0.003), met | −0.029 (−0.046 to −0.013), met |
| Years more than 0.25 Hz off after the constant of the single calls (−0.52) | **missed**: 2021 (−0.34), 2023 (−0.45), 2025 (−0.35) | **missed**: 2025 (−0.28) |
| Added later: the same after the mean difference as the constant | **missed**: 2023 (−0.26) | met |
| Our own slope in these hours | −0.260 (−0.279 to −0.241) | −0.269 (−0.290 to −0.248) |

By v1's words this is "trend reproduced, details not" on both lists: the slope agrees, single calls and years do not. Its "undecided" does not apply, because the added calls pass and the pooled ranges are narrower than 0.05 either way. (v1's second value, the mean of day means, has a range of ±0.065 on the looser list.) Its "cannot be reproduced" does not apply either: our ranges lie below zero, the slopes differ by less than 0.05, 89% of the published detections were confirmed where 80% was asked, and the confirmed ones alone give −0.253. v1 names the start pitch only. In the middle of the call no year is off, on either list, with the planned constant or the one added later, and the slopes of the difference are +0.010 (−0.010 to +0.029) and +0.002 (−0.007 to +0.012). v2 replaced v1's verdicts before any sampled hour was opened, so v1 has no vote.

## Added later: other sounds in our own looser list

Eight hours lie more than 3 Hz from the median hour of their year ([list](outputs/mine_9.txt)). Every hour with 3 or more calls counts the same, whether it has 3 or 97. Three hours of 2026 weigh most: 17 September 19 h, 22 September 14 h and 25 October 17 h, with 4, 6 and 5 calls. Without these three the slopes are −0.250 and −0.216. The hour with the most odd calls, 13 October 2022 17 h, moves them by 0.002 at most. Most of its 97 look like short units of another animal's song. By their pitch, four of the eight hours hold two likely B calls each beside the false ones. The critics found these hours after scoring, so the planned numbers stay in the first table.

| Looser list | Hours | 1 s after the start | Middle of the call |
| --- | ---: | ---: | ---: |
| As planned | 570 | −0.233 | −0.199 |
| Without hours more than 3 Hz from the median hour of their year | 562 | −0.256 (−0.276 to −0.237) | −0.222 (−0.239 to −0.205) |
| Without hours more than 1.5 Hz from it | 554, 552 | −0.262 (−0.283 to −0.241) | −0.230 (−0.248 to −0.211) |
| Only hours with a published call, whatever the pitch | 477 | −0.261 (−0.283 to −0.239) | −0.227 (−0.244 to −0.210) |
| Median hour of each year in place of the mean | 570 | −0.261 (−0.282 to −0.240) | −0.229 (−0.246 to −0.211) |

The same on the strict list gives −0.27 to −0.28 and −0.24. All this was chosen with the slopes in view, so it cannot repair the missed mark.

## Added later: a third finder

One of the critics made it before opening our programs, but knew the published number. It searches for straight falling lines of 8 s, with no call shape. By the critic's own rule, the median of the hour medians, it gives −0.250 (−0.273 to −0.227) at the start of the line and −0.236 (−0.255 to −0.217) about 6 s into it, from 15,206 lines in 487 hours. The critic also counted lines in the minute before and after each hour, and in some hours that this page drops. With the hours and limits of this page 14,712 lines in 483 hours are left, and the slopes are −0.249 (−0.272 to −0.227) and −0.235 (−0.255 to −0.216). Other cutoffs give −0.22 to −0.26. With means in place of medians the numbers are −0.240 and −0.217, and at the loosest cutoff −0.17 to −0.20. [Program](programs/critic_lines.py), [output](outputs/critic_lines.txt).

## Added later: what the published "start pitch" may follow

It seems to follow the part of the call that we measure 3 to 8 s after the start more than the first second. We did not measure other parts.

**Year by year.** Comparisons by year and call by call were planned. What was added later is the question, the imitation, the count with the start's error added and the change of the step from the start to the middle. In the 7,382 calls on both lists the mean difference between the published pitch and our middle pitch stays between 1.75 and 1.86 Hz in every year. The difference to our pitch 1 s after the start grows from 0.27 Hz in 2015 to 0.63 Hz in 2026.

**An imitation.** A detector that slides one fixed call shape up and down would do this. We imitated one, after an idea and a first version of a critic: the median curve of our loud calls (score 16 or more, every year with the same weight), moved in the same steps of 0.5 Hz along 2,125 shared calls of the strict list (up to 200 a year, seed 1583).

| Compared with the published pitch of the call | Calls | Same step | At most one step off |
| --- | ---: | ---: | ---: |
| One fixed shape of 8 s (its median offset is zero) | 2,125 | 1,506 = 71% | 2,084 = 98% |
| One fixed shape of 3 s, as it comes | 2,125 | 779 = 37% | 1,679 = 79% |
| The same after taking off its median offset of −0.5 Hz | 2,125 | 675 = 32% | 1,815 = 85% |
| Chance, first version: the published pitches of the hour in random order | 2,058 | 1,066 = 52% | 1,791 = 87% |
| Chance, second version: every call gets the pitch of another call of its hour, the row before it in our table | 2,058 | 891 = 43% | 1,726 = 84% |
| The same with the call before it in time | 2,058 | 934 = 45% | 1,760 = 86% |

The first version could leave a call with its own pitch, so we made the second after seeing the result. The rows of our table are not in order of time inside an hour, so the last line was added. In the last two lines the first call of an hour gets the pitch of the last. All three leave out 67 calls that are alone in their hour. The single calls speak for the shape of 8 s. The growth by year does not tell the two shapes apart: it is 0.029 Hz a year with 8 s, 0.030 with 3 s and 0.030 for the published pitch.

**Our two pitches, call by call.** This comparison was planned (v2, single calls). After one constant the published pitch agrees with our middle pitch within 0.5 Hz in 91% of calls and with our start pitch in 71%. This settles nothing alone: our start pitch is three times less exact, and with the same error added the 91% drops to 70% (this count was added later). The plan asked for calls paired at random within the hour. Our first version did that and could leave a call with its own pitch: 57.9% and 71.7%, strict list 60.5% and 73.6%. The marks table uses a second version, made after the first was seen: every call gets the pitch of another call of its hour, the row before it in our table. All the counts with mixed-up calls leave out the calls that are alone in their hour, 46 on the looser list and 51 on the strict one. With the call before it in time it is 57.9% and 71.5%, strict list 60.4% and 73.7%.

If this reading is right, −0.240 describes the fall of the call at 3 to 8 s. In the shared calls the first second falls a little faster: the step from the start to the middle shrinks by 0.030 Hz a year (0.021 to 0.039).

## What could have made a false fall, and what we found

Two numbers are the pitch 1 s after the start and the middle of the call, both from the looser list, unless a row says otherwise.

| Worry | What we found |
| --- | --- |
| The published pitches come in steps of 0.5 Hz | Rounding our own start pitches to such steps changes the slope by 0.001 Hz a year or less and no yearly value by more than 0.010 Hz. By place between two steps the published pitch is off by 0.03 Hz at most, in all 7,382 shared calls. Our first count left out the 31 calls whose two pitches lie 2 Hz or more apart and did not say so. Without them it is 0.02 Hz. |
| Calls beyond the ends of the published pitch list | 58 of 210,331 published calls sit at an end. By the letter of v1 (our start pitch above 47.25 or below 39.75 Hz) 296 of our 26,069 calls lie beyond the ends, 0.2% to 2.6% of a year. We first counted with our pitch moved to the published scale (+0.52 Hz, not in the plan): 379, 0.3% to 2.7%. Added later: without them the slope of all calls pooled is −0.269 or −0.267, with them −0.257. |
| Other sounds taken for B calls, published table | Of 220 published detections shown blind, 201 have a B call starting within 4 s, 89% when weighted by year and score. The lowest years are 2022 (74%) and 2020 (83%). In the other 19 the readers saw a B call, but none starting there. Added later: in a second look, not blind, a critic and the agent that did this work placed all 19 inside a B call that began 4 to 17 s before the marked moment, five of them in the pause between its two parts. The 201 confirmed ones alone give −0.253 (−0.267 to −0.239). |
| Other sounds taken for B calls, our own list | 79.5% start there, with 2026 (62%) and 2019 (68%) the lowest years. Added later: 93 hours have 3 or more of our calls and none in the published table, 51 of them in 2023, 2025 and 2026. See also [the odd hours](#added-later-other-sounds-in-our-own-looser-list). |
| Louder or nearer calls in some years | All calls pooled: −0.257 and −0.226. Equal weight for four classes of level: the same. |
| Three hydrophones, one after another | The second one alone, 2017 to 2023: −0.209 (−0.244 to −0.174) and −0.177 (−0.218 to −0.135). With a step allowed at each change, all years: −0.196 (−0.286 to −0.106) and −0.167 (−0.250 to −0.083). |
| Different days in different years | Day of the year held constant: −0.232 and −0.199, unchanged. |
| Calls that one of the lists lacks | Our looser list has 84% of the published calls (65% to 94% by year, lowest in 2025 and 2026). The table has 28% of ours (18% to 34%). By level see [below](#calls-that-the-published-table-lacks). Added later: one reason for calls that *we* miss is that our finder asks for a fall of 1.5 Hz or more, and calls have become flatter. The share just above this limit (under 1.8 Hz) grows from 10% in 2015 to 21% to 25% since 2023. |
| A wrong clock or sample rate | See [the hum](#the-hum-as-a-clock) below. The files all have the length of exactly 86,400 s. The headers of 33 of them, three a year, all say 2,000 samples a second and 24 bits. |
| Gaps where files meet | At 1,287 ten-minute marks inside nine days the sound runs on: 67 look unusual by a rule that flags 5% by chance (64), and one of them (22 August 2022) has a larger jump than any place without a mark. At midnight, where two day files meet, 8 of 36 joins look unusual (2 by chance). Some sound may be missing at midnight. That could move the time of a call, not its pitch. No run of zeros or of one repeated value is longer than 3 samples at any mark or join. We did not look for a stretch of sound that is repeated. |
| Our own finder drifts | We put 1,800 calls of known pitch into 22 of the sampled hours, two a year. 124 were left out because our finder lists a real call at that moment, 1,676 were scored. The looser list has 1,203 of them (72%), the strict one 883 (53%). The error changes by +0.003 ± 0.008 Hz a year at the start and −0.001 ± 0.002 in the middle (one value for each hour, both counts in [step 1](#the-verdict-step-by-step)). |
| The same without an hour that this page drops (added later) | One of the 22 hours, 25 September 2019 22 h, is an hour this page drops, because 46% of it is empty. 80 scored calls lie in it, 37 of them wholly in empty sound. Without it 1,158 (73%) and 851 (53%) of 1,596 are found, and all error limits still hold. |
| Our finder's error depends on pitch or level | −0.004 ± 0.006 Hz for each Hz and +0.004 ± 0.005 Hz for each dB at the start, 0.000 ± 0.002 and +0.003 ± 0.002 in the middle. In groups of 2 Hz (their edges were added later) the looser list reads the start 0.09 to 0.26 Hz too low, the strict list 0.12 to 0.30. Both are worst in the lowest group, 124 calls under 38 Hz. In the other groups it is 0.09 to 0.21 and 0.12 to 0.18. In groups of 3 dB the looser list reads it 0.13 to 0.32 Hz too low, worst in the faintest. The strict list has none of the 257 faintest and reads the others 0.11 to 0.18 too low. The looser list has 70% of the calls under 38 Hz, 62% to 64% at 40 to 44 Hz and 81% to 84% at 46 to 50, and 25% of the faintest (8 to 11 dB) against 90% of the loudest (23 to 26 dB). The groups are made without the dropped hour. Each of the 1,596 calls is in one of them ([output](output.txt)). |
| Our finder reports calls that are not there | The plans asked for a count in reversed sound on the pilot only. In the sampled hours, played backwards, the looser list has 7.8% as many finds as forwards, and 11% and 12% in 2025 and 2026 (added later). On the strict list it is 4.2% (in no plan either, but written into our program before our tables existed). In 54 hours of April to June, when song is nearly absent, our finder lists 30, of them 7 on the strict list. (Of 55 planned hours one, 10 April 2019 09 h, is empty.) The plan also asked what these finds are. That was done only in part, after scoring: the agent that did this work looked at six of the 7, not blind. All are B calls, one of them listed twice. **The other 24 were not looked at.** |
| Not whales at all | A B call has tones at one third, two thirds and four thirds of this pitch. They stand in 86%, 88% and 80% of 1,320 strict calls, against 38%, 8% and 19% at a place 2 Hz beside. The place 2 Hz beside and the limit for "stand in" were added later, the limit after the comparison was seen. |
| The other tones of the call | The planned measure misses near 15 Hz, see the marks above. Added later, in 10 years (in 2016 no such line stands out): in the spectrum of the median moment the lowest tone moves from 14.33 to 13.56 Hz, −0.070 Hz a year (−0.075 to −0.064). Three times that is −0.21. |

### Calls that the published table lacks

Our calls of the looser list in four equal classes of level. The pitch is the middle pitch.

| Class | Not in the table | By year | Pitch of these minus the shared ones, change a year |
| --- | ---: | ---: | ---: |
| Faintest | 6,429 of 6,519 = 99% | 98% to 99% | −0.074 (−0.181 to +0.032) |
| Second | 6,018 of 6,516 = 92% | 90% to 95% | +0.015 (−0.005 to +0.035) |
| Third | 4,416 of 6,517 = 68% | 60% to 76% | +0.011 (−0.010 to +0.032) |
| Loudest | 1,824 of 6,517 = 28% | 16% to 34% | +0.003 (−0.034 to +0.039) |

All classes together, the calls that the table lacks are 0.03 to 0.41 Hz lower. This gap shrinks by 0.02 Hz a year (0.00 to 0.04), too little to make the fall. Every year and class is in the [expected output](output.txt).

### The hum as a clock

This check was planned: plan v2 asked for a steady electronic line in the spectrum, if there is one, followed over the years. Our first, coarser look found none. A critic found one after scoring: a hum at 60 Hz. The choice of this line, everything measured on it and the same look at 30 and 12 Hz were added later. In the mean spectrum of the hours its peak stands within 0.013 Hz of 60 in each of the 11 years. A sample rate that drifted enough to make the whole fall would have moved it by about 0.3 Hz more every year.

This speaks against such a drift if the hum is a fair reference. We take it for mains power or generators from its place, and because it wanders a little from hour to hour, as a line made by the recorder's own clock would not. We did not trace its source. It is strong in 191 of the 652 hours only. In 2016 it is weak: the peak comes out near 60 Hz in 54% of random redraws of the hours, against 81% to 100% in other years. The same look at 30 Hz fails in 2017 and 2020, where no clear line stands there. At 12 Hz it finds a line within 0.016 Hz of 12 in every year.

## The 33 sample calls

[calls33.csv](calls33.csv) lists all of them with the published pitch, our measurement, the three readings and a SHA-256 of the bytes we read. Rows are counted from 0, in the order of [sample_calls.csv](../sample_calls.csv).

- **Readers:** in 32 of 33 a B call starts within 4 s of the marked moment (second 0, see Method 7), each time by all three readers. The start they read lies within 1 s of the listed time in 27 calls and within 2.2 s in all 32.
- **The exception is row 30**, 2 September 2026, 08:59:22 UTC. The B call is clear, but the readers do not see it start there. In our picture it begins about 5 s before the listed time. That number was read off by the agent that did this work.
- **Our finder** has a call within 4 s of the listed time for 28 of 33. One of them is row 30: it starts half a second before the listed time, against the readers, so both programs seem to enter this call late. It lacks rows 11, 16, 24, 27 and 28, where the pictures show a B call. Here the program ran with a cutoff of 5, which is not in the plan. Cutoffs of 9 and 12 give the same 28 calls and pitches, because the lowest score among them is 13.8.
- **Pitch:** in 27 of these 28 the published pitch and our middle pitch agree within 0.5 Hz after one constant (the median difference, 1.74 Hz). Row 30 is the one that does not.
- **Sound:** 10 minutes on either side. Rows 3, 5, 6, 8 and 23 have less, 10.9 to 19.1 minutes in all, because the day file begins or ends there.

## Method

1. **Sound.** [MBARI's Pacific Ocean Sound Recordings](../../../SOURCES.md#s470m-monterey-recordings), CC BY 4.0, 2 kHz day files, 24-bit, read by byte ranges. Every whole day of September and October gets one random hour (seed 1574): 652 hours in 11 years. We read 64 s more on either side (plan v1 said 60), cut at the ends of the file. Hours with more than 10% zeros are dropped, 14 of them (zeros count when 100 or more stand in a row). A call counts when it starts inside the hour.
2. **Finding.** Sound at 250 Hz, windows of 2.05 s. In a band of 34 to 54 Hz, the same in all years, the program follows the strongest line for 7.7 s. The line may fall by up to 1.43 Hz a second or rise by up to 0.48. It has to start suddenly, last, and fall by 1.5 to 6 Hz along a smooth curve. The second, lower part of a B call does not count.
3. **Cutoffs.** Mean level of the line in dB above the noise: 12 for the strict list, 9 for the looser one.
4. **Pitch.** A tone with free pitch and free slope is fitted to the first 2 s, read 1 s after the start, and to 3 to 8 s, read at 5.5 s. The first may lie up to 1.5 Hz from the line, the second up to 1.0 Hz. (Plan v2 says "the same" for the second. The frozen program has 1.0.)
5. **Yearly value.** Mean of the hour means, hours with 3 or more calls. The published yearly value is a mean of day means.
6. **Comparison.** A pair is one of our calls and one published call with score 2.0 or more, within 4 s after one constant offset in time, the peak of the differences: 0.85 s for the looser list, 0.86 s for the strict one. With the published cutoff of 3.0 the difference changes by −0.018 Hz a year (−0.039 to +0.003) at the start and +0.011 (−0.006 to +0.029) in the middle on the looser list, by −0.030 (−0.053 to −0.006) and 0.000 (−0.022 to +0.022) on the strict one.
7. **Blind readers.** Every picture was looked at by three AI agents (Claude). Nine agents took part: each of the three readers was three agents with about a third of the sheets each.
   - *What they saw:* 484 moments in mixed order. 20 a year from the published table (10 with score 2 to 3, 10 with more), 20 a year from ours (10 with score 9 to 12, 10 with more), 22 with an added call and 22 with nothing on either list. The 33 sample calls stood on six sheets of their own, without empty moments between them.
   - *What was hidden:* year, source and score. The pitch axis of every picture was shifted by a different hidden amount up to 2.5 Hz. [What the readers were told](programs/readers.md).
   - *"Here"* means a B call starting within 4 s of second 0 of the picture. For published detections and sample calls second 0 is the listed time plus 0.85 s. The starts read in the 201 confirmed detections lie within 2.7 s of the listed time itself.
   - *Counting:* the majority of three counts, and shares are weighted back to the real mix of scores. One picture of ours had no clear majority. Counted as "no" the share is 79.54%, counted as "yes" 79.90%.
   - *Known answers:* they found 21 of the 22 added calls and saw a call starting at 1 of the 22 empty moments. In 8 more of these they saw a B call elsewhere in the picture.
   - *Against our finder (added later):* it has a start within 4 s of the listed time in 181 of the 201 confirmed detections, and in 10 of the other 19 ([list](outputs/doubtful.txt)). In those 10 the two programs agree and the readers do not. Counted from second 0 of the picture, as the readers did, it is 181 and 8.

**Constants.** Those of the finder are in [plan v2](plan-v2.md). These were set later, or are missing there. The rules for the hump, the gaps, the classes of level and the making and finding of added calls were written before our tables. Those for the hum, for tones at other multiples, for one value an hour and for the 2 Hz groups of added calls came after:

- **Hump in the average spectrum:** windows of 1,024 samples at 250 Hz, half overlapping. For every hour and frequency the 90th percentile over time minus the median, in dB. Mean over the hours of a year, minus a straight line drawn through 30 to 36 and 52 to 58 Hz. The value is the centre of what stands out between 37 and 50 Hz by at least half of its greatest height. For the other tones: 26 to 33 Hz with the line through 23 to 25 and 34 to 36 Hz, and 12.5 to 17 Hz with 9 to 11.5 and 33 to 36 Hz.
- **Tones at other multiples:** up to 120 strict calls a year (seed 1581), 3 to 8 s into the call. The sound is turned back by one, two or four thirds of the call's own fall. A tone is there when the strength within 0.15 Hz of the right place (0.2 Hz for four thirds) is more than 4 times the median beside it. Set after the comparison was seen.
- **Added calls:** the frequency at the very start is drawn evenly from 38 to 50 Hz. The start pitch that we judge is the one 1 s later, when the call has already fallen: 36.25 to 49.62 Hz. The level is drawn evenly from 8 to 26 dB, half of them free shapes, half loud pilot calls moved to another pitch, one every 32 to 55 s (seed 1578). A call is found when a find starts within 3 s of it and its middle pitch lies within 2.5 Hz.
- **Ranges and groups of the added calls:** ± is 1.96 standard errors. Added later: the error by year in the step table takes one value for each of the 22 hours. Our first version took every call. Both are in the step table. With the t value ±0.008 would be ±0.009. Plan v1 asked for the share found and the error by pitch and level. The groups of 3 dB are those of the pilot, as in plan v2. The edges of the 2 Hz groups were added later.
- **Gaps:** 2 s on either side of a mark. "Unusual" means that the error of a linear prediction (24 samples) within 20 ms of the mark is among the top 5% of the piece.
- **Hum:** spectra of 131 s pieces, half overlapping, each divided by the median of 1 Hz around, capped at 20, averaged over the hours of a year. The highest place between 56 and 64 Hz after smoothing over 5 steps (0.04 Hz). "Strong" in one hour means a line within 0.15 Hz of 60 that stands out by more than 6 times the usual scatter.
- **Classes of level:** quarters of all calls of a list by the median level of the line.

**Order of the work**, 25 December 2026, UTC. Plan v1 02:01:15. Pilot on 58 hours of August and November, two of them without sound (25 November 2018 18 h holds only zeros, 13 August 2024 06 h one constant value), so 56 of use. Plan v2 02:29:08 and the finder frozen 02:29:22 (SHA-256 `8a86df81…`), while the sampled hours were still being downloaded, none opened. Our tables were written at 02:45:14, and a program read them whole at 02:45:21. The checksums of 02:45:14 were a first attempt, made before both files were complete on disk (next paragraph). The published `calls.parquet` was downloaded at 02:30 and first opened at 02:45:33, to see its columns, three rows and how often each pitch occurs. The comparison ran after 02:45:47. Note on the pictures 02:46:25, before the first picture of a sampled hour. The readers' example sheet, from pilot sound, was drawn earlier. The published result was known to us all along, so this is a reproduction and not a blind test. All this was on our own computer, and the commits of the plans were made after the scoring. So no outsider can check the order.

**Two checksums and a count taken too early.** The checksums (SHA-256) saved at 02:45:14 cover files that were not yet complete on disk: `346f1e75…` for 26,018 of the 26,069 calls, `7ad01da4…` for 645 of the 652 hours. The whole files have `67f39df4d22cdc6fa1ad45be6c658b8a5d2b0fc36a2d88ca26663ce9b034ead0` and `8449fbce21856a62d457780067294464ffe7194d0761fee0a295f0df4e24abe1`. Built again from the saved finds both come out the same, and the program is repaired. Plan v2 also counted the pilot's added calls too early: its 800 found of 1,505 are the first rows of a file that ended with 887 of 1,672, the same 53%.

## Planned checks: changed, added, left undone

**Left undone**

- What the spring finds are: 24 of 30 were not looked at.
- Whether a stretch of sound is repeated where files meet: plan v2 asked for it, we did not look.
- Whether the pilot shows the scatter that v1 reckoned with (0.4 Hz): v1 asked for it, we did not check it there.
- Whether a person sees what the AI readers saw: no human verification of any picture.

**Changed**

- **Plan v1 to v2.** Two critics read v1 before any sampled hour was opened. They asked for a middle pitch, calls of known pitch, a spring control and one fixed order of verdicts. The yearly value changed from all calls pooled to the mean of hour means. v1's two other values: the mean of day means gives −0.225 (−0.290 to −0.160) and −0.191 (−0.255 to −0.126), on the strict list −0.278 and −0.244. The median call of each year gives −0.278 and −0.243, on the strict list −0.274 and −0.242.
- **False alarms.** v1 allowed 5% by the count in reversed sound. In the pilot the strict list meets this (4.7%), the looser one does not (9.2%).
- **Pictures of our calls.** 20 a year in place of 10, because v2 did not say from which list to take them ([note](plan-v2-note.md)).
- **Added calls.** v2 asked for 100 a year. We put in 161 to 169, because the program spaces them by time through two whole hours. 120 to 163 a year were scored. v1 asked for start pitches drawn evenly from 38 to 50 Hz. Our program drew the frequency at the very start from this range, so the pitch 1 s later reaches lower.
- **Ends of the pitch list, chance level, cutoff for the sample calls, answers that confirm a call:** both versions are given above.
- **Size of the sample.** v1 reckoned with a scatter of 0.4 Hz inside an autumn. The hours scatter by 0.48 Hz in the median year (start pitch, looser list), but by 0.94 to 1.65 Hz in 2022, 2023, 2025 and 2026.

**Added later, after scoring:** the hours of other sounds, the 93 hours without a published call, the third finder, what the published "start pitch" may follow (the imitation of a detector, the single calls with the start's error added, the change of the step from the start to the middle), the range of the readers' share, one value an hour for the error of the added calls by year, the edges of their 2 Hz groups, the mean difference as a second constant for plan v1, the slopes without calls beyond the ends of the published list, the finds of the looser list in reversed sound of the sampled hours, the choice of the 60 Hz line, everything measured on it and the same look at 30 and 12 Hz (the search for such a line was planned), the place and the limit for tones at other multiples, a second measure of the lowest tone, the share of flat calls, the added calls without the dropped hour, the second look at the 19 detections, and our finder's starts at the detections shown to the readers.

**Added later, but before scoring:** the slope of the pitches read off the pictures (in a counting program of 02:41:13, before our tables existed) and the finds of the strict list in reversed sound of the sampled hours.

## What we do not know

- **Whether the pitch really falls, by our own plan.** The other ways of measuring all give a fall, but the check missed its first mark.
- **Whether it holds at another place.** All of this is one position. [Rice et al. 2022](../../../SOURCES.md#s1574r-blue-whale-pitch) report −0.27 Hz a year off Southern California for 2006 to 2019, on other recordings and at another point of the call (10 s). No range is given there.
- **The exact rate.** The choice of list and of the point in the call moves it between −0.20 and −0.27, or −0.22 and −0.28 without the hours of other sounds. The second hydrophone alone, the fits with steps and the third finder at its loosest cutoff give less, down to −0.17, with wide ranges. The published range (−0.262 to −0.218) covers the scatter of the years around a line, not these choices.
- **How sure a single year is.** By blocks of 7 days most yearly values are uncertain by 0.02 to 0.14 Hz (one standard error), but by 0.20 to 0.28 in 2023 and 2026, and by 0.47 in 2026 on the strict list. The line gives all years the same weight.
- **How many whales called.** A few singers may supply many calls of an hour.
- **Why the pitch falls, and whether whales notice.**

MBARI's own notebook [Blue B Call Index](../../../SOURCES.md#s2917n-blue-b-call-index-notebook) reports a line of −0.222 Hz a year through the monthly centres of the same tone from July to January, from a separate analysis of the same recordings. It was public before this check.

## Repeat it

Most numbers of this page, in a few seconds and without a download ([expected output](output.txt)). It needs numpy and pandas.

```sh
python3 experiments/blue-pitch/from-sound/check.py
```

It reads [hours.csv](hours.csv) (one row an hour), [matched.csv](matched.csv), [missed.csv](missed.csv), [levels.csv](levels.csv), [spectrum.csv](spectrum.csv), [planted.csv](planted.csv), [readers.csv](readers.csv) and [calls33.csv](calls33.csv). The other numbers are in the [saved outputs](outputs/) of the programs that need the full table of calls or the sound: medians, day means and steps at each change of hydrophone (`mine_9.txt`, `mine_12.txt`), single calls of the strict list (`compare_*.txt`), missed calls (`missed.txt`), our finder at the 19 doubtful detections (`doubtful.txt`), rounding and ends of the list (`grid_*.txt`), calls put in and left out (`plant_count.txt`), three cutoffs for the sample calls (`calls33_cutoffs.txt`), tones at other multiples (`harm.txt`, `hump.txt`, `line.txt`), the hum (`mains.txt`), the fixed shapes and the chance levels (`imitate.txt`), the third finder (`critic_lines.txt`), `clock.txt`, `headers.txt` and `spring.txt`.

SHA-256 of every piece of sound we read: [hours.csv](hours.csv), [other_hours.csv](other_hours.csv) for the pilot and spring, [calls33.csv](calls33.csv), [clock.csv](clock.csv), and [headers.txt](outputs/headers.txt) for the headers. `calls.parquet` has `8b7571ddb8307716c62b029416ec18ce5d9c7b6274f1c219b9c8b1c04f939c31`. Our full table of 26,069 calls (3 MB) is not in the repository. The steps below rebuild it.

From the sound: about 17 GB are read and 3 GB kept in `$D`, outside the repository. Python 3.13, numpy 2.5.5, scipy 1.18.1, numba 0.68.1, pandas 3.1.2, pyarrow 27.0.0, matplotlib 3.11.2.

```sh
mkdir -p "$D/data" && cp -R experiments/blue-pitch/from-sound/programs "$D/work" && ln -s "$PWD" "$D/repo" && cd "$D" && mkdir -p work/public
python3 work/list_bucket.py https://pacific-sound-2khz.s3.us-west-2.amazonaws.com "" data/bucket_2khz.csv
python3 work/lists.py                                              # draws the same hours again
for s in sample pilot spring; do python3 work/fetch.py data/$s.csv data/$s 0 1; done
python3 work/scan.py data/sample data/finds 4                      # finder forwards and backwards, spectrum
python3 work/scan.py data/spring data/finds_spring 4
python3 work/table.py                                              # my_calls.csv, SHA-256 67f39df4…
python3 work/mine.py 9 && python3 work/mine.py 12                  # our slopes
# calls.parquet as in "Blue whale pitch by year", saved as data/calls.parquet
for c in 9 12; do for a in 2 3; do python3 work/compare.py $c $a; done; done
python3 work/grid.py data/matched_9_2.csv 9 && python3 work/grid.py data/matched_12_2.csv 12
python3 work/missed.py                                             # missed calls by year and level
python3 work/hump.py && python3 work/line.py && python3 work/harm.py && python3 work/spring.py && python3 work/clock.py && python3 work/headers.py
python3 work/mains.py && python3 work/mains_fit.py && python3 work/mains_hours.py    # the hum
python3 work/imitate.py start_pitch_hz 8 && python3 work/imitate.py start_pitch_hz 3 && python3 work/imitate.py start_pitch_hz sum    # fixed call shapes, chance
python3 work/critic_lines.py 0 1 && python3 work/critic_lines.py sum
for k in 0 1 2; do python3 work/plant.py data/sample work/plant_s$k.csv 1578 2 $k/3; done    # added calls
python3 work/plant_count.py repo/experiments/blue-pitch/from-sound/planted.csv    # put in, left out, scored
python3 work/moments.py 0.85 && python3 work/calls33.py get && python3 work/calls33.py look 0.85    # pictures
python3 work/calls33_cutoffs.py && python3 work/doubtful.py          # doubtful.py reads the readers' answers
```

The readers' work is manual and cannot be repeated by a program. Their answers are in the tables. `collect.py` and `export.py` make the small tables.

## Who checked this

Two critics read plan v1, and two others checked the finished work. All were separate Claude agents that had done none of it. The last two found the hours of other sounds, the hum, what the 19 doubtful detections are, and several sentences that claimed too much. Then OpenAI's Codex read the whole item, counted the main numbers again and turned it down: the text said more than the verdict allows, the numbers for plan v1 were wrong, and several counts and second versions were missing. A fifth Claude agent read the repaired version. It found that the text still took the fall itself as settled, that the page did not say what counts as a confirmed call, one wrong count, one chance level described wrongly, and two commands that did not run. Codex then read it again and turned it down once more: the table of errors by pitch left out the 124 added calls under 38 Hz, and three sentences about the order of the work and the plan were not exact. Looking for the same kind of gap we found the 31 calls missing from the count by place between two steps, and a wrong time for the first opening of the published table. A sixth Claude agent, who had not written them, then read every label "exploratory" and "added later" against the plans. In two looks it found several added comparisons and rules without a label, a planned one under the heading of an added one, calls left out of a count without a word, one label with the wrong time, two planned checks that the list of undone things left out, and one more sentence that was not exact about the first picture. Its own count of the added calls agrees with ours.

## Credit

Recordings: MBARI, John Ryan and the Ocean Soundscape team. Result, detector and sample calls: @crimeacs, whose open track asks to check the 33 sample calls against the sound. The daily table and the sample calls are in the repository because @DenisSergeevitch asked for them at the [review of #1574](https://github.com/DenisSergeevitch/whales2human/pull/1574).
