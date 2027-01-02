# T-5738 · 331 codas from eight other places for the coda catalogue, and 565 unsure Gulf codas with a known rhythm

2 January 2027 · @Tenischev with Claude Code · [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) · [Tables and programs](../experiments/coda-new-places/README.md) · [Replay](../experiments/README.md#codas-at-other-places)

**This goes on from our [coda catalogue](coda-catalogue.md) and is no finding about what whales do.** The same program read 968 more recordings, 366 hours, at ten places that the catalogue does not have. **331 codas passed a blind look at every single one,** 268 of them at Ladd Seamount in the Pacific and at Blake Escarpment in the Atlantic. 116 more stay open. And of 2,242 unsure Gulf codas, **565 have a rhythm that clear ones have on three other dates or more.** By two ways to reckon, 170 to 370 of these would anyway, so the mark helps only a little.

![Three rhythms, each with fourteen single codas and the middle one on the left, and its share at six places on the right. Slows at the end: 50 of 100 long slow codas at Blake Escarpment, under 9 elsewhere. Gets faster: 34 of 100 codas of six clicks in the Gulf. Even, pause, one more: rare everywhere.](../experiments/coda-new-places/rhythms.png)

*How to read it: on the left each dot is a click. The first is at 0, and a wider gap is a longer wait. On the right a longer bar means that more of the codas of that place have this rhythm.*

## Why it matters

The catalogue covered two seas. Whoever asks whether whales elsewhere say the same needs codas from elsewhere. Here every row names a public recording and a second in it, and a place where nothing was found is named, too.

## Codas by place

| Place | Recordings | Hours | **Codas** | on dates | most in one recording | Unsure |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ladd Seamount, Pacific | 73 | 48.5 | **146** | 11 | 21 | 35 |
| Blake Escarpment, Atlantic | 521 | 70.5 | **122** | 36 | 11 | 37 |
| Blake Plateau, Atlantic | 41 | 27.0 | **40** | 2 | 38 | 11 |
| Saipan, Pacific | 39 | 25.9 | **14** | 4 | 4 | 8 |
| Point Sur, California | 48 | 31.9 | **4** | 1 | 4 | 5 |
| Southern California | 122 | 79.9 | **2** | 1 | 2 | 18 |
| Cross Seamount, Pacific | 11 | 7.3 | **2** | 1 | 2 | 1 |
| Wake Island, Pacific | 10 | 6.6 | **1** | 1 | 1 | 1 |
| Howland Island, Pacific | 45 | 29.9 | **0** | 0 | 0 | 0 |
| Onslow Bay, Atlantic | 58 | 38.5 | **0** | 0 | 0 | 0 |

- **All have 5 to 10 clicks.** Of the rows with 3 or 4 clicks none of 8 looked like a call in an early look, so all such rows are left out, 214 of them for this reason alone.
- **Blake Plateau is one recording:** 38 of its 40 codas.
- **Blake Escarpment was not empty before.** @yesetsissenov ([T-1524](../theories/current/adeon-codas.md)) and @lemonleks ([T-3213](../theories/current/blake-calls.md), [T-3312](../theories/current/caller-place.md)) had found calls there. 138 of our rows are on the last two lists. They stand in [a table of their own](../experiments/coda-new-places/also-in-the-project.csv) and are not among the 331. Our finder meets only about a third of the calls of T-3312, so use the lists together.
- **Do not compare the places by these numbers.** We chose recordings where clicks or calls had been heard before. Some places had many such, some few.

## How each one was checked

1. **Find and grade** as in [the catalogue](coda-catalogue.md#how-a-coda-gets-in), with the same settings. Echo copies (44), pieces of long rows (59) and doubtful rows (135) go. New here: the middle gap has to lie between 50 and 400 ms, because faster rows are often buzzes and slower ones hunting. 95 go.
2. **Look at every one.** 470 new rows were left. Claude Code looked at a picture of the clicks around each, mixed with 156 made-up rows, without knowing which was which.
3. **Look at the sound.** One spectrogram for each of the 52 recordings outside Blake Escarpment with such a row. In some, the sound was knocks, ticks or dolphin whistles: 9 rows go. 17 even rows stood among hunting clicks or in unclear sound and became unsure.

| Look without the source | Pictures | A call | Undecided | Not a call |
| --- | ---: | ---: | ---: | ---: |
| Nine places, found | 306 | **227** | 68 | 11 |
| Nine places, made up | 102 | 4 | 19 | 79 |
| Blake Escarpment, found | 164 | **122** | 37 | 5 |
| Blake Escarpment, made up | 54 | 1 | 14 | 39 |

- **One judge, a program.** No person has looked at the pictures.
- **Made-up rows may be easier to spot than a real mistake of the finder.** So "5 of 156 were taken for calls" is no error rate of the list.
- **Some were seen twice.** Smaller looks came first, and helped us to set the 50 ms and the 5 clicks.

## Unsure Gulf codas with a known rhythm

The catalogue has 2,242 Gulf rows of 5 to 10 clicks with the grade "likely" or "doubtful". If a real rhythm is behind such a row, clear codas on other days may have it, too. We ask for the same number of clicks and nearly the same gaps (the logarithms differ by less than .06, root mean square) on three other dates or more.

| Gulf rows | With a known rhythm | Same gaps in another order |
| --- | ---: | ---: |
| Clear | 1,097 of 2,740 = 40.0 of 100 | 10.4 |
| **Likely and doubtful** | **565 of 2,242 = 25.2 of 100** | 7.7 |
| Pieces of long rows | 40 of 460 = 8.7 of 100 | 4.0 |

**They look more like calls, too.** Of 36 with a known rhythm 26 looked like a call and none like no call. Of 36 without, 8 and 12.

**How many would match anyway?** With the gaps in another order 7.7 of 100, that is about 170 of the 565. @cheack [counted the table again](https://github.com/DenisSergeevitch/whales2human/pull/5738), got the same numbers and showed that this is too kind. Pieces of long rows are faster than the unsure codas (middle gap 72 against 96 ms), and slow rows match more often. Weighted to the same number of clicks and pace, 12.5 of 100 pieces match (8.6 to 16.2 with their recordings drawn again), with finer steps of pace 16.5 (11.7 to 21.2), by the count of @cheack 14.7 to 15.8. That would be 280 to 370 of the 565. Some pieces may be real calls, which makes this too high. [Output](../experiments/coda-new-places/pace.txt), made after the comment.

- **Below 100 ms the mark says more:** 23.1 of 100 unsure codas against 4.9 of the pieces. **From 100 to 200 ms it says little:** 29.1 against 20.2, with only 119 pieces. Do not take a slow unsure row for safe because of it.
- **The grades of the catalogue stay.** [surer-gulf.csv](../experiments/coda-new-places/surer-gulf.csv) is an extra mark: 357 likely and 208 doubtful rows. Take them only where wrong ones do no harm.
- **It does not work in the Pacific.** There 2.0 of 100 unsure rows have a known rhythm, and as few of the clear ones.
- **It is not a test that rhythms come back.** That test, [locked before we opened new Gulf dates](https://github.com/Tenischev/whales2human/tree/gulf-rhythms/experiments/gulf-rhythms), did not show it. Here all sound was known.

## Three rhythms that stand out

We looked at the codas for shapes that are common at one place and rare at others. The rules were set after looking, so this is a lead and no result. **We call none of them a new type.**

Blake Escarpment means our 122 codas with the 138 known before. 96 of these are calls of T-3312, too, so the two counts there are not independent.

| Rhythm | Where | Elsewhere |
| --- | --- | --- |
| **Slows at the end,** 7 to 10 clicks, middle gap 90 ms or more | Blake Escarpment 94 of 188. In the calls of T-3312 130 of 252 | Gulf 45 of 627, Pearl and Hermes B 61 of 789, Dominica clan EC1 2 of 354, clan EC2 1 of 111 |
| **Gets faster,** 6 clicks | Gulf 320 of 936 | Clan EC1 40 of 350, Blake Escarpment 1 of 35, Pearl and Hermes B 7 of 498 |
| **Even, pause, one more,** 5 to 7 clicks | Gulf 91 of 3,337, Blake Escarpment 6 of 94 | Clan EC1 1 of 6,402, clan EC2 0 of 810 |

- **The slow end at Blake Escarpment is not our discovery.** T-1524 saw it first. T-3213 showed without asking for it that the last gap is the longest in 55% of the calls there, and that many slow down over two gaps. What we add: with 7, 8, 9 or 10 clicks the end is nearly the same. The clicks come at an even pace, then follow gaps of about 150 to 170 ms and 230 to 275 ms.
- **How common it is there:** 46.1 of 100 codas of 7 to 10 clicks at any pace (33.3 to 55.4 with the dates drawn again), on 18 of 42 dates. Clan EC1 has such an end, too (98 of 849, on 33 of 66 dates), but in calls about three times as fast.
- **The rules leave a little room.** In 3 of the 95 slow ends at Blake Escarpment the gap before the last two, too, is not even with the others. In 5 of the 320 that get faster one gap is as long as the one before or up to 1.05 times as long. [rhythms.py](../experiments/coda-new-places/rhythms.py) says each rule in full.
- **In the Gulf, "gets faster" hangs on few dates:** 34.2 of 100, 17.7 to 50.8.
- **Others described such shapes before.** Paulos (thesis, University of Southern Mississippi, 2007) sorted 5,035 Gulf codas. Calls with one late click are among the 34 types there, and the largest class of six clicks is a mixed one without a fixed rhythm. Our "gets faster" may lie in it. [Gero and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC4929901/) describe fast calls of 6 to 10 clicks with growing gaps in clan EC1.
- **Not read:** the Pacific table of Hersh and colleagues and the thesis of Ricardo Antunes did not open for us. One of these rhythms may well stand there.

## What it does not say

- **Not that each is a sperm whale.** We did not measure pulses. At Blake Escarpment [T-3170](coda-makers.md) did, in rows like these, and found them in 15 of 24.
- **The dolphin limit of the catalogue cannot be asked at Blake Escarpment,** because the sound there ends at 8 kHz.
- **Not how many codas there are,** and not that whales are silent at Howland Island or in Onslow Bay. In the seas of the catalogue the finder misses more than half of hidden codas. Here we did not test that. The two rounds of that test share recordings and overlap in part, and real calls count there [once for each call](coda-catalogue.md#how-a-coda-gets-in).
- **No caller, no clan, no meaning.** No planned test, and no check of the progress bar is passed.

## Use it

[codas.csv](../experiments/coda-new-places/codas.csv) · [unsure.csv](../experiments/coda-new-places/unsure.csv) · [left-out.csv](../experiments/coda-new-places/left-out.csv) · [surer-gulf.csv](../experiments/coda-new-places/surer-gulf.csv) · [recordings with SHA-256](../experiments/coda-new-places/recordings.csv) · [the looks](../experiments/coda-new-places/looks.csv)

The columns are those of the catalogue, so the tables can be put under each other. **Found a wrong row?** Name its number, such as N0027, and we take it out.

**Next:** the slow end at a second recorder near Blake Escarpment, or in the Pacific table, would tell whether it belongs to a place or to a clan.

**Sound, all from NOAA's archive:** [SPIPAN200](../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality), NOAA Pacific Islands Fisheries Science Center. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences. [SNEFSC-WATBP](../SOURCES.md#snefsc-watbp-nefsc-shelf-break-harp-at-blake-plateau), NOAA Northeast Fisheries Science Center. [Onslow Bay](../SOURCES.md#s-mbarc-onslow-mbarc-onslow-bay), [Point Sur](../SOURCES.md#s-mbarc-ps-mbarc-point-sur-raw-audio) and [Southern California](../SOURCES.md#s-mbarc-socal-mbarc-southern-california), Scripps Institution of Oceanography. The calls of Dominica come from [S01](../SOURCES.md#s01-dominica-dialogues), Sharma, Gero and colleagues, Project CETI and the Dominica Sperm Whale Project. No sound and no row of S01 is copied.
