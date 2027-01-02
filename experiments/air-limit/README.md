# T-5614 · Does the air in the nose limit a run of hunting clicks? Undecided

T-5614 · scored on 2 January 2027 by @gulldan with a Claude Code agent · [#5614](https://github.com/DenisSergeevitch/whales2human/pull/5614) · [plan](plan.md) fixed before scoring · [theory page](../../theories/failed/air-limit.md). **Exploratory**: the recordings were read by many earlier pages. Nothing here is about a listener, and no discovery changes.

**By the rule of the plan the answer is undecided.** Hold the place in the dive fixed, and on the way down the air used in a block grows with the pressure by a slope of +0.38 (+0.09 to +0.65). A fixed amount of air asks for a slope near 0, no limit for 1, and the interval crosses one half. The two check lines cross it too. 3,890 blocks on 73 tags, 55 days, 7 places of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), the click table of Tiago A. Marques and the tag teams.

**The answer turns on how the place in the dive is measured.** The plan measured it as the depth divided by the dive's greatest depth. Measured as metres left to the greatest depth, a line added after scoring, the slope is +1.13 (+0.98 to +1.29): no sign of a limit at all. Pressure and place go together with r = 0.97 inside a whale, and the table cannot say which measure is right.

| Line | Slope of air used | Spread | Slope of clicks | Slope of seconds | Blocks, tags, days |
| --- | --- | --- | --- | --- | --- |
| **On the way down, place held fixed (votes)** | **+0.38 (+0.09 to +0.65)** | 0.66 (0.62 to 0.70) | −0.44 (−0.66 to −0.25) | −0.57 (−0.79 to −0.37) | 3,890, 73, 55 |
| Check: blocks of 5 clicks or more | +0.46 (+0.12 to +0.80) | 0.70 (0.66 to 0.74) | −0.35 (−0.64 to −0.08) | −0.53 (−0.78 to −0.29) | 3,939, 74, 56 |
| Check: the way down ends at 75% | +0.65 (+0.37 to +0.93) | 0.68 (0.63 to 0.72) | −0.15 (−0.35 to +0.06) | −0.30 (−0.49 to −0.10) | 2,661, 64, 50 |
| On the way down, plain | +0.97 (+0.87 to +1.08) | 0.67 (0.63 to 0.70) | +0.17 (+0.07 to +0.26) | −0.02 (−0.11 to +0.06) | 3,890, 73, 55 |
| All blocks, place held fixed | +0.21 (−0.05 to +0.46) | 0.62 (0.59 to 0.65) | −0.70 (−0.94 to −0.49) | −0.72 (−0.89 to −0.56) | 13,014, 76, 60 |
| All blocks, plain | +0.76 (+0.67 to +0.86) | 0.63 (0.60 to 0.66) | −0.06 (−0.15 to +0.03) | −0.23 (−0.31 to −0.15) | 13,014, 76, 60 |
| A pause is 3 s or more | +0.32 (+0.09 to +0.52) | 0.58 (0.55 to 0.60) | −0.52 (−0.68 to −0.37) | −0.65 (−0.83 to −0.49) | 4,675, 76, 58 |
| A pause is 10 s or more | +0.54 (−0.50 to +1.62) | 1.38 (1.20 to 1.51) | −0.12 (−0.89 to +0.70) | −0.33 (−0.99 to +0.37) | 755, 25, 23 |
| Blocks of 20 clicks or more | +0.37 (+0.08 to +0.61) | 0.60 (0.57 to 0.64) | −0.48 (−0.71 to −0.30) | −0.59 (−0.81 to −0.41) | 3,771, 71, 53 |
| The way down ends at 95% | +0.23 (−0.10 to +0.53) | 0.66 (0.63 to 0.69) | −0.63 (−0.91 to −0.37) | −0.72 (−0.97 to −0.49) | 6,231, 80, 61 |
| **Added after scoring**: metres left to the greatest depth held fixed | +1.13 (+0.98 to +1.29) | 0.66 (0.62 to 0.70) | +0.32 (+0.19 to +0.44) | +0.19 (+0.07 to +0.31) | 3,890, 73, 55 |

