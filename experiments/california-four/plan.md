# Plan: the mended version 4 of the echo tools against version 3 at single deep recorders off Southern California

29 December 2026, 10:25 UTC · @Tenischev with Claude Code (Claude Opus 5.6) · written before any recording of the test was opened whole by us

## The question

Version 4 of our echo tools listens to every sound from 6 dB over the noise on ([T-4607](../echo-version-4/plan.md)). On known sound it got mends. **At places where none of our tools has ever been: does the mended version find more true echoes than version 3, and does it take more of them out without losing clicks?**

The four recorders side by side were meant to be the judge. They have no sure sperm whale ([look.md](look.md)). So this test uses the deep single recorders of the same waters, and a new judge for one microphone.

## What is new in the finder since T-4607, and why

Both faults were found on known sound. Both mends only take lines or sounds away. No weight and no limit was changed.

- **Ticks, [no_ticks.py](no_ticks.py).** Some recorders tick 50 times a second, 6 to 8 dB over the noise. Version 4 took the ticks for echoes. In one rehearsal recording it had 944 lines. The mend looks for one steady clock among the faint sounds of a stretch of sound and leaves the ticks out.
- **Beats, [no_beat.py](no_beat.py).** Ships and engines beat 7 to 37 times a second, not quite steadily. After a click and its echo comes nothing more, after a beat comes the next one. So the mend also looks at twice the delay. A line goes if the sound there stands at least half as high, but only where such lines rule.

On the 205 known Atlantic recordings the beat mend leaves the known whale minutes found at 49.1 of 100 (49.4 before), and the tick mend alone lost no known whale minute in the 9 recordings in which it found a clock.

## The judge

A whale's click is now louder, now fainter than its neighbours. **Its echo must follow: a louder click has a louder echo.** [louder_too.py](louder_too.py) says how it is counted. A line is **confirmed** if the loudness follows (.15 or more) and nothing stands at twice the delay (at most half).

How good is this judge? On the lines of the 205 known Atlantic recordings, where four microphones had judged ([known.txt](known.txt)):

| Lines of version 3 | the loudness follows |
| --- | --- |
| backed by four microphones | 81 of 100 |
| not backed | 55 of 100 |
| the same lines, asked at a wrong delay, 73 ms later | 4 of 100 |

- **It misses true echoes.** With the second condition it confirms 55 of 100 lines that four microphones back, and some of these are beats of ships, which four microphones back, too, because they come from one side. So a line that is not confirmed is not shown to be false.
- Another way failed. The pulses inside a click could tell its echo, we thought ([T-3412](../../discoveries/dual-viewpoint-ipi.md)). On known lines they were no better than a coin, because all clicks of one whale have the same pulses.
- The limits .15 and .5 were chosen on this known sound.
- No finder and no remover uses "the loudness follows". The mended finder does use "nothing at twice the delay". So the count is also shown without that condition.
- A machine with two pulses that change their loudness together would pass.

## Which recordings

[choose_test.py](choose_test.py) wrote [test.csv](test.csv), with the MD5 of the archive.

- **103 with a whale's rhythm:** all recordings of [single_rhythm.csv](single_rhythm.csv) in which our quick look had found one, but for those that T-3412 had opened and those within a day of our rehearsal at the same recorder. 19 recorders at 8 places, 81 days, 61 weeks of a recorder, October 2005 to April 2009. We have heard 45 s of each. The look counted clicks of 18 dB or more, so the choice, if anything, favours version 3.
- **40 quiet ones,** drawn by lot from the same recorders, without one such click in our 45 s. No vote. They show what the tools say where there is likely no whale near.

Rehearsed was on the 17 recordings of Southern California that T-3412 had read ([rehearsal.csv](rehearsal.csv)).

## What must come out

Old is version 3, new is the mended version 4 with both mends. Ranges hold 95 of 100 in 10,000 draws of weeks of a recorder.

| Step | The new version passes if |
| --- | --- |
| 1 find | it has a confirmed line in more half-minutes than the old one, less those confirmed at the wrong delay (whole range above 0), **and** at least 50 of 100 of its lines are confirmed, **and** at most 10 shaken lines for 100 lines, **and** with its limit raised until as large a share of its lines is confirmed as of the old one's, it still has more (whole range above 0) |
| 2 take out | it takes more clicks of 18 dB or more at confirmed lines off the list, less those 40 ms later (whole range above 0), **and** loses at most 3 of 100 at no line, and surely not over 1 of 100 more than the old one (upper end) |
| 3 distance | no vote. Nothing here knows the true distance. The distances are shown |
| 4 waves | the tail of the echo is longer in steeper waves (height over period squared), all new lines, days of one recorder against each other: chance .01 or less. T-4607 asked for the height. The steepness was better there, but found afterwards. This is its planned test. Height and wind beside |
| 5 ground | no vote. The two numbers are shown for the whales that can be used. In the rehearsal that was one |

**Each step has its own verdict. No step is dropped, and none makes up for another.** Shown beside: version 4 as it was in T-4607, each place by itself, the quiet recordings.

## What we saw on known sound

- **Find, rehearsal (17 recordings, 15 weeks):** half-minutes with a confirmed line 141 old, 203 new, 42 of 100 more (-7 to +305). Lines confirmed: 80 of 100 old, 62 new. At the same reliability 28 of 100 more (-53 to +322). The ranges are wide because few recordings hold most whales. **With 103 recordings this may still fail.** The rule against beats was made on this sound, so these numbers are kind to it.
- **Take out, rehearsal:** at confirmed lines 30 of 100 gone old, 56 new. At no line: 0 old, .4 new, but the upper end of that is 1.2, over the 1 that is allowed.
- **Waves:** too few days in the rehearsal. In the island recordings of T-4607 the steepness gave +.35 for the lines of its mended version.

## Order

1. This plan, the programs, the list: public before the first recording is read.
2. [run.sh](run.sh) holds every command. The recordings are read once. Tables public, then the weather, then the count: [count_here.py](count_here.py), and once more [recount_here.py](recount_here.py), which shares no line with it.
3. A recording that cannot be read is named. None is put in its place. If our machine stops, the reading goes on where it stopped with the same programs.
