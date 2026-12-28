# Plan, first half: do whales heard together swim the same way in the north-east Pacific too?

Written 27 December 2026, 07:56 UTC. **No recording, no list of files and no count of whales of these places has been seen.** Owner @abarsegov, with a Claude Code agent. The second half (dates, counts, clocks) is added once, after the counts and before any drift is looked at.

## Question

Sperm whales heard at the same time drift round our Atlantic landers as if they swam one way ([Cape Hatteras](../../discoveries/shared-course-hatteras.md), Blake Escarpment, Gulf of Maine). All those landers have no compass, stand in one ocean and mostly on one slope. The [box arrays](README.md) off Canada stand in another ocean, are tied to a cable, and their heading is written down.

## Unit, whales and score

- As in [`far.py`](../adeon/far.py), with its constants: bearings only, windows of 60 s every 30 s, whales at least 12 degrees apart and heard together for at least 120 s. No surface echo is needed.
- **Score:** sum(cos * z1 * z2) / sum(|cos * z1 * z2|), z a drift divided by its error, cut at 3. From -1 to +1.
- **Unit:** a run of dates, days in a row (UTC) with pairs at one place.
- **Judged by turning whales:** the drift of every whale is turned round or not at random, 10,000 times, who was heard with whom stays. A whale keeps its turn through all its recordings: whales of one place up to 2 hours and 30 degrees apart count as the same, nearest first (`chains` in [`runs_needed.py`](runs_needed.py)). Where nothing is shared this passes in 2 to 4%, and the interval from drawing runs again, which our earlier pages used, in 4 to 9% if there are fewer than 20 runs ([output](runs-needed.txt)). It finds a common way about as often. The interval is shown, without a vote, and so is the turning of whole runs.

## Split

- **Development:** the Barkley node up to 31 December 2022. Everything may be tuned there.
- **Test, scored once:** the Barkley node from 1 January 2023, and all of Clayoquot Slope, Cascadia Basin and Endeavour, together.

## Verdict

- **Held:** turned whales reach the score in less than 2.5%, on at least 16 runs of dates.
- **Failed:** at least 16 runs, and not reached. If the score is also below what 97.5% of as many runs from our Atlantic seasons give, a common way as strong as there is ruled out.
- **Undecided:** fewer than 16 runs. A common way as strong as in the Atlantic (+0.44) would then be missed in more than one case in six. With fewer than 8 runs nothing is scored.

## Rivals, each with its check

1. **The recorder turns.** Then whales on one side look alike and whales on opposite sides unlike, by as much. The score of pairs less than 90 degrees apart and of those more than 90 apart is given for each, and their sum. A common way makes both positive. The bearing of anything that stands still and sounds (instruments on the cable) is followed through the hours in question. If it moves as fast as half the middle drift of the whales, the test does not count.
2. **The current carries them.** If a current meter stands within 5 km: the way that the pairs have in common, by the written heading, against the current of the same hour at the depth nearest to the whales. The current is the likelier cause if the two are within 45 degrees in most runs, weighted as in the score, and the drift that this current would give is at least half of the one heard.
3. **One whale counted as two, or echoes.** Pairs whose clicks match at one steady delay are left out before the score.
4. **Wrong clocks between the hydrophones** bend all bearings. Found from the clicks as in `box.py`, hour by hour. Hours in which they cannot be told to 5 microseconds are left out.
5. **Machines.** Trains with an interval that varies by less than 1% over a minute are left out.

## What it cannot say

That whales react to each other. A common way can come from the place, the hour, the food or the group. It says nothing on a single click.

## Before the second half

Files and gaps, among them those cut out for the navy. Clocks. The written heading and how it was read. Current meters. Then the number of runs with two whales or more, by a program that prints no drift.

# Second question, first half: are surely different whales alike minutes later here too?

Written 27 December 2026, 08:20 UTC. **Still no recording, no list of files and no count of whales of these places has been seen.** The first question above is about whales heard at once and stays as it is.

## Question

