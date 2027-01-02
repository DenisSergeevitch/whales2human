# Plan · Would a far microphone make hunting rows look like calls?

27 December 2026, written before we laid any row into the sound of the test recorders · @maksim201242 with Claude Opus 5.6

**In short.** Quick rows of clicks in raw sound from the Gulf of Mexico end like calls ([T-3250](../../discoveries/own-clicks.md)). The rows of hunting whales end otherwise ([T-3316](../../theories/current/hunting-rows.md)). But the hunting rows came from tags on the whales, the others from microphones near the sea floor. A far microphone can miss clicks. Would a hunting row look like a call if such a microphone had heard it? We lay the very rows of T-3316 into the same raw sound, let the unchanged program of T-3250 read them, and ask the question of T-3316 once more.

## The question

[W01](../../discoveries/closing.md) says: once a quick row of clicks has its first gap of a tenth of a second or more, at most two more clicks follow. We call this gap the *wide gap*. Gaps before the one that ends at click nine do not count.

- In raw sound from the Gulf, read afterwards with the whole recording at hand, W01 was right in 795 of 846 rows with a sure forecast, 94%.
- In the hunting rows of T-3316, from tags, it was right in 118 of 253, 47% ([output](../hunting-rows/result.txt)). At the same click, after the same time and at the same pace it was right in 46% of the hunting rows and in 93% of the calls beside them.

