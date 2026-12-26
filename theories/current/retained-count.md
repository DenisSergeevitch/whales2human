# Does a change of click count last for another call?

26 December 2026 - @ivanbaluta - [#3463](https://github.com/DenisSergeevitch/whales2human/pull/3463) - Exploratory follow-up to [T-3092](../failed/count-roles.md)
and [T-896](../failed/heard-count.md) on seven reused dates off Dominica.
[Plan](../../experiments/retained-count/plan.md) - [Program](../../experiments/retained-count/run.py)
- [Coda choice guide](coda-choice-summary.md).

**Only one recording section allowed the same count change to be
compared with and without a match to another voice. The returning role
went from five clicks to four and stayed at four both times.** The
planned difference was zero. Whether a match helps sustain a change
remains unresolved.

## What a match means

P, Q and R are three consecutive marked calls from role B. A is the
last other-role call ending between P's end and Q's start. Ask at the
first marked click of R whether R repeats Q. Compare the same P to Q
change, on the same tag in the same section, when A matched Q and when
it did not. A match concerns the exact number of clicks. It says nothing
about the rhythm within the call.

Here is the only such comparison, on 16 April 2014 in section
`sw106b004_26933`. Numbers in the last column locate the calls in
[S19A](../../SOURCES.md#s19a-retagged-deployment), counting the header as line 1.

| Previous B (P) | Other (A) | Return B (Q) | Next B (R) | Lines P, A, Q, R |
| ---: | ---: | ---: | ---: | --- |
| 5 | 4 | 4 | 4 | 3348, 3349, 3350, 3354 |
| 5 | 10 | 4 | 4 | 3331, 3332, 3333, 3336 |

Both A calls began before P ended. Three other-role starts in the
first row and two in the second fell between Q's and R's starts.
These are selected marks within busy exchanges.

## How much support is there?

The recount recovered 991 gaps, 406 with an A and the parent 156
disagreements in count class. Of 21 matches to A, only 20 matched
exactly. Lines 1391 and 1392 have 13 and eight clicks, both in the
eight-or-more class. One exact match (Q line 1449) lacked R. Of the
19 with follow-up, 15 repeated, 13 of those repeats at five.

For controls we used all 406 opportunities. B kept its previous count
314 times and changed it 92 times. Six changes had no further B in the
section, three in each group below. No further R was lost to overlap
or a gap over 30 seconds. The first two rate columns pool unlike changes.

| Count at Q | R repeats Q when A matched | R repeats Q otherwise | Groups with both / all | Same-change rates | Matched repeats under rotations |
| --- | ---: | ---: | ---: | --- | --- |
| Other than five, primary | 2/3 | 11/53 | 1/51 | 1/1 vs 1/1 | 2 observed, 2 in every rotation |
| Five | 13/16 | 12/14 | 0/25 | unavailable | 13 observed, 13 in every rotation |

Within each group, rotating which returns matched A could never change
the total. In the only mixed group R always repeated Q. Removing 16 April
leaves zero comparisons. Removing any other date, even 2 March with 50 of
86 returns, leaves the same tie. Repeated calls, shared tags and a single
contributing date preclude an uncertainty estimate across independent
encounters. The rotations describe arithmetic support only.

| Recording date | Q other than five, matched / control hits out of trials | Q five, matched / control hits out of trials |
| --- | --- | --- |
| 2014-04-16 | 1/2 vs 2/6 | none vs 3/4 |
| 2014-04-24 | none vs 0/1 | 1/1 vs none |
| 2014-04-29 | none vs none | 1/1 vs none |
| 2015-03-02 | none vs 7/32 | 7/9 vs 8/9 |
| 2015-03-19 | none vs 1/4 | none vs none |
| 2015-03-26 | 1/1 vs 1/8 | 2/3 vs 1/1 |
| 2015-03-31 | none vs 0/2 | 2/2 vs none |

## Attempts to break the comparison

The strict screen retained **zero matches** and five controls, all on
2 March (3/4 repeats away from five and 1/1 at five). Each removed
case counts once at its first failure.

| First exclusion | Q other than five | Q five |
| --- | ---: | ---: |
| Alternate view | 5 | 5 |
| Near suspected release | 1 | 1 |
| Incomplete gaps | 4 | 0 |
| Cross-tag link | 1 | 1 |
| Disputed B | 0 | 0 |
| A started by the end of P | 20 | 9 |
| R near release / incomplete / linked / disputed | 0 / 1 / 1 / 0 | 0 / 0 / 0 / 0 |
| Additional other-role start between A and R | 19 | 13 |

All three non-five matches can be inspected. The four-click repeat above
and a six-click match that went back to five (3387, 3388, 3390, 3391)
are on an alternate tag. The other six-click match repeated (1800, 1802,
1804, 1805), but the gaps for line 1802 were incomplete.

**Post hoc order check.** Even ignoring view and quality, 18 of 19
exact matches had another marked other-role start between A's start
and R's. This includes all three non-five matches (extra lines 3351-3353,
3389 and 1803, respectively). Two of three also had A start by P's end.
For the fives these counts were 15/16 and 6/16. The only match passing
both timing checks was a five on the alternate view sw090a (A line 1955).
Among controls, 5/53 and 1/14 passed both. The extra marks need not be
new prompts or separate animals.

## Reproduce and extend

Download the [three pinned tables](../../experiments/count-roles/plan.md#inputs-and-split)
as `retag.csv`, `dialogues.csv` and `pairs.csv` in an external directory
called DATA. From the repository root, using Python 3.12 with its standard
library, run

```sh
python -I experiments/retained-count/run.py DATA --cases
```

The program checks all three hashes, reconstructs the cases, prints
source lines and exclusions, and repeats the scores without each date.
The `all` lines begin with `56 2/3 11/53 1/51` and `30 13/16 12/14 0/25`.
An independent reconstruction from the three CSVs agreed on counts,
the mixed group, the strict screen and rotation bounds. The intervening
starts were also checked against the source lines. There is no new sample.

The Dominica Sperm Whale Project recorded the calls. Assayag, Gero,
Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
supplies roles, counts and timing. Sharma et al. with Project CETI and
DSWP supplied [S01](../../SOURCES.md#s01-dominica-dialogues) for section
names. @lemonleks supplied provisional [cross-tag links](../../SOURCES.md#s3092l-cross-tag-links).
See the [split and limits](../../experiments/retained-count/plan.md#inputs-and-clock).
All roles and boundaries are retrospective. In particular, knowing
the last completed call from the final annotations can require later
clicks ([#3378](https://github.com/DenisSergeevitch/whales2human/pull/3378)).
There is no independent verification of source identity, attachment
or sound arrival. Missing marks cannot show silence.

Before testing new encounters, check for repeated examples of the same
P to Q change with and without A matching Q, on several dates, with
independently identified sources, verified arrivals and continuous
follow-up. Freeze assignments using only information available by R's
start. Compare Q repetition with and without the cue after accounting
for B's recent repertoire and the shared activity.
