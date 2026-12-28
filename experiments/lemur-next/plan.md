# Plan · When one animal leaves, who goes next?

@NikitaZhidkov with Claude Code (Opus 5.6) · 25 December 2026 · written before the order of any named animal was read

## Question

"Two whales dive one after the other" is this project's simplest case of one move foretelling another. Off Dominica a whale's record on other days names the first diver in 62% of joint dives ([T-2531](../../theories/current/dive-lead.md)). Nobody can say if that is much. And no whale table tells who else was there and stayed.

Red-fronted lemurs live in small groups that set off together several times a day. In one published table every leaver has a name. So we ask:

1. **What do our two published rules on dive order print for lemurs?**
2. **Does the animal that has just left tell which one leaves next,** beyond how eager each animal is in general?

## What is known

- **The team's own paper**, [Sperber, Kappeler and Fichtel 2019](https://doi.org/10.1098/rsos.180991), read in full. Females leave early, young ones in the middle, males late. Friends leave in closer succession. An animal follows sooner if it was near. **None of this would be our finding.** The paper does not forecast the next name on departures left out, and does not count how often a pair keeps its order.
- In Tonkean macaques the pairs that [directly joined each other](https://doi.org/10.1016/j.anbehav.2009.07.029) matched the pairs of friends. Desert baboons [follow friends](https://doi.org/10.1016/j.anbehav.2011.09.017). So a yes to question 2 is likely in a primate. Its size on our scale is what we lack.
- **Closest here:** T-2531 and [T-2023](../../theories/current/dive-order.md) (dive order), [T-2544](../../theories/failed/companion-gain.md) (a companion's last move as a forecast), T-2406 and T-2629 (meerkats), T-2755 (geese), T-2765 (penguins). No page or open PR uses lemurs. We share no whale encounter with any of them. What separates this one: at every step the whole group is known, who had gone and who was still there.

## Data

Supplement of the paper, [figshare 7830068](https://doi.org/10.6084/m9.figshare.7830068), CC BY 4.0, archive SHA-256 `cad6e01b2f6a136d6caafa8008bfcc449a95ed2cdd208cd66b98342204f893ee`. We read `analyses/numbprec.txt` and the friendship tables `analyses/dsi_A.txt`, `B`, `F`, `J` (hashes in the [program](lemur_next.py)). The readme asks nothing of users beyond the licence. Kirindy Forest, Madagascar, April to September 2014, 167 departures of four groups (8, 6, 6 and 11 animals).

`all_data.txt`, the main table, leaves out 27 animals that left right after two others had left at once. `numbprec.txt` has them, so we use that one.

**No dates.** We only know the running number of each departure, and we assume that neighbours in number are neighbours in time.

## Rules

1. **Order.** By `numbprec`, the number of animals gone before. The first animal has 0.
2. **Left out:** 4 departures in which one animal has no place in the order.
3. **Cut:** in 5 departures an animal came back and left again. They end for us just before its second leaving.
4. **Block.** Five neighbouring departures of a group, in the order of their numbers after rule 2. Fewer than three over at the end join the last block. The block takes the place of the *day* in our published rules.

### Part 1: the two published rules

5. **T-2531, second test.** Two animals of one departure that left 1 to 300 s apart, by the seconds after the first animal. An animal's record is (times first − times second) / (joint departures + 2), over all partners and all *other* blocks. The better record is forecast to go first, a tie counts half. Range: 95%, blocks as units. p: whole blocks reversed by a coin, 5,000 times, two-sided. The program of T-2531 is called as it is.
6. **Who counts.** The whales were adult females, as grown males are left out there. So the test takes **pairs of two adult females**. All adults, and everybody, are shown beside it. There the published difference of females and males helps the forecast.
7. **T-2023.** The same with 3 to 300 s, and the leader of the *pair* in other blocks.
8. **T-2531's first test cannot be run.** It asks if the same animal goes first again within 90 minutes. The table has no time of day.

### Part 2: who goes next

9. **Step.** One animal has just left, one goes next, at least two are still there. Choice: all animals of the group still there, also those that never left that time. Not scored: steps where two left at once, or that follow such a pair, and steps with one animal left.
10. **Own forecast.** Each animal has an eagerness and a slope for how far the row has come (animals gone − 1, over group size − 2, less one half). The chance to be next is the usual share, exp(eagerness + slope × place) over the sum of all still there. Fitted per group, pulled to zero as if they had spread 1.5 and 1 (ridge).
11. **Told forecast.** The same plus one number for each pair (last leaver, next one), pulled to zero as if they had spread 0.5.
12. **Left out in turn:** each block, and the two departures on either side of it, are not used to train the forecast of that block.
13. **Score,** as in T-2544: the part of the squared error of the own forecast that the told one takes off. Squared error: over all animals still there, (chance − 1 or 0)², summed.
14. **Range:** 95%, blocks as units, Student's t. **p:** 999 sets of made-up departures dealt by the own forecast (same first animals, same numbers of leavers, same ties), share that gain at least as much.

## Decision

**Part 1.** *Lasting order shown:* p ≤ .05 and over 50%. *Against the whales:* lemurs have more joint departures behind each record than whales, so the same strength prints a higher share here. We therefore dealt made-up orders to these females with the strength of the whales (spread 1.1, error 0.32, read off [T-2531's own made-up table](../dive-lead/corrected-simulation.txt)). In 95% of tables they print 51 to 81%.

| Verdict | Share of the two-female test |
| --- | --- |
| **STRONGER than the whales** | above 81% |
| **WEAKER** | below 51% |
| **NOT TOLD APART** | between |

**Part 2,** the table of T-2544:

| Verdict | When |
| --- | --- |
| **HELPS** | p ≤ .025, whole range above zero, gain 5% or more |
| **HELPS, BUT LITTLE** | p ≤ .025, whole range above zero, gain below 5% |
| **TOO SMALL TO MATTER** | not the two above, whole range below 5% |
| **UNDECIDED** | anything else |

**What we expect, and what would prove us wrong.** Part 1: 60 to 70% for two females, NOT TOLD APART. Part 2: a gain of 1 to 5%, HELPS, BUT LITTLE, since friends are known to leave close together. A gain of zero or less would say that the last leaver's name is worth nothing once each animal's eagerness is known.

**Do not read the per cents of part 2 as a scale for whales.** T-2544 forecast *whether* a whale moves within ten minutes, this one *who* goes next. Same score, another question.

## Rivals

| Explanation | Record names the first of two | Name of the last leaver helps | What else |
| --- | --- | --- | --- |
| Each animal has its own eagerness, nobody follows anybody | yes | **no** | |
| The next one follows this animal | either | **yes** | more than being told the one *before* the last |
| Eagerness changes down the row, or from day to day | either | no | |
| **Friends sit side by side, and the near one goes next** | either | **yes, if friends are nearly always side by side** | alike in both directions, and gone where distance is known |
| Age and sex: females early, males late | yes in mixed pairs | no | not between two females |

**The distance can hardly be tested, and we say so now.** The table notes how far the *next* animal stood from the last leaver, but never how far the *others* stood. Only the distance to the first animal is noted for several at once. It is complete for all followers in 31 departures, so for 31 first steps. For other departures it is noted for 71 of 163 first followers but only 164 of 767 later ones. "Distance noted" would itself give the answer away, so we do not fill gaps. **A yes in part 2 therefore means: the name tells, whether by friendship, by habit or by place.**

## Counts

| | Count |
| --- | ---: |
| Departures used | 163 of 167 (A 48, B 37, F 35, J 43), in 33 blocks |
| Joint departures of two adult females, 1 to 300 s | **305** in 132 departures, 11 pairs, 11 females |
| The same, 3 to 300 s | 302 |
| All adults / everybody, 1 to 300 s | 1,322 / 3,170 |
| **Steps scored in part 2** | **754** of 930 (A 231, B 137, F 113, J 273) |
| Not scored | 97 with one animal left, 79 with two at once |
| Animals still there at a scored step, mean | A 4.8, B 3.6, F 3.7, J 6.4 |

So the claim of part 2 covers 81% of all steps.

**What we have seen.** The paper's results. The counts above. Seconds, places and gaps in the order, with names masked. **One slip:** a trial run on made-up names kept the real distances in their real places, so we saw one true number of the distance row: the nearest animal was first to follow in 12.3 of 31 cases, 6.9 by chance. The paper says the same in other words, and that row has no vote. Nobody has seen who goes first in any pair, or who follows whom.

## Would the rules notice?

Made-up orders on the real departures ([output](simulation.txt)). *Spread* is a standard deviation in log odds.

**Part 2,** 200 rounds a world, 400 without a link. "Yes" is HELPS or HELPS, BUT LITTLE.

| Made-up world | Mean gain | Yes |
| --- | ---: | ---: |
| No link, eagerness of spread 0.5, 1 or 2 | −1.0% | **0 to 0.2%** |
| No link, eagerness changes down the row | −1.0% | 0.5% |
| No link, a new mood each departure, or a mood over neighbouring ones | −1.0% | 0 to 0.2% |
| **Link:** the last leaver draws some more than others, spread 0.5 | +1.6% | **66%** (all LITTLE) |
| **Link,** spread 1 | +7.6% | **100%** (97% HELPS) |
| Link, alike in both directions, spread 1 | +7.0% | 100% |
| Link, draws its friends | +4.8% | 100% |
| Planted artefact: friends share a mood, nobody follows (two strengths) | −1.1, −0.9% | 0.5, 0% |
| Planted artefact: only nearness counts, friends sit nearer (two strengths) | −0.4, +0.5% | 1.5, **19%** |
| **Planted artefact: only nearness counts, friends nearly always side by side** | +2.2% | **84%** |

- Without a link the told forecast is a little worse (−1%), as it learns numbers that mean nothing. So the rule is strict: a false yes comes in under 1%, and a weak link (spread 0.5) is missed in a third of trials. TOO SMALL TO MATTER does not mean that there is no link.
- **Friends that always sit together pass as a link.** That rival stays open after a yes.

**Part 1,** 200 rounds a world, two adult females.

| Made-up spread | Share printed, mean (95%) | Lasting order shown | STRONGER | WEAKER |
| --- | ---: | ---: | ---: | ---: |
| 0, no order | 50% (40 to 57) | **1%** | 0% | 53% |
| 0, but a strong mood over neighbouring departures | 55% (39 to 66) | **13%** | 0% | 27% |
| 0.5 | 58% (48 to 68) | 28% | 0% | 11% |
| **1, about as the whales** | 65% (55 to 75) | 79% | 0% | 1% |
| 2 | 76% (62 to 87) | 98% | 24% | 1% |
| 3 | 82% (68 to 92) | 100% | 61% | 0% |
| 4 | 86% (72 to 95) | 100% | **84%** | 0% |

**The comparison with whales is blunt.** Eleven females are few. Only an order far stronger than the whales' (spread 4, right in 86% of cases) would be called STRONGER in 8 of 10 trials. We expect NOT TOLD APART and will not call it "the same".

## Planned rows, all reported, no vote

**Part 1.** All adults, everybody. Two males, a female and a male. The female before the male. Each group alone and left out. Without each female in turn. Gaps of 1 to 9 s, 10 s and more, up to 60 s. Each female's count. Same order in departures 1, 2 to 5, and 6 or more numbers apart: if neighbours agree more, a mood of the day is at work.

**Part 2.** Each group alone and left out. Without each animal in turn. Next one within 19 s (the median) and later. First follower and later ones. Without gaps of 0 s. A second way of fitting. Pairs alike in both directions. Only friendship (the paper's index). Only age and sex of the two. Names and friendship. **Told the one before the last instead of the last.** **Mirror in time: told the one that left *after* the next one,** with that one taken out of the choice for both. Animals that merely sit together should gain as much backwards. Distance in the 31 first steps.

## What it cannot show

- **Not why.** Following, friendship, sitting together or a shared wish all give the same names in a row.
- It is about these 31 animals. Blocks as units say what more departures of the same groups would give, not what other lemurs do.
- Only departures that somebody joined. No calls are noted, though lemurs grunt before they leave.
- Land animals in one patch of forest, in sight of each other. Nothing here is evidence about sperm whales. It is a yardstick for our rules.

## Replay

Python with numpy. TABLES is the folder `analyses` of the unpacked supplement.

    python3 -I experiments/lemur-next/lemur_next.py TABLES --counts
    python3 -I experiments/lemur-next/lemur_next.py TABLES --simulate 200
    python3 -I experiments/lemur-next/lemur_next.py --whales PHOTOS.xlsx
    python3 -I experiments/lemur-next/lemur_next.py TABLES --score

## Added after the review, 25 December 2026

Nothing above was changed. The review of the finished study found two gaps in this plan.

- **Rule 5 has no guard.** Rule 12 keeps the two departures on either side of a block out of training. Rule 5 does not keep them out of an animal's record. With them out, the test reads 58.5% of 305 (50.0 to 67.0) instead of 61.3%. The verdict stays *not shown* ([part 8 of the checks](after.txt), [reviewer's count](review_check.txt)).
- **"What is known" missed the closest study.** Armand Jacobs, Cédric Sueur, Jean Louis Deneubourg and Odile Petit (2011), [brown lemurs](https://doi.org/10.1007/s10764-011-9497-8), found that a model in which animals join their friends explains the order of departure in one group. Lennart W. Pyritz, Peter M. Kappeler and Claudia Fichtel (2011) described [how red-fronted lemurs set off](https://doi.org/10.1007/s10764-011-9549-0) in the same forest.
