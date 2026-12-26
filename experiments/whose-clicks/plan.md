# Plan · Did a sperm whale make this row of clicks?

Owner @lemonleks, by Claude Code (Claude Opus 5.6), 26 December 2026. **When this plan became public no network had been taught and nobody here had seen a score of any place.**

## Question and why it matters

You hear 5 to 14 clicks from one direction on a recorder on the sea floor. **Did a sperm whale make them, or somebody else?** Sperm whales, dolphins and pilot whales click at the same places off the eastern
United States, and these recordings hold nothing above 8 kHz.

Several studies here need the answer. In [T-3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) we took short even rows of clicks for codas, and @sergey-nechaev found that most of them probably were none. His test looks for the pulses inside a click,
which only sperm whales are known to have. It misses a lot: with 5 to 14 clicks it finds about one in three rows of hunting sperm whales. We try whether a small network finds more of them, at places it has never heard.

**It would say who made a row, and not what the row is.** A row of a sperm whale can be a coda, a buzz or hunting clicks.

## What has been tried

- **The pulse test** of @abarsegov ([length.py](../adeon/length.py)), on short rows in T-3099 and in the plan of @sergey-nechaev in [#3170](https://github.com/DenisSergeevitch/whales2human/pull/3170).
- **Spectrum and length of a click** as a veto against dolphins in [T-1060](../adeon-listener-plan.md) by @rskvazh. How often it is right could not be said, because no animal was known for sure.
- **Days instead of rows** in [T-2986](../../tools/whale-minutes.md): a day belongs to sperm whales if 15% of its whales show pulses.

## Two kinds of recordings

All from [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), recorders with 16,000 samples a second. Drawn at random by [rows.py](rows.py), 3,536 of them, 91 GB. Every file with its MD5 is in [list.csv.gz](list.csv.gz).

| Kind | Which recordings | What says so |
| --- | --- | --- |
| **With a sperm whale,** 681 | T-2986 followed a whale in them for three minutes or more and could measure the spacing of its pulses | the pulses, over 60 clicks and more |
| **Without,** 2,855 | the hour is marked for clicks or whistles of dolphins or whistles of pilot whales. No sperm whale is marked within three days before and after, T-2986 followed no whale with measured pulses at this place in that time, and the marks cover it | the hourly list of JASCO's detectors and listeners ([SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)) and T-2986 |

**One rule finds the rows in both:** a click at random, and the next 4 to 13 clicks from its direction (8 degrees) in the ten seconds after it. Up to 12 rows for each recording, no click in two of them. In a recording with a sperm whale a row counts only if it comes
from where that whale was at that moment (5 degrees). The program that finds clicks and directions is the same, run anew for both.

**These are kinds of recordings, not named animals.** The marks miss many sperm whales: only 9 of the 67 recordings at Hatteras in which we have measured pulses have a mark in their own hour. A person looked at 0.5% of the data. In 378 recordings "without"
T-2986 followed a whale within three days whose pulses could not be measured. We keep them, they may be pilot whales. A row "without" can also be a ship. So we say **passes** and not "false alarms": it is no error rate for dolphins.

**Left out:** all 189 recordings of the plan of #3170, so that its author can test on them. And one of two recorders at Blake Escarpment while both lay side by side.

## What the network gets

16 ms of each click, 1.5 to 8 kHz, one hydrophone at a time, each click as loud as the others. **It does not get** the times of the clicks, their direction, their loudness, the place or the day. While it learns, both kinds have the same recorders
and the same loudness, and within these every week counts the same. Two networks learn 6,000 steps each from another start, and their mean counts. Size and settings come from an earlier trial on another question and are not tuned here. Program: [whose.py](whose.py).

**Beside it, on the same rows:** the pulse test. A regression on mean spectrum, fading and the numbers of the pulse test. A regression on the middle of the spectrum alone. And one on loudness, height and number of clicks, which shows how much the two kinds differ without the sound of a click.

## Open and closed places

| Places | What for | Recordings with / without |
| --- | --- | ---: |
| **Open:** Jacksonville, Savannah, Wilmington, Charleston Bump, two of three fortnights, drawn by a hash | here the network and the regressions learn | 188 / 1,015 |
| **Open,** the other fortnights | nothing learns here. Each way gets the limit above which 5% of the rows "without" pass, every week counts the same | 160 / 698 |
| **Closed:** Hatteras and Blake Escarpment | test 1 | 174 / 902 |
| **Closed, no vote:** Virginia Canyons | reported. Its recordings "without" come from three months in which we have only 8 with a sperm whale | 159 / 240 |

The closed places teach nothing and set nothing, and the programs do not even load their rows before. They are scored once, with networks and limits whose SHA-256 is public before.

We look at the other fortnights of the open places first. If the network has not learned there, or a program is wrong, we may change it, and say so here with date and reason. After that nothing changes.

## Test 1. Does it accept more rows of sperm whales than the pulse test?

Hatteras and Blake Escarpment, each counts the same, all months in which a recorder has both kinds of recordings. 95% by drawing the weeks of each place, never narrower than for independent rows.

| First that applies | Reading |
| --- | --- |
| It finds at least 20 points more rows "with" than the pulse test (lower end), and passes less than 5 points more of the rows "without" (upper end) | **finds many more rows of whales with measured pulses at places it has never heard, for hardly more that pass** |
| it finds more (lower end above 0) | finds more, at a price: we name both numbers |
| it finds fewer (upper end below 0) | worse than the pulse test |
| anything else | cannot tell |

Both regressions are read by the same table. **We recommend the network only if** it also finds more than the regression with pulses (lower end above 0) and passes less than 5 points more (upper end). Otherwise the regression, because it is simpler.

## Test 2. Does it hold for rows that look like codas?

The network learns from rows at random, mostly hunting clicks. What people need are short even rows. We have

- **near sperm whales:** the 93 rows of the development part of #3170 at Blake Escarpment, published by @sergey-nechaev with their pulses, 65 are clear. They come from 16 recordings on 8 days. In reversed time his search finds far fewer near sperm whales, so many are probably codas, but nobody has proven each of them,
- **without:** up to 12 rows by rule 2 of T-3099 from each closed recording "without".

**It holds** if it says sperm whale for more than half of the first (lower end, drawn by days), and lets pass less than 20% of the second (upper end). This is an explorative look, because the first rows and their pulses were known before.

## Controls

- **The sea instead of the clicks.** The networks get moments without a click from the same recordings. If they still put the two kinds in order (interval above 0.6, 0.5 is chance), part of what they know is the sea or the recorder, and every reading gets that note.
- **Loudness, height and number alone.** If this regression reaches the same line of the table as the network, the network has shown nothing.
- **Each place alone,** by loudness, and with the first five clicks only.

## What for

The 6,944 rows that T-3099 took for codas, less those in recordings of #3170: what share does each way call a sperm whale, place by place? We do not turn it into a share of codas, because the rates of test 1 are those of other rows. No listener is looked at.

## Strongest objections

- **The recordings "with" are chosen by pulses,** the same thing that the pulse test looks for. That favours the pulse test. What anybody finds of whales whose pulses cannot be measured stays unknown.
- **The two kinds differ in more than the animal:** season, who else is there, regular hunting clicks against anything. The controls above show a part of it, and only rows that somebody has named one by one could settle it.
- **One coast.** Seven places off the eastern United States are no proof for another sea.
