# Plan: who made the call? The sound answers, the direction judges

25 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · written before the sound of any call outside 19 July 2017 was compared for this question

## The question

Two whales call at the same place. A new call comes. **Which of them made it?** One microphone has only the sound of the clicks. We ask whether that is enough.

Off Hawaii we can check the answer. In 2017 a NOAA ship towed a line of hydrophones, and the time between the two ends of the line tells from where a call came. [T-1539](../hawaii-codas-card.md) lists 2,802 calls with this time. So the sound at one hydrophone is the witness, and the direction from the whole line is the judge. They share no number.

**The strongest rival is a very simple rule: the last whale that called calls again.** Whales often call several times in a row. In [T-2686](../../discoveries/who-clicks.md) the spacing of the pulses in a click named the caller of a call in 41 of 46 cases, and this simple rule in 41 of 46 too. In [#2908](https://github.com/DenisSergeevitch/whales2human/pull/2908) by @eugeneasib a vote of voices named 18 of 26 and the simple rule 21 of 26. So nobody has shown yet that the sound of a call tells more than "the same one again".

@Tenischev set the goal: use what we have learned about echoes to make the first step of the project safer, "who made the call?".

## What is a case

All calls come from the table of T-1539 (`hawaii-codas.csv`). A call is taken if

- it is *likely* (`likely` .5 or more) or *clear* (`sharp_db` not below the 10th percentile of the likely calls, `delay_sd_ms` not above their 90th), and has no flag `double`,
- its angle can be used: no flag `endfire` or `turning`,
- **it is not an echo:** it does not repeat a call of the 8 s before it click by click at one lag of more than 20 ms (all clicks but one, at least four, within 3 ms). Such copies come back from the sea floor from the same direction. They would count as "the same whale again" and flatter the simple rule.

These are the rules of [#3086](https://github.com/DenisSergeevitch/whales2human/pull/3086) ([direction.py](https://github.com/Tenischev/whales2human/blob/cab8dd2c99ac569abed1b08463a45cc6c43d0c2d/experiments/who-calls-next/direction.py)), unchanged. 1,089 calls of 17 encounters are left.

**A case** is a call for which we also have

- the last call before it from its own direction, that is within .3 ms of its delay, and not more than 120 s earlier,
- the last call before it from another whale, that is 1 ms or more away in delay, and not more than 300 s earlier.

Seconds count from the end of the earlier call to the start of the new one. The question of each case: does the new call sound more like the first or more like the second?

- **A stay:** of the two earlier calls the one of its own direction was the later one. The simple rule is right.
- **A turn:** the other whale had called last. The simple rule is wrong.

So the simple rule is right in every stay and in no turn, by definition. A sound that only says "like the last one" could not do better. **Whoever tells stays from turns by ear knows more than the simple rule.**

## The sound of a call

[rows.py](rows.py) reads it from one hydrophone near one end of the line, the same one that T-1539 names first for the encounter. The table has the time of each click. We take 50 ms around it, bring them from 500 to 200 kHz, then to 50 kHz below 20.5 kHz, take out everything below 2.5 kHz, and put the strongest moment within 1.5 ms at the main pulse. All clicks of the call are used, each scaled to its own peak. The whole call becomes two things:

- **The row of pulses.** A click of a sperm whale is followed by weaker pulses, because the sound runs to and fro in the head. Each click is matched with its own first 1.6 ms, from .4 ms before the main pulse to 1.2 ms after it, all clicks of the call are averaged, and the part from 1.60 to 6.78 ms after the main pulse is kept in steps of .02 ms, with its sign.
- **The tone.** The mean spectrum of 1.3 ms, from .24 ms before the main pulse on, 100 steps of 195 Hz from 2.5 to 21.9 kHz, as a logarithm less its mean.

Two rows are as alike as their correlation, the best of five shifts of up to .04 ms. Two tones are as alike as the cosine of their angle.

**The score.** (likeness of the rows to the own earlier call − likeness to the other one) / .28 + (the same difference for the tones) / .08. Above 0 the sound names the right whale. .28 and .08 are the spreads of the two differences on 19 July.

**The check on the simple rule.** Say "the last one again", unless the sound speaks for the other whale by more than 1.5. The margin comes from 19 July too. We chose the one that gives most there if only 15 of 100 calls are turns, for so many are turns in the other encounters, as the table tells.

## The rules

Everything is counted on all encounters except 19 July 2017. Every case gets an answer, a tie counts half. Each number has two 95% ranges: one from drawing whole encounters 2,000 times, one from drawing stretches of five minutes.

1. **The sound tells stays from turns.** Take a stay and a turn of one encounter. How often does the sound speak more for the last caller in the stay? Averaged over the encounters with n·m/(n+m) as weight, n stays and m turns. .50 is chance. **Held** if it is .75 or more and both ranges lie above .50. This is the rule that rules the rival out.
2. **The sound names the right whale** in 75 of 100 cases or more, and both ranges lie above 60. Half of them would be right by chance.
3. **It pays:** with the sound as a check on it, the simple rule names more callers right, and both ranges of the gain lie above 0.

**Undecided** instead of held or not held if there are fewer than 200 cases, fewer than 30 turns or fewer than 6 encounters with a turn. We know from the table and from which calls have sound that there will be 240 cases with 35 turns in 6 encounters.

**How likely is a pass?** [power.py](power.py) takes the real times and directions of the test and gives each case a score of the practice day by lot ([output](power.txt)).

| If the sound of the test is | rule 1 | rule 2 | rule 3 |
| --- | ---: | ---: | ---: |
| as good as on the practice day | 100 of 100 | 100 | 54 |
| empty for half of the calls | 14 | 0 | 0 |
| empty for all | 0 | 0 | 0 |

So rules 1 and 2 would tell a good ear from a half deaf one. **Rule 3 is close to a coin toss even with a good ear, because there are only 35 turns.** If it fails alone, that says little. The table draws each case by itself. Real cases of the same two whales hang together, so the true chances are somewhat lower.

## What else is printed, whatever comes out

- Row alone and tone alone.
- The same question put to things that need no voice: loudness, length of the call, number of clicks, rhythm. And the voices of each encounter dealt out anew by lot, 200 times.
- The far end of the line, 38 m away: the new call heard at one end, the earlier ones at the other. What a hydrophone adds to every sound cannot help there.
- Without the biggest encounter. Own call up to 60 s ago and the other's up to 120 s, as in T-2686. Directions within .15 ms instead of .3. Judged by the next calls instead of the last ones. Only likely calls, only clear calls. With the copies off the sea floor left in. By the age of the own call: up to 30 s, 30 to 60 s, 60 to 120 s.
- Every encounter by itself, and every case as a line of a table.

## What we have already seen

- **19 July 2017 is the practice day.** On it we chose the score, the scales and the margin. It has 251 cases with sound, 116 stays and 135 turns. There the sound tells stays from turns in .91 (.86 to .95), names the right whale in 85 of 100 (79 to 90), and as a check it lifts the simple rule from 46 to 65 of 100. That day counts for nothing in the test.
- **Times and directions of all encounters** are known, from the table. The numbers of cases, stays and turns above come from there.
- **The sound of these calls was used once before,** in our own [#3086](https://github.com/DenisSergeevitch/whales2human/pull/3086). There we asked, with a simpler row of pulses (1.5 to 6.6 ms, no tone, another way of matching), how alike two *next* calls are from one direction and from two. Outside 19 July it was .88 for one direction and .43 for two after 2.5 to 10 s, .56 and .78 after .6 to 2.5 s, .25 and .39 for calls 1 to 5 minutes apart. So we know that something of the caller is in there within ten seconds, and that it was not seen at some minutes. Nobody has asked these calls which of two earlier ones they resemble, and nobody has looked at stays and turns.
- **T-2686 and @eugeneasib's tests** used calls of the same table. So this is a new question to known recordings. It is no replication on new ones.

## What could fool us

- **The direction is not perfect.** A line cannot tell left from right, so two whales on both sides can share one delay. Then "its own earlier call" is of another whale. That costs right answers and wins none.
- **It may be the place and not the body.** A whale that sits at another angle or distance sounds different, too, and the echo off the waves above the line can fall into the row. For the question "who made this call, just now?" that does not matter. For a name that lasts it does. The test cannot tell the two apart, and we will say so.
- **Few whales.** 82 of the cases come from one encounter. So whole encounters are drawn, and the count without the biggest one is printed.
- **A fault that we know.** The program that finds the strongest moment adds up energy in 32 bits, and after a very loud moment an error stays in the sum ([#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975)). Here it only runs over 50 ms at a time. It would take a sound 60 dB louder in the same 50 ms to move a click.
- **Calls that the table does not have.** If a third whale has called in between, "the last call" is not the last one. It is the same for the sound and for the simple rule.

## What follows

- **Rules 1 and 2 held:** the sound of a call tells who made it, beyond "the last one again", at this place and within two minutes. We then put a line about it into the README table and propose to the maintainer to say so at the step HEAR of the progress bar. Next is the sea floor, where echoes fall into the row of pulses and have to come out first.
- **Not held:** the page goes to the failed theories, with every case.
- **Undecided:** it goes to the open ones, and says what more sound is needed.

## Run it

    python3 rows.py FOLDER 4 near.csv far.csv           # reads 395 minutes of public sound, 71 GB, and keeps none of it
    python3 whose.py practice near.csv far.csv > practice.txt
    python3 power.py near.csv far.csv 200 > power.txt
    python3 whose.py test near.csv far.csv every-case.csv > test.txt
    python3 recount.py near.csv far.csv > recount.txt   # the same count, written a second time from the words above. It agrees on the practice day

The programs of [#3086](https://github.com/Tenischev/whales2human/tree/cab8dd2c99ac569abed1b08463a45cc6c43d0c2d/experiments/who-calls-next) and [the finder of #2994](https://github.com/Tenischev/whales2human/tree/29871bb1ebee842494abeba52072b4ebddc5f59a/experiments/deep-callers) stand in the folders beside this one. The recordings behind it are listed with size, MD5 and SHA-256 in [recordings.csv](recordings.csv).

## Note of 22:18 UTC: after the first count, a fault in rule 1, and rule 4

The plan was public at 22:14:11 UTC, the count followed at 22:14:40 ([test.txt](test.txt)). Rules 1 and 2 are met: stays told from turns .83, the right whale in 77 of 100. Rule 3 is not: +2.1 of 100, and the ranges reach zero. The second program gives the same ([recount.txt](recount.txt)).

**But rule 1 does not do what the plan says.** The plan calls it the rule that rules the rival out, because "a sound that only says 'like the last one' could not do better" than .50. That is wrong. Sound can drift with time, so that a call resembles whatever was heard last, the more so the shorter ago it was. In the test the own call of a stay was 6 s old and the other's 107 s, in a turn 30 s and 5 s. So the stays have the longer lead. **An ear without any voice, one that knows only how long ago each call was, would tell stays from turns in .80 to .84** ([clock.py](clock.py) `time`, [output](clock_time.txt)). We should have asked for this before the count.

What speaks against such an ear are the turns. There it would always be wrong, and the sound named the right whale in 23 of 35. But 35 are few.

**So here is rule 4, written and public before it was counted.** The clock is made to point to the wrong whale in every case:

- A call, and the last call of another whale before it (1 ms or more away in delay, not more than 300 s ago), as before.
- The last call from its own direction (within .3 ms) that had ended before that one began, not more than 300 s ago. If its own whale has called in between, that call is passed over.

So the other whale's call is always the younger one. An ear that goes by the time is wrong in every case, an ear that hears nothing is right in half. The score is the one of the plan, nothing in it was changed.

**Rule 4 is held** if the sound names the right whale in 60 of 100 cases or more, both ranges lie above 50, and it is right in more than half of the cases that were no turn of the first count. With fewer than 100 cases it stays undecided.

- **What we know of these cases:** there are 123 with sound in 7 encounters, from times and directions. 34 of them are turns of the first count, and their answers have been seen. The other 89 have not. In the middle the own call is 116 s old, that is far longer than in the first count.
- **What the practice day says** ([output](clock_practice.txt)): 158 of 204, 77 of 100 (69 to 86). By the age of the own call it is 80 of 100 up to 60 s, 11 of 16 up to 120 s and 7 of 12 beyond. So the test, with its older calls, should come out lower, perhaps at 65.
- **What it can say:** if it is held, it is the caller and not the time. If not, rules 1 and 2 may still be true, but the rival stays in the game.

Beside it, without a vote: by the age of the own call, without the biggest encounter, row and tone alone, the far end of the line, directions within .15 ms, loudness, length, clicks and rhythm, and pairs of calls that are about equally old.


## Note of 22:45 UTC: after rule 4, and how this folder now stands by itself

**Rule 4 was public at 22:19:00 UTC and counted at 22:19:14. It is held:** right in 85 of 123, 69 of 100 (62 to 75; 59 to 79), and in 62 of the 89 cases that were no turn of the first count ([clock.txt](clock.txt), [every case](clock-every-case.csv)). The second program counts the same. These 89 are not as new as the note above makes them: 60 of these calls had been in the first count, held against the same call of the other whale, but against a younger one of their own. The other 29 calls had not been in it, there it is right in 18.

- **Where the first two versions are.** The plan as it was before the count is [da4760693](https://github.com/Tenischev/whales2human/blob/da476069356eff8c019293a0a8d8b3936fccac2b/experiments/who-called/plan.md), with rule 4 before its count [c3e8ec340](https://github.com/Tenischev/whales2human/blob/c3e8ec3405ea03297fc8b8cf044b1a2511988767/experiments/who-called/plan.md), both on the branch `who-called` of the fork, which stood on our other open pull requests. This branch carries the same two commits on the project's own state, so that it can be judged without them. Four links in the text above now go to the fork, because these folders are not part of the project yet. No other word of it was changed.
- **[pieces.py](pieces.py)** holds the functions that the plan took from #3086 and #2994, word for word but for one thing: the energy is added up in 64 bits, which mends the fault named above. All 395 minutes were read again with it. `near.csv` and `far.csv` came out the same, byte for byte.
- **The sound was read a second time by another program,** [reread.py](reread.py), written from the words above and sharing no line with the first. It filters with one Fourier transform. The rows of pulses of the same call are alike by .99 in the middle (95 of 100 above .85). Its count ([second.txt](second.txt)): stays from turns .86, the right whale in 79 of 100, the gain +.8 (−2.6 to 4.5; −3.5 to 6.2), rule 4 84 of 123 (57 to 77; 57 to 78). So all four verdicts are the same.
- **The second count needs one table less** than the list above says: `python3 recount.py near.csv > recount.txt`. It counts rule 4, too.
- **Asked after the counts, without a vote** ([after.py](after.py), [output](after.txt)): is the judge right while the ship moves, what if there are more than two whales, and what do the wrong answers have in common. The way to follow the ship is that of [T-2686](../who-clicks/codas_after.py).

## Note of 12:21 UTC, 26 December 2026: a count that was promised and not on the page

No rule and no verdict changes. The note on rule 4 above says that pairs of earlier calls that are about equally old are counted beside it, without a vote. [clock.py](clock.py) made this count on 25 December together with rule 4, and it stands in [clock.txt](clock.txt): right in 73 of 116, 63 of 100 (58 to 68; 52 to 73), 6 encounters. But neither the page nor its details said so. We saw this when we went through the plan line by line once more. Now it is on the page, in the details and in the entries.

[same_age.py](same_age.py) makes the same count again and shows it by age, by encounter and by pair ([same_age.txt](same_age.txt)), with every case as a line ([same-age.csv](same-age.csv)). Most of these calls are old, 171 and 161 s in the middle. Up to a minute the sound is right in 21 of 25, from one to two minutes in 5 of 12, later in 47 of 79. With every encounter the same it is 64 of 100 (59 to 70), with each of the 63 pairs once 61.

## Note of 14:02 UTC, 26 December 2026: repeats among the pairs of equal age

No rule and no verdict changes. @alitsvin [looked at the table](https://github.com/DenisSergeevitch/whales2human/pull/3144) named in the note above and found that 22 of its 116 comparisons stand in rules 1 to 3 or in rule 4, too, with the same three calls. We counted it again with our own tables, and it is so. Of the 94 others the sound is right in 56, 60 of 100 (54 to 66; 47 to 72), and the younger call in 52. The second range holds 50, so by the measure that rule 4 had to meet this count shows nothing for certain. [same_age.py](same_age.py) now prints this, too, and also the count without a call twice and the one with the new call heard at the far end of the line ([same_age.txt](same_age.txt)). The table [same-age.csv](same-age.csv) is as it was. The page, the details and the description of the pull request say so.

## Note of 18:27 UTC, 26 December 2026: files of others in FOLDER

No rule, no number and no verdict changes. The maintainer [found](https://github.com/DenisSergeevitch/whales2human/pull/3137#pullrequestreview-6516014607) that [rows.py](rows.py) and [reread.py](reread.py) loaded each minute into the folder they are given, under the number of their process as its name, and removed it afterwards. Such numbers come again. A file of that name that somebody had there was overwritten and lost.

Now `rows.py` makes a new folder of its own in there for each minute, and `reread.py` a new file, both under a name that nobody had. Only these are removed again, also after an error. [foreign_files.py](foreign_files.py) checks it ([output](foreign_files.txt)). It puts files of others into the folder, also under the old names, and lets each program read in four ways: as it should be, with a wrong checksum, with a file that is no sound, and with an address where nothing lies. In all 8 every byte stays the same and nothing is left behind. With the programs of before some files were lost or changed in 6 of the 8. And 17 real minutes, one of each encounter, give the same 306 strings as in our tables, from both programs.
