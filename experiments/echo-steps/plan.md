# Plan: all five echo steps at new recordings

27 December 2026, 16:24 UTC · @Tenischev with Claude Code (Claude Opus 5.6) · written before any of the new sound was read

## The question

A single microphone near the sea floor hears every click of a sperm whale several times: straight, off the sea surface and off the ground. We have built five steps on these echoes. Each was shown once, most of them in the Gulf of Mexico:

| Step | What it does | Shown so far |
| --- | --- | --- |
| 1 Find | finds a whale by the line of echoes behind its clicks | wherever whales click close by, never counted as a test |
| 2 Take out | removes the echoes from the sound, the whales stay | [T-2975](../../discoveries/distil-echoes.md), on calls that we knew |
| 3 Distance | tells how far away the whale is | T-2975, Gulf |
| 4 Waves | the tail of the surface echo tells how rough the sea is | [T-2891](../../discoveries/echo-and-waves.md), Gulf |
| 5 Ground | two numbers for the ground: what comes back, and how much it is stretched | [T-3821](../../discoveries/two-numbers.md), Gulf; [T-3987](../../theories/current/rocky-islands.md), islands |

**Do all five work with settings that are locked now, at the rocky islands of the Pacific, in recordings whose echoes nobody in this project has looked at at full quality?** The settings below are the last ones. They are not changed once the reading has begun. No whale behavior is forecast here. The steps are tools for the question who called and who answers, and a tool should be known to work before it is used.

## The five steps and what they must show

**1 Find.** Clicks of 18 dB or more over the noise ([whale.py](../deep-callers/whale.py), 64-bit sum of T-2994). In each minute (60 s, moved on by 5 s) the program looks for one delay, or one that drifts by up to 2 ms a second, at which something follows most clicks ([leaving.py](../gulf-fast-start/leaving.py), [after.py](../gulf-fast-start/after.py), score 7 or more). That is a *line*. The best comes first, and its neighbours within 25 s fall away. The same search with time turned round finds only false ones, because no echo comes before its click.

- A recording is *clean* if it has 5 lines or more, and turned round at most a fifth as many. Only clean recordings go on to steps 2 (hunting clicks), 3 and 4. So the tool says by itself where it does not work.
- For the count no half of a recording vouches for itself: the lines in its even pieces (375 s each) count if the odd pieces have 2 lines or more and turned round at most a fifth as many, and the other way round.
- **Asked: at most 10 false lines for 100 lines, and the upper end of the range at most 15.** Range: 10,000 draws of recordings (of stretches for calls), 95 of 100.
- Beside it: which lines of our older reading of poorer copies are heard again (within 45 s and 8 ms), and how many with the delays of other recordings?

**2 Take out** ([remover.py](remover.py)). T-2975 cut 13 ms behind every click. Now each echo is measured first. Around its loudest delay it goes from where the level rises 3 dB over the sound beside it (at most 10 ms before) to where it falls back (at most 30 ms after). This part is pressed down, tone by tone, to the noise of the 50 ms around it. Clicks of others stay: the first 4 ms of every click that stands outside of the echo or is more than 7 dB louder than it. Then the program listens again, up to three rounds.

- *Whales that hunt.* In each clean recording the piece with the most lines is cleaned. Which of its lines (25 ms or more) are gone, with no line left within 15 s and 6 ms?
- *Calls.* A call has a *sure* echo if its own copy stands 5 dB over what is beside it and 6 dB over anything at the same delays before the clicks, or if four fifths of its clicks (4 or more) are followed by a click at one delay. The sound from 3 s before to 5 s after is cleaned. Is an echo still heard (now 4 dB are enough)? Is the call listed as before (all clicks but one within 1 ms, same kind)?
- *Known truth.* Clicks of strangers are laid into the very echoes that are cut out, 22 to 42 dB over the noise, up to 60 in a piece. Calls of strangers are laid over the echo of a call, in loudness between the echo and the call. Those that the finder lists before the cleaning must still be listed after it. The strangers' clicks come from known recordings ([bank.csv](bank.csv)).
- *Control.* The same program with every cut 40 ms too late. It takes out as much sound and no echo.
- **Asked, all six: 80 of 100 lines gone (lower end 70); with the control at most 30; 95 of 100 laid-in clicks stay (90); 80 of 100 echoes of calls gone (70); 95 of 100 calls that are no echo listed the same (90); 80 of 100 laid-in calls stay.** Beside it stand the cut of T-2975, and the same in three rounds. That is the rival: perhaps the whole gain comes from listening again. Measuring the ends is worth its trouble if the range of the difference in lines lies above 0.

