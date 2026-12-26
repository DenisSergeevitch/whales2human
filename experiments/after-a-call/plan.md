# Plan: when a whale begins to call, do the others that hunt below change what they do?

Written on 25 December 2026 (public since 05:18 UTC), before anything that a whale of the 84 test encounters does after a call was read out. The same question for whales at the surface has a plan of its own, [plan-after.md](../gulf-fast-start/plan-after.md), public since 00:37 UTC. Both are counted together and go on one page.

## Question

A whale calls. Others hunt a few hundred metres deeper and go on clicking. In the next half minute, two minutes and ten minutes, do they do anything that their own last minutes do not foretell?

- **Sound:** the first call of a bout, after at least two minutes in which no call was heard.
- **Listener:** a whale that hunts. The recorder lies 10 m above the bottom and hears each of its clicks twice, straight and from the surface. The delay between the two draws a line that moves as the whale goes up or down. One line is one whale. It must have been followed for at least three minutes, up to the call, **from the sound before the call only**.
- **Next move:** it falls silent, it turns, it comes up, or its hunt ends.
- **Strongest rival:** whales of a group come and go together, with or without a call. So the listeners are compared with listeners of the same encounter at moments far from any call. And whatever is seen after the call must not be there already shortly before it.
- **Second rival:** the listener is the caller itself, which cannot click and call at once. A line at the delay of the call's own echo is left out. But some calls have an echo too faint to be heard. So a silence counts only if it is also there where the echo of the caller is read and lies elsewhere.
- **Third rival:** the clicks of the call fall between those of the listener and thin its line. They are left out.

**Expected:** I would like to see them come up. In the training encounters below nothing like that shows, so I expect no answer.

## Why here

The project's own [summary of 300 listener tests](../../theories/current/listener-summary.md) says that nobody has shown an answer, that nine in ten of these tests share the same tags, and what is missing: sound and movement on 12 to 40 new days. [Ten tests with planted answers](https://github.com/DenisSergeevitch/whales2human/pull/2818) (open) found that none of them notices half of the answers. These recordings have movement for whales of many days, though only up and down. No tag is needed.

## What was seen before this plan

- **Training: 35 encounters**, those in which the way of a deep caller was counted on [our page](../../theories/failed/gulf-fast-start.md). All four next moves were looked at there, in several versions. At the beginning of bouts the listeners did the same as at quiet moments (by the count below: 361 bouts in 34 encounters, *falls silent* +.02 with limits -.07 to +.10, *turns* +.009 with -.005 to +.023, *comes up* +.008 with -.016 to +.037, *ends its hunt* -.04 with -.09 to +.02). 93 practice hours of recorder dep01_s6 served to build the follower.
- **Test: the other 84 encounters.** Only sound before the calls was used, to see how many listeners there are: 207 bouts with 334 listeners in 56 encounters. And the calls themselves had their blind look (rule 10). What these whales do after the call has not been read out. One count of our earlier page touches it: how often a whale leaves the surface around one call of each encounter.

## Method in full

1. **Calls, encounters, bouts.** All calls of both rounds of [the earlier page](../../theories/failed/gulf-fast-start.md) that the eye has not struck out, in encounters as there. A bout begins with a call after at least 120 s without one, or with the first call of the encounter. The sound from an hour before the first call to an hour after the last is cut into steps of 5 s. **The moment** is the beginning of the step in which the call begins. **Shortly before:** the same 2 min before every bout, and 10 min before those that follow 10 min without a call. **Quiet moments:** every 3 min from 40 min before the first call to 40 min after the last, at least 15 min from every call. A moment counts only if none of the steps from 3 min before to 15 min after it is a hole (more than 95 of 100 levels are zero).
2. **Table.** For 20 min to each side of the moment the sums and numbers of rule 9 of [plan.md](../gulf-fast-start/plan.md), for every 5 s and .973 ms. Clicks that belong to a call (within 3 ms) are not used. The five minutes that are put over their own root mean square are counted from the moment, so nothing after the call changes what was before it. The value of a step and bin is the sum over three neighbouring bins over the root of their number, limited to ±2.5, and zero where the number is below three. The first 20 bins are not used.
3. **Path ahead.** From a bin and a way at one step the best path over the next 36 steps, forward or backward. Ways run from -2 to 2 ms/s by .1. At each step the way may change by .1 or stay. The position moves by the way times 5 s, in quarter bins, and stays within 60 bins of the start. The best path has the largest sum of values, less .35 for every change of way.
4. **Going on.** The first 12 steps of the path are taken if the mean value of its first 24 steps is 1.45 or more and that of its first 12 is 1 or more. Then the next path starts from there. Near the end of the table, where fewer than 24 steps are left, only the second condition counts. In sound turned round in time, where no echo can be, 24 steps ahead reach a mean of 1.36 in 5 of 100 trials.
5. **Lines.** Begin with the straight minutes of rule 3 of plan-after.md that score 7 or more and lie before the moment, best first. From the middle of each go on to both sides. A line of 24 steps or more is kept and closes the bins from 5 below to 11 above it for the next ones. A shorter one closes its own minute. A minute with more than 3 of its 12 bins closed is passed over.
6. **Listener:** a line of 36 steps or more whose last step is one of the last four before the moment. A line is left out if a call that begins within a minute from the moment has an echo of its own within 6 ms of it. From the last step of the line the path of rule 3 goes on to 36 steps after the moment.
7. **Next move,** from the last step of the listener:
   - *falls silent:* the mean value of the path in the first 30 s after the moment;
   - *turns:* the way over the first two minutes of the path less the way over the last 30 steps of the line, without its sign;
   - *comes up:* the same with its sign;
   - *ends its hunt:* going on by rule 4 ends within 10 min.
