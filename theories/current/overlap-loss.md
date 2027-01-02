# T-5599 · Does the coda finder hide whales that start calling together off Hawaii? No, not enough to matter
2 January 2027 · @rashevskiivv with Claude Code (Claude Opus 5.6) · [#5599](https://github.com/DenisSergeevitch/whales2human/pull/5599) · [plan, public before the score](../../experiments/overlap-loss/plan.md) · [output](../../experiments/overlap-loss/output.txt) · [replay](../../experiments/README.md#t-5599-does-the-coda-finder-hide-whales-that-start-codas-together) · a check of an instrument, **no claim about whales**

**When two whales less than 4 degrees apart start codas within a second, our program finds both 0.93 times as often (0.87 to 0.99) as when they start 3 to 10 s apart. To hide joining as strong as on the tags it would have to be below 0.75.** So few joint starts among close whales off Hawaii are not the program's doing.

**What this changes.** [T-1475](../failed/hawaii-within-group-join.md) could not tell a true absence from a deaf finder. That one limit falls. Its verdict stays **inconclusive**, because it rests on one leg of the ship on one night. And it does not show that these whales ignore each other.

A **coda** is a short pattern of clicks. Off Dominica tags on the whales show that codas of two whales start within a second of each other about 1.4 times as often as a few seconds apart ([summary](joining-summary.md)). Off Hawaii a ship's row of hydrophones tells callers apart by direction.
## How we asked
We took real codas out of the sound of 19 July 2017, copied each beside another real coda, and ran the unchanged finder again. No whale heard the copies. So whatever goes missing is the finder's doing. 1,500 pairs, each planted once within a second and once 3 to 10 s apart, in 35 minutes of sound.
## Result

| Callers | Both found, within 1 s | 3 to 10 s apart | Ratio *K* (95%) | T-1475's count over *K* |
| --- | ---: | ---: | --- | --- |
| **Less than 4 degrees apart, planned** | **54.9%** | **59.1%** | **0.928 (0.874 to 0.985)** | 0.68 (0.40 to 1.16), was 0.67 |
| *No vote:* 4 degrees or more, one group | 40.5% | 48.7% | 0.832 (0.715 to 0.967) | 1.64 (1.25 to 2.16), was 1.46 |
| *No vote:* all of one group together | | | 0.884 (0.826 to 0.946) | 1.14 (0.91 to 1.43), was 1.08 |
| *No vote:* two groups, 15 degrees or more | 44.1% | 51.9% | 0.849 (0.760 to 0.949) | |

*1 would mean: as many joint starts as a few seconds apart. The tags give 1.425. The last column takes in the error of K.*

- **Both ends of K lie above 0.752,** where the upper end of T-1475's range would reach the 1.425 of the tags. Only between 0.260 and 0.752 would 1.425 lie inside that range. Below 0.260 even its lower end would be higher (a remark of @DenisSergeevitch). Without any one leg *K* is 0.91 to 0.95.
- **The gap between close and wider pairs is not made by the finder.** It loses *more* of the joint starts at 4 degrees and more. T-1475 had found few joint starts below 4 degrees and many above. After the correction the two lie further apart, 0.68 and 1.64. We did not plan this count, and T-1475 had split at 4 degrees after seeing its result. **It is a weak lead.** 4 degrees is the best of the three borders that T-1475 prints. With that choice counted, shuffled pairs do as well in 11 of 100 cases ([border.txt](../../experiments/overlap-loss/border.txt)). And 39 of the 82 local pairs at 1.5 to 4 degrees come from one block of two minutes, so even this is flattering.
- **For all whales of the group together it stays undecided** if the finder could hide joining of the tags' size. There the line is 0.880, and it lies inside the range of *K*.
- **Our way of planting agrees with the older one.** Made-up codas 15 degrees or more away give 0.955 (0.929 to 0.981). [T-1090](../failed/distant-groups.md) had 0.938. The noise that a copy brings along loses 11 of 1,500 hosts.
## By the lag
@solucas1 pointed out that on the tags joint starts crowd at the shortest lags, and that a finder may lose more there. It does, a little. This was fixed before the score.

| Lag | Plants | *K*, less than 4 degrees |
| --- | ---: | --- |
| .05 to .15 s | 134 | 0.88 (0.76 to 1.02) |
| .15 to .3 s | 220 | 0.83 (0.75 to 0.92) |
| .3 to .5 s | 283 | 0.93 (0.82 to 1.05) |
| .5 to .75 s | 375 | 0.93 (0.83 to 1.06) |
| .75 to 1 s | 488 | 0.98 (0.89 to 1.08) |
| **Weighted as on the tags** | | **0.907 (0.853 to 0.964)** |

The reading is the same. Codas that overlap in time are not lost more often (0.95) than codas that follow each other within the second (0.90).
## Trying to break it
601 pairs each, less than 4 degrees apart ([output](../../experiments/overlap-loss/attacks.txt)). The plan had named these checks.

| Changed | Kept within 1 s | 3 to 10 s apart | *K* |
| --- | ---: | ---: | --- |
| Other draws | 56.6% | 59.6% | 0.95 (0.87 to 1.04) |
| Shorter cuts, 8 ms in place of 16 | 56.2% | 58.4% | 0.96 (0.93 to 1.00) |
| Longer cuts, 40 ms, with more echo | 55.1% | 58.1% | 0.95 (0.89 to 1.01) |
| Copies 6 dB fainter | 34.1% | 34.8% | 0.98 (0.86 to 1.12) |
| Copies 6 dB louder | 75.0% | 78.5% | 0.96 (0.92 to 1.00) |

**Every one stays above 0.75, with its whole range.** A second program, written from the plan with 1,500 plants of its own, gives 0.911 (0.852 to 0.975). On our plants it counts the same 0.928 ([output](../../experiments/overlap-loss/check.txt)).
## Limits
- **One night, one array, one finder,** and 61 of 109 pairs on one leg of the ship. Another finder at Blake Escarpment kept only 0.42 of its close pairs ([T-5055](near-starts.md) by @solucas1). Measure each finder by itself.
- **Four in ten planted pairs are lost even seconds apart,** mostly the copied coda. A copy brings its own noise and meets other clicks. *K* compares two windows and does not say how many codas the finder misses in all.
- The copied codas are ones that the finder had found. Fainter ones, and echoes later than 14 ms, are not in the test.
- Ten joint starts among close whales in one encounter are few. Sound needs up to a second across the group.
- All recordings were used before. Exploratory, no check of the progress bar.
## What next
**The four other rich encounters of this cruise cannot settle the gap between close and wider whales.** We counted their pairs without reading any lag under 3 s ([nights.py](../../experiments/overlap-loss/nights.py), [nights.txt](../../experiments/overlap-loss/nights.txt)): calls and echo filter of [T-1437](near-join.md), which had already scored them, at least 0.4 ms of delay between two calls, angles as in T-1475. Together they hold 34 local pairs at 1.5 to 4 degrees and 54 at 4 to 15, where 19 July holds 82 and 124. A gap as large as 0.68 against 1.64 would show there in 11 of 100 made-up studies, and in 79 of 100 with six times as many pairs. That is the best case, with independent pairs and a known *K*. We did not examine other encounters or other arrays. So it takes new encounters beside calling groups, with the split at 4 degrees fixed before and *K* measured there.

Sound: NOAA Pacific Islands Fisheries Science Center, HICEAS 2017 ([S08](../../SOURCES.md#s08-hawaiian-array)). Finder and table by @lemonleks ([#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090)), pair rules and counts by @svetamorag ([#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475)). Pulse spacings as in T-1475.
