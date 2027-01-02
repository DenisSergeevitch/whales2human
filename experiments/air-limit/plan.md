# Plan: does the air in the nose limit a run of hunting clicks?

Written on 2 January 2027, before the measure was computed on any recording. [Changed the same day](#changed-after-a-review-before-scoring) after a review on made-up whales, still before any scoring. Owner @gulldan, with a Claude Code agent (it chose the question, wrote the rules and the program). **Exploratory**: every recording here has been read by many earlier pages.

**Why.** A sperm whale makes a click by pushing air past a pair of lips in its nose ([Huggenberger, André and Oelschläger 2014](https://doi.org/10.1017/S0025315414001118)). Air shrinks as the pressure grows. [Wahlberg 2002](https://doi.org/10.1016/S0022-0981(02)00411-2) followed males off northern Norway with a hydrophone array, one complete dive and four incomplete ones. Clicks came in blocks of 29 to 249, separated by pauses of 6 to 117 s, and the blocks grew shorter with depth "in a manner predictable from a pneumatic sound generator". [Madsen and colleagues 2002](https://doi.org/10.1242/jeb.205.13.1899) tagged four whales off Papua New Guinea and analysed mainly the fourth. On its one dive the click trains were broken by silences of 5 to 30 s, the loudness and pitch of the clicks did not change with depth, and the authors conclude that the whale moves the air back after each click or group of clicks, or uses very little air per click. In what we read we found no count of whether the pause comes after the same amount of air at every depth, on many whales and in several seas.

**What we read.** Wahlberg 2002: the abstract only, no open copy was found. Madsen 2002: the text of the copy kept by the Ocean Alliance, through an automatic extract, figures not seen. Huggenberger 2014: the body of the open copy.

**What is on record here.** On labelled trains of Norwegian males, trains were shorter at depth ([T-3632](../../theories/current/s299r-reliable-rc-dur-vs-depth.md)) and held fewer clicks ([T-4076](../../theories/failed/s299r-rc-click-count-vs-depth.md), rank correlation −0.32, 15 whales). The pause after a train did not grow with depth ([T-4074](../../theories/failed/s299r-rc-pause-vs-depth.md)). In the click table used below, gaps of 5 to 20 s lay a little deeper than the dive's other clicks ([T-3619](../../theories/failed/s429c-buzz-gap-depth-vs-search-depth.md)). None of these pages tests the law of the air, and none separates pressure from how near the whale is to its hunting depth.

**No listener.** This is about how the sound is made. Its use for the project's question is as a control: several pages read a pause as a whale falling silent for another whale ([T-2256](../../theories/failed/coda-hush.md), [T-2415](../../theories/failed/coda-echolocation-pause.md)), and a pause the whale has to make for air would be the wrong thing to read that way. Whatever comes out is not a discovery about the calls and moves no check of the progress bar.

## Two readings and the strongest rival

- **Air limit.** Each click passes the same small volume of air at the pressure around the whale, and the nose holds the same amount of air after every refill. Then the clicks in a block are in inverse proportion to the pressure. Add up the pressure at every click of a block and call the sum the **air used**: it is the same at every depth. On a log scale the air used does not change with the pressure at the block's first click, slope 0. If some blocks stop early for other reasons the slope is a little above 0 (made-up whales below: +0.1 to +0.2).
- **No limit.** The length of a block does not depend on the pressure. The air used then grows in proportion to the pressure, slope 1.
- **The rival.** The whale pauses more often the nearer it is to its hunting depth, to listen or because prey is there. On the way down depth, pressure, time and nearness all grow together, so a plain slope cannot tell this from air: a made-up whale of this kind gives a plain slope of −0.40. We therefore hold the **place in the dive** fixed: the depth of the block's first click divided by the greatest depth of that dive. The dives of one whale reach different depths, and only that difference separates pressure from place.

The prediction under test is the air limit: the slope lies between 0 and one half, blocks are shorter in seconds at greater pressure, and they pile up at one amount. It fails if the interval lies wholly above one half or wholly below 0.

## Inputs

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), the click times of tagged sperm whales gathered by Tiago A. Marques and the tag teams, supplement at commit f35af43. `clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`: click time in seconds, tag, depth in metres. `ListOfTagsUsed.txt`, SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`: 118 tags with place and year. Which clicks belong to the tag's wearer is taken from the table as its authors decided it. No licence was identified, so only counts and fitted numbers enter this folder, no rows.

## Rules

1. **Clicks.** Rows of a tag in the tag list with a depth. Sort by time and drop a click that is not later than the one before. The copied list sw19_243a ([runs](../opposites/runs.md)) is not in the tag list.
2. **Place and day.** Place is the `location` of the tag. Day is place, year and the tag's name without its final lowercase letters. Two tags of one day are drawn together.
3. **Dive**, as in [T-2463](../ascent-descent-click-pace/plan.md): clicks with no gap of 480 s or more between them, at least 100 clicks, greatest click depth at least 250 m.
4. **Pressure** in atmospheres is 1 + depth / 10. A depth shallower than 1 m counts as 1 m.
5. **Block.** Successive clicks with every gap from 0.2 s to below 5 s. A shorter gap is a buzz, a longer one a pause. Madsen's silences began at 5 s and Wahlberg's pauses at 6 s.
6. **A block counts** if it has at least 10 clicks, the gap before its first click is 5 s or more and the gap after its last click is 5 s or more. The first block of a dive counts as following a pause, unless the dive opens the record. The block that holds the dive's last click does not count. A block with a buzz on either side does not count.
7. **On the way down**: the block's first click comes before the dive's first click at 85% or more of the dive's greatest click depth.
8. **Per block**, all as natural logs: pressure at the first click, place in the dive, air used, number of clicks, seconds from the first click to the last.
9. **A tag qualifies for a line** with at least 20 blocks on that line whose start pressures differ by a factor of 1.5 or more between the 10th and the 90th percentile of the log pressure.
10. **The fit.** Within each tag take the tag's own mean away from the four quantities. Then one least-squares fit over the blocks of all tags: air used on pressure and place (lines "place held fixed") or on pressure alone (plain lines). The number is the slope on pressure. The same fit for the number of clicks and for the seconds. The **spread** is the root mean square of what the fit leaves, of the air used or of the clicks.
11. **Uncertainty.** 4,000 draws of whole days with replacement, one generator with seed 1 through the lines in the order printed. The 95% interval is the 2.5th to 97.5th percentile.

## The verdict

One line votes: **on the way down, place in the dive held fixed**. Two check lines must fall on the same side as it: the same line with blocks of 5 clicks or more, and the same line with the way down ending at 75%. Each of the three needs 15 days from 4 places.

- **Not one amount of air**: all three intervals of the slope lie wholly above 0.5. The air used in a block grows with the pressure. This covers no limit at all and also a nose that refills to a fixed volume.
- **Less air at depth**: all three lie wholly below 0. Neither reading.
- **The same air at every pressure**: all three lie wholly below 0.5 and none wholly below 0. Then one of three endings:
  - **but blocks are no shorter in seconds**, if the interval of the seconds' slope on the voting line reaches 0. A habit kept in seconds is not excluded.
  - **and blocks pile up at one amount, as an air limit predicts**, if the upper end of the spread's interval on the 5-click line is below 0.6.
  - **but blocks end at any amount** otherwise. A limit is not told from pauses that come sooner with pressure, with time into the dive or with the kind of dive.
- **Undecided**: anything else.

Printed without a vote: the plain way down, which is the form of Wahlberg's observation; all blocks, place held fixed and plain; the voting line with a pause of 3 s or 10 s, with blocks of at least 20 clicks, and with the way down ending at 95%; for the voting line each place alone, all places but one, and the lowest and highest slope when any one day is left out. No line is printed for a single tag.

Nothing is fitted in advance, so there is no split into training and test days.

## Checked on made-up whales before freezing

[`score.py test`](score.py) makes seven kinds of whale, 55 of each with ten dives, one whale a day, and scores them with the rules above. That is as many days as qualify in the table, and pressure and place go together as closely (r about 0.97). The last column is `score.py test 12`, twelve sets of whales.

| Made-up whale | Slope of air used | Spread, 5 clicks or more | Slope of seconds | Verdict | In 12 sets |
| --- | --- | --- | --- | --- | --- |
| Air: a block ends at a fixed amount of air, which differs by up to 30% between dives; one block in a few stops early | +0.29 (+0.11 to +0.47) | 0.42 | −0.65 (−0.82 to −0.48) | same air, piles up, as an air limit predicts | 12 the same |
| Volume: the nose refills to a fixed volume, so a block holds a fixed number of clicks | +0.98 (+0.82 to +1.16) | 0.37 | +0.03 | not one amount of air | 12 the same |
| Free: pauses at a whim that depends on nothing | +0.90 (+0.59 to +1.20) | 1.04 | −0.01 | undecided, a check line crosses 0.5 | 6 not one amount, 6 undecided |
| Near: pauses more often near its hunting depth, whatever the pressure | +1.03 (+0.69 to +1.37) | 0.94 | +0.05 | not one amount of air; the plain slope is −0.39 and would be fooled | 10 not one amount, 2 undecided |
| Prey: pauses come faster in exact proportion to the pressure | +0.33 (−0.01 to +0.66) | 0.93 | −0.61 | undecided | 8 undecided, 4 same air at any amount |
| Squared: pauses come faster as the square of the pressure, most blocks short | −0.16 (−0.36 to +0.03) | 0.70 | −1.11 | undecided | 9 undecided, 2 same air at any amount, 1 less air |
| Clock: a block lasts a regular time in seconds, clicks slow with the distance to the hunting depth | +0.42 (+0.28 to +0.55) | 0.40 | +0.04 (−0.07 to +0.14) | undecided | 7 undecided, 5 same air but no shorter in seconds |

**No wrong verdict in 84 scored sets, but the measure is weak.** The interval is about 0.3 wide on each side, so a free whale is undecided half the time and a true slope between about 0.2 and 0.8 mostly is.

## Changed after a review, before scoring

A reviewer agent read the [first revision of this plan](https://github.com/gulldan/whales2human/blob/47360368cd/experiments/air-limit/plan.md) and the program on 2 January 2027 and scored made-up whales of its own. No recording had been scored. What it found and what changed:

- **A habit kept in seconds read as an air limit.** The clock whale above got the old verdict "air limit" in 13 of 32 sets. Now the seconds must also grow shorter with pressure.
- **The floor of 10 clicks made the pile-up.** For a whale like the squared one the spread fell from 0.89 to 0.58 as the floor rose from 2 to 10 clicks, and the old verdict was "air limit" in 6 of 6 sets. Now the spread comes from the 5-click line.
- **The names said too much.** A refill that shrinks through the dive gave −0.60 and was called "one amount of air": a slope wholly below 0 is now its own outcome. A nose that refills to a fixed volume gave slope 1 and was called "no air limit": the outcome is now "not one amount of air".
- **A real limit with unlisted buzzes from half depth** gave the old "no air limit" in 1 of 5 sets. Now the 75% line has to agree.
- **Two versions before that** failed the check on the author's own made-up whales. The first asked the interval to include 0: the air whale with a few early stops gave +0.11 (+0.07 to +0.16) and fell outside. The second voted on the plain way down, which the near whale fools.

The reviewer's own whales ran from scratch programs that are not in this folder. Its counts are given as it reported them, and the three whales it added are now in `score.py test`.

## Seen before this plan

[`score.py count`](score.py) printed who qualifies and nothing else: 118 tags read, 89 days, 7 places, 3,860,585 clicks. On the way down 3,890 blocks on 73 tags and 55 days: Azores 22, Dominica 14, Gulf of Mexico 6, Norway 5, Delaware 3, Kaikoura 3, Mediterranean 2. Pressure and place go together with r = 0.972. With blocks of 5 clicks or more: 3,939 blocks, 74 tags, 56 days, so only 49 blocks have 5 to 9 clicks. With the way down ending at 75%: 2,661 blocks, 64 tags, 50 days. All blocks: 13,014 on 76 tags and 60 days, r = 0.950.

The direction of the plain slope is already known for Norwegian males from T-3632 and T-4076, and the Norwegian tags here may be the same animals. The line without Norway is therefore printed. No slope, spread or block length from this table was seen.

## What this cannot show

- It is a correlation. A habit whose rate follows the absolute pressure exactly cannot be told from a limit, except by whether blocks pile up at one amount.
- The air per click is taken as the same at every depth and loudness.
- Only a limit of a fixed amount of air is tested. A nose that refills to a fixed volume at depth looks like no limit here; a small spread of the clicks would hint at it.
- Some lists may leave out buzz clicks, so a gap of 5 to 30 s may be an unlisted buzz and not a silence ([T-3619](../../theories/failed/s429c-buzz-gap-depth-vs-search-depth.md)). With a real limit this pushes the slope up. Buzzes are rare high in a dive, which is why the vote is on the way down and the 75% line must agree.
- Blocks next to a listed buzz are dropped. For a made-up whale without a limit whose buzzes grow with pressure this pulled the slope from +0.90 to +0.60.
- Place in the dive is a ratio of depths and the dive's greatest depth is the deepest listed click. A dive cut by the end of the record or by a hole of 480 s in the list gets too small a depth.
- The dives of one whale differ little in depth, hence the wide interval. On made-up whales the 95% interval held the long-run value in 87% to 96% of sets, so read it as about 90%. Days of one season at one place are drawn as if independent.
- 73 of 118 tags qualify, the ones with many blocks on the way down.
- The recordings are reused. A clear result is a lead to repeat on new tags.

## Commands

```sh
python3 -I score.py test
python3 -I score.py test 12
python3 -I score.py count CLALL.txt TAGS.txt
python3 -I score.py score CLALL.txt TAGS.txt
```

Python 3 with NumPy. The test takes about twenty seconds, twelve sets four minutes, the score under a minute.
