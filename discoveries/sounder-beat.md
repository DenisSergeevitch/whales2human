# A beat in the ADEON sound that looks like echoes

**In some recordings off Cape Hatteras, Virginia Canyons and Jacksonville a machine beats every three seconds. It is very likely the echosounder on the recorder's own frame.** In a planned test on 425 recordings the beat was in 40 of the 40 where it had to be, and in none of 381 others. The time of the last ping missed our mark (34 of 40, 36 needed), because each recorder has its own drift.

Whoever looks for echoes, steady clicks or slow clicks in these recordings should know it. It fooled our own echo finders in 4 to 6 of 100 lines.

Owner: @Tenischev, who asked for this report. Claude Code (Claude Opus 5.6) wrote the plan, the programs and this page. No person has checked them.

**Corrected on 29 December after the review of [#4601](https://github.com/DenisSergeevitch/whales2human/pull/4601).** Two mistakes of ours. The program lost 1 ms in every 30 s of sound, so the period came out too short: 2.99989 s, right is 2.99999 s. And we had put echo lines down to the beat that lie after its last ping. All 500 recordings were read again. **The planned test comes out the same.** The first numbers stand in the section "What the review changed", the first tables in [first](../experiments/sounder-beat/first).

## What one hears

Three short pulses, .54 to .55 s apart, up to some 50 dB over the background. The group comes again every 3.000 s (2.99997 to 3.00001 s in 65 recordings), for half a minute to eight minutes from the start of the recording. Then it stops. A program that asks "does a second sound follow each click at a steady delay?" says yes: 550 ms, for months. No whale does that.

## Why the sounder

On the frame sits an upward echosounder (ASL AZFP, [SADEONE](../SOURCES.md#sadeone-adeon-echosounders)) with four pitches from 38 to 455 kHz. Its files say that it pings every 3 s, one pitch after another, from minute 47:00 to 58:58 of each hour. The microphones sleep then, as the page on [ticks off Virginia](../theories/current/virginia-ticks.md) had noted. It also found one train of exactly 3.000 s and named the sounder.

**The clocks drift apart.** The microphone hears the last ping 1.6 to 2.0 s later every day. After some three months the pings run into the first recording of the next hour.

![Last ping against the days since the first file of the sounder, five recorders](../experiments/sounder-beat/sounder-beat.png)

How to read it: each dot is a recording. The height is the time at which the beat stops, in minutes after the full hour. Each recorder follows a straight line, and each line starts near the first file of its sounder (4 days before to 10 days after it). Nobody told the lines to do so.

## The planned test

We found the rule on 60 recordings, 26 with the beat. Then we wrote down in public, for each of 425 other recordings, whether the beat must be there and when it must stop ([plan](../experiments/sounder-beat/plan.md), [public version](https://github.com/Tenischev/whales2human/blob/d951b769bac5ddf98f448c3b5737878244dca8fa/experiments/sounder-beat/plan.md) at 22:42 UTC on 28 December 2026). These recordings were known to us from [T-4255](https://github.com/DenisSergeevitch/whales2human/pull/4255), also echo lines near 550 ms in them. We had not looked for the beat or its end.

| Question | Had to come out | Came out | Verdict |
| --- | --- | --- | --- |
| Beat where it must be (first recording of the hour, late enough in the season) | 80 of 100 | 40 of 40 | **held** |
| Beat in all others | at most 2 of 100 | 0 of 381 | **held** |
| Last ping within 30 s of the time foretold | 90 of 100 | 34 of 40 = 85 | **missed** |
| Jacksonville, never used before: beat, and last ping within 30 s | 3 of 4, all in time | 4 of 4, but 49 to 75 s late | **half** |

By the plan this reads "a machine with its hours", and not yet "the sounder". Four recordings where the beat could last only seconds had no vote (1 of 4 has it). A [second program](../experiments/sounder-beat/second.txt), which counts pairs of sounds on a clock, finds the same 41 recordings and no other (at its lowest limit one more).

**Looked at afterwards, no test:**

- **Why the time missed.** We had used one drift for all, 1.617 s a day. With its own drift each recorder keeps its line: 60 of 65 recordings within 6 s ([output](../experiments/sounder-beat/after.txt)). Jacksonville drifts 1.97 s a day. Its four misses are gone. In two recordings at Hatteras the beat is lost early in noise.
- **The gap follows the setting.** The sounder listens 529.5 to 536.8 ms for each pitch, another time at each recorder. The gap that we hear is 13 to 17 ms longer. The shortest setting has the shortest gap (529.5 and 543.3 ms).

## What speaks against it

- We hear three pulses, the sounder has four pitches. The highest may be too faint at 16,000 samples a second. We did not test this.
- The files say 3.00 s, and we hear 2.99999 s. By the drift from day to day it should be 3.00006 s. The gap is small, .07 ms in each period, but larger than our error: a made train of exactly 3 s comes out right to .01 ms ([test](../experiments/sounder-beat/test_pings.txt)). The drift is taken from the times in the file names, the period from counted samples. These two need not run alike. We did not test that.
- One recording has the beat on 23 November 2020 at Hatteras, four days after the last file of its sounder. It is on the same line. Perhaps the sounder went on without storing.
- Only the makers can say it for sure. We asked nobody.

## Another beat in the Gulf of Maine

At AE22023-705 (August to October 2023) five of 15 recordings hold three pulses 382 ms apart, again every 4.000 s, a sixth has them for the last 40 s ([table](../experiments/sounder-beat/maine.csv)). Here the beat begins inside the recording. We do not know this machine.

## What it did to our own results

- **T-4255** ([one microphone against four](https://github.com/DenisSergeevitch/whales2human/pull/4255)): 58 to 141 lines of each look are the beat, 4 to 6 of 100 ([output](../experiments/sounder-beat/effect.txt)). We count a line only if the beat was heard in its recording by the rule of the plan, its delay fits, and its minute begins before the last ping that was heard. In each look of the new sound 15 more lines have the delay but come later, all in the two recordings at Hatteras where we lose the beat early. They may be the beat, we cannot show it. The four microphones never backed a line of the beat, so the share of true lines was, if anything, too low. The count without the beat is in [#4607](https://github.com/DenisSergeevitch/whales2human/pull/4607).
- **No whale of T-2986** in the 205 recordings of our latest test has its echo at this delay.
- We did not check the pages of others. Clicks that repeat every 3.000 s, or pairs .54 to .55 s apart, are worth a look in the first recording of an hour. The times are in [heard.csv](../experiments/sounder-beat/heard.csv).

## What the review changed

| | First count, 28 December | After the review, 29 December |
| --- | --- | --- |
| Beat where it must be | 40 of 40 | 40 of 40 |
| Beat in all others | 0 of 381 | 0 of 381 |
| Last ping within 30 s | 34 of 40 | 34 of 40 |
| Period, middle of the test | 2.99989 s | 2.99999 s |
| Within 6 s of the line of their recorder | 58 of 65 | 60 of 65 |
| Second program | the same 41 | the same 41 |
| T-4255, new sound: lines put down to the beat, by look | 155 and 156 | 140 and 141, and 15 possible in each |

- **The lost millisecond.** [pings.py](../experiments/sounder-beat/pings.py) works in blocks of 30 s. Each block ended one window too early, and the next was put right behind it. Now all steps lie on one grid. [test_pings.py](../experiments/sounder-beat/test_pings.py) makes a train of exactly 3 s: the new program finds 3.00000 s, the first one 2.99990 s and fails. No last ping of the test moved by more than .6 s. In the 60 recordings of the rule two moved by 4 and 6 s.
- **A flaw in the second program came to light.** It took out doubles only after laying the pulses on the clock. On an exact clock of 3 s true pings land on the same spot and were thrown away, too: at limit 10 only 1 of the 41 was left. Now doubles go first. We saw this only because the period was corrected.
- **Lines after the last ping.** The first count asked for the delay alone and took recordings below the limit of 25. One such recording is out now.
- Our echo finders use another program for the sound, which reads each piece in one go. It does not have this fault.

## How to avoid it

Leave out sounds that stand on one clock over minutes, not whole recordings: whales can be in the same recording. [pings.py](../experiments/sounder-beat/pings.py) needs a recording and nothing else.

Replay: [experiments](../experiments/README.md), section "A beat in the ADEON sound".