**3 Distance.** From the delay of the surface echo alone, every whale taken to be 430 m deep or at .8 of the microphone's depth, whichever is less, as in T-2975. With *u* the depth of the microphone, *z* that of the whale and *t* the detour of the echo (1.5 m for each ms) the distance is (4uz - t²) / 2t. A *whale* is a line of three minutes or more. The judge knows nothing of echoes: water swallows high tones, so the clicks of far whales have less from 25 to 40 kHz beside what they have from 10 to 16 kHz.

- **Asked: farther whales have lost more of the high tones.** Rank correlation, whales compared within a place only. In 99 of 100 draws of the recordings it lies below 0. Beside it stands the fall in dB a km up to 2 km. Books give 4.8 to 5.4.

**4 Waves.** The tail of the surface echo as in T-2891 ([smear.py](../echo-and-waves/smear.py)): lines with a delay of 80 ms or more, a tail between .35 and 25 ms and a fit that stands 8 times over the rest. The value of a recording is the mean of the middle three fifths of ln(tail) less .51 ln(delay / 200 ms). It needs 5 such lines (T-2891 asked 8 in 140 minutes; these recordings last 37). The judge is the wind of the same hour, ERA5, mean of three hours at the nearest point. The weather of the new days is fetched after the tails are public.

- **Asked: a longer tail in more wind.** Rank correlation within a recorder (two recordings or more), chance .01 or less in 100,000 shuffles of its days.

**5 Ground.** *What comes back* is the energy from .2 ms before the ground's first return to 2.2 ms after it, in dB of the click. *The stretch* is the share of it that comes more than .15 ms after the first return. Programs and limits are those of [T-3987](../rocky-islands/plan.md), unchanged. Its table of 24 hydrophones at a place ([counted.csv](../rocky-islands/counted.csv)) is public since this morning.

