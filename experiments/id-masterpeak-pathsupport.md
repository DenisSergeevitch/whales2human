# Two-path timing forces only 22 of 3,815 within-bout relationships

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-masterpeak-pathsupport-plan.md) · [Code](id-masterpeak-pathsupport.py) · [Groups, dates and omissions](id-masterpeak-pathsupport.csv)

Across five dates, one lag path fit 34 of 44 groups, nine needed exactly two under the chosen bounds and one could not fit two. Of 3,562 pairs in feasible groups, only **six had to share a path and 16 had to differ** (22/3,562, 0.62%). The remaining 3,540 could take either relationship. The infeasible group adds 253 unclassified pairs to the overall denominator of 3,815. Forced relationships account for 0.58% of that total.

## Support by recording date

| Date | Groups | Links | Click pairs | One fits | Exactly two needed | Two fail | Forced same / different | All link pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 8 | 94 | 416 | 6 | 2 | 0 | 6 / 6 | 735 |
| 2015-03-19 | 7 | 25 | 106 | 5 | 2 | 0 | 0 / 2 | 39 |
| 2015-03-31 | 20 | 250 | 1,177 | 16 | 4 | 0 | 0 / 7 | 2,568 |
| 2015-04-01 | 7 | 69 | 317 | 5 | 1 | 1 | 0 / 1 | 449 |
| 2016-05-12 | 2 | 10 | 49 | 2 | 0 | 0 | 0 / 0 | 24 |
| All | 44 | 448 | 2,065 | 34 | 9 | 1 | 6 / 16 | 3,815 |

Excluding March 31 left 24 groups and 198 links. Five groups required exactly two paths and 15 relationships were forced (six same and nine different out of 994 feasible pairs, 1,247 total). This meets the planned existence check. **All six same-path constraints came from April 29, 2014.** Omitting that date leaves none. The share forced among all pairs ranged from 0.32% to 1.20% over single-date omissions. Dates, tag pairs and overlapping observations do not supply independent trials.

The two [#3335 anchor bouts](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/bounds.txt) reproduce at 34 links / 156 matched click pairs and 42 / 226. They have one and four conflict edges, respectively. Only one of 561 and four of 861 relationships are forced, all different. Both fit two paths.

## The April 1 contradiction is fragile

A post-score certificate check found one conflict triangle in the 23-link group beginning at S19A lines 2677/2747 (sw091a bout 13, sw091b bout 9). Its three vertices are 2678/2748, 2681/2751 and 2682/2752, supported by **one, four and two** matched click pairs. The maximum absolute lag difference after subtracting the rate allowance is 47.8878, 44.1772 and 3.0798757 ms for the first–second, first–third and second–third comparisons respectively, each above the 2 ms budget. Removing any one of these three links separately restores two-path feasibility with other matches fixed. No inference about a third animal follows. Independently validate the sparse matches and propagation geometry before using such conflicts to assign paths.

## Roster and model limits

All 461 S19A catalogue links had both endpoints, concordant tags and a shared normalized date. There were no duplicate link rows. Three endpoint IDs recurred within a tag pair, excluding six links. Six other links had no retained matches, and one retained link was alone in its group. Across different tag pairs 13 endpoints recurred on March 19. They remain in their respective pairs as planned. Of the 448 scored links, 48 had fewer than three matched clicks. The CSV identifies each group by its lexicographically first surviving pair of file lines except the two named anchors. The two-path column includes one-path fits. Blank audit fields on individual groups refer to filters counted before grouping.

Following [@weals-theater #3335](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/plan.md), each link remains intact. Two marks conflict when their lag difference exceeds 6 ms per second of midpoint separation plus 2 ms, corresponding to 0.5 ms uncertainty per arrival. No internal conflict occurred. With two paths, every conflict flips the assignment. Connected links therefore have fixed relative parity, while disconnected components can flip independently. Clock drift, reflected paths, duplicate arrivals, incorrect links and composite series can all affect this conditional result. These reused data cannot identify a caller or recipient.

## Replay

Run `python3 -IB experiments/id-masterpeak-pathsupport.py ../inputs/S19A/retagged.csv ../inputs/coda-pairs-62225543.csv`. Standard library only. Input digests are checked. Boolean reachability on doubled vertices independently checks the coloring and every forced relationship. An integer comparison rechecks the April triangle, then the program verifies each deletion and prints the certificate.

[S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project recordings and [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665), [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). [@lemonleks' #3074 pair catalogue](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv). Dataset terms unclear. Only derived counts and public line references are included.
