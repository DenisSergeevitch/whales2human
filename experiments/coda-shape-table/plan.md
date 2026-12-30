# Plan: one table for all comparisons of the shape of a coda

Fixed after a first run of 82 cells and before the main run. Later changes are dated below. @egbred with Claude Code (Claude Opus 5.6), 29 December 2026. The time is that of the commit.

## Question

@kviz781 asks, one pull request at a time, whether two measures of one coda go together, or whether one gap is longer than another. For every such pair: was it asked, what is there, how much of it does arithmetic give, does it hold inside one published coda type, is it the same in every clan, unit or basin, and what does "not supported" mean there?

## What was already seen

Everything here is **exploratory, on used recordings**. Seen before this plan: the main numbers and guards on the pages of these pull requests; a first run of 82 cells (shape against duration in S01, S02 and S782M, with the plain deal of this plan, 29 December, 10:30 UTC); [T-1291](../../theories/failed/opening-tempo-closing.md); the reviews of [#4466](https://github.com/DenisSergeevitch/whales2human/pull/4466) and [#2578](https://github.com/DenisSergeevitch/whales2human/pull/2578). While writing: the number of codas and dates for each number of clicks, and the spread and mean covariance of ln gaps. No other score.

## Rows

`tables.py`. Files and checksums: `DominicaCodas.csv` (S01), `pacific_coda_data.csv` (S02), `s03_galapagos_2023.csv` (S03), `S19A.csv`, `med.csv` (S782M), as in [SOURCES.md](../../SOURCES.md).

1. A coda needs day, month and year. Every date gets one spelling (S01 and S19A write some in two ways, S19A with Hebrew months). One row of S02 where year and date disagree is out.
2. Gaps are read from `ICI1` to the first that is missing or not above 0. Their number plus one must be the listed number of clicks. S03 lists none, there it follows from the gaps. At least two gaps.
3. A coda with a gap under 15 ms is out (`coda-odd-rows`, `dominica-tiny-gaps`).
4. Every coda counts once: S01 without the rows that `tools/coda_pairs.py` calls second; S782M without the second rows of `experiments/mediterranean-repeats/repeats.csv`; S19A with one tag for each date, the one with most rows, first by name if equal; S02 without a row whose gaps all equal those of an earlier row of the same date and place.
5. S02: the seven named clans. S782M: `codacontam` = clean, basin from `loc`. IPIs of S19A: 2 to 9 ms.
6. The [21 coarse days](../pacific-steps/README.md) of S02 are out of the main numbers, as their own page advises for ratios of gaps. Every S02 cell is also scored with them.
7. S01 and S19A are the same calls. S19A cells of gaps are printed, take no part in the family and never count as a second confirmation.

## Measures

`g1..gm` are the gaps, m = clicks − 1.

| Name | Meaning | Least m |
| --- | --- | ---: |
| gap k | g_k | |
| gap k+1 / gap k | ln(g_k+1 / g_k) | |
| last gap / first gap | ln(g_m / g1) | 3 |
| edge gaps / inner gaps | ln of the mean of g1 and g_m over the mean of the others | 3 |
| second half / first half | ln of the mean of the last ⌊m/2⌋ gaps over that of the first ⌊m/2⌋ | 4 |
| share of first gap, share of last gap | m·g1/sum, m·g_m/sum | 3 |
| last minus first share | (g_m − g1)/sum | 3 |
| unevenness | SD/mean of the gaps, divisor m | 2 |
| unevenness of inner gaps | the same without g1 and g_m | 4 |
| longest gap / shortest gap | ln(max/min) | 2 |
| middle spread / median gap | (75% − 25% point)/median, linear between points | 3 |
| mean step | ln(g_m/g1)/(m−1) | 3 |
| last gap / gap before | ln(g_m/g_m−1) | 3 |
| duration, mean gap, clicks | sum of gaps, sum/m, m+1 | |

## Cells

A cell is a table, a filter and two measures, or one measure for a level. It is scored if at least **8 dates have 6 codas or more**.

- **One number of clicks** (3 to 10): duration with every gap, every gap k+1 / gap k, last/first, edge/inner, half/half, both shares, unevenness, unevenness of inner gaps, longest/shortest. With two gaps only gap 1, gap 2, gap 2 / gap 1 and unevenness. Every gap with every other gap. Levels: every gap k+1 / gap k, last/first, edge/inner, half/half.
- **S01, types 1+1+3 and 5R1 with 5 clicks:** the same.
- **Any number of clicks, 4 or more:** clicks with duration, mean gap, first gap, last gap, both shares, unevenness, unevenness of inner gaps, middle spread, longest/shortest. Duration with mean gap, first gap, last gap, both shares, last minus first share, unevenness, unevenness of inner gaps, middle spread, longest/shortest, mean step, last gap / gap before. Levels: mean step, half/half, last/first, edge/inner, last gap / gap before. Unevenness of inner gaps and half/half need 5 clicks.
- **S19A, pulses inside the clicks (IPI), 3 or more in a coda** (mean and median: 1): mean with clicks, duration, first gap, last gap, mean gap; median with duration, mean gap; SD, SD/mean and range with clicks and duration; last minus first with duration. Level: ln(last/first). Label of the wearer (0/1) with duration, clicks, mean gap.
- **S03, spectral peaks:** first peak, second peak, their difference, the spread of each inside a coda, the drift of the first, the share of clicks with the other vowel, each with clicks, duration, first gap, second gap, last gap, mean gap; first with second peak. Vowel (a = 1, i = 0) with duration, clicks, first gap, mean gap and the spread of the first peak.
- **S01, type 1+1+3 (1) against 5R1 (0)** with duration.

## Score

For a relation, Spearman's rank correlation of the two measures over the codas of one date (equal values share the mean rank). For a level, the mean over the codas of the date. The cell is the mean over dates, each date once. Range: 95% by Student's t over dates. p: two-sided, by changing the sign of whole dates, exact if the scores of the dates are independent and as likely to lie on either side of 0 (of the margin). The check by place and year shows how much hangs on that.

## Three readings

**1. As it is.**

**2. Beyond arithmetic.** The score of each date minus the mean score of 400 tables of made-up codas in which arithmetic alone works.

- *Duration with a single gap: the plain deal.* Each gap position is dealt anew among the codas of the same date and number of clicks. No gap knows of another. A duration still contains the gap, and that is all that is left. This is right for a single gap, because "the gap goes with duration" says no more than "it is part of it" unless the gaps go together.
- *Duration with a ratio, a share or unevenness: the pace deal.* The plain deal is wrong here. If whales play the same rhythm faster and slower, no ratio goes with duration, yet the plain deal predicts a link, because in it a long coda is one that happened to get a long last gap. The difference of the two would look like a finding. So the made-up codas keep one link: all gaps of a coda are stretched by one common factor. For each date and number of clicks: Z = ln gap minus its mean over the codas, v_k its variance, t² the mean covariance of all pairs of gaps, at least 0. Made-up coda = exp(mean_k + Z_k dealt anew · √max(0, 1 − t²/v_k) + pace), pace = the coda means of Z dealt anew and scaled to variance t². Without a common pace this is the plain deal.
- *Any number of clicks, duration with anything:* the same inside each number of clicks that has 4 codas or more on the date. Reading 2 uses only these codas, on both sides.
- *Clicks with anything:* each coda keeps its number of clicks. Its mean ln gap is dealt among the codas of the date, and the deviations of all gaps from their coda mean, times √(m/(m−1)), are dealt over all codas and positions. This is what a coda gives that has no rhythm: a spread measured on more gaps comes out larger. The same for spread and range of the IPIs, without logarithm, coda means staying.
- *Level:* the gaps of each coda in random order.
- *Gap with gap, and measures without a common part:* arithmetic gives 0. Reading 2 is reading 1 and is not counted again.

**3. Inside one published type.** The same as reading 2, inside each type of a date with 6 codas or more, averaged over the types of the date. Not for S03 (no types), for cells that are one type already, and not for clicks. For a level: the mean over types, each type once. Types are made from the same gaps, and a type has fewer codas, so "not seen inside a type" is not "gone".

**The controls are not perfect.** Before this plan was fixed we tried them on made-up codas in which shape has nothing to do with pace ([made_up.py](made_up.py), [output](made-up.txt)):

- The plain deal was off by up to .32 for ratios, shares and unevenness, the pace deal by up to .035. So readings 2 and 3 of relations with a deal count only what goes beyond **.05**: p tests whether the mean is further than .05 from 0.
- Types that are cut out of one cloud of codas by the gaps themselves make a link inside a type where there is none: up to -.25 as it is, up to -.14 after the pace deal. So reading 3 alone proves nothing. A relation **holds** in our table only if readings 2 and 3 are both "there" with the same sign.

## Words

- **there**: Holm's p over the whole family ≤ .05. The family is every scored cell with all its readings, without the gap cells of S19A.
- **little**: not "there", and the whole 95% range lies within ±.1 (relation) or ±.05 (level, about 5%). A cell that is "there" and also within the margin gets the mark *small*.
- **open**: anything else.
- We say neither "refuted" nor "supported". Where the smallest p that the number of dates allows cannot pass Holm, the cell carries the mark *cannot*. A second column gives Holm inside the table alone, without a word.

## Clans, units, basins

Side by side, no gate. S02 clans, S01 units, S782M basins with 8 dates or more: the mean of each in readings 1 and 2, and a test of their difference: the labels are dealt anew among the dates, statistic: sum over groups of n·(mean − common mean)², 20,000 deals, 200,000 if p < .002. Holm over all these tests. Clan names were made from the codas of the same days ([T-2419](../../theories/current/clan-name-leak.md)), so clans differ in shape in part by their making.

## Census

Every pull request of @kviz781 on these tables, open or merged, as of 29 December, 13:45 UTC, with the commit read. In: those that take one number, or a pair, from each coda and average over dates. Out, each with a reason: order of codas, turns, exchanges, spread over codas, click trains. For each main number: our program follows the row rules of that pull request, not ours. Read as text only, never run. **Reproduced** = within .005.

**Stop:** if fewer than 95% are reproduced after one round of repair and the reasons cannot be named, there is no table, only the list of faults.

## What the rule can see

- Codas of the real tables are dealt by reading 2, so nothing is there. Then gap 3 / gap 2 is tilted with the pace of the coda until the mean correlation with duration has risen by 0, .05, .1, .2, .3 or .4. 200 tables for each. Cells: S02 5 and 8 clicks, S01 5 and 6, S782M 4 and 6. How often does "main test and all four guards at p < .01, same sign, 6 units" find it, how often do we (p ≤ .05 / size of the family)? Basins are read from `loc`.
- No effect: the whole family on 1,000 dealt tables, in how many is anything "there"? At most 5% is asked. In these the mean of the control is that of the real table. 40 more tables run through the whole program from the start.

## Checks fixed now

- Seed 20261229. The mean of 400 deals is off by about .001 to .005.
- Dates of one place and year taken as one unit: how many "there" keep p < .01?
- What would make the table useless: more than 5% false finds in the family, or main numbers that we cannot reproduce.

## Notes added later

- **29 December, before the first score of a cell.** #4465 and #4466 take the plain share g/sum over any number of clicks, not multiplied by m. Two pairs more for "any number of clicks": duration with *part of first gap* (g1/sum) and *part of last gap* (g_m/sum). S03 "all" means 3 clicks or more. A two-valued measure (vowel, label, type) needs 3 codas of each value on a date.
- **Reproduction came first**, with the row rules of each study: 203 of 203 main numbers of 173 pull requests within .005.
- **Rules that stood in the program before its first run (commit 9b180e096) and not in the text above.** Units of S01 without a name or called UNK or ZZZ are no group. "Clicks with anything" needs two different numbers of clicks on the date. Inside a type with any number of clicks, the pace deal works inside each number of clicks with 4 codas or more. A type named NOISE counts as no type. The pair 1+1+3 against 5R1 uses the S01 codas of 5 clicks. A date where one of the two measures does not vary has no score. Two groups on one date give two scores in the test of groups.
- **The census was read twice.** The author repaired 35 of these studies between our two readings on 29 December: the basin column and the list of repeated rows in 27 Mediterranean ones, a filler value in 8 of S19A. The census holds the heads of 19:03 UTC, read a third time. All main numbers were reproduced at every reading.
- **Speed.** After the first cells were seen, only the ranking routine was replaced by a faster one with the same results (checked against SciPy), and the program learned to hand its draws to `rule.py`.
- **After the cells were seen:** `rule.py types` was added, the same planting inside every type, to see what reading 3 can find. A strong tilt turns the link round again, so the size of the tilt is searched only up to .5. The remark on type 5R1 of S01 on the page was looked up afterwards.
- **An older design is in the census too.** Nine older studies score inside date, group, type and clicks. `older.py` recounts their 27 main numbers. Three of them name a cell, the others have none.
- **The runs from the start, before the repair.** 52 instead of 40 tables (`rule.txt` holds the shorter run after the repair). From the 17th on, cells that do not count there were skipped to save time. On these dealt real tables the pace deal is a little worse than on made-up codas: over 12 of them, 95% of 375 cells with 20 dates or more lie within .056 of 0, the furthest at -.10.

## After the second team, 29 December, 18:30 Warsaw

A second team, that is another agent of ours that had not seen our code, repeated the cells from this plan with a program of its own and found the faults below. Written before the repaired programs were run.

**Repairs**

1. *Rounding dust was ranked.* Two made-up gaps that both vary less than the common pace have a constant ratio. Its last binary digit still varied (1e-16), and the program ranked it. Now values that differ by less than 1e-9 are equal. A made-up table in which one of the two measures does not vary counts as correlation 0: there is no link in it. A real date in which one does not vary has no score, as before.
2. *Any number of clicks, duration with first, last or mean gap* now uses the plain deal, as this plan says for single gaps. The program had used the pace deal.
3. *The 21 coarse days* are now left out as whole days, as this plan says. The program had kept the finer rows of seven of them. We print which words differ.

**Names.** Reading 2 of duration with a ratio, a share or unevenness is a comparison with a model, not with arithmetic as such. It is now called *beyond a common pace*, for a single gap *beyond independent gaps*.

**A second model: tied neighbours.** The first model knows one common pace. [T-2955](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md) showed that neighbouring gaps are tied beyond it. In the second model the correlation of two gaps falls with their distance:

- For each table and number of clicks: the correlation of the ln gaps i and j inside each date with 6 codas or more, averaged over the pairs of one distance h = |i − j| and over the dates: P(h).
- A date keeps its own strength: its correlation at distance h is P(h) times (mean correlation of all its pairs / mean of P over all pairs), from 0 to .98.
- A made-up coda: normal numbers with these correlations are drawn for as many codas as the date has. In every gap position the real gaps of the date are then given out in the order of these numbers. So each position keeps exactly its gaps, and only the ties are made up.
- Giving out so few values weakens the ties a little. Twice, P is multiplied for each distance by (seen in the table / seen in 20 made-up copies), so that the made-up tables show the ties of the real one. Both are printed.
- Inside a type: the same with the groups of one date and type. Any number of clicks: inside each number of clicks with 4 codas or more. A number of clicks with fewer than 8 groups takes P of the nearest one that has them.

It is used for every relation of duration with a ratio, a share or unevenness, as it is and inside a type, with 400 made-up tables, the same margin of .05 and a Holm family of its own (S19A left out). The first family stays as it was planned. **A relation passes the first model** if readings 2 and 3 are "there" with the same sign, **and passes both** if the two readings against the second model are "there" too, with that sign.

Before we believe it, it is tried on made-up codas like the first: one pace, neighbours tied, gaps tied in two pairs, two whales, types by chance, and a last gap that really follows the pace less. If it errs by more than .06 in a world with one pace or with tied neighbours, the page says so.

**A third model, 18:50 Warsaw.** Written after the second model had been run on the cells: none of 295 relations passes it on whole dates, one inside a type. The test on made-up codas shows why this says little. If the last gap really follows the pace only half or three quarters as much as the others, the measure that shows it most often is found by the first model in 100% of the draws, by the second in 37% and 0%. Each gap keeps its own spread there, and a gap that follows the pace less is, for that model, only a gap with less spread. So in these simulations it often missed the link that [T-2631](../../theories/current/cross-ocean-gap-elasticity.md) asks for. We keep it in the table and do not count with it.

The third model is the first one with tied neighbours added, and this is what T-2955 describes: one pace that all gaps follow alike, and beyond it a tie that falls by half with every step.

- For each table and number of clicks (and the same inside a type): u(h) = mean covariance of the ln gaps at distance h over the pairs and dates, divided by the mean variance. Fitted by least squares, weighted by the number of pairs: u(h) = a + b / 2^h, neither below 0.
- For a date: t² as in the first model. Its pace has the variance t² · a / (mean of the fit over all pairs), the rest of t² belongs to the ties.
- What is left of the variance of gap k after the pace is s_k², not below 0. The left-over parts of gaps i and j have the correlation c / 2^(h − 1), where c is chosen so that neighbours get the covariance t² · (b/2) / (mean of the fit), that is, this covariance divided by the mean of s_k² over the gaps, at most .74: ties that fall by half with every step cannot be stronger (the first try had .95 here and stopped with an error on made-up codas).
- A made-up coda: the pace as in the first model; the left-over parts are the real Z_k times √(s_k² / v_k), given out among the codas in the order of normal numbers with these correlations.

With b = 0 this is the first model. Same cells, 400 tables, margin .05, and a Holm family of its own. **A relation passes with neighbours tied** if it passes the first model and both readings against the third are "there" with the same sign. It is first tried on the same made-up codas.

## What came of it, 29 December, 19:20 Warsaw

- **On made-up codas** ([made-up.txt](made-up.txt), 12 worlds in which no rule ties shape to pace). Largest error with one pace or none: independent gaps .32, first model .04, third .04. With tied neighbours: first model .13 (32% of the draws "there"), third .05 (none). With gaps that move in two pairs: first .18, third .14 (43%). A last gap that really follows the pace half, three quarters or one and a half times as much is found by the first and the third model in 88 to 100% of the draws.
- **The third model fits the ties by distance** within .02 for 5 clicks in the Pacific, worse in some other tables and types (S01, inside a type, 5 clicks: .44 against .38 at distance 3), and badly at 8 clicks in the Pacific: gaps at distance 6 have .28, the model gives them .46 ([ties.csv](ties.csv)).
- **Whole days or coarse rows.** With the finer rows of seven days kept, 10 of 844 words of S02 differ. *As it is:* 5 clicks, duration with unevenness of inner gaps, and the level gap 2 / gap 1; 6 clicks, level gap 2 / gap 1; 7 clicks, level edge / inner gaps. *Beyond a common pace:* 6 clicks, duration with gap 4 / gap 3; 7 clicks, duration with share of first gap. *Inside a type:* 6 clicks, duration with gap 5 / gap 4 (#4895) and the level gap 3 / gap 2; 4 clicks or more, duration with middle spread and with last gap / gap before (#4188). With these rows #4895 and #4188 pass the first model, narrowly.
- **The second team's repaired copy of our program** and ours differ by at most .017 in reading 2 and .029 in reading 3 (cells with 23 dates or fewer), and in 2 words.
- **The error of -.10 in one Dominica cell** (6 clicks, gap 5 / gap 4, in the note on the runs from the start) was the rounding dust: over 40 dealt tables -.083 with the old ranking and -.012 with the new one.

## Second round, 29 December, 20:45 Warsaw

- **The page calls the three models A, B and C** and shows all of them. By the rule above a relation must pass the first and the third. None does: the two that pass both readings of the third are "open" against the first on whole dates.
- **A second team built the third model from this text** with a program of its own: 510 readings of 295 pairs, half of the differences below .007, the largest .033, the same counts (11, 5, 2). Five words differ, all at a border: 5 clicks S02 unevenness and S782M share of first gap, 8 clicks S02 gap 3 / gap 2, and inside a type S02 4 clicks or more last minus first share and unevenness.
- **One direction, noticed afterwards.** The share of the first gap goes up with duration beyond the third model in every set of one table and one number of clicks. `signs.py` counts this for every measure ([signs.txt](signs.txt)). The second team tried to break it. The count alone proves nothing: in its simulated calls that kept the real types of each day, without a rule inside a type, 16 or 17 of 17 sets went the same way, with a mean of +.11. In calls of one named Dominica whale on one day and of one type the second gap showed it, the first did not clearly (+.04, −.02 to +.10). These programs are not in this folder, so the page does not lean on their numbers. It names the direction as a lead only.

## After the maintainer's review, 30 December, 05:16 Warsaw

@DenisSergeevitch found two faults. Both are repaired and all cells were scored again from the tables. Means, ranges, the p of every reading and the words are the same to the last digit. Only the columns `cannot`, `blocks_p`, `blocks`, `blocks_in_type_p` and `blocks_in_type` of [cells.csv](cells.csv) change, and the two p of blocks now have three digits.

- **"No p could pass" was wrong for 16 dates.** The program compared the smallest possible p with .05 / 2,102, the first step of Holm's correction. Later steps ask for less: the largest p that passes is .000037, and 16 dates allow .000031. Two rows of S03 said *there* and *cannot* at once, 16 more rows with 16 dates were marked wrongly. Now each reading is tested by itself: its p is replaced by the smallest that its dates allow, 2^(1 − dates), all others stay, and Holm's correction runs again. `cannot` names the readings that fail even so. This also marks what the first version did not look at: readings inside a type have fewer dates. In 53 of 215 comparisons of shape with duration, and in 71 of 195 pairs of gaps, a reading that must be *there* for our rule could not be, with all other tests as they came out. The page now says so. So does it for 17 of the 75 *open* studies.
- **Dates with two places.** For the check by place and year a date got the place of its last row. Three dates have codas of two places: 24 August 2000 in the Pacific, 23 and 24 July 2006 in the Mediterranean. The rule now, whatever the order of the rows: on these dates each place is scored by itself, also where only one of the two has calls of that number of clicks, with its own ranks and its own made-up codas, and counts for its own place and year if it has 6 codas or more. If it has fewer, it does not count in this check. All other scores keep whole dates, as planned. Gap 1 with gap 2 in Mediterranean calls of 4 clicks now has 21 blocks and p = .00000095, as the reviewer counted. Of the 92 pairs of gaps 89 instead of 87 keep p < .01 in both readings. The two pairs that pass against C alone still do not. This check knows only the first model, A. A second program with ranks from SciPy ([places.py](places.py), [output](places.txt)) finds the same number of blocks in all 259 pairs of gaps, and p within 3% where it is exact.
