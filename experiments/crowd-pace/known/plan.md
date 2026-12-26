# Plan: does our own method make whales in company click faster?

Written on 2026-12-25, before any slope of a planted whale was seen. Owner @abarsegov, with a Claude Code agent.

## Why

[T-2564](../../../discoveries/crowd-pace.md) says that hunting whales leave less time between clicks where more of them are heard: -2.6% for each doubling off Virginia to Florida, -2.3% in the Gulf of Mexico (only even tracks). The page names a weak point that we never tested: **when many whales click at once, the program may mix up their clicks, and a mix has shorter intervals.** Off Virginia to Florida the share of tracks that are not even grows from 8% for whales alone to 27% in large companies, as mixing would make it.

@cheack asks the same of single hydrophones at other places in [#2864](https://github.com/DenisSergeevitch/whales2human/pull/2864), with seas made up from nothing. Here the recordings, the crowd and the noise stay real, and only one whale at a time is ours.

## The test

Each published whale is taken out of its recording, and a **whale of known pace** is put in its place, for the same minutes. The programs that made the published tables then look for it.

- **The planted whale** is the click train of a real whale that was alone, from another recording as a rule: its times, its loudness and its scatter in angle. It is stretched by a few percent to an interval that is drawn from the even whales of the same recorder, **without regard to company**.
- **Where it is put**, for the same whale three times:

| Place | Off Virginia to Florida | Gulf of Mexico |
| --- | --- | --- |
| **anywhere** | any direction | any angle |
| **beside** | 10 degrees (sd) from another whale of the recording | 0.04 in sine (sd) from another whale heard then |
| on top, no vote | 2 degrees (sd) | 0.008 in sine (sd) |

A whale that was alone has nobody to be put beside and goes anywhere. So "beside" makes mixing grow with company as much as it can.

- Of two clicks within 10 ms the louder one is heard.
- It is heard if a track that counts as a whale has at least half of its clicks from it.
- Company is that of the published whale.
- Two planted whales for each of 8,459 published ones off Virginia to Florida, eight for each of 1,010 in the Gulf of Mexico.

**The method alone** makes the slope of the heard interval on company. The true slope is zero. This holds everything that the way of counting does: mixed clicks, lost clicks, and slow or fast whales that are missed more often in a crowd.

**What is left** = published slope - slope that the method makes. 95%, the same days drawn for both, 4,000 times. Only even tracks, planted and published.

| Verdict, for each sea | If |
| --- | --- |
| **Stands** | what is left lies below 0 for "anywhere" and for "beside" |
| **Not shown** | it holds 0 for "anywhere" |
| **Depends on where the whales are** | anything else |

With "not shown" the finding is withdrawn for that sea in the README and on its page.

**Can the test see a slope at all?** The same run with intervals that do fall with company, by 2.6% and 2.3% for each doubling. We report what comes back.

## Already seen

- The published slopes, all of them.
- For lone planted whales off Virginia to Florida in recordings from which the real whales had been taken out: 94 to 98% are heard at every interval from 0.40 to 1.3 s, and 2 to 8% of these get an interval wrong by 5% or more. So we expect little from missed slow whales there.
- In made-up seas off Virginia to Florida, with several numbers of whales and distances: the share of tracks that are not even stays at 2 to 9%, below the real 8 to 27%. How the pace went with company there was not computed.
- Trial runs of these programs on 60 recordings and 20 files, without looking at a slope: 86% and 79% of the planted whales are heard "anywhere", 71% and 57% "beside", 51% and 57% "on top".

**We expect** "stands" off Virginia to Florida. In the Gulf of Mexico, where eight clicks in a minute are enough for a track, we do not know.

## What it cannot tell

- Whales that are never heard, in company or alone, are missing here as in the published tables.
- The other whales of the recording may be mixed up already. Their number is taken as published.
- If large slow whales hunt alone, the slope is real and says nothing about company. This plan is only about the counting.

---

# Part 2, off Virginia to Florida only

**Added on 2026-12-25 at 07:08 UTC. The planted whales of part 1 were being computed. No slope of part 1 or of part 2 had been printed.**

**Why.** At 07:04 UTC we read [#2864](https://github.com/DenisSergeevitch/whales2human/pull/2864) and the plan of [#2869](https://github.com/DenisSergeevitch/whales2human/pull/2869) by @cheack. They found a way to a false slope that part 1 does not hold: **whales of one hour click alike, fast ones are found more easily, so a fast hour looks full.** One planted whale in a real crowd cannot show this, because its pace is ours and the crowd is not. So the sentence in part 1 that it "holds everything that the way of counting does" is wrong.

@cheack tests this for the Gulf of Mexico in #2869. We leave it to them and do the coast, which #2869 leaves out.

**Seas.** Every whale of every recording is taken out and all of them are replaced by ours, in the real rest of the sound. Numbers are set so that as many are heard as in the real recordings, recorder by recorder. Whales of one hour share part of their pace, which fades over days. **No pace knows how many whales there are.**

| Setting | Values |
| --- | --- |
| Where the whales are that nobody heard | anywhere; half of them near a heard one (30 degrees); nine in ten close to one (10 degrees) |
| Common part of the pace | 0.47, as alike as real whales of one recording (+0.42 for even tracks) come out; 0.75 |
| Clicks missed, besides those that the lone whales had lost already | none; 15% |

**All twelve seas vote**, six rounds each. What is left = published slope - mean slope of the sea, with days drawn and the uncertainty of that mean.

**The verdict off Virginia to Florida is now:** *stands* if part 1 says so **and** what is left lies below 0 in all twelve seas. *Not shown* if part 1 says so or if it reaches 0 in more than six. *Depends on the sea* otherwise.

**The verdict of part 1 in the Gulf of Mexico** is about mixed and lost clicks only, whatever it is. For the full hour see #2869.

**Seen before:** in five seas made while the program was built, with a common part of 0.47 and no more clicks missed, whales of one recording came out alike by +0.36 to +0.40, and 2 to 9% of the tracks were not even (real 8 to 27%). Their slope was not computed.

## Changed after the plan, before any slope of a made-up sea was seen

*25 December 2026, 07:43 UTC. Part 1 had been scored at 07:33 UTC ([output](score.txt)). `seas.py` had not run until then.*

- **It stopped at the start:** two files are called `pace.py`, and the wrong one was loaded. One line repairs that.
- **Too few whales came in twos.** The first sea gave 495 recordings with two whales heard, the real ones 904. The program had smoothed over neighbouring numbers of whales and so mixed up one and two. The smoothing is gone, and small numbers get more tries. Now it is 860 to 910. We looked only at the columns up to `alike`. The run was stopped and its table deleted, unread to the right of them.
- Settings, votes and verdicts are as planned.

---

# Part 3, off Virginia to Florida only: does our sea lose slow whales as easily as the real one?

**Added on 2026-12-25, after the scores of parts 1 and 2, before any loss below was counted, in a real recording or in a sea.**

**Why.** @cheack did their own seas for the coast in [#2876](https://github.com/DenisSergeevitch/whales2human/pull/2876). In them counting explains 0 to 1.2% of the slope and what is left is below 0 in 37 of 40, so their verdict is "undecided". They name what is missing: **how many whales the programs lose on real clicks for each 1% of slower clicking.** If it is much more than in made-up seas, counting can explain the whole slope. The same doubt holds for our twelve seas. The whales in them have the clicks of lone whales that were heard well, and real ones may be closer to the edge of being missed. @cheack plans to measure it from the sound in [#2889](https://github.com/DenisSergeevitch/whales2human/pull/2889). We have the click tables of all 4,335 recordings and need no sound, so we take their measure from that plan.

**The measure.** Every click time of a recording is multiplied by 1.1, clicks past its end are dropped, and the programs look again. Loss = share of whales gone, as a logarithm, for each 1% of slower clicking. A second way, which @cheack also names: 10% of all clicks are left out at random. Both ways vote. 20% is shown and does not vote.

The same is done to the twelve seas of part 2, two rounds each. **What a sea lacks** = loss in the real recordings - loss in the sea. Range: 95%, whole days of a recorder drawn 4,000 times, with the uncertainty of the sea.

**Then the seas are made again** and what they lack is taken out by force, as in #2876: a heard whale stays with the chance (interval / a fast one of its recorder, the 5th percentile)^(-what is lacking), at most 1. More whales are put in, until as many are heard as in reality. Four rounds, for both ways, with what is lacking as counted and at the upper end of its range. A sea that loses more than the real recordings is left as it is.

| Verdict off Virginia to Florida | If what is left of the published slope lies below 0 |
| --- | --- |
| **Stands** | in all twelve seas, both ways, with the upper end |
| **Not shown any more** | in fewer than half of the seas, one of the ways, with what is lacking as counted |
| **Undecided** | anything else |

"Not shown any more" or "undecided" replaces the verdict of part 2 for the coast. The page, the title and the table of discoveries then have to say so.

**Check first:** with the clicks as they are, the program must hear at least 98% of the published whales again. In a trial on 217 recordings it was 418 of 418.

**Already seen.** Everything in parts 1 and 2, #2876 with its forced losses, and the plan of #2889. In #2876 1.9% taken out on top made -1.9 to -3.2% by itself. In the Gulf of Mexico the program there lost 0.5 to 0.7% with slower clicks and 1.4 to 1.9% with clicks left out. No loss off Virginia to Florida.

**We expect** that real whales go more easily than ours, by a few tenths of a percent. If it is one percent or more, the result will not survive.

**What it cannot tell.** Slower clicks also stretch gaps and echoes. Whales that are never heard at their real pace are not counted.

## Outcome of part 3, 2026-12-25, 12:50 UTC

**Undecided.** What is left lies below 0 in 12 of 12 seas three times and in 11 of 12 once: slower clicks, upper end, the sea "most close, more, 0%", -1.1% (-2.3 to +0.1). The real recordings lose 0.88% of the whales for each 1% of slower clicks, more than any of our seas, as we expected. Outputs: [loss-rate.txt](loss-rate.txt), [loss-score.txt](loss-score.txt).
