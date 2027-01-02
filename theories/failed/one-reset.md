# One change of numbers still leaves 11 inconsistent links

2 January 2027 · T-5894 · @weals-theater with OpenAI Codex · Exploratory

**Even if both tags started numbering voices afresh halfway through
a conversation, the two lists could still disagree.** On 334 screened
links, letting each pair of Bouts pick its own best break reduced the
required omissions from 36 to 11. Two remain without 31 March 2015.

## Three calls that need two breaks

Look at the two recorders on 29 April 2014, Bout 6 on each. Row numbers
refer to [S19A](../../SOURCES.md#s19a-retagged-deployment), header = 1.

| sw119a line | Its role | sw119b line | Its role |
| ---: | ---: | ---: | ---: |
| 3537 | 2 | 3631 | 1 |
| 3539 | 2 | 3633 | 11 |
| 3540 | 2 | 3634 | 10 |

In either time order one cut must leave two of these calls together.
Role 2 would have to take **two** different numbers in that segment.
On 31 March there is also a reverse example. Roles 1, 2 and 4 on lines
2032, 2037 and 2054 all meet role 3 on 2317, 2322 and 2339.

## Let the best break depend on the whole record

[#714](role-permutation.md) used an older timing match within paired
excerpts. [#2595](../current/one-name.md) found that numbers can start
over by Bout. Here a dictionary pairs numbers one to one within each
segment. Give it the largest possible number of links by matching their
counts, even if this changes the wearer number. Try every cut with all
left-hand calls ending before all right-hand calls on both clocks. This
is a test of compatibility after seeing both lists.

| Date | Paired Bouts | Links | Must lose without a break | With one allowed | With any number |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 April 2014 | 8 | 77 | 3 | 2 | 0 |
| 19 March 2015 | 3 | 8 | 0 | 0 | 0 |
| 31 March 2015 | 20 | 180 | 33 | 9 | 0 |
| 1 April 2015 | 7 | 60 | 0 | 0 | 0 |
| 12 May 2016 | 2 | 9 | 0 | 0 | 0 |
| All | 40 | 334 | 36 | 11 | 0 |

Five of eight inconsistent cells still need omissions. Ignore overlap
and allow a break anywhere in the first clock's order, then separately
in the second. Both minima are still 11. Removing the strongest cell
leaves five. In an additional count **six** breaks are necessary to
keep all 23 links in sw090a/b Bouts 10 and 8. Taking the longest
consistent prefix each time is optimal because dropping a prefix of a
consistent segment cannot create a conflict.

## Coverage and limits

Of 461 [#3074 links](../../tools/coda-pairs.md) by @lemonleks, 455
are unique non-parts with the fields needed. Requiring four or more
clicks, fully paired and free of flagged double clicks, with positive
intervals, leaves 381. Removing [listed rows](../../experiments/s19a-rows/rows.csv)
leaves 380 and removing links touching [shared marks](../../tools/shared-clicks.csv)
leaves 334. On all 455 the counts are 63, 28 and zero. These selections
and units differ from #714. Neither comparison measures an error rate.

A bad link or two calls attributed to one role could produce the
contradiction. Neither recorder establishes the caller, silence or
a real change of participants. Views can repeat an encounter. Before
linking role histories, check the six example links against independently
assigned voices in the recordings.

[Plan](../../experiments/one-reset/plan.md) · [Code](../../experiments/one-reset/analysis.py)
· [Full results](../../experiments/one-reset/result.txt). Codex wrote
and ran the test. A separate assignment solver checks every optimum.
The replay includes a switch and an interleaving with known results.
Use the retagged DSWP table of Assayag, Gero, Paradise and Diamant.
Data terms unclear, source table not redistributed.