Off the southeastern United States whales that are surely two, heard 1 to 45 minutes apart, are alike in course (+0.49), depth (+0.32) and click pace (+0.21) ([two ends](https://github.com/abarsegov/whales2human/blob/2045a62d48f/experiments/two-ends/README.md)). That was a second look at recordings scored before, nearly all from one place. **Here nobody has looked, so this can confirm it or not.**

## Rule and score, all as there

- Tracks as in [`scan.py`](../adeon/scan.py) with the build of `box.py`. Whales, places at both ends of a track, depth, pace and sideways speed as in `ends.py` and `more.py` of commit 2045a62d48f, silence 60 s to 45 minutes. Each deployment is freed of distance and bearing for itself.
- **Surely two:** the rule by the ends of the tracks. Its spare way is set anew for these arrays in the same way and before any two whales are compared: single tracks with a silence cut out, 99 of 100 must stay one whale, by steps of 500 m, rounded up to 50 m, never below 300 m. A step with fewer than 100 tracks takes the value of the next farther one that has them, the farthest is closed if it has too few.
- **Likeness** as there. **Unit:** a run of days in a row at one place. **Judged** by turning whole runs round at random, 20,000 times.
- **Passes:** at most 2.5% come as high, for all runs and also without the heaviest one. Where nothing is shared this happens in about 1 to 2% ([output](https://github.com/abarsegov/whales2human/blob/2045a62d48f/experiments/two-ends/needed.txt)).
- **Three measures, one order, fixed now:** course, then depth, then pace. The next one has a vote only if the one before has passed. So the chance of any false pass stays that of one test.

## Split and verdict

- Split as above: Barkley node to the end of 2022 for development, everything else for the test, scored once.
- A place takes part if at least 100 hunting whales there have a distance. This is counted before any likeness.
- **Held** for a measure: it passes.
- **Failed:** it does not, with at least 12 runs for course, 16 for depth, 24 for pace. As strong as in the Atlantic it would then have been found in 85%, 73% and 89%.
- **Undecided:** it does not, with fewer.

## Rivals

1. **The same whale.** The rule above. Beside it, without a vote: only whales nearer than 2 km, and what is left if as many whales came back as the 1% allows ([`leak.py`](https://github.com/abarsegov/whales2human/blob/2045a62d48f/experiments/two-ends/leak.py)).
2. **The hour of the day and the place.** Whales of other days at the same hour and spot. Their likeness is given beside it. If it is more than half as large, the text says that the hour is not needed to explain the result.
3. **A turning recorder** makes a false common course. The check of the first question decides for the course here too.
4. **Wrong distances shared by an hour,** for example by a wrong clock. Then depths of one hour err together. Hours without clocks good to 5 microseconds are left out.

Both questions use the same test whales. If both hold for the course, that is one finding seen twice and not two.

**Added at 08:25 UTC, still blind.** At Blake a harder rule, by the bearing alone, left only the depth sure ([output](https://github.com/abarsegov/whales2human/blob/5fdb7e600db/experiments/two-ends/broken.txt)). So here the same rule of [`broken.py`](https://github.com/abarsegov/whales2human/blob/5fdb7e600db/experiments/two-ends/broken.py) stands beside each vote. "Surely two whales" is written only for a measure that passes by both. If it passes by the first alone, the text says that a whale that came back is not ruled out.

## Added 08:48 UTC, still blind: whales told apart by body size

Nothing of these recordings has been seen yet, not even their sampling rate. In the Atlantic a rule without distances turned out the better one ([two sizes](https://github.com/abarsegov/whales2human/blob/claude/two-ends/experiments/two-sizes/README.md), after this plan was begun): two whales are different if the gap between the pulses in their clicks differs by more than 0.3 ms.

- If the sound reaches 7.5 kHz or more, the second question is **also** asked by that rule, waits 1 to 45 minutes, measures in the order course, depth, pace. Same program, `sizes.py`, same sizes of clear peaks, nothing refitted.
- First on single tracks: how often the two halves differ by more than 0.3 ms. The room for whales that came back is the share of returning pairs times that rate, over the share of pairs of different size. The whole interval has to lie above it, and turned runs of dates come as high in at most 2.5%, with and without the heaviest run.
- Expected from the Atlantic: course and depth pass, the pace does not. **A pass here is a repeat in another ocean, a miss with 16 runs or more counts against us.**
- "Surely two" is written for a measure if it passes by the size rule, or by both distance rules above.

# Second half, frozen before any sound of the test is opened

Written 27 December 2026, 16:21 UTC. The first half above is unchanged.

## What has been seen until now

- **Sound:** only the development half, Barkley node, April to November 2021 (five minutes every three hours, then 6,701 sets around whales). 
- **What the development half shows** ([output](development.txt)): 145 whales in pairs, 18 runs of dates, score **+0.16**, reached by turned whales in 1.2%. So a common way half as strong as in the Atlantic may be there, or not one: whales less than 60 degrees apart make it (+0.20), and the few more than 90 degrees apart go round the recorder the same way and not over the ground (score -0.20, 49 pairs). Two runs hold two thirds of the weight, without the heaviest it is +0.10. An earlier look at part of it gave -0.01. **This was looked at for the settings and has no vote.**
- **Of the test, no sound:** the lists of files of 2024, the minute logs of the hydrophones on 53 days of 2024 (compass and tilt), and the current at Bullseye. Not a click, not a count of whales.
- @abarsegov is the only one who listens here, as far as the project's pages and pull requests show.

## Test, made narrower

- **The year 2024 at all four places,** 1 January to 29 December, 52 weeks. All other years and dates of the test half stay closed, for a repeat by whoever wants one.
- **Weeks in random order** (seed 2024, [`weeks.py`](weeks.py)), the same weeks at every place, four at a time. H2 is heard for five minutes every three hours. Around a file with a whale (90 minutes to either side) at most three pieces of 40 minutes a day are read with all four hydrophones. On the development half this keeps 11 of 18 runs of dates with a third of the work ([output](spread.txt)).
- **It ends with the first step that brings 48 runs of dates with two whales at once,** or with the year. So many, because the development half promises no more than half the likeness of the Atlantic. The program that decides prints counts and never a drift.
- Only sets whose four files start at the same millisecond. That is over 99% of the sets of 2024 at every place.
- Then `write` and `score` of [`together.py`](together.py) once, all places together.

## Settings, as they came out of the development half

- Clicks from 7.8 dB, windows of 60 s every 30 s, half width 1.5 degrees, jumps up to 2 degrees, holes up to 90 s, stretches of ten minutes. A pair: 12 degrees apart, 120 s together. Drift by its error, cut at 3. All in `together.py` and [`far.py`](../adeon/far.py) at this commit.
- A track whose clicks match those of another one at one delay up to 8 s, also a slowly changing one, is an echo and left out.
- The shape of each array comes from its own loud clicks ([`box.py`](box.py)). **A place counts only if at least 95% of them fit it** (Barkley 98.3%). Otherwise it is left out and the text says so.
- A track whose intervals are alike to 1% in at least half of its minutes is a machine and left out. At Barkley there was none.

## Verdict, with numbers

- **Held, failed, undecided** as in the first half. The limit is 2.5% of 10,000 turnings, with 16 runs or more.
- **What it can find** ([output](power.txt)), from whales as they are heard at Barkley: a likeness as in the Atlantic (0.44) in 85% with 16 runs and 98% with 32, half of it in 42%, 64% and with 48 runs 80%. Where nothing is shared 2 to 3% pass.
- **"As strong as in the Atlantic is ruled out"** is written if the test fails and the score is below +0.08 with 16 runs, +0.14 with 24, +0.18 with 32, +0.23 with 48 ([output](atlantic.txt)).
- Without a vote: every place alone, without the heaviest run, whole runs turned, runs drawn again.

## Rivals, as they can be checked now

1. **The recorder turns.** Pairs less and more than 90 degrees apart, as planned. A turning recorder makes the plain product of the drifts positive on both sides, a common way only on the same side. If the score passes and the pairs more than 90 degrees apart have a score below 0, the text says that a turning recorder is not excluded. **No sound that stands still was found** at Barkley, so that check falls away. In its place stand the compasses. At Barkley the frame has a good one: in the development half the whales do not drift with it, slope -0.03 (error 0.13), where a turn that makes a likeness of 0.16 would give -0.75 ([`compass.py`](compass.py), [output](compass-development.txt)). The same is given for 2024. At the other places two hydrophones of a frame would show a turn of 0.3 to 0.6 degrees in ten minutes, and none does ([output](turning.txt)). The whales drift by about 1 degree in that time.
2. **The current.** Only Clayoquot Slope has a current meter near by, 3.7 km away ([`water.py`](water.py)). Quarter-hour means between 700 and 1,100 m, taken by the hour. The written heading there is 93 degrees. Distances are not known, so 3 km is taken, which is generous to the current: most whales are probably farther. By made-up whales the rule names a current that carries them in 75% and one that does not in 1% ([output](water-try.txt)). Given only with 8 runs or more there. For the other three places nothing can be said about the current.
3. **Echoes and one whale twice:** see the settings.
4. **The water bends the sound sideways.** Whales far away on one side would then seem to drift together. If the pairs less than 60 degrees apart have a score above 0 and those 60 to 120 and more than 120 degrees apart have none (0 or below), the text says that bent sound is not excluded.
5. **Clocks.** The bearings do not jump where one file ends and the next begins (Barkley, [`seams.py`](seams.py)). The same is given for each place.

## The second question

- Its unit, rules and verdict stay. It is asked if at least 100 hunting whales of one place have a distance ([`ranged.py`](ranged.py)), counted before any likeness. At Barkley very few have.
- By body size it is asked if the read weeks hold at least 16 runs of dates with whales of clear and unlike size 1 to 45 minutes apart. Sizes are read in a second pass over the sets with whales, by the unchanged rules of [`size.py`](../depth-elsewhere/size.py), before any likeness. The course is then the drift by its error, as in the first question, since distances are missing. The depth cannot be asked without distances. **This is a new measure of the course,** so it is written as exploratory unless it is planned again.

## If it holds

It says that whales heard at once off Canada tend to go one way, as off the eastern United States. It does not say that they follow each other, and nothing about a single click.

## Added 16:24 UTC, while the first weeks of 2024 are being read

No count and no drift of 2024 has been seen. One more check without a vote, made on the development half:

- **Do two whales tremble together?** ([`jitter.py`](jitter.py)) The steady drift and bend are taken out of each track. What is left are steps of 0.1 to 0.2 degrees from one half minute to the next. A frame that shakes or water that bends the sound would give them to two whales at once. At Barkley in 2021 they share nothing: correlation +0.001 (-0.052 to +0.030), 195 pairs ([output](jitter-development.txt)). A common trembling of 0.1 degrees, planted, gives +0.18, one of 0.05 gives +0.06, which this check could just miss.
- The same is given for each place of 2024. **If the correlation is clearly above 0 at a place** (whole dates drawn again, 2.5% end above 0), the text says that there the picture moves, and the score is given also without that place.
- It does not see a turn or a bend that goes on evenly for ten minutes. For that there are the compasses and the whales on opposite sides.

## Added 17:33 UTC, after 8 of the 52 weeks

Seen so far are counts only: 261 tracks in 160 recordings, 8 runs of dates with pairs, 75 pairs of 47 whales, 55 of them in one run. No drift.

- **The search stopped at a file of less than two seconds.** `seek.py` compares a click with the two seconds around it and has nothing to compare it with there. Such a file is now written down as `TooShort` and skipped, as an unreadable one already was. Nothing else changed, and files read before give the same rows. The reading went on where it had stopped.

## Added 20:21 UTC, after 32 of the 52 weeks

Seen so far are counts only: 22 runs of dates with pairs, 264 pairs of 151 whales. No drift.

- **All steps of the evaluation are now one script,** [`evaluate.sh`](evaluate.sh), in the order of this plan: fit of each array, the score, the second program, each place alone, the checks without a vote. It writes into a new folder and stops if that folder exists, so it runs once. On the development half it gives the numbers above again.
- Nothing in the question, the rule or the checks changes.

## Added 20:47 UTC: a second test of the first question, Barkley in other years. Written before the score of 2024

Seen of 2024 so far are counts only, no drift. What is written here does not touch the test of 2024.

- **Question, programs, rule and verdict are those above,** unchanged: `together.py score` once, held if turned whales reach the score in less than 2.5% with 16 runs of dates or more, failed otherwise, undecided with fewer. No constant is new.
- **Recordings:** the Barkley node in 2022, 2023, 2025 and January to November 2026. 2021 was for the settings and 2024 belongs to the first test, so neither is in it. (a) The sets of four that start together, as [`years.sh`](https://github.com/abarsegov/whales2human/blob/claude/next-dive/experiments/next-dive/years.sh) reads them for another question. It stops by counts of that question. (b) The sets of 2022 and 2023 whose four files start apart, see below. One score over all of them when both readings have ended.
- **Why a second one:** 2024 will bring about 33 runs. Half the likeness of the Atlantic would be found in 64% with 32 runs and in 80% with 48. And one test at one time is one test.
- **Both are told, whatever they say.** They are not put together for a verdict. If one holds and the other does not, title and first sentence say so.
- **What is known of these years:** in how many files `seek.py` found rows of clicks, 31 followed whales of 2022, and that a clock can be set right (next lines). For that, directions of clicks of 29 April to 5 May 2022 were used, all together. No whale was followed there and no drift was made.

**Files that start apart.** In 2022 and 2023 the four hydrophones often begin their files up to a quarter of a second apart, and for days each keeps its own beginning. If they count the same time, only three numbers are missing for such a stretch: by how much B, C and D are late beside what their names say.

- They come from the clicks. Every click has to cross the known array with the speed of sound, from wherever it comes. A wrong clock moves the centre of that sphere.
- Tried on six days of 2022: one set of three numbers fits 99.3% of 3,681 clicks, and those of single days agree with it.
- Tried on 2021 with clocks spoiled on purpose by up to 0.7 ms ([program](apart.py), [output](apart.txt)): in stretches of a day or more the bearings come back to 0.1 to 0.2 degrees in the middle, nine of ten to 0.3, the worst to 1.6. The height over the bottom is less sure, up to 8 degrees off. The question needs bearings only. That an error which stays the same for days makes no drift, as this line said at first, [is wrong but nearly true](#added-2136-utc-after-a-review-by-codex-and-before-any-score). (The first version of this line spoke of 29 stretches and of 0.5 degrees at the worst. It was a smaller trial, of 27.)
- Tried from the sound: 16 sets of 2021 with their beginnings cut off give 10,240 clicks where the files as they are give 10,255, and their bearings differ by 0.24 degrees.
- **Rule:** a stretch is used if the sets read from it have at least 300 clean clicks. Others are left out. The numbers are found from the clicks alone, before any whale is followed: from 16 sets of the stretch, from up to 64 if these have too few clicks.

## Added 21:36 UTC, after a review by Codex and before any score

Of 2024 only counts are known: 40 of 52 weeks, 30 runs of dates with pairs, 357 pairs of 213 whales. Of the recovered sets no whale has been followed.

Codex read `apart.py` and [named two points](https://github.com/abarsegov/whales2human/blob/32a3dce2c83/inbox/codex-notes.md). Both are right.

1. **The sets read for the clocks were not spread evenly.** Of 31 sets only the first 16 were taken, and a second pass could reach more than 64. Now 64 are spread evenly from the first to the last set of a stretch, and the 16 evenly over these. The reading had begun with the old choice and was started again. `read` in `clocks.csv` tells the number for each stretch.
2. **"An error that stays the same makes no drift" was wrong.** A clock error moves a bearing by more when the whale is high over the array than when it is low, so a whale that rises or sinks gets a false drift. How much? The clocks of all of 2021 were spoiled anew for stretches of one and of three days, found again, and every whale was followed again, for eight divisions of the year ([output](apart.txt)):
   - The drift of a whale changes by 0.002 to 0.005 degrees a minute in the middle, where the usual drift is 0.105. Correlation with the drift before 0.98 to 0.99.
   - **The score of the year moves from +0.158 to between +0.148 and +0.187, on average by +0.007.** The errors of two whales heard at once, by themselves, add +0.01 to +0.04. So a score that is made by the recovered sets and is smaller than about 0.05 could come from the clocks.
- **New without a vote:** the score of the sets that start together alone, and that of the recovered ones alone. If only the recovered ones carry a score that passes, the text says that the clocks are not excluded.

## Counts of the test of 2024, 23:48 UTC, before its one score

All 52 weeks are read, the last step ended at 23:48 UTC. No drift has been looked at. 1,825 tracks in 1,181 recordings with a whale, 393 of them with two or more. **46 runs of dates with pairs, 430 pairs of 287 whales** by the counting program; the score also leaves out echoes. Pairs per run: 87, 42, 37, 26, 25, 25, 20, 19, 11, 11, then 36 runs with 1 to 8. Files that could not be read or did not start together: 10 at Barkley, 29 at Clayoquot Slope, 63 at Cascadia Basin, 14 at Endeavour. The score follows with `evaluate.sh` as frozen, whatever it says.

## Outcome of the test of 2024, scored once at 23:50 UTC, written 23:51 UTC

**Held.** All 52 weeks at four places, every array fits (99.2 to 99.9%). Score **+0.21**, turned whales reach it in **0.16%** (limit 2.5%), 46 runs of dates, 430 pairs of 287 whales. The second program gives +0.212 and 0.25%. Everything that was printed is in [evaluation.txt](evaluation.txt). The attempts to break it follow in [the page of the experiment](README.md).

## Added 28 December 2026, 00:01 UTC: two questions for the second test that came up after the score of 2024

Of the second test nothing is known beyond what stands above. Its main question, rule and verdict stay as they are. The two questions below come from [looking at 2024 afterwards](after.txt), so 2024 cannot confirm them.

| Seen in 2024 ([program](split.py), [output](split-2024.txt)) | First half | Second half | Difference (95%) |
| --- | ---: | ---: | ---: |
| Up to 45 degrees apart, farther | +0.30 | -0.01 | +0.31 (0.06 to 0.56) |
| January to June, July to December | +0.27 | +0.04 | +0.23 (-0.06 to 0.51) |

- **Known from Codex' recount**, before any score of the second test: with equal weight for each place the season's difference of 2024 is gone (-0.08). The second test has one place, so this cannot disturb it.
- **Known from the Atlantic** ([output](split-atlantic.txt), all seasons scored before): up to 45 degrees +0.50, 45 to 90 +0.34, beyond 90 -0.06. January to June and July to December +0.44 each. So we expect the first difference to come back and not much of the second. *Corrected 00:41 UTC, before any score of the second test:* the two halves of the year come from different places there. Cape Hatteras alone, the one place with both, has +0.82 and +0.40. So for the season we expect nothing in particular.
- **Measure:** `python3 split.py` once, on the same table as the main score, after it.
- **A difference holds** if the whole interval lies above 0. It is **turned round** if the whole interval lies below 0. Else it stays open. With fewer than 16 runs of dates in one of the two halves it is not judged.
- **How often it can be found:** a difference like that of 2024 would be found in about two of three tries for the angle and one of three for the season if as many runs of dates come together, so "open" says little. *Corrected 00:43 UTC, before any score of the second test:* that was reckoned from all four places, and the second test has Barkley alone. There the angle gives +0.21 (-0.15 to 0.57) and the season +0.21 (-0.08 to 0.60) in 2024 ([output](split-2024.txt)). With as many runs of dates as in 2024 such a difference would be found in about one of five tries, with three times as many in about half.
- **What each would mean.** If the angle holds, whales near each other in direction go one way and not all whales of the hour, which speaks for groups and against a current or a habit of the whole place. If the season holds, something that changes with the year has a part in it.
- **Both are told, also when the main score fails.** They cannot save it.

## Added 28 December 2026, 05:49 UTC: clocks as a rival, also for the second test

No whale, count or score of the second test has been seen since the lines above. Main question, rule and verdict stay. Without a vote: [`slip.py`](slip.py) on the clicks of the second test, for all sets and for the sets with recovered clocks alone. If the slip that two whales share allows +0.05 or more of the score, the text says that clocks are not excluded there. In 2024 they are ([output](slip.txt)).

## Added 28 December 2026, 05:58 UTC: files full of clicks were thrown out. What is done about it, written before any new score

- **The fault.** [`hear.py`](hear.py) first listens to one hydrophone and goes on only if a row of clicks there is longer than rows that come by chance. Where many whales click at once chance makes long rows too. Such files were taken for empty. In 2024 that are 5 to 10% of the files with 300 clicks or more, in the development year about 10%. Found when whales of 2021 seemed to fall silent together just where a file ended, in another question.
- **It knows nothing of drift,** so it cannot make the finding of 2024. It takes away pairs from the most crowded minutes. How the score does without this fault nobody knows yet.
- **Mended by** [`refill.py`](refill.py): every set thrown out with 100 clicks or more at that hydrophone is read in full, all else stays. Then the same `together.py track`, `write` and `score` once, for all four places of 2024 together. **Criterion:** the finding stands as published if turned whales reach the mended score in less than 2.5% again. If not, the page says in its first lines that it hangs on the files that were read. The planned score stays the planned score.
- **For the second test** nothing is scored yet. There the mended reading decides, by the same rule as before. The score of the first reading is given beside it, and if the two verdicts differ the text calls the test undecided.
- **Outcome, 06:40 UTC, scored once: the finding stands.** 605 of 608 sets thrown out were read, for 3 the archive gave no whole files. 1,884 tracks instead of 1,825, 448 pairs instead of 430, 47 runs of dates. Score **+0.22, reached by turned whales in 0.18%** (planned score +0.21, 0.16%). [All output](mended.txt).
- **What this does not mend.** The stretches to be read were chosen by [`seek.py`](seek.py), which asks for the same kind of row in five minutes every three hours. A crowd that hid itself there was never looked at. So the most crowded hours can be missing still. That takes whales away and adds none.
