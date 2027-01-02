# Plan: does the call tell more than the moment? The Gulf finding from the sound again, held against hours without a call

@solucas1 with Claude Code · 2 January 2027 · public before we looked at anything that follows a call

## The question

[T-4386](../../discoveries/down-after-a-call.md) by @Tenischev found in the Gulf of Mexico that 6 to 18 minutes after a coda, a short call of sperm whales, more echo lines sink than at other moments of the same hours. We read a sinking line as a whale going down. The page leaves open **whether the call tells more than the moment at which it comes**: whales call near the surface, and whales at the surface dive soon anyway.

**Closest result:** T-4386 itself, and [#5546](https://github.com/DenisSergeevitch/whales2human/pull/5546), which asked the same of 53 leftover marks (+.019, −.050 to +.089). **Shared encounters:** all 160 of T-4386. They are spent and their result is public, so this is a check and no confirmation. **What would tell the two explanations apart:** hours without any marked call in which the whales had behaved alike before. If lines sink as much after such moments, the moment is enough.

## What is new

- **Lines from our own program.** All recounts so far start from the clicks, levels or lines of T-4386, or run its extractor. We start from the recordings. No list of clicks is made for the lines: whatever is loud leads, we add up what sounds 20 ms and more later in columns of 2.5 s, and add one minute of it along slanted lines ([flow.py](flow.py)).
- **Controls from other hours.** So far every call was held against at most 26 moments of its own encounter. Few of them are like the call in what came before. We draw 478 blocks of three hours with whales, at least 6 hours from every mark of a coda that this project has published ([draw.py](draw.py)). *(The program checked this on the same recorder only and left out T-1765. Mended in the [third part](#third-part-two-faults-found-in-the-review).)*

The marks of codas are found by the finder of T-4386 on purpose, so that "no call" means the same for both sides. It misses calls. So the controls are moments without a *marked* call.

**Dated note, 06:00 UTC, 2 January, blind:** after the first 39 blocks we compared the pool with the calls in the eight numbers from before the moment, and in nothing else of the calls. Whales at the calls are nearer: loud clicks in the last 3 minutes were .9 spreads more. So every case keeps its first block and the 45 blocks drawn first stay. In place of the others come two blocks for each case whose middle recording has a train of 22 dB or more and 450 clicks or more in the table of T-2666. This gives 431 blocks and not 478. Threshold of a ridge 7, chosen on made-up noise and on the moments of T-4386 that are no calls.

**Second dated note, 09:19 UTC, blind.** All sound is read, nothing after a call was looked at ([output](blind.txt), [trials](trial.txt)). What changed before the count:

- A like moment now also has a heard ascent if the call has one, and none if not. Without that rule the like moments had come up less than the calls (.4 spreads). To keep enough cases the limits became 4 hours of the clock and 60 days of the season in place of 3 and 45. Now no number differs by more than .21 spreads.
- Units: theirs spread 1.28 times as wide as ours. So TARGET is .094, and half of it .047.
- The null can only be taken 42 to 51 minutes after the call, because the sound begins 68 minutes before it. It is +.016 for all and +.029 after a heard ascent. The second lies above .025. So the verdict must hold as it is and with .029 taken off.
- There are 79 cases after a heard ascent. In 300 trials with moments that are no calls the rule says "the call adds" in 1%, "the moment is enough" in 37%. With all of TARGET planted it finds it in 99%, with half in 51%. **So if the moment is enough, we will probably end undecided.**

## Cases, pool and controls

1. **Cases:** the 160 encounters, at the published clock of the call.
2. **Pool:** for every case three blocks by lot. Same place, middle hour within 2 hours of the clock and 45 days of the season, a train of clicks in the table of [T-2666](../../discoveries/pace-hours-apart.md), never the same recording twice. A moment every 3 minutes. It counts if no mark of a coda, not even a doubtful one, lies between 40 minutes before and 20 after it.
3. **Net way**, as in T-4386: ridges that sink (+.3 ms/s or more) less those that rise (−.3 or less), over all ridges and 12, from 6 to 18 minutes after the moment. We take a ridge every 15 s and not every minute, so 12 stands for their 3.
4. **Like moments:** eight of the pool, from eight blocks, of another date, at the same place, within 4 hours of the clock and 60 days of the season, with a heard ascent if the call has one and else without, nearest in eight numbers (Mahalanobis). All eight are known 30 s before the moment *(the first counts could use up to 4.3 s after it, see the third part)*: net way in the last 15 minutes and in 15 to 36 before, number of lines in the last 6 minutes and in 6 to 12 before, rising lines of 120 ms or less in the last 15, loud clicks in the last 3, clicks in 3 to 15 before, noise in the last 3. A case needs five such moments.
5. **What is still unlike** is taken off with a linear forecast from the same eight numbers and the place, learned from the pool only.
6. **Limits:** 95%, the dates of the cases and the dates of the pool drawn anew 10,000 times.

## The count

**Primary:** calls after a heard ascent (four or more rising ridges in the last 15 minutes). A coda proves that a whale is near the surface. A like moment proves it only if a whale was heard coming up. So without this limit the call would win by showing what nobody could hear, and not by foretelling more.

TARGET is the published difference, +.12, in our units (blind gate 3 gives the factor).

| Verdict | Needs |
| --- | --- |
| **the call adds** | difference at least half of TARGET, lower limit above 0 |
| **the moment is enough** | upper limit below half of TARGET, and the finding comes back from our sound (call less other moments of its encounter, lower limit above 0), and in the pool lines sink more after a whale came up and it grew quiet than otherwise (lower limit above 0) |
| **undecided** | anything else |

"The moment is enough" means: whatever the call adds is less than half of the published difference. It does not mean nothing.

If the null gate (4) (for all or after an ascent) is off by more than .025, the verdict must also hold with that difference taken off, else it is undecided.

## Blind gates, before the count

1. Made-up whales that sink, rise or swim level, added to real sound and read by the same program.
2. Time turned round in the pool: no way up or down.
3. At the other moments of T-4386, which are no calls, our net way and the published one agree (Spearman at least .4). The ratio of the spreads is the factor between the units.
4. **Null:** moments of the cases' own encounters 36 to 48 minutes before and 42 to 54 after the call, held against the pool in the same way. Should be near 0.
5. What is still unlike before the moment, for every number.
6. 300 trials with moments of the pool in place of calls: how often the rule speaks falsely, and how often it finds an addition of a quarter, a half and all of TARGET.
7. At least 60 cases after an ascent, each with five like moments.

## Without a vote

All calls, calls without a heard ascent, known and new, fast and slower calls, only steep lines, time turned round, every place left out once, without the ten cases that weigh most. First calls that our finder marks in the pool, if a blind look takes enough of them for calls.

## Limits known now

One microphone. It names no caller and no listener. A whale that rests in silence is not heard, so like moments may still differ in what nobody hears. The controls lie in other hours and maybe among other whales. Whatever comes out, the listener stage does not move.

# Second part: calls that nobody had read

**Written 09:20 UTC, 2 January, after the count above ([output](count.txt)) and before anything that follows these calls was looked at.** In the count the call added (+.100, +.035 to +.165). But its 160 encounters were spent. Reading the pool whole gave marks of codas by the same finder in blocks that lie 6 hours and more from every mark published before *(on the same recorder only, see the third part)*. We counted only how many: 333 in 119 of 431 blocks, in 95 blocks with whole sound around one. They are fresh for this question.

1. **Candidates:** in every block the first four marks of the kinds "fast" or "slower" that have whole sound from 36.5 minutes before to 18.5 after.
2. **A blind look.** Two agents, apart from each other, see a picture of 14 s around each mark, in random order, without place, date, echo or anything that follows. Among them are 15 marks that the eye of T-4386 took for calls and 15 that it struck out. The word is "call" if a short row of 4 to 9 like clicks stands by itself, and "not" if clicks of the same kind go on at the same pace before or after it, if the row is part of a longer one, or if it cannot be told.
3. **Case:** the first mark of the block that both take for a call. One case a block.
4. **The same count** as for all calls in the first part: like moments of other dates, the same eight numbers, ascent with ascent, the same limits. **It held if the lower 95% limit is above 0.** With a standard error near .03 and a true +.072 it holds in about two of three tries, so a miss alone does not refute. The difference with the null of +.016 taken off is given beside it.
5. **Without a vote:** cases with and without an ascent, all marks without the look, the marks that were struck out.

**Dated note, 2 January 2027, before publication.** The clock times of two notes above were first written wrongly and were set to the times of the commits. Model names were taken out. No rule was changed.

# Third part: two faults found in the review

**Written 16:24 UTC, 2 January 2027, before the counts below were run by us.** The [review](https://github.com/DenisSergeevitch/whales2human/pull/5746) by @DenisSergeevitch found that the programs did less than this plan promises. Both outcomes were known when this was written, and so were two numbers from the review: about +.103 on 42 fresh calls with the first fault out, about +.093 with lines cut 65 s before the mark. So these counts mend the two above. They are no new test.

1. **"At least 6 hours from every mark" was checked on the same recorder only** ([draw.py](draw.py)). 90 of the 431 blocks lie nearer than that to a mark on another recorder. Reading the other promises again we found a third gap: draw.py says that it uses the marks of T-1765, and it does not. Seven more blocks lie within 6 hours of a recording that T-1765 searched for codas. **Now** a block counts only if it lies 6 hours from every mark on every recorder and from every recording of T-1765. *(Added later: [screen.py](screen.py) reads the tables of marks of T-2871, T-3248 and T-4386, with those of #5546, and the recordings of T-1765. In fifteen other published tables of Gulf marks no mark lies nearer than 6.1 hours to a block that is left, [screen_more.txt](screen_more.txt).)* This leaves 334 blocks.
2. **"Known 30 s before the moment" was wrong.** The middle of a line was held to 30 s before. But a line adds up 31.25 s to either side, looks .41 s further for echoes, and its noise comes from 2.6 s to either side. So it could use sound up to 4.3 s after the mark. Clicks and noise by half minutes reach 2.6 s too far. **Now** the middle of a line lies at least 65 s before the moment, and a half minute ends at least 33 s before it. This holds for the eight numbers and for the heard ascent, for calls and like moments. The three numbers of the finer phase in attack.py get the same limits.
3. **Dates scored before:** the dates (UTC, any recorder) of the 160 encounters of T-4386, of its count with nothing struck out and of the 53 marks of #5546. The fresh calls are given apart for dates among these and for all other dates, and once more with like moments from other dates only.
4. **The rules stay:** first count at least +.047, lower limit above 0, and also with the null after an ascent taken off, measured anew under the new limits. Fresh: lower limit above 0. The trials run again, too.
5. **Counted beside them, without a vote:** each mend alone, everything in attack.py and extra.py under both mends, and narrower windows of clock and season, as asked by @cheack. For these the same cases are also scored with the window of the plan, because fewer cases are left.