@sergey-nechaev, whose comparison this is, saw its weak place first, in the [review of T-3250](https://github.com/DenisSergeevitch/whales2human/pull/3250#issuecomment-8089038473). T-3250 [took it up](../own-clicks/details.md#how-we-tried-to-break-it): "a far microphone may lose a next click that a tag would hear". Then a hunting row would seem to be over when it is not.

There is a second sign. Before the wide gap most calls slow down step by step. We ask if this sign, too, comes through a far microphone.

## The rows

- **Hunting rows:** the 577 rows of 43 tags behind the 47%, from the click lists of Marques and the tag teams, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The program of T-3316 reads and chooses them: from 100 m on, nine clicks or more, until no click comes for 0.6 s, and with the opening of W01. It leaves out 13 lists that miss many buzzes or hold the clicks of another whale ([its plan](../hunting-rows/plan.md#the-rows)). We had read the ends of many of these buzzes before ([T-2436](../../theories/current/ending-without-listener.md), [T-3801](https://github.com/DenisSergeevitch/whales2human/pull/3801)). So the rows are not new. New is only what the microphone makes of them.
- **Calls, as a check:** the 115 calls off Dominica that T-3250 used for its own made-up calls, [S01](../../SOURCES.md#s01-dominica-dialogues). They come from five days, 57 of them from one.

## How they get into the sound

We use the program with which T-3250 lays made-up calls into sound.

- **Place:** beside a real row in the list of the 17 test recorders of T-3250, within 2 s of its start. Where a recording has just begun or is about to end it can be more. The real row stays in the sound. So there are as many echoes and other whales around as there are around the real rows.
- **Clicks:** real clicks of the Gulf, with a copy off the ground and an echo off the surface. Each row uses the 8 to 19 clicks of one call from the practice recorder of T-3250, a long row again and again.
- **Loudness:** the middle one of the first nine clicks lies 24 to 38 dB over the noise, as in T-3250. The lists of S429C do not say how loud each click was. So we lay every hunting row twice. The first time it is as loud from click to click as T-3250 made its calls. The second time it follows a real hunting row, drawn by lot from 535 rows of [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) (20 clicks or more, shorter than 10.5 s, with the opening of W01) and stretched to its length. For this we change one line of the program.
- **Length:** a piece of sound is 16 s long. We lay the first 10.5 s of a row, but never cut it within five clicks after its wide gap. 99 of the 577 rows lose their end.

**1,154 hunting rows and 300 calls.** The number of a row decides all its draws. The practice had other numbers, so the test has new places, loudness and echoes. If the archive gives no sound for a row, we run the command again. A row that stays without sound is left out, and we say so.

## What we count

**Which rows.** A row is ours if five or more of its clicks, and at least half of them, lie within 1.5 ms of clicks that we laid. It counts, as in T-3250, if it has nine clicks or more, 22 dB or more over the noise (the middle one of the first nine clicks), and the opening of W01: the first eight gaps are 15 ms or more, the first two 230 ms at most, and the pace is 30 to 60 ms. The pace is the middle of the first six gaps, or of the six after the larger one of the first two if that is 100 ms or more. If two rows of ours count, we take the first. T-3250 also leaves out dolphins and echoes of a louder call. We do not, because we know whose clicks we laid.

**W01.** *Right:* after the click that ends the wide gap at most two more come. *Wrong:* more come. *No forecast:* there is no wide gap. *Open:* a click may have been missed, and with it the word would change ([how T-3250 tells](../own-clicks/plan.md#how-one-caller-is-followed)). Right and wrong are the sure forecasts.

**Four steps up.** We take the wide gap and the four gaps before it. Each of the last four is longer than the one before it. This is counted in the rows with a sure forecast. T-3250 found three such steps in 626 of its 846 rows, 74%. We show three steps, too, without a say.

## The answers

**First a check.** W01 has to be right in 80% or more of the calls that we lay. If not, the reader or our laying is at fault, and question 1 gets no answer.

**1. Is W01 still right less often in hunting rows than in calls when the microphone hears the hunting rows?** We use the comparison of T-3316 and its program. Each sure forecast of a hunting row, as read from the sound, stands beside up to three calls of its tables ([S01](../../SOURCES.md#s01-dominica-dialogues), [S02](../../SOURCES.md#s02-pacific-codas)) with a sure forecast at the same click, within 100 ms of time and 10 ms of pace, the nearest first ([its rules](../hunting-rows/plan.md#what-is-counted)). It gives the difference twice, with every forecast alike and with every tag alike that has three forecasts or more. For the ranges it draws tags and days anew, 2,000 times.

| Answer | If | What would follow |
| --- | --- | --- |
| **The difference stays** | both ranges lie below -10 points | At this loudness missed clicks do not make hunting rows end like calls. The comparison of T-3316 gets stronger |
| **The microphone can make it** | both differences lie above -10 points | 94% against 47% says nothing about calls and hunts. We would propose a note on both pages |
| **Open** | anything else, or fewer than 30 different rows or 10 tags with a call beside them | We cannot tell |

**These two ranges are a little too narrow,** because they hang on few tags ([T-2716](../day-intervals/README.md)). We keep them, because T-3316 had fixed this rule before. We also show them with longer arms, without a say. On practice they are then -73 to -16 and, every tag alike, -78 to +1. By these the answer would be "open".

T-3316 also has its hunting rows beside the rows of the Gulf, 42% against 97%. That would fit the doubt even better. But a program would have to read how the real rows end, and we keep that for a later test.

**2. Do calls slow down in four steps more often than hunting rows when the microphone hears both?** The share of the calls that we laid, less the share of the hunting rows, both as read.

| Answer | If |
| --- | --- |
| **Yes** | the whole range of the difference is above zero |
| **No, the microphone blurs it** | the difference is smaller than 10 points, and its range is not wholly above zero |
| **Open** | anything else |

**All other ranges.** For the shares and for question 2 every tag counts the same, for the calls every recorder and day. They are 95% ranges, too. We draw tags, or recorders and days, anew 20,000 times and make both arms longer by the factor of [T-2716](../day-intervals/README.md) for their number, for example 1.20 for 33 tags and 1.81 for 8 days. The lower arm of the difference is the root of the sum of two squares, the lower arm of the calls and the upper arm of the hunting rows. The upper arm comes from the other two.

**Shown without a say:** both shares before the microphone. How each word was read. W01 with the open rows, as T-3250 shows it. How many of the right rows end 6 dB or more fainter than they begin.

## What we have seen

All rules were settled on the practice recorder of T-3250, dep01_s6 ([practice.txt](practice.txt)).

| On the practice recorder | Hunting rows | Calls off Dominica |
| --- | ---: | ---: |
| W01 is right, before the microphone, in the rows that count | 40% (25% to 57%) | 99% (95% to 100%) |
| W01 is right, as read from the sound | 41% (25% to 58%) of 233 | 98% (91% to 100%) of 132 |
| Four steps up, before the microphone | 41% (26% to 57%) | 98% (92% to 100%) |
| Four steps up, as read from the sound | 31% (18% to 45%) | 91% (79% to 100%) |
| Three steps up, as read. In the real rows of the Gulf 74%, all rows together | 40% (25% to 55%) | 97% (88% to 100%) |

**Why 40% here and 47% above?** The 47% count every forecast alike. If every tag counts the same, it is 30%. The cut at 10.5 s takes away 19 wrong forecasts and 3 right ones, and that makes it 34%. The 40% stand for the rows that count ([aside.txt](aside.txt)).

**For question 1** 75 forecasts from 64 rows of 19 tags have a call beside them. W01 is right in 45% of them and in 92% of the calls, -46 points (-65 to -25), and with every tag alike -43 (-64 to -17). In question 2 the calls lie 60 points higher (41 to 76). By the rules above these are "the difference stays" and "yes". **We expect the same of the test.**

**We tried twice to turn the first answer round,** with the loudness of the hunting rows bent on practice.

- From a moment drawn by lot on they got fainter by 30 dB a second. W01 was then right in 49% (32% to 66%). For question 1 the difference was -38 points (-54 to -18), every tag alike -37 (-54 to -12). In this run the answer was the same, but only just. In the made-up tests below "open" comes out more often ([practice-fading.txt](practice-fading.txt)).
- Every click after the one that ends the wide gap was 10 dB fainter. **This did turn it round.** W01 was then right in 85% (74% to 95%). For question 1 the difference was -6 points (-15 to +4), every tag alike -7 (-16 to +4), and the answer would be "the microphone can make it". Question 2 would still be "yes": 31% of the hunting rows go up in four steps, as without the bend ([practice-drop.txt](practice-drop.txt)).

**Will the test give an answer?** It lays the same rows again, with new places, clicks and loudness. So we made up 400 tests from the practice: each laying got one of the two practice readings of its row, drawn by lot. 352 of them said "the difference stays" and 48 said "open". From the rows that fade it was 179 and 221. From the rows with the drop 233 said "the microphone can make it" and 167 "open". None said the opposite. This is at best, because the practice has one recorder and the test has 17 others. So "open" is a real possibility.

**An earlier form of this plan** laid other hunting rows, those of S243C. That table stops where a marked buzz ends, so W01 could look right too easily. Three reviewers, AI agents like the one that wrote this plan, found this and other mistakes before anything was public, and one of them had the idea to lay the rows of T-3316 themselves. A fourth checked the new form and found the second way to turn the answer round.

**Of the test recorders** we know what T-3250 has published, also about its made-up calls there. We have looked at the beginnings of their real rows, and at the sound before 115 of them. We have not read how a single real row of 16 clicks or more ends. Of shorter rows we have read the first eight gaps, and in a row of nine clicks that is all of it. We have also counted, all rows together, how loud the right rows end: 6% end 6 dB or more fainter than they begin.

## What it cannot show

- **The strongest doubt about "the difference stays":** our rows may be easier to hear than a real hunt. They are as loud as the calls, their clicks keep their shape, and they are the same few clicks again and again. A real far microphone could lose more.
- **If hunting whales often get much fainter just after the wide gap.** Then the microphone makes their rows look like calls, as our second try shows. How loud the right rows end would not tell us, because the program stops before the fainter clicks. On the tags of S243C the next three clicks are louder than the nine before them in 64 of 100 rows, and 10 dB fainter or more in 6 of 100. But a tag does not hear what a turn of the head does far away.
- **If the lists are right.** Programs marked the clicks of S429C. If they lost or added some, our rows carry the same mistakes into the sound.
- **Other calls.** The range of the calls shows how much the place in the Gulf matters, and not how much the day off Dominica does.
- **A forecast at its moment.** Like T-3250 we read every row afterwards, with all that follows.

## Credit

The reader, the made-up calls and the list of places: @Tenischev, T-3250. The hunting rows, the comparison, the doubt about the microphone and the slowdown step by step in raw sound: @sergey-nechaev, T-3316 and the review of T-3250. Wider ranges: @cheack, T-2716. Sound: BOEM, Cornell University and Woods Hole Oceanographic Institution, [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings). Click lists: Tiago A. Marques and the tag teams, S429C. Loudness: Isojunno and Miller with the tag teams, S243C. Calls: Sharma, Gero and colleagues, S01, and Hersh and colleagues, S02.

## Replay

Python 3.12 with NumPy 2.5.5, SciPy 1.18.1, Numba 0.68.1 and soundfile 0.14.0. CLALL.txt is `clall.txt` of S429C. SHEET2 and SHEET3 are the two data sheets of S243C, S01.csv is `sperm-whale-dialogues.csv`, S02.csv is `pacific_coda_data.csv`. Their checksums stand in [SOURCES.md](../../SOURCES.md). KEEP is a folder of your own with `donors.pkl`, which `python3 ../own-clicks/donors.py KEEP` makes. The sound comes in pieces from the public archive, about 9 GB in all, and is not kept.

```sh
python3 lay.py hunts CLALL.txt SHEET2,SHEET3 KEEP ../own-clicks/test.csv 0 1154 7 hunts.csv
python3 lay.py calls S01.csv - KEEP ../own-clicks/test.csv 0 300 7 calls.csv
python3 count.py hunts.csv calls.csv S01.csv S02.csv > result.txt
```

The practice, and the numbers of this plan that count.py does not print:

```sh
python3 lay.py hunts CLALL.txt SHEET2,SHEET3 KEEP ../own-clicks/practice.csv 1154 2308 7 practice.csv
python3 lay.py hunts CLALL.txt SHEET2,SHEET3 KEEP ../own-clicks/practice.csv 2308 3462 7 fading.csv fall30
python3 lay.py hunts CLALL.txt SHEET2,SHEET3 KEEP ../own-clicks/practice.csv 1154 2308 7 drop.csv drop10
python3 lay.py calls S01.csv - KEEP ../own-clicks/practice.csv 1000 1300 7 practice-calls.csv
python3 aside.py CLALL.txt SHEET2,SHEET3 S01.csv S02.csv 7 practice.csv fading.csv drop.csv > aside.txt
```

The program of T-3250 gives us all 120 rows of its practice table for this recorder to the last digit.

[lay.py](lay.py) lays and reads, [count.py](count.py) counts, [aside.py](aside.py) prints the rest. We will publish what became of each row in words and counts, without the time and the pace of its forecast, because S429C has no licence. lay.py makes them again.
