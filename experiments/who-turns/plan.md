# Plan: after a call, who goes down, the caller or a whale whose tag recorded it?

**Counted once, on 28 December 2026 at 16:02 UTC, with the rules below: [no difference shown](../../theories/failed/who-goes-down.md).** The text under this line is as it was before the count.

@sergey-nechaev with Claude Code (Claude Opus 5.6) · 28 December 2026 · public before the count of rule 7 was run on a real call. **Exploratory all the same,** see [what we have seen](#what-we-have-seen). Checked by @siriusfreak before the count, made clearer after that, and stricter in one rule ([changes](#changes-before-the-count)).

## The question

@Tenischev found that whales of the Gulf of Mexico go down 6 to 18 minutes after a call, more than at other times of the same hours, and it held on new sound ([T-4386](https://github.com/DenisSergeevitch/whales2human/pull/4386)). One microphone cannot tell two things: **who goes down, the caller or another whale, and whether the call tells more than the moment does.** Whales that have just come up will soon go down again, call or no call.

A tag can tell both. It knows the depth of one whale all the time, and its list of calls says which are the wearer's own. So we ask twice, off Dominica:

1. After its own call, does **the caller** go down 6 to 18 minutes later more than it does from the same point of its dive without a call?
2. After a call of another whale, does **the wearer, whose tag recorded it,** do so? The sound reached the tag. Whether the whale heard it, no tag tells.

| | |
| --- | --- |
| The sound | the first coda on the tag after half an hour or more without one. This is the "what a listener could know at the time" of T-4386 |
| Moment of the forecast | the first full second after the last click of the call |
| Caller, and whale that is forecast | question 1: the wearer is both. Question 2: another whale calls, the wearer is forecast |
| Behavior and time | the net way of the wearer from 6 to 18 minutes later (rule 3) |
| Compared with | moments without a call at which a whale was at the same point of its dive (rule 5) |
| Unit | the recording day. Every day counts the same |
| Our bet | no difference: the moment explains the turn |
| Strongest rival | that the wearer is not at the same point after all. We match depth, way and time, not company: a whale that calls is in company, and company may make a rest longer or shorter |

**Closest results.** @sergekzhr took the rules of this plan to tagged males off Norway and has counted already ([T-4430](https://github.com/DenisSergeevitch/whales2human/pull/4430), [below](#other-whales)). Off Dominica a tagged whale seldom left the surface in the first minute after a coda ([T-1577](../../theories/current/next-move.md) by @Danikanik) and in the five minutes after another whale's ([T-1606](../../theories/failed/silence-before-leaving.md) by @kateryna-che). Both pages say that the moment may explain it. Other whales left as often as at other times ([T-2892](../../theories/failed/untagged-listeners.md) by @vectorvp). In the Azores whales stayed up for four minutes after their own coda, just short of the threshold ([T-2139](../../theories/failed/coda-then-stays.md) by @ponikarovskii). Of these only T-4430 asks about 6 to 18 minutes, and none puts the same question to the caller and to another whale. On the Gulf recordings two studies ask whether the call tells more than the moment. Knowing the call lowered the error of a forecast from the last 36 minutes by 5.2%, and zero was not excluded ([T-4387](https://github.com/DenisSergeevitch/whales2human/pull/4387) by @alitsvin). It helped almost as much to tell the *past* (3.6% against 4.6%, [T-4397](https://github.com/DenisSergeevitch/whales2human/pull/4397) by @weals-theater). We share tags with T-1577 and T-1606 and days with T-2892, and no recording with T-4386. What tells the explanations apart is a turn that is more frequent than after alike moments without a call.

## What we have seen

**The moment alone foretells a turn.** This needs no look at what follows a call ([output](states.txt)). Of the 17 own calls that count, 10 come while the whale rises from the deep and 5 while it is at the surface. When a whale is at such a point and nobody has called, its net way 6 to 18 minutes later is **+.33** on average, and at the points of the calls of others +.27. At any minute of the records it is +.003.

**So a comparison with other moments of the same hours says "yes" without any call.** We put stand-ins in the place of the calls: moments at which nobody had called for half an hour, with the whale at the same point of its dive. We held them against the moments 15 to 54 minutes away, as T-4386 does first. In 400 studies of this kind the stand-ins "went down more" (chance at most .025) in **100%** for question 1 and **98%** for question 2, by +.45 and +.35 ([output](rehearse.txt)). T-4386 says itself that the moment may explain much of its result. Here is how much it can be for a whale whose depth we know. How much it is in the Gulf, tags off Dominica cannot tell.

**One look too early.** While we tried the program on stand-ins, one line without a vote ran on the real calls by mistake. It was the line for calls after ten minutes of silence, and all 17 and 21 calls of this plan are among those. It said: own calls 24, seen +.417, foretold +.298, more by +.119, chance .007. Calls of others 28, seen +.229, foretold +.263, more by −.035. The trial can no longer reach a real call. But **both answers are partly known. So this study is exploratory, and a "yes" will need other whales** ([below](#other-whales)).

**One rule was changed after that look:** moments from the call's own cycle no longer count as alike. Our [second program](second.py), written from the text of this plan, left them out and showed the difference. A later moment of the same rest is there only if the whale stayed up long after the call, so it must not be used. The change moves what is foretold by +.002 and +.004. What it does to the answer we do not know. The count under the rule as it was before is printed too (rule 9).

These tags have been used for dozens of studies in this project, some of them about leaving the surface.

## Data

- **Calls:** Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, recordings of the Dominica Sperm Whale Project ([S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605…9856`), 23 tags on 14 days from 2014 to 2016. A call begins at `TsTo` and ends `Duration` later, in seconds of the depth record of the same tag, no shift. (The record of 091a skips 11 s at 6,432 s, and its calls skip with it.) `Focal` = 1 is the wearer's own. Where the field is empty (133b) all calls count as those of others, as [known-faults](../../tools/known-faults.md) says. Two of the 21 calls of question 2 are from there (lines 3753 and 3827 of the table), and they may be the wearer's own. The label may rather be one of loudness ([T-748](../../theories/current/caller-audio.md)), so "own" can be wrong for a loud neighbour.
- **One coda on two tags.** On day 090 of 2015 the 8 calls of question 2 are 6 codas: lines 2084 and 2369 are one, lines 2163 and 2451 another, each heard by the tags 090a and 090b. And line 2150, a call of another whale on 090a, is line 2438, the wearer's own on 090b: one coda, once in each question.
- **Depth:** Ellen Jacobs, Shane Gero and colleagues, [S06](../../SOURCES.md#s06-depth-and-posture), through [tools/s06.py](../../tools/s06.py) with its repairs of the pressure and its end of every record. 106a ends at 30,625 s, when its tag came off, and 078c at 16,346 s, where its clock skips.
- **The list has holes.** Near the surface (0 to 2 m) a tag lists 23 of 263 calls that a second tag of the day has, and below 400 m none of 199 ([T-1653](../listing-share/README.md)). So "half an hour without a call" means "without one that the tag heard". Among the moments without a call some had one. This makes a "no" weaker.

## Rules

**1. Depth** is read at full seconds *t*: the sample nearest to *t*.

**2. Where a whale is in its dive** comes from the seconds up to *t* alone.

- The *surface* is 22.5 m or less, as in T-2139. A *deep dive* is one that reaches 200 m. It ends with the first second at the surface.
- Not yet down to 200 m since the last deep dive: *at the surface* (22.5 m or less) or *under water*. Its *age* is the time since that dive ended.
- In a deep dive: *coming up* if it rose by 13.5 m or more in the last 60 s, *going down* if it sank by as much, else *level*. Its age is the time since the last second at the surface.
- Before the first deep dive of a record we do not know the point, and the call does not count. From the second at which that dive reaches 200 m on, we do.
- A whale *leaves the surface* at its last second at the surface before a deep dive.

**3. Net way.** Take the twelve minutes from 6 to 18 minutes after the moment, from full minute to full minute, counted from the moment and not by the clock. The net way is the share of them in which the whale sinks by 13.5 m or more, less the share in which it rises by as much. (13.5 m a minute changes the delay of the surface echo above a deep microphone by .3 ms each second, the limit of T-4386.) Its value goes from −1 to +1. T-4386 divides by the number of pieces and 3. Here there are always twelve.

**4. Calls.** A coda counts if no coda on this tag's list ended in the 1,800 s before its start (the record's start counts as an end), and if 18 more minutes of the record follow. The second condition is known only later. It has to do with the tag coming off, not with the whale. The moment is the end of the coda, rounded up to a full second.

**5. Alike moments.** A *cycle* runs from the end of one deep dive to the end of the next. The first stretch of a record, up to the end of its first deep dive, counts as a cycle too, and so does the last one, which the end of the record cuts off. From every cycle of every tag we take one moment, the one whose age is nearest, if

- it is not the call's own cycle;
- the whale is at the same point (rule 2), and no coda ended in the 1,800 s before (here, too, the record's start counts as an end);
- the ages differ by at most 60 s at the surface, 300 s under water, 600 s in a deep dive;
- not at the surface: the depths differ by at most 25 m or 15% of the call's, whichever is more;
- at the surface or under water for 20 minutes or longer: compared only with such moments, whatever their age. Every 60th of the seconds of a cycle that qualify counts, together as one cycle. Younger ones are compared only with younger ones;
- it is on another day, or on the same tag at least 54 minutes away. Other tags of the same day are left out, as they may show the same event;
- 18 more minutes follow.

A call with fewer than 10 such cycles does not count.

**6. Foretold** is the mean net way over these cycles, each counted once. For every call: seen less foretold. First the mean over the calls of a day, then over the days.

**The second way of counting** takes every minute alike instead of one moment from every cycle: of the seconds of a cycle that qualify under rule 5 the first and every 60th after it, and all of them, from all cycles, count the same. It, too, asks for 10 cycles.

**7. Chance.** For every call draw one of its cycles by lot (and one of its moments, if it has several), 100,000 times (numpy, `default_rng([4386, 0])` for question 1 and `[4386, 1]` for question 2). If one coda is a first call on two tags of a day ([coda-pairs.csv](../../tools/coda-pairs.csv)), the two draws are tied (*changed 12:16 UTC*, [why](#changes-before-the-count)): both tags get the same cycle as often as this is possible while each of them keeps an even chance over its own list. Say the lists have *m* and *n* cycles. If the first tag has drawn one that is in both, the second gets it too, with chance *m*/*n*, or always if *m* is not below *n*. Otherwise it draws from its own list, where a cycle that is in both weighs 1/*n* less the smaller of 1/*m* and 1/*n*, and any other 1/*n*. In the second way one of all the minutes is drawn (`[4386, 0, 1]` and `[4386, 1, 1]`), and such a pair is tied in the same way, by the minutes with the same number in the same cycle. *p* is the share of draws that reach what was seen, or stay as low, with what was seen counted as one more draw. The 95% limits come from 10,000 sets of days drawn anew.

**8. The words need both ways of counting.** For each question: "more than the moment foretells" if in both ways at most .025 of the draws reach what was seen, "less" if in both at most .025 stay as low, else "no difference shown". If both upper limits lie below +.18 (question 1) or +.24 (question 2), we add that a call which sends every second whale down is unlikely. That is what such a call gives, see below.

**9. Without a vote,** all printed whatever they say, all with one moment from every cycle:

- leaving the surface more than 6 and at most 12 minutes later; the net way from 0 to 6, 6 to 12 and 12 to 18 minutes;
- only calls while the whale comes up or is at the surface; only while the tag is 2 m deep or more; without each day; every whale that wore a tag the same weight instead of every day, and days in a row taken as one (both *added 11:04 UTC*); without 133b (question 2); first calls after ten minutes of silence;
- **the other readings of rule 5:** with the call's own cycle, as the rule was before [our early look](#what-we-have-seen), and with cycles between two deep dives only, without the first and the last stretch of a record;
- as T-4386 compares: against the moments 15 to 54 minutes away, whatever the whale did then. That is every third minute from 48 to 15 minutes before the call and from 15 to 54 after it, if 18 minutes of the record follow, and at least 5 of them;
- both questions together. The coda that is in both then counts twice, once for each whale;
- the days of question 1 together with the 15 days of T-4430, every day the same weight.

## What could it see?

The same stand-ins in 400 studies each ([output](rehearse.txt)). All stand-ins of a day come from one day where possible, so that what its whales share stays in. It is another day, but in 9 and 4 of 100 cases another dive of the same tag. To make a call matter, some stand-ins get a new net way: that of an alike moment, drawn by lot, after which the whale left the surface 6 to 12 minutes later, if this is higher than their own. (Of each cycle only the first alike moment is asked. If the whale left after none, it is 8/12.) Each study has 1,000 draws for the chance and 1,000 sets of days for the limits.

"More by" is counted with one moment from every cycle, "more" needs both ways.

| The call makes a whale leave in | 1. more by | 1. "more" | 2. more by | 2. "more" |
| --- | ---: | ---: | ---: | ---: |
| none of the cases | +.01 | 3% | .00 | 2% |
| every fourth | +.10 | 38% | +.11 | 35% |
| **every second** | +.18 | **80%** | +.24 | **84%** |

T-4386 found about one more whale leaving for every fourth call. If the caller alone did that, we would miss it in two of three studies. **So a "no difference" refutes little.** With nothing there the study says "less" in 1% and 2%. The 95% limits are too narrow with so few days: they hold the truth in 85 to 91% of the studies.

What the program says of a moment, the point of the dive, its age and the silence before it, does not change if all that follows is exchanged: tried at 300 moments ([output](known.txt)). The alike moments are another matter. They are the yardstick and come from whole records, later dives of the same tag among them. The second program finds the same 38 calls and the same alike moments for each of them, and foretells the same (+.332 and +.269, in the second way +.300 and +.242). [A third one](https://github.com/DenisSergeevitch/whales2human/pull/4413#pullrequestreview-6527478300), written by @siriusfreak from this text without a look at ours, finds the same in the first way. The second is newer than that check.

## What it cannot show

- That a whale heard the call, or that the call sent anybody down. A whale in company may be about to leave, and call for that reason.
- What happens in the Gulf of Mexico.
- Who called, where the label is wrong.

## Other whales

**Norway, counted before us.** @sergekzhr took the rules of this plan to tagged males off Norway ([T-4430](https://github.com/DenisSergeevitch/whales2human/pull/4430), public with its result on 28 December, 07:43 UTC): 29 first calls on 15 days, more by +.081 (−.098 to +.264), chance .14, so "no difference shown". We have [counted it again](https://github.com/DenisSergeevitch/whales2human/pull/4430#pullrequestreview-6527750582) with a program of our own and found the same. That recount made one rule here stricter ([why](#changes-before-the-count)).

**The Azores, fixed now.** No answer of this study can count as held, because we have seen a part of both. So here is a test that can, fixed before the count here, as a program: [azores.py](azores.py).

- **Whales:** the seven tags of August 2010, on five days, whose depth and codas stand in a drawing of a thesis (Figure III.2 of [S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)). Counted there so far: leaving within four minutes of a coda at the surface ([T-2139](../../theories/failed/coda-then-stays.md)), and hunts and descents after a coda on the way down ([T-2152](../../theories/failed/coda-then-hunt.md), [T-2177](../../theories/failed/coda-then-slower.md)). Nobody has asked about 6 to 18 minutes.
- **Question 1 only.** The drawing marks the wearer's codas alone. So half an hour of silence means there: without one of its own.
- **Reading:** lines and marks as [figure.py](../coda-then-stays/figure.py) by @ponikarovskii takes them, with its limits for 228a and the two pieces of 230a, which count as two records. One column is 63.9 s. The depth at a second lies on the straight line between neighbouring corners of the drawn line. Of several corners in one column the last counts. A coda fills its column, and the forecast is made at the end of it.
- **Then rules 2 to 8 as they stand,** second by second, with the seeds of question 1. The answer is the word of rule 8, so it needs both ways of counting. The sentence on the upper limit is left out: its +.18 was found off Dominica. With fewer than 8 calls or 3 days it is "no decision".
- **Order:** `states` and `rehearse` first, and public. Then `score`, once, whatever comes out here.
- **What the grain of the drawing does:** we redrew the Dominica tags on its grid ([output](grid.txt)). All 38 first calls of the wearer are found again, 32 of them at the same point of the dive, and the moment foretells +.41 instead of +.35. We also drew 24 pages like the one in the thesis, from the seven longest of these records and with calls at random seconds. The program reads the depth back to within 7 to 18 m (median of a record). The end of the column comes up to a minute and a half after the coda. The calls mean nothing there, and the test says "more" on 0 pages and "less" on 3.
- **Who:** we do not have the thesis, its archive does not let programs in. @ponikarovskii and @siriusfreak have worked with the drawing. Whoever has it can run the test, and we would be glad.

## Changes before the count

**28 December 2026, 08:15 UTC** (this line first said 08:17), after [the check by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/4413#pullrequestreview-6527478300), who wrote a program of their own from this text, found the same 17 and 21 calls and the same +.332 and +.269, and looked at nothing that follows a call. **No rule with a vote has changed, and the outputs published before are the same.**

- **Rule 5 says what a cycle is at the two ends of a record.** Both programs counted these stretches from the start, the text did not say so. Five calls fall into a first one (lines 1459, 3092, 3400 and 3688, the wearer's own, and 2581, of another whale) and one into a last one (3698, own). Without these stretches the same calls count, and the moment foretells +.350 and +.289 instead of +.332 and +.269. That count is now printed without a vote, and so is the one with the call's own cycle, as the rule was before our early look (+.330 and +.265).
- **Rule 5 may lean a little, and it stays.** It takes one moment from every cycle. A call at any second would fall more often into a cycle that stays long at that point. So we took 3,792 quiet seconds by the clock, as if each were a call: what followed was .018 less than rule 5 foretells (from .055 less to .017 more, [output](states.txt)). At the points of the real calls it foretells +.300 and +.242, if every minute counts the same. A lean of this size works against "more" and for "less". In 400 studies with stand-ins picked by the minute "more" came in 4% and 0%, "less" in 1% and 3% ([output](rehearse.txt)). We do not change the rule, because we have seen a part of the answer and the change would help a "yes". The other count is printed beside it.
- **The test for the Azores is fixed,** see above.
- **Written out:** when a whale leaves the surface, what a full minute is, on which clock the calls are, the moments T-4386 compares with, how a call is made to matter in the rehearsal and with how many draws, and the seeds.
- **Said more carefully:** that the tag recorded a call and not that the whale heard it, that both questions are partly seen, where stand-ins come from, what the test with exchanged data shows, one coda on two tags, and the empty field of 133b.
- **T-4430** is named and gets a line without a vote.

**28 December 2026, 08:31 UTC** (this line first said 08:34), after we had [counted T-4430 again](https://github.com/DenisSergeevitch/whales2human/pull/4430#pullrequestreview-6527750582), which uses our rule 5 off Norway.

- **A word now needs both ways of counting (rules 6 to 8),** here and in the Azores. Off Norway the lean named above shows clearly. We took 4,669 quiet minutes of the Norwegian tags as if each were a call. What followed was .036 less than one moment from every cycle foretells (from .069 to .006 less), and .001 less than every minute alike foretells. Off Dominica it is .018 and .001 ([output](states.txt)). So the first way foretells a little too much sinking. That makes "less" and "unlikely" come too easily and "more" too seldom.
- **This can take a word away and never give one.** Whatever one moment from every cycle says is printed as before, and all numbers published before are the same. In the rehearsal "more" comes as often as it did: in 3% and 2% of the studies with nothing there, in 80% and 84% if every second whale leaves. "Less" comes in 1% and 2% instead of 2% and 3% ([output](rehearse.txt)).
- We do not let the second way speak alone. In the rehearsal it said "more" in 6% and 7% of the studies with nothing there.

**28 December 2026, 11:04 UTC.** No rule with a vote has changed, and all outputs published before are the same.

- **Two more lines without a vote, because a day is not always a new whale.** S19A names the wearers. The 17 calls of question 1 are of 10 whales, two of them on two days each: JOCASTA with 5 calls and FORK with 2. The 21 of question 2 were recorded on 8 whales, FORK again on two days. (The one of 103a has no name.) And 31 March and 1 April 2015, days 090 and 091, follow each other: 2 of the 17 calls and 11 of the 21 are from there. So each question is also counted with every whale the same weight, and with days in a row as one.
- **By the clock.** In [T-4386](https://github.com/DenisSergeevitch/whales2human/pull/4386) the maintainer found a call after midnight that had been given the date of its file. Here a day is the one on which the tag was put on. By the starting times in S19A (`TagOnTime`) none of these calls comes after midnight, and no records of two days overlap. For 133a, with three calls of question 1, the table gives no time.

**28 December 2026, 12:16 UTC,** after @eugeneasib with Codex had read how we draw ([T-4499](https://github.com/DenisSergeevitch/whales2human/pull/4499)).

- **Rule 7 now gives both tags of one coda an even chance over their own cycles.** Until now the second tag took the cycle of the first wherever it had it too, and otherwise drew from its whole list. So a cycle that is in both lists came too often for the second tag. T-4499 shows with made-up lists that this can turn a chance of .10 into one of .01, only because one tag comes before the other.
- **Here it moved nothing that one could see.** Question 1 has no such pair. Question 2 has two. Lines 2084 and 2369 have 93 and 61 cycles, and 53 are in both. Lines 2163 and 2451 have 90 and 26, and all 26 are in both, so there the old draw was even as well. The mean of the draws was .00005 too high, and their spread is .07. This was counted in the lists of comparison alone. Nothing that follows a call was read, and all outputs published before are the same.

**28 December 2026, 15:03 UTC.** No rule, no program and no output has changed.

- **The starting times in S19A are an hour early for seven tags:** 078a, 090b, 091a, 091b, 097a, 100a and 100b ([T-2023](../../theories/current/dive-order.md#camera-clocks-for-ten-tag-days)). We use these times for one sentence only, the one on midnight above. It stands with the hour added: the last coda of any day ends at 22:07.
- **Seen in the meantime.** To find the studies that this hour touches, we ran three finished programs again at 14:54 UTC, on the same tags. One, of [T-2821](../../theories/current/joint-starts-by-stage.md), prints what a second tagged whale was doing when two whales began a coda together. One, of [T-186](../../theories/failed/offbeat.md), looks at the tilt of a wearer in the four seconds after a click, and one, of [T02](../../theories/current/two-listeners.md), at whether it calls within three seconds. None of them looks at the minutes of rule 3, and nothing from there went into this plan.
