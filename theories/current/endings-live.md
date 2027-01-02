# T-5825 · Wait 200 ms in silence: a surer word that a rapid call is ending, in every call, but it comes late

2 January 2027 · @Tenischev with Claude Code · [#5825](https://github.com/DenisSergeevitch/whales2human/pull/5825) · [Tables and programs](../../experiments/endings-live/README.md) · [Replay](../../experiments/README.md#a-surer-word-that-a-rapid-call-is-ending)

**[W01](../../discoveries/closing.md) hears that a rapid call slows down and says: at most two more clicks. If we wait until the caller has been silent for 200 thousandths of a second (ms) and say the same, we are right more often, and we can say it in every call.** In raw sound, read as a live ear would hear it, W01 is right 84 times of 100 in the Gulf of Mexico and 78 at the Pacific Islands, and it speaks in 28 and 46 of 100 rows. The silence is right 90 and 88 times of 100 and speaks in all of them.

**The price: mostly the call is over by then,** in 83 of 100 rows in the Gulf and 70 in the Pacific. So this is a sure mark for the end, and a weak look ahead. While clicks still come, the silence is right in only 259 of 574 Gulf rows.

**Exploratory.** We chose the rule after seeing these rows, and all sound was known to us. No new sound was opened. The [rule for a later test](#the-rule-for-a-later-test) is written down below. No level of the progress bar moves.

![Two panels, Gulf of Mexico and Pacific Islands. The longer one waits in silence, the more often the word is right, from 80 and 73 of 100 at 100 ms to 93 and 92 at 300 ms. The share of rows that are over already climbs as well, from 57 and 42 to 88 and 82. W01 as published stands at 84 and 78.](../../experiments/endings-live/waiting.png)

*How to read it: blue is how often the word "at most two more" is right after that much silence. Green is how often nothing came at all, so the word was late. Orange is W01, only in the rows where it speaks.*

## Old and new side by side

The rows are those of the live replay of [T-3250](../../discoveries/own-clicks.md#at-the-moment-itself): a program puts together the clicks of one caller from sound of one far microphone and knows only what has come so far. A row counts once it has nine clicks and begins as W01 asks. What came later is told by the whole recording. In brackets stand 95% ranges, with whole encounters drawn again.

| "At most two more clicks" | Gulf: speaks in, of 3,280 | Right, of 100 | Pacific: speaks in, of 1,958 | Right, of 100 |
| --- | ---: | --- | ---: | --- |
| **Old:** W01 as published | 910 | 83.5 (79.8 to 88.7) | 903 | 78.4 (71.5 to 87.3) |
| W01, if a second look into the gap finds no missed click | 769 | 87.6 (84.8 to 90.9) | 845 | 79.8 (72.8 to 89.2) |
| 150 ms of silence | all | 87.7 (85.6 to 90.4) | all | 84.0 (79.2 to 88.5) |
| **New: 200 ms of silence** | all | **90.4** (88.7 to 92.7) | all | **88.0** (84.3 to 91.6) |
| 300 ms of silence | all | 93.1 (91.8 to 94.8) | all | 92.3 (89.9 to 94.6) |

Said blindly at click nine, the same words would be right in 28 and 33 of 100 rows.

**On the same rows,** where W01 speaks, so that nobody gains by easy ones:

| | Gulf, 910 rows | Pacific, 903 rows |
| --- | --- | --- |
| W01 right | 760 | 708 |
| 200 ms of silence right | 803 | 806 |
| Difference, points of 100 | **+4.7** (1.8 to 7.0) | **+10.9** (3.7 to 16.4) |
| Only the silence right, only W01 right | 64, 21 | 117, 19 |
| Rows that went on after W01's word: W01 right, silence right | 231 and 288 of 381 | 318 and 423 of 513 |
| 150 ms instead: difference | +.2 (−2.7 to 2.4) | +4.9 (.3 to 9.0) |

**Where is the gain?** @cheack recounted the main numbers from our table with a program of their own, got the same, and then looked only at rows where clicks still came after both words. There W01 is right in 91 and the silence in 92 of 185 Gulf rows: **no gain at all** (+.5, −5.5 to 4.9). In the Pacific a gain stays, 208 against 172 of 298 (+12.1, 4.5 to 21.9). This choice of rows uses what came later, so it describes and is no score.

**Why is the silence better?** It waits longer and so knows more. W01 speaks when a click has come after a wide gap. A faint click that the program missed leaves such a gap, too, and the call simply runs on ([T-3250](../../discoveries/own-clicks.md#at-the-moment-itself)). Who waits for 200 ms hears the next click in many of these cases. It is no proof that the whale does anything different.

**In calls cut out afterwards** the same rule, asked after the fact and so easier:

| | W01 | 150 ms of silence, all calls | 200 ms, all calls | Over already at 200 ms |
| --- | --- | --- | --- | --- |
| Dominica ([S01](../../SOURCES.md#s01-dominica-dialogues)) | 71 of 74, silent in 41 | 115 of 115 | 115 of 115 | 82.6 of 100 |
| Gulf of Mexico | 795 of 846 | 98.5 (97.8 to 99.1) of 100 | 99.1 | 92.3 |
| Pacific Islands | 754 of 930 | 94.0 (91.4 to 96.3) | 96.7 | 78.3 |

These tables say little about the silence itself: a row was cut where the clicks stop. The Pacific table of W01 (268 of 285) we could not open, so it is not counted here.

## Before click nine the rhythm knows something, too

W01 must wait for nine clicks. We asked of every row at clicks 5 to 8: among the 40 rows of other encounters with the most similar gaps so far, how many ended within two clicks? We take one more of each kind for caution, (n + 1) of 42. If at least 85 of 100 did, the word is "at most two more", and if at most 10 did, "more than two". Otherwise no word. Each row was asked with its own encounter left out, and all outcomes are read after the fact.

| | Gulf, click 5 | Gulf, click 8 | Pacific, click 6 | Pacific, click 8 |
| --- | --- | --- | --- | --- |
| Rows | 9,711 | 6,246 | 6,044 | 5,018 |
| Right with one answer for all / by pace / by rhythm, of 100 | 64 / 73 / 77 | 72 / 73 / 77 | 75 / 74 / 79 | 71 / 69 / 78 |
| Sure "at most two more", right | 887 of 957 | 68 of 83 | 61 of 70 | 130 of 144 |
| Sure "more than two", right | 796 of 868 | 680 of 756 | 720 of 784 | 665 of 740 |

So about one row in five gets an early word in the Gulf at click 5, right about 92 times of 100. In the Pacific no row gets a sure "ends" at click 5. All clicks and ranges stand in [early.txt](../../experiments/endings-live/early.txt).

**The steps therefore stand one after the other, each with its own score:** the rhythm before click nine, W01 at the wide gap, the silence as the last word. **Put into one word they are worse** than the silence alone, because the earliest and least sure one then decides.

## What we tried to break it

- **Rows that are missing.** My reader saw 148 Gulf and 139 Pacific rows that the table of T-3250 does not have. With them the silence is right in 90.3 and 88.1 of 100. Another 194 and 106 rows could not be found again afterwards, so nobody knows their end. If the silence were wrong in all of them, 85.4 and 83.8 would stay. 20 and 13 of these lost rows start with the same click as a row that was found again, as @cheack saw. They are probably the same calls. Without them it would be 85.9 and 84.3.
- **A few rich encounters.** Without the three richest in each sea: 91.3 (88.5 to 93.8) and 88.6 (85.6 to 91.2), and above W01 by 3.3 (.8 to 5.9) and 5.0 (2.3 to 8.2). With one vote for each encounter: 91.4 and 83.2.
- **A choice after the fact.** All seven silences that we tried stand in [live.txt](../../experiments/endings-live/live.txt). 100 ms is worse than W01, 150 ms is no better in the Gulf. We compared 150 and 200 ms with W01 on the same rows, and only 200 ms beats it in both seas.

## What it does not say

- **No forecast for a listener.** Mostly the call is over. In T-3250 [an extra warning before the last click](../failed/late-warning.md) was not shown for W01 either.
- **Silence in our microphone is not silence of the whale.** It may turn away or click too faintly.
- **Rows were looked for around those that the later reading knows.** A live ear also starts on clicks that turn out to be nothing. T-3250 found few of them.
- **The same program** puts the clicks together and tells what came afterwards. There is no second reader here, no tag and no judge by eye.
- **One microphone** cannot prove that the clicks are one whale's.
- **How this fits older work.** That long gaps and limits other than 100 ms work as well is [known](ending-guide.md). New is only the count at the moment of the silence, in sound, for every row.

## The rule for a later test

It is written here before any new sound is opened. A test on new sound must first publish its list of recordings.

1. **Sound:** recordings that no page of this project has read for calls, from the Gulf of Mexico or the Pacific Islands.
2. **Rows:** the reader, the start of W01 and all limits of [silence_read.py](../../experiments/endings-live/silence_read.py) as they are. A row counts once it has nine clicks at some moment. Rows that are not found again afterwards are counted and named, and the verdict is also given with all of them wrong.
3. **Word:** the first time 200 ms have gone by after the last own click known at that moment, say "at most two more clicks".
4. **It holds if both are true:** on the rows where W01 speaks in time and is sure, the silence is right more often, with a 95% range of the difference above 0, whole encounters drawn again. And over all rows the lower end of the range of the silence is at least 80 of 100.
5. **How much sound:** at least 600 rows where W01 speaks, in at least 30 encounters. If the truth is as here, such a test would show the difference in 84 of 100 cases with the Gulf's numbers and nearly always with the Pacific's. With 300 rows it would be 52 and 84. With less than 600 rows the verdict is "undecided", whatever comes out.
6. **Told beside it, without a verdict:** how many rows are over at the word, how many of the others are right, how both words do where clicks still come after both, and the sure early words at click 5.

## Replay

Every row stands in [words.csv](../../experiments/endings-live/words.csv) with the word of W01, the moment of each silence and the clicks that came after it. Every number above is in [live.txt](../../experiments/endings-live/live.txt), [early.txt](../../experiments/endings-live/early.txt) and [after.txt](../../experiments/endings-live/after.txt), counted in half a minute without sound.

**Sound and calls:** the recordings of T-3250, [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality), each with its SHA-256 in [recordings.csv](../../experiments/own-clicks/recordings.csv). Dominica: [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero and colleagues, Project CETI and the Dominica Sperm Whale Project. No row of it is copied.
