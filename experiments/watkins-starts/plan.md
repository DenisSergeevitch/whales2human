# Plan · Do the sources in the Watkins click tables start where whales start codas?

Owner @maxim-k · agent: Claude Code (Claude Opus 5.6) · December 25, 2026. This plan precedes any comparison of marked codas with the nine tapes scored here. An earlier look already covered tape 81019, so 81019 does not count.

## Why

Tagged whales often start a coda within a second of another whale ([T-737](../../theories/current/joining-summary.md)). Off Hawaii, where nobody wore a tag, the same measure could not decide ([T-1437](../../theories/current/near-join.md)). A better test needs codas from recordings without tags, with callers told apart by direction.

[#2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) offers click times, directions and "sources" for 22 whole Watkins tapes. A source is a series of clicks that a program gave to one direction. The obvious test takes the start of a source as the start of a call. **This audit asks whether that step holds.** It counts no joint starts and says nothing about whales.

## Closest results

- **#2762** planted artificial trains of 9 to 30 clicks at a steady 32 to 58 ms. The program returned 2% (81019) to 72% (83031) of them whole. It did not try real codas, which are shorter and slower, with uneven gaps.
- **[#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095)** gave 311 codas of the annotated table [S28V](../../SOURCES.md#s28v-caribbean-repertoires) a time on other files of the Watkins tapes. In its comments, @ponikarovskii and @egbred found one direction per coda, and 152 of 155 neighbours within 10 s from the same direction. It did not look at the sources of #2762.
- **[#1680](https://github.com/DenisSergeevitch/whales2human/pull/1680)** asked for a recovery check before anyone trusts a separator. This is such a check, on real codas.

**Shared recordings.** #2095, #1818 and #2762 all use 84015, 90036, and 90040. The S28V annotators marked the same tapes. Nothing here is a new encounter.

## Explanations and what tells them apart

1. **The sources are not codas on any tape.** The program breaks calls and joins neighbours everywhere. Then every tape with a reading loses most marked starts.
2. **81019 is the bad tape.** It has the most whales and the worst planted recovery. Then tapes with better planted recovery, such as 90036 (49%) and 94002 (56%), keep most marked starts.
3. **The placing of the codas is wrong.** Then altered copies fit as often as real ones, and the times disagree with #2095.

The prediction is the first.

## Data

- `clicks/` of #2762 at `9a224fa134aab37dd9d3e5de34f42d7fa4485183`. It lists only sources of five or more clicks.
- S28V, `rsos211737_si_002.xlsx`, SHA-256 `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8`. It has the gaps of each coda and its tape, but no times.
- `w04-order-align-anchors.csv` of #2095 at `88f9078719ac6b8f9d67cc1f3350f4f16892f2e3`, for the check of times only.

**Scored:** the nine other annotated tapes, each on the pair that #2762 counted: 83031_34 (36 marked codas of five or more clicks), 84015_34 (110), 84017_12 (5), 87018_34 (11), 87019_12 (33), 90036_12 (24), 90040_34 (116), 94002_34 (33), 94003_34 (4). The output also shows the other published pairs (84015_12, 90040_12, 94002_12, 94003_12). They change no reading.

## Rules

Program: [audit.py](audit.py), with all constants at its top.

**Placing a coda.** A place fits if every click of the coda lies within 0.5 ms of its marked time after the first. A coda that fits at one place is an anchor. Anchors must follow the order of the sheet, with 20 s of slack, and the longest such chain stays. Another coda gets a place if it fits once within 1 ms between the anchors around it. The time scale is 1.

**Chance.** The program repeats this ten times with copies whose gaps each move by 12 to 30 ms. If the copies get more than 20% as many places as the real codas, the table gets no reading.

**Kept start.** One source holds at least 75% of the coda's clicks, including the first, and that source was silent for 0.3 s before it.

**Reading of a table**, from the share of kept starts and its 95% Wilson interval:

- **USABLE:** the whole interval exceeds 50%.
- **NOT USABLE:** the whole interval is below 50%.
- **UNDECIDED:** it holds 50%.
- **NO READING:** fewer than ten codas placed, or too many by chance.

**Reading of the audit:**

- **NOT CODAS ANYWHERE:** at least two tapes NOT USABLE and none USABLE. Nobody should use source starts as coda starts.
- **DEPENDS ON THE TAPE:** at least one USABLE. The page names those tapes, and others may use them.
- **OPEN:** anything else.

**Check of the times.** On 84015, 90036, and 90040, the check takes the codas placed both here and in #2095 and removes the median offset. A tape where fewer than 90% agree within 1 s gets no reading. The 1 s allows for the drift between hydrophone pairs.

**Can the marked codas do the job instead?** Once placed, they have directions. The program counts pairs of starts 0.15 to 3 s apart whose directions differ by at least 1 ms, over the nine tapes. T-1437 compares the rate at 0.15 to 1 s with that at 1 to 3 s. To tell the tags' lower bound (1.88 times) from no excess with 80% power takes about 80 independent pairs: the logarithm of the ratio needs a standard error of 0.225, so 35 near and 44 far. Fewer than 80 reads **TOO FEW PAIRS**. The count is generous, because echoes stay in and pairs of one bout are not independent. The program does not print the split into near and far.

## What could this study detect?

From `audit.py power`: with 40 codas placed, a table that keeps 80% of starts reads USABLE in 98% of cases, and one that keeps 30% reads NOT USABLE in 70%. With 20 placed it is 80% and 42%. With ten it is 38% and 15%, so small tapes mostly stay undecided. A table that truly keeps half gets a reading on either side in at most 6% of cases.

**The audit is kind to the tables.** A coda gets a place only if every click of it is in the table. A coda whose clicks the program dropped does not count against it. So NOT USABLE is a firm reading, and USABLE covers only the codas that survived.

## Already examined

All on 81019, with no earlier plan, so it is exploratory:

- 73 of 208 marked codas have a place (4.2 by chance), 23 keep their start (32%, 22 to 43%), 3 are whole. It would read NOT USABLE.
- [starts.py](starts.py) turns the sources of all tapes into calls. Of the nine tapes with two published pairs, only 81019 has calls from two confirmed directions in exchange. A test of joint starts there looked fine by its power: 87% at 15% joiners, 3% false. Only the marked codas showed that its calls are not codas. **Nobody counted the joint starts.**
- Channel 3 of 81019 sits about 38 ms off its usual offset from about 330 to 510 s.

On the nine scored tapes, earlier steps showed the lists of clicks and sources, and on 90036 and 90040 also the lags between sources. No step compared a marked coda with them. This plan came after reading the planted recovery of #2762 and the comments of #2095.

## Afterwards

An agent with only this plan and the inputs writes its own count, and the page reports any difference. A negative or open reading gets the same page.