- **Asked: a hydrophone at its place gives the same two numbers again.** Its value is the middle of its recordings, each the middle of its whales. The angle is taken out of both tables by the one curve that the older whales give, so nothing is fitted to the new ones. Hydrophones with 3 recordings or more in both tables, rank correlation of old and new, chance .025 or less. Each number has its own verdict, undecided with fewer than five hydrophones.
- This says nothing on why: hydrophone or spot, T-3987 left that open. The noise of a hydrophone stays the same, too, and both numbers grow with it (@crimeacs on [#3987](https://github.com/DenisSergeevitch/whales2human/pull/3987)). So the same with noise and loudness taken out stands beside it.

**Each step has its own verdict. No step is dropped, and none can make up for another.** By luck alone step 3 would pass in 1 of 100 cases, step 4 in 1, each number of step 5 in 2 or 3. For every place there is also a mark for each step (yes, no, too little). The marks have no vote: find, 10 false lines or fewer for 100; take out, 80 of 100 lines and of echoes gone, each where there are five or more; distance, -.25 or lower with 10 whales or more; waves, +.25 or higher with 10 recordings or more; two numbers, old and new value of its hydrophones closer together than two hydrophones with nothing in common usually are in T-3987. The first four need 5 recordings or more, the last one 3 in both tables.

## What we saw on known sound

The settings were chosen on 352 recordings that we had read before ([known_recordings.csv](known_recordings.csv)). The rehearsal read 80 whole recordings of 28 recorders and 240 stretches with calls with the locked programs ([known.txt](known.txt), tables in [known](known), second program [known_recount.txt](known_recount.txt), chance to pass in [power.txt](power.txt)).

| Step | Rehearsal | How often 120 clean recordings like these would pass |
| --- | --- | --- |
| 1 Find | 251 false for 3,733 lines: 6.7 of 100 (4.6 to 9.1) | 100 of 100 |
| 2 Hunting whales | 961 of 1,120 lines gone: 86 of 100 (81 to 90). As T-2975 50, that in three rounds 75, with the control 12. Laid-in clicks 99 of 100 stay | 100 of 100 |
| 2 Calls | 278 of 284 echoes gone, as T-2975 143, that in three rounds 270, with the control 22. 352 of 355 calls listed the same, all 107 laid-in calls stay | not reckoned |
| 3 Distance | -.49 (-.64 to -.30), 213 whales, -4.4 dB a km | 100 of 100, with half the effect 99 |
| 4 Waves | +.49, chance .011 from 39 recordings. It would not have passed | 95 of 100, with half the effect 36 |
| 5 Ground | no rehearsal: these are recordings of T-3987 itself | 84 of 100 for what comes back, 55 for the stretch |

**Our forecast:** all five pass, the stretch of step 5 is the least sure. Kona fails in distance (+.11 in the rehearsal, +.17 in the practice before). Howland is not clean: a machine clicks there. At Kauai too few known recordings were clean to say anything (3 of 24).

**What was tried on the way,** so that nobody takes these settings for a first guess:

- *Remover:* seven settings (2, 3 or 4 dB for the ends, 30 or 45 ms after, one or three rounds) on 673 known calls. The ends hardly matter. **Listening again does:** one round clears 82 to 94 of 100 echoes, three rounds clear 91 to 99. In the rehearsal the old 13 ms in three rounds do nearly as well on calls. With hunting whales they clear 75 of 100 lines, the new cut 86 (+7.7 to +13.2). So most of the gain comes from the rounds, the rest from the measured ends. A cut of at least 13 ms gives nothing more.
- *Distance:* the echo off the ground as a second ruler makes it worse (-.25 against -.47, 307 whales). The pair of tones is one of the best among 15.
- *Clean:* tried on 201 known recordings, 5.3 false lines for 100 (4.1 to 6.7).
- *Waves:* 5 lines for a recording, +.59 over 53 recordings of 15 recorders.

## The new sound

NOAA Pacific Islands Fisheries Science Center, Pacific Islands Passive Acoustic Network, 200,000 samples a second ([doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95)). All chosen by [choose.py](choose.py) from older tables alone:

| What | How many | How chosen |
| --- | ---: | --- |
| Whole recordings with whales ([hours.csv](hours.csv)) | 297 | In [T-2639](../../theories/current/pacific-fast-start.md) we had searched copies at 10,000 samples a second for echo lines, two minutes in every 37 ([heard.csv.gz](heard.csv.gz)). Taken are recordings in which one of these minutes had a high score, and turned round less than 5. Each recorder has its own limit, the lowest of 6, 7, 8, 9 and 10 at which it has four times as many such minutes as the other way round. Seven recorders have none and give nothing. Only Howland takes part all the same, to see whether step 1 notices the machine there. At Pearl and Hermes B 13 to 16 and Wake 03 there was no copy, so a first look for loud clicks chose ([T-3987](../rocky-islands/plan.md#the-new-sound)). A day or more from every recording at the place that had been read before, up to 25 for each hydrophone, up to 50 at Kona, a day apart |
| Four minutes around known calls ([stretches.csv](stretches.csv)) | 528 | Calls that T-2639 found in the same copies, no song, up to four stretches for each encounter, up to 300 at Pearl and Hermes A |
| Drawn by lot ([lot.csv](lot.csv)) | 50 | Five for each place, whales or not. What does the finder say in hours that nobody chose? No vote |

**Whole recordings at each place:** Saipan 81, Kona 50, Pearl and Hermes B, south 42, Wake, east 42, Pearl and Hermes B, north 31, Ladd 18, Pearl and Hermes A 15, Kauai 13, Wake, west 3, Howland 2. Where there are few the marks will say *too little*. American Samoa is left out, because none of its ten known recordings was clean.

**Ladd Seamount** (28.63° N, 176.73° W, 1,170 m deep, on a slope) is new to all five steps. But it is not unknown: T-2639 learned its rules on the poorer copies of this recorder. The two fixed minutes had not been kept, so the same program read the copies again on 27 December, before this plan. At full quality nobody has opened it.

**What had been done with this sound before.** At full quality we had read 1,602 recordings of these recorders for echoes, all listed in the tables that choose.py names. 159 more were read by @rskvazh for [#3886](https://github.com/DenisSergeevitch/whales2human/pull/3886), a pull request of today that is not merged yet ([opened_elsewhere.csv](opened_elsewhere.csv)). We found that after our first choice, which held five of them, and chose again. None of all these and none within a day at the same place is in the first table. The stretches with calls lie in recordings that were never read, but some within a day of one. No other table of this project, merged or in one of the 553 pull requests open today, names a chosen recording as read at full quality. **Touched, but not read:** to choose its own recordings T-3987 had counted loud clicks this morning in 9 seconds of 57 and in 72 seconds of 193 of the 297 recordings. It measured nothing else there.

## What could fool us

- **Whatever we cut, some lines vanish.** A line near the limit drops out by chance. The same cuts 40 ms too late show how many.
- **The finder judges the remover.** *Gone* means only that it hears no echo any more. That is why strangers are laid in: there the truth is known.
- **Wind makes noise, and noise hides the weak end of a sound.** That makes a tail look shorter, not longer. T-2891 laid noise over quiet recordings: with 6 dB more the echo's tail was .95 times as long. So noise works against step 4. Beside it stand the tie with the noise taken out, and the tail of the click itself, which never meets the surface.
- **Faint clicks lose their high tones in the noise.** A far whale then seems to have lost less than it has. That makes the fall in step 3 look flatter. Beside it stands the tie with the loudness taken out.
- **Same hydrophone, same programs.** What a hydrophone adds by itself would also come back in step 5. So a yes there says that the numbers can be read again, not that they are the ground.
- **Not every clicker is a sperm whale.** Dolphins and beaked whales have echoes, too. For steps 1, 2 and 4 that does not matter. In step 3 they stand at a wrong distance, which works against us.
- **The choice helps.** These are recordings in which an older reading of a poorer copy had heard an echo line. So step 1 counts how clean the lines are, not how many whales are missed. The recordings drawn by lot stand beside it.

## What a yes or a no would mean

- **All five hold:** the chain can be used at a new microphone as it is. Then the calls of the Pacific can be read again without echoes.
- **One fails:** we name it, and the later steps are read without it. Step 5 failing would mean that the two numbers of T-3987 are chance or drift.
- **It fails at one place only:** that is a lead about the place, no verdict.

After the count nothing is changed. What we look at afterwards is called exploratory. A recording that cannot be fetched is tried again and, if it still fails, named and left out.

## Commands

[run.sh](run.sh) holds every command in order. The counts are made once by [count_steps.py](count_steps.py), and once more by [recount_steps.py](recount_steps.py), which shares no line with it.

## Notes after the plan went online

*Note of 17:36 UTC, 27 December 2026. The 297 recordings, the 528 stretches and the 50 recordings by lot are read and their tables are made. No count has been made and no weather fetched.*

**The 528 stretches hold no call.** The table of calls came out empty. The program is right: in a known stretch (`phr_a_04`, 18 June 2011) it still finds the 28 calls and their echoes. Our choice was wrong. For [T-3086](../../theories/current/who-calls-next.md) we had read these very stretches at full quality on 25 December and found that the poorer copies had been mistaken there ([its list](../who-calls-next/stretches.csv)). The recordings in which it did find calls are on our lists of read sound, so [choose.py](choose.py) left them out. What remained were the mistakes of the copies. We had searched all tables for the names of our recordings. In that table the recorder and the time stand in two columns, and the search passed over it.

**So two sentences above are wrong.**

- "The stretches with calls lie in recordings that were never read." All 528 had been read, in search of calls.
- "No other table of this project ... names a chosen recording as read at full quality." The list of T-3086 names four of the 297 recordings and two of the 50 by lot, four minutes of each, read in search of calls. It found none there. [T-2994](../../theories/current/deep-callers.md) had looked for calls in four pieces of 18 seconds of every recording of its recorders, so also in 18 of the 297 and in 7 of the 50.

We have now searched all 32,978 files of the project and the files of the 553 open pull requests by the time stamp alone. Nothing else at full quality turned up. That nobody had looked at an echo in the 297 and the 50 recordings stays true.

**What changes: only the list of stretches with calls, for step 2.** [choose_calls.py](choose_calls.py) takes every stretch of four minutes within half an hour of a call that T-3086 had found, at the ten recorders where a look at the pictures had confirmed its calls, and leaves out every recording that the remover had met. That gives [stretches2.csv](stretches2.csv): 587 stretches of 103 recordings, 44 encounters, at Kona, Kauai, Pearl and Hermes A and B north, and Saipan. They hold 189 known calls, and by the older tables 37 of them have a sure echo. 216 of the stretches had been read by T-3086, 262 lie in recordings of which another part had been read, and 109 in recordings that nobody had opened. Programs, settings, limits and verdicts stay as they are. The 528 stretches stay in the tables.

**So the test on calls is no test on new sound.** The remover has never met these recordings. But we knew the calls and the delays of their echoes. For the lines of hunting whales, and for all other steps, the sound is as new as the plan says.

**One recording cannot be read.** `Saipan_A_06_150529_004945` holds one and the same value for 150 seconds, and our reader stops there, twice. It is left out. 296 remain.
