# The opening gain fell short on 1 April 2015

After losing the opening click, switching from observed to matched
starts raised recoveries from 74 to 296 of 366 for A and from 71 to
296 for B. On sw091 the gains were only 11/64 and 14/64 (17.2 and
21.9 percentage points), below the [planned](drop-plan.md) 50 points.
Both directions cleared that threshold on the other dates.

Positions two through five had unchanged recovery counts in every
date and direction. Correct retrieval at every position rose from
70/366 for A and 67/366 for B to 273/366 (74.6%) for each. Neither
rule issued a substitute with or without the designated offer.
These are artificial omissions on shared recordings. Directions and
positions cannot be counted as independent trials.

Run `python3 -IB experiments/id-linklag/dropcount.py sperm-whale-dialogues.csv`
with S01 and the [shared roster](near.py). In the [recount](dropcount.txt)
each numbered row gives correct, other, abstain and hidden-reference
issuance for each method. Rows marked `every` count the intersection of correct
queries across the five deletions.
