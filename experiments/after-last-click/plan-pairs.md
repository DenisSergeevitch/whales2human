# Plan: when one whale is silent, does a second one click?

*Written on 28 December 2026 before it was counted, by an agent (Claude Code). What was known before is said below. Goes with [the page](../../theories/current/after-last-click.md).*

**Why.** The page says how often a sperm whale with a tag has not clicked for half an hour. Its weakest line is "It is one whale. Others in its group may click". For 16 encounters two to four whales wore tags at the same time. We can ask how many of the quiet half hours of one whale the clicks of a second one remove.

**Who else needs it.** Counts of sperm whales on recorders turn five-minute windows with clicks into densities ([Solsona-Berga and others 2024](https://doi.org/10.3354/meps14693)). They need the share of windows in which at least one whale of a group clicks. For *s* whales it comes from a formula, *P · (s − (s − 1) · o)*. *P* = .58 is the share of time in which one whale clicks. The overlap *o* = .77 comes from three whales of one day in the Gulf of Mexico, 11 September 2002. For a class of whales taken as twos the result is .71 ([Posdaljian 2023, page 114](https://www.cetus.ucsd.edu/docs/dissertations/PosdaljianPhD2023.pdf#page=137)).

## Data

- Click times of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Some dives have next to no listed click. A moment does not count if more than five minutes since the last click of either whale lie in dive cycles with less than a tenth of the clicks that are usual for that tag, as in [plan-rules.md](plan-rules.md)
- Clocks from the table of @venglov in [T-2528](../head-start/plan.md#dates-and-clocks), good to about a minute. The clock of `sw15_078c` jumps by 9 to 17 s in the middle ([T-429](../../theories/failed/next-click.md)), so the clock of the four tags of that day is uncertain by as much. They are among those that do not decide. Of the Gulf only what lies after 15:20 local time counts for pairs, an hour after the airguns
- **Moments:** every 10 s, from an hour after the later first click to the earlier last click of the two. So this is about moments inside both lists of clicks, not about all the time the whales were there. 77 hours in 15 encounters ([hours of each](pairs-cover.txt)). The sixteenth, 16 July 2003, has none
- **Blocks:** encounters that share a whale or lie on days that follow each other are one: 29 April 2014 with 19 March, 31 March and 1 April 2015, and 24 April 2014 with 10 April 2015 ([who wore the tags](../id-sourceledger-sessions.csv)). Eleven blocks

## What is counted

At the same moments, for watches of *w* = 5, 10, 20, 30, 45 and 60 minutes:

- *one:* the share of moments at which a whale has not clicked for *w* minutes, mean of the two
- *neither:* the share at which none of the two has
- *independent:* what *neither* would be if the timing of the two had nothing to do with each other, the product of their shares

Where more than two wore a tag every pair counts, and all pairs of the encounter together weigh as one. Hours of all encounters are added up. The brackets show where 95% of 100,000 draws of whole blocks lie. With so few blocks that is no guaranteed 95%.

## Rule

**The watch of 30 minutes, in the ten encounters for which we had not counted joint silence,** nine blocks. *D* = *neither* less half of *one*, in points of all moments.

- *The second list removes more than half of the quiet watches of the first:* the upper end of *D* is below 0
- *It removes less than half:* the lower end of *D* is above 0
- *Cannot tell:* everything else. Also if five blocks or fewer hold a silence of 30 minutes, or if *D* changes its sign when any one block is left out

**Our guess:** less than half, because of the five encounters we know. All 15 encounters are shown beside it without a verdict. "Less than half" does not mean that the whales rest together: two whales that are quiet for most of the day would do the same by chance. *Independent* stands beside it for that.

**The windows of 5 minutes have no rule.** We show *P*, a click of one whale, *Q*, a click of at least one of the two, and what the formula makes of our *P*, 1.23 · *P* but never over 1. And the overlap, windows with both over the mean of the windows of each ([Hildebrand and others 2015](https://www.cetus.ucsd.edu/docs/publications/HildebrandSR2015.pdf#page=13), equation 4). The Gulf, from which .77 comes, stands apart.

## Looks beside the rule, no verdict

- **The ends of the lists.** Silence before the first and after the last listed click is lost, and that can move the answer either way. On eight dates off Dominica we know [how long the tags sat](../behaviour-labels/deployments.csv). There we count once more while both sat on the whales, as if a whale without listed clicks was silent, each watch from its full length after the later tag was on. The fourth tag of 19 March 2015 has no such times and is left out of both sides of this look. And for all ten: each watch asked as soon as it fits after the start
- No hole at all in a watch. The Mediterranean left out, where there may have been sonar. Each clock in turn a minute off, for the ten and for all
- Clicks that stand on the lists of two whales ([by the rule of T-2528](../head-start/head_start.py)) taken out of both. That is a stress test: it does not say whose they are
- The five dates on which both whales are of one social unit (16, 24 and 29 April 2014, 1 and 10 April 2015)
- Dates with three or four tags, at moments that all of them share: *P*, two, all, overlap. For the Gulf this resembles how .77 was found, but it is no reconstruction. Their figure runs from 11:00 to 23:00, and they give .80, .76 and .71 for the three pairs
- One whale alone, all 118 tags of the page, place by place: windows of 5 and 10 minutes with a click. The .58 of the formula is a share of time, and a window counts already if it holds one click

## What was known before

- For one whale all numbers of the page
- [An unplanned look](rules.txt) at five of the 15 encounters (29 April 2014, 2, 19 and 31 March and 1 April 2015), 22 hours: silent for 20 to 60 minutes at 14, 10, 8 and 7% for one whale, 12, 10, 8 and 7% for any of them. So there a second list removed almost nothing. That is why these five do not decide
- Of the ten others the hours and the number of clicks on two lists. We had not counted their joint silence. What each of these whales did alone, and other studies of the same tags in this project, were known

## What it cannot say

Two whales with tags are not the group, and we do not know for most encounters that they were of one. If both are of the group, *neither* is the most that the group can have been silent at those moments. It says nothing about rest, about who hears whom, or about when a zone is clear. The tags sit mostly on females and young.

## After the count

*28 December 2026, counted once at 12:14 UTC, [output](pairs.txt), one row for each pair in [pairs.csv](pairs.csv).*

- **The rule: cannot tell.** *D* is +0.4 points (−4.1 to +6.0). Only five of the nine blocks hold a silence of 30 minutes, and the sign changes when the Gulf or 3 August 2021 is left out. Our guess, less than half, is not shown
- **A second program,** written by another agent (GPT-6.3 Astra) from this plan alone, gives the same numbers to the last digit printed. It read "only what lies after 15:20 counts" first as "moments after 15:20". Meant is that the whole hour before a moment lies after it. *D* would hardly change (+0.43)
- **Then we looked at the ends of the lists with the depth** ([output](pairs-worn.txt), `pairs.py worn`), because the look of the plan had taken every tail without a listed click for silence. On 19 March 2015 three whales did lie near the surface for more than two hours before their first click. `sw14_106a` and `sw14_119b` dived below 300 m after their last listed click, these stretches are left out there. On the eight dates off Dominica both whales had then been silent for 30 minutes at 12.9% of the moments, against 6.4% inside the lists
- That took back a sentence we had already written down, that a second whale of the same unit always clicked. Inside the lists it did on all five dates. With the ends, on 10 April 2015 both of one unit had been silent at 40% of the moments, all of it outside one list or the other