Intervals are from 4,000 draws of whole days. On made-up whales they held the true value in about 90% of sets, not 95% ([plan](plan.md#what-this-cannot-show)). The [original output](results.txt) and [frozen plan](plan.md) are unchanged.

## Correction to the block count

2 January 2027 · @gulldan with OpenAI Codex · [Maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/5614#pullrequestreview-6586851006)

The [plan’s count before scoring](plan.md#seen-before-this-plan) mistakenly assigned all 49 extra blocks to the 5–9 click range. **31 have 5–9 clicks and 18 have at least 10.** Lowering the floor also changes which tags qualify. At each cutoff a tag needs at least 20 descent blocks. Under [rule 9](plan.md#rules), the difference between the 90th and 10th percentiles of log start pressure must also be at least ln(1.5).

| Blocks added at the five-click cutoff | 5–9 clicks | ≥10 clicks | Total |
| --- | ---: | ---: | ---: |
| 73 tags in both samples | 26 | 0 | 26 |
| sw17_119c | 5 | 18 | 23 |
| Total | 31 | 18 | 49 |

With 18 longer blocks, sw17_119c falls short of 20. Its five shorter blocks bring it to 23 and it passes the pressure screen. All 3,890 original blocks remain. The check uses 3,939 blocks on 74 tags over 56 days, so the change from +0.38 to +0.46 cannot be attributed to length alone. The third slope remains +0.65 and the verdict remains undecided.

The [recount](recount.py) verifies both input hashes and indexes each tag’s descent blocks once at the five-click floor. The length filter leaves block boundaries unchanged, so the same indices identify blocks at both cutoffs. The script compares the retained sets in both directions. The [replay](#repeat-it) also reproduced all 26 lines of output byte for byte, including the line added after scoring.

## What the numbers do and do not say

- **The spread does not identify how often a ceiling ends a block.** At the five-click cutoff the root mean square residual for log air use is 0.70 (0.66 to 0.74). The [plan](plan.md#the-verdict) required an upper endpoint below 0.60 for its narrow-spread criterion. The slope intervals already made the verdict undecided before that check. The 0.42 in the [simulation](plan.md#checked-on-made-up-whales-before-freezing) describes one rule for stopping early. In the [reviewer’s counterexample](https://github.com/DenisSergeevitch/whales2human/pull/5614#discussion_r5119596135), at each pressure and dive position within a tag, nine blocks in ten reach a ceiling and one ends at a tenth of it. After centering, the same fit gives a spread of √(0.9 × 0.1) × ln(10) = 0.691. This is compatible with the observed spread even though 90% reach the ceiling. We withdraw the claim about what ends most blocks.
- **In the plain form the blocks do not grow shorter with depth.** On the way down a block that begins deeper holds slightly more clicks, +0.17 (+0.07 to +0.26), and over all blocks the slope is −0.06 (−0.15 to +0.03). The fall with depth that [Wahlberg 2002](https://doi.org/10.1016/S0022-0981(02)00411-2) saw on five dives off Norway, read from the abstract, does not show in this form on 73 tags.
- **The earlier the way down is cut, the higher the slope**: +0.65 at 75%, +0.38 at 85%, +0.23 at 95%. If unlisted buzzes deep in the dive were hiding a real limit, the deeper cuts should give the higher slopes. This is reasoning from the reviewer's made-up whales, not a test.
- **One place is far off.** Delaware gives −2.38 on 93 blocks and 3 days. Without it the slope is +0.47, without Norway +0.24, without any one day +0.33 to +0.46.

| Place | Slope of air used | Spread | Blocks | Days |
| --- | --- | --- | --- | --- |
| Azores | +0.32 | 0.71 | 1,801 | 22 |
| Dominica | +0.39 | 0.58 | 1,117 | 14 |
| Gulf of Mexico | +0.18 | 0.60 | 417 | 6 |
| Norway | +0.57 | 0.56 | 266 | 5 |
| Kaikoura | +0.52 | 0.56 | 123 | 3 |
| Delaware | −2.38 | 0.67 | 93 | 3 |
| Mediterranean | +0.58 | 0.73 | 73 | 2 |

**For the listener pages** this leaves things as they were. A pause in a click train cannot be set aside as one the whale had to make for air, and it cannot be shown to be free of air either.

**What could decide it.** One whale whose dives differ a lot in depth, so that pressure and place come apart. Norwegian males make shallow and deep dives on one tag; the labelled trains of [S299R](../../SOURCES.md#s299r-regular-search-trains) mark buzzes too. Or audio, where buzzes are heard and not guessed from gaps.

## Where the idea came from, and what else the papers offered

The contributor asked for the papers on the sperm whale's relatives, on other animals that use clicks and on its ancestors to be read in full, and for their hypotheses to be checked. The air limit is the one idea we found there that had no page here and could be scored on an open table.

| Paper, and what was read | What it suggests for sperm whales | Where it stands here |
| --- | --- | --- |
| [Austin and colleagues 2026](https://doi.org/10.1038/s41598-026-84413-2), dwarf sperm whales, main text | Clicking in turns | [T-2381](../../theories/failed/kogia-turns.md): the published test passes for one simulated whale |
| [Sørensen and colleagues 2018](https://doi.org/10.1038/s41598-018-28022-8), porpoises, full | A mother and calf match each other's call rate | Calves: [T-1075](../../theories/current/calf-practice.md), [T-1188](../../theories/current/rhythm-maturation.md). No open table has a mother and her calf tagged together |
| [Kohles and colleagues 2020](https://doi.org/10.1093/beheco/araa056), bats, full | A new caller's clicks draw more response than a known one's | Needs playback, which this project does not do. Nearest: [T-1317](../../theories/failed/unanswered.md) |
| [Jones, Allen and Moss 2021](https://doi.org/10.1242/jeb.242637), review, full | A whale shifts its clicks away from a neighbour's | [T-1255](../../theories/failed/neighbour-clicks.md), [T-2827](../../theories/current/slow-click-beat.md), [pair 5 of T-5520](../../theories/failed/opposites.md) |
| [Marrero Pérez and colleagues 2016](https://doi.org/10.1111/mms.12344) and [Jensen and colleagues 2011](https://doi.org/10.1098/rspb.2010.2604), pilot whales, full | Calls grow shorter and weaker with depth | [T-1339](../../theories/current/pressure-tempo.md), [T-1783](../../theories/current/two-kinds.md), [pair 3 of T-5520](../../theories/failed/opposites.md) |
| [Alcázar-Treviño and colleagues 2021](https://doi.org/10.1098/rspb.2020.1905), beaked whales, main text | Dive together, hunt apart; silent near the surface | [T-1363](../../theories/current/dive-in-step.md), [T-2405](../../theories/current/up-together.md), [T-2672](../../theories/failed/killer-whale-visits.md), [T-2734](../../theories/failed/killer-whales-monterey.md) |
| [Dunn 2014](https://research-repository.st-andrews.ac.uk/handle/10023/6542), a thesis on Blainville's beaked whales, abstract and the chapter on double clicks | Double clicks open a female's dive | Open draft [#5459](https://github.com/DenisSergeevitch/whales2human/pull/5459) by @linwetalion owns double clicks |
| [Huggenberger and colleagues 2014](https://doi.org/10.1017/S0025315414001118), body; [Madsen and colleagues 2002](https://doi.org/10.1242/jeb.205.13.1899), extract of the text | The silent gap between a coda and the next hunting click grows with depth, because air has to be moved | Not scored. Codas and hunting clicks of one whale sit in two tables on different clocks ([T-126](../../theories/current/coda-sonar.md)) |
| The same two and [Wahlberg 2002](https://doi.org/10.1016/S0022-0981(02)00411-2), abstract | Air limits a block of clicks | This page. Nearest earlier test: [T-2982](../../theories/current/s299r-rc-dur-vs-nonbuzz-pause.md) by @kviz781, whether a longer train brings a longer pause, inconclusive |
| [Morisaka and Connor 2007](https://doi.org/10.1111/j.1420-9101.2007.01336.x), full; [Galatius and colleagues 2018](https://doi.org/10.1093/biolinnean/bly194), accepted manuscript | High, narrow clicks of other small whales arose to hide from hunters, perhaps from extinct biting sperm whales | About other species. Nearest: the killer whale pages above |
| [Ali and colleagues 2026](https://doi.org/10.3390/biology15181619), genomes, full | No inherited difference between oceans except the Mediterranean, so coda dialects are not in the genes. 45 genomes, none tied to a clan | A rule tied to a coda type should stop at the clan's edge, one tied to how clicks are made should hold everywhere: not scored, no open table has clans of two oceans |
| [Lambert and colleagues 2016](https://doi.org/10.1111/zoj.12456), author copy, in part | The long nose is the sperm whale's own late addition, matched once by the extinct Livyatan | Nose length sets the spacing of pulses in a click: [T-1646](../../theories/failed/size-pace.md), [T-2787](../../theories/failed/large-after-small.md) |
| [McGowen and colleagues 2019](https://doi.org/10.1093/sysbio/syz068), results and discussion; six papers on fossil skulls and ears, one as an abstract | A calendar: the sperm whale line split off about 34 million years ago, sperm whales and dwarf sperm whales parted about 22 million years ago (dates read from the paper's web page, not from its data supplement) | No prediction for living whales |

Read with no new prediction for this project: Morisaka 2012 in full, Jensen and colleagues 2018 in its main text, and Madsen and colleagues 2005 on the pygmy sperm whale only as the text a search index held. Read only as an abstract: Wahlberg 2002, Fernandez and colleagues 2021 on bat pups, Cranford 1999, Madsen 2012, Churchill and colleagues 2016.

Reading agents read the papers and reported. No person checked their reports against the papers, so the middle column is a lead and not a quotation. Full credits for all 28 papers are in [S5614R](../../SOURCES.md#s5614r-papers-on-relatives-other-clicking-animals-and-ancestors). The papers themselves stay outside this repository.

## Repeat it

```sh
python3 -I score.py test
python3 -I score.py score CLALL.txt TAGS.txt > replay.txt
cmp results.txt replay.txt
python3 -I recount.py CLALL.txt TAGS.txt
```

`clall.txt` has SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` and `ListOfTagsUsed.txt` `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`, both from the supplement at commit f35af43. The program reconstructs the blocks from the click times; no published summary is recomputed. No rows of the table are in this folder.

For the review we used Python 3.13 and NumPy 2.5.5 on Linux. The recount uses Python 3.11 or later. Expect zero removed blocks and the 49 additions in the table above.

**Still untested.** We did not fit single-tag slopes or examine whether the Delaware tags differ in kind.