8. **What its own past foretells.** For each of the four a straight-line forecast from the mean value of its last 24 steps, of its last 6, the logarithm of its age in minutes (at most 20) and its way without the sign. The weights come from the quiet moments of the training encounters and are in [listeners.py](listeners.py). Counted is what is left.
9. **Count.** One number for each bout: the mean over its listeners. From it the mean of the quiet moments of the same encounter is taken off (if fewer than five of them have listeners, that of the same deployment, or else of all test encounters). *Falls silent, turns* and *comes up* use every bout, *ends its hunt* only bouts after 10 min without a call. The encounter is the unit: its differences are added up. p: every encounter's sum keeps or changes its sign by lot, 100,000 times, and p is the share of draws at least as far from zero as what was seen. 95% limits by drawing encounters.
10. **Blind look at the calls.** The first call of every bout with a listener was shown as in the earlier rounds, in an order drawn by lot, without place, date or listeners, and by the same working rule. Of 172 calls 17 were struck out ([looks.csv](looks.csv)), 35 had their word from before. A bout whose first call is struck out does not count. The same holds for the time before it.

**An answer is seen** if for one of the four

- p is .0125 or less (.05 shared by four),
- it is new: from every bout take what was counted 2 min before it (for *ends its hunt* 10 min). What is left goes the same way, p ≤ .05,
- for a silence: it is also there, p ≤ .05, in the bouts in which the echo of a caller is read within the first minute,
- and the second program agrees.

**No answer seen** in any other case. Then we say how many listeners at most can have answered: the 95% limit over what the measure does when every listener answers.

**What the count can find.** Answers were made up in the training sound itself and went through every step from rule 3 on. With 54 encounters, 4 bouts in each and 2 after a long silence, an answer is seen in so many of 100 tries:

| What the listeners do | one in five of them | half of them | all of them |
|---|---:|---:|---:|
| silent for 15 s | 10 | 85 | 100 |
| silent for 30 s | 42 | 100 | 100 |
| turn by .4 ms/s, up or down | 25 | 100 | 100 |
| come up by .2 ms/s more | 15 | 88 | 100 |
| come up by .4 ms/s more | 43 | 100 | 100 |
| end their hunt within 5 minutes | 9 | 80 | 100 |

Without any answer it says so in 1 of 100 tries. A delay that changes by .4 ms/s means .3 m/s up or down for a whale right above the recorder, more for one to the side. In the tries the extra demand on a silence (third line above) was left out, so a silence is a little harder to see than the table says.

**What can hide an answer.** The whales hear calls that the program misses, so some bouts begin earlier than we think. And a whale that we follow may be too far from the caller to care.

**Without a vote:** the training encounters, and all encounters; bouts that begin with a fast and with a slower call.

## What the answer would mean

A yes is a forecast: after a call on new recordings, whales that hunt do something that neither their own last minutes nor other moments of the same encounter foretell. It would not show that the call was meant for them. A no says that hunting whales go on as before when another one begins to call, within the limits given. It says nothing about whales at the surface, about moves to the side, or about answers in sound.

A second program, [recount_listeners.py](recount_listeners.py), is written from this text and not from [follow.py](follow.py) or listeners.py.

---

*Note of 05:31 UTC, 25 December, before any look at the test encounters after a call:* **the two programs agree on the training encounters.** The second one makes its own list of the 2,249 moments, and it is the same list. It follows 3,077 listeners, the first one 3,084, and 3,043 of them are the same (delays within 3 ms). Its four numbers are +.006, +.009, +.006 and -.041 where the first program has +.015, +.009, +.008 and -.039. Its search for the best path was rewritten to run faster. On 150 made-up tables old and new gave the same path.

---

*Note of 15:16 UTC, 25 December, after the maintainer's review:* the made-up answers behind the table above now have their own files. `KEEP=keep python3 listeners.py planted planted.csv` makes [planted.csv](planted.csv) from the sound, `python3 listeners.py power > power.txt` counts them without the sound, 1,000 tries for each line where the table above had 400. The numbers differ by at most 4 of 100. In that table "end their hunt within 5 minutes" is what the made-up listeners do. The measure is the one of the plan, an echo line that is over within 10 minutes.
