# T-5722 · A coda catalogue for the Gulf of Mexico and the Pacific Islands: 6,028 clear and 3,103 likely codas, each with its place in public sound

2 January 2027 · @Tenischev with Claude Code · [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) · [Tables and programs](../experiments/coda-catalogue/README.md) · [Replay](../experiments/README.md#a-coda-catalogue-for-the-gulf-and-the-pacific-islands)

**This is a catalogue, no finding about what whales do.** A program read 443 public recordings, 352 hours, from deep microphones in the Gulf of Mexico and at the Pacific Islands. Together with our earlier lists that gives **6,028 codas that stand clear of other clicks. 2,452 of them were on our earlier lists.** 3,103 more are likely and carry that word. In a blind look at 48 clear ones, 46 looked like calls, 2 were undecided.

![Left: clear codas by number of clicks, from 3 to 10, on our earlier lists and in the catalogue. Right: five examples with the clicks around them: two clear ones, a likely one, a fainter echo copy and a piece of a long row.](../experiments/coda-catalogue/catalogue.png)

*How to read it: on the left each pair of bars is one length of coda. On the right each line is a click, its height is its loudness over the noise. The two lower examples were left out.*

## Why it matters

The project's two large tables of codas come from [Dominica](../SOURCES.md#s01-dominica-dialogues) and the [Pacific](../SOURCES.md#s02-pacific-codas). The only coda table from the Gulf that we know of here has [82 codas that two judges accepted](../theories/current/gulf-codas.md). Here every row names a public recording and a second in it, so everybody can listen to the call itself.

## What is in it

| | Gulf of Mexico | Pacific Islands | Together |
| --- | ---: | ---: | ---: |
| **Clear** | **3,381** | **2,647** | **6,028** |
| of them on our earlier lists | 1,593 | 859 | 2,452 |
| with 3, 4 or 10 clicks | 742 | 828 | 1,570 |
| recordings with a clear one | 170 | 216 | 386 |
| dates with a clear one | 101 | 61 | 161 |
| **Likely** | 1,618 | 1,485 | 3,103 |

- **The Gulf:** 18 deployments, May 2018 to June 2020.
- **The Pacific Islands:** Pearl and Hermes Reef B (1,903 clear), Pearl and Hermes Reef A (692) and Kona, Hawaii (52), 2011 to 2024.
- **Evenness:** one recording in the Gulf holds 158 of the clear ones, the fullest one in the Pacific 84. One encounter can fill an hour, so count dates, not codas, when you ask how common something is.
- **Columns:** clicks and gaps stand as in the Dominica table (`nClicks`, `Duration`, `ICI1` to `ICI9` in seconds). Then come place, recorder, recording, second, time in UTC, loudness, grade and who found it. One Kona recorder rests inside its files, so its rows have no clock time.
- **What is missing:** the name of the caller, and the type of the coda.

Our earlier lists ([Gulf](../experiments/coda-catalogue/../gulf-fast-start/calls.csv), [Pacific](../experiments/coda-catalogue/../deep-callers/whole.csv)) were made for quick calls of 5 to 9 clicks. They hold 4,590 rows. Two of them, lines 535 and 536 of the Pacific list, are one call here (P1809), so that leaves 4,589 calls. Under the grades of this page 548 of these are pieces of longer rows or echo copies, and 87 more are one call heard twice. We have not counted the pages that use them again. Their own rules and looks stay as they are.

## How a coda gets in

1. **Find.** [finder.py](../experiments/coda-catalogue/finder.py) puts clicks together that are alike, in two ways: by the click alone, and by the click with what comes back from the sea floor in the 14 ms after it. Then it asks whether the same voice goes on clicking before and after. If it does, this is no coda.
2. **Join.** Of the 4,589 calls of our two earlier lists the finder has 1,888, too. The 2,701 that it missed are added. Each call counts once.
3. **Take echoes out.** A fainter call with the same gaps as a louder one within .6 s is its echo. With calls heard over two paths that takes out 1,360 rows.
4. **Take pieces of rows out.** If three or more clicks go on at the same pace and as loud, the "coda" is a piece of a long row: 1,278 go.
5. **Grade.** **Clear:** no click goes on at its pace, and no click 3 dB louder stands within a second of its middle. If both finders have it, up to three louder ones may. **Likely:** up to two clicks go on, or up to three louder ones stand near. **Doubtful:** more louder ones. The 2,507 doubtful ones are not in the catalogue.

All 5,145 rows left out stand in tables of their own, each with the reason.

**Does the finder gain from the echo?** We hid codas in real sound and asked how many come back whole at 10 chance finds an hour. By the click alone 26.8 of 100 come back, with the ground echo 31.6, and with the question about the voice, too, 45.0 (2,649 codas in 143 recordings). A second round gave 20.7, 25.8 and 42.9 (2,681 in 135). It is no independent check: the two share 82 recordings, and 58 pairs of their stretches overlap. So most of the gain comes from both together, not from the echo alone. Of real calls on our earlier lists, each counted once in a round, 43.6 instead of 34.8 came back in the first (305 calls, +8.9, 2.6 to 14.9) and 33.4 instead of 27.6 in the second (290 calls, +5.9, .0 to 11.9). Some stretches of one round overlap, too. Weighted by trials, as we counted first, the same call can count up to four times: +5.6 (−3.4 to +13.7) and +6.8 (+.2 to +13.4). In the Pacific alone no gain is shown for real calls. All numbers: [first round](../experiments/coda-catalogue/finder-test/first.txt), [second round](../experiments/coda-catalogue/finder-test/second.txt), [each real call once](../experiments/coda-catalogue/finder-test/once.txt). [Every hidden coda, every real call and the false finds with the highest scores](../experiments/coda-catalogue/finder-test/README.md) stand there with the score of each method, so that limits, shares and ranges can be counted again. The ranges draw whole recordings again.

## How sure are the grades?

We looked at pictures like those above, mixed, without the grade or the source, and with made-up "calls" put together from real clicks of the same sound. Two looks (281 pictures) helped to make the rules. **The third look (117 new pictures) came after the rules were set:**

| Third look | Pictures | A call | Undecided | Not a call |
| --- | ---: | ---: | ---: | ---: |
| **Clear** | 48 | **46** | 2 | 0 |
| **Likely** | 32 | **17** | 14 | 1 |
| Doubtful (left out) | 15 | 5 | 5 | 5 |
| Made up | 21 | 3 | 3 | 15 |

One more picture showed a call heard twice.

**How the 117 were drawn:** by lot, without those of the first two looks. In each of the two seas 24 clear, 16 likely and 8 doubtful rows. For the made-up ones we drew rows of any kind by lot and put together other clicks from 10 seconds before to 10 after it, with gaps within a quarter of those of the row and loudness within 5 dB of their first click. Where that was not possible, there is no picture. The 48 clear ones come from 40 recordings, the 32 likely ones from 32.

**So the shares hold for these pictures.** Both seas have the same weight here, but not in the catalogue, and some pictures share a recording. We give no range for all rows.

- **One judge, and no person.** The pictures were looked at by Claude Code alone. Over all three looks it took 8 of 62 made-up calls for real.
- **The judge likes what the rule likes.** "Clear" asks for quiet around a call, and a call with quiet around it is easy to believe. So this look tells whether clear rows look like calls. It cannot prove that they are.
- **The first two looks were a little less good for the clear ones:** 60 of 62 and 47 of 57 looked like calls, 2 of the 57 did not. They were used to make the rules.
- **Three times one row goes straight on into the next** at the same pace and as loud: G2946 and G2947, G3490 and G3491, P2579 and P2580. They may be one longer row each. In none of the three are both clear. @cheack found them and [counted the tables again](https://github.com/DenisSergeevitch/whales2human/pull/5722).
- **The rules throw real calls away, too.** Of 24 pieces of rows in the first two looks 6 looked like real calls.

## What it does not say

- **Not that each is a sperm whale.** All rows pass the dolphin limit of our Gulf plan (at least 7 dB more at 6 to 16 kHz than at 25 to 60 kHz). But [rhythm alone does not show who called](coda-makers.md), and we did not measure the pulses in the clicks.
- **Not how many codas there are.** The recordings were chosen because calls had been heard in them, and the finder misses more than half of hidden codas. So the shares of lengths are those of this list.
- **No types.** In the same calls we looked for rhythms that return, after seeing all of them. A [test on new Gulf dates](https://github.com/Tenischev/whales2human/tree/gulf-rhythms/experiments/gulf-rhythms), locked before, did not show that they come back (109 calls, 34 dates).
- **No planned test.** The rules were made on this sound, with pictures. Nothing here passes a check of the progress bar.

## Use it

[codas-gulf.csv](../experiments/coda-catalogue/codas-gulf.csv) · [codas-pacific.csv](../experiments/coda-catalogue/codas-pacific.csv) · left out: [Gulf](../experiments/coda-catalogue/left-out-gulf.csv), [Pacific](../experiments/coda-catalogue/left-out-pacific.csv) · [recordings with SHA-256](../experiments/coda-catalogue/recordings.csv) · [the three looks](../experiments/coda-catalogue/looks.csv)

Take `grade` = `clear` when a false call would hurt. **Found a wrong row?** Name its number, such as G0627, and we take it out.

**More:** [331 codas from eight other places](coda-new-places.md), and a [list of 565 unsure Gulf codas](coda-new-places.md#unsure-gulf-codas-with-a-known-rhythm) whose rhythm clear ones have on three other dates or more. Species, callers and types stay open.

**Sound:** [SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell University and Woods Hole Oceanographic Institution, and [SPIPAN200](../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality), NOAA Pacific Islands Fisheries Science Center, both from NOAA's archive. The rhythms of the hidden codas come from [S01](../SOURCES.md#s01-dominica-dialogues), Sharma, Gero and colleagues, Project CETI and the Dominica Sperm Whale Project. No sound is copied.
