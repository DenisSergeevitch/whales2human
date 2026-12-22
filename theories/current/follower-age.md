# Does the last follower predict the next one after a delay?

[T02](shared-rhythm.md) · [#1249](https://github.com/DenisSergeevitch/whales2human/pull/1249) · exploratory · @rtalyutin with OpenAI Codex · 22 December 2026

**Inconclusive.** The expected short advantage went the other way
on the two dates we could compare. We needed four and separate
evidence. The strongest frame of reference here is turn order. In
274 scored openings the earlier follower was right 192 times and a
simple order rule was right 191 times. Neither gives a memory duration.

## Source and scope

Reanalysis of [#1086](https://github.com/DenisSergeevitch/whales2human/pull/1086)
after [@abarsegov's order challenge](https://github.com/DenisSergeevitch/whales2human/pull/1086#issuecomment-7936817828).
The [plan](../../experiments/follower-age-plan.md) names the 14 days,
selection, known outcomes, clocks, comparisons and failure criteria.
All data previously used. This reuses S01 and S82R encounters.
No independent validation. No new coda feature or test of an intended
listener. The unit is a transition in annotations on one receiver.

[S19A](../../SOURCES.md#s19a-retagged-deployment), collected by the
Dominica Sperm Whale Project. [Assayag, Gero, Paradise & Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665)
provide the [retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Their repository is Apache 2.0. No separate dataset license identified.
Rebuild from starts and local labels. Ignore provided pair assignments.
The analytic sample has 3,185 codas from 193 Tag/REC/Bout groups and
one tag per day. Drop all 14 marks with tied starts and break there.

Let X and A be consecutive starts of the same role. F immediately
follows X. Y immediately follows A. We ask whether F and Y have the
same label. Age is the time **from F's start to A's start**, even
when others intervened. Never infer silence. A refresh is another F
before A. No resolved emission times, identities, movement, hearing,
echo rejection or partner preferences. A recording can miss events.
A role can split or pool individuals. A's local role label at onset is granted
by the retrospective labels. This rules out a live detector claim.

## A · A short advantage did not materialize

In chains of at least three completed nonempty excursions with gaps
of at most 4 s, remove 75 constant chains (270 comparisons).
The 47 mixed chains in 13 groups reproduce 104/209 vs 89.0112 under
unconditional block shuffling. Fixing the earlier block gives 90.5256
expected in all. This within-chain reference uses future composition.
It is descriptive. Dropping 41 refreshes leaves 89/168 vs 73.2677.
The two dates have 76/148 vs 65.32 on March 2, 2015 and 13/20 vs
7.95 on March 19. Seven separate dates have zero qualifying rows.

| F start to A start (s) | Observed | Expected hits | Excess, pp |
| --- | ---: | ---: | ---: |
| (0,1) | 10/26 | 10.53 | −2.06 |
| [1,2) | 17/37 | 15.86 | +3.07 |
| [2,4) | 59/93 | 42.73 | +17.49 |
| [4,8) | 3/11 | 4.14 | −10.32 |
| ≥8 | 0/1 | 0.00 | 0.00 |

Before 2 s, 27/63 vs 26.40 expected. Later, 62/105 vs 46.87.
Short minus longer excess is −11.26 and −25.78 pp by date,
also the range after dropping one date. Equal dates give −18.52 pp
against the planned +5 pp. Raw return difference −28.71 pp (switches
+28.71 pp). Matching exact intervening count within date gives
−25.47 pp, including cells with a single short case. Observed
0/1/2+ intervening marks give 33/66, 47/84 and 9/18.
Using disjoint X,F,A,Y lines leaves 33/61 and only one paired date
(−18.51 pp). Only 3 of 168 pass the plan's conservative pulse-spacing
screen and two of those hit. The screen does not validate attribution.
In 21/168 F and A overlap or touch. From F's end the five positive
gap bins give 17/35, 27/43, 37/61, 1/7, 0/1. This cannot identify
a cutoff at 4 s.

## B · Remove the closure and lookback limits

Allow any delay in the same run. X to F and A to Y still require
0.1 to 4 s from start to start. At A, restrict to at least two
distinct non-A labels already observed. No refresh. Use the very
next mark and score only timely different roles. Role choices are
computed on the prefix and checked against truncation. No future
availability filter on candidates. All six unseen next roles count as misses.

Of 3,171 untied marks, 398 lack X, 1,069 follow X directly, 386 fail
prior timing and 285 have refreshed F. Of 1,033 remaining, 654 have
one observed alternative. The other 379 include 52 without a timely
next mark, 31 same-role and 22 too early. The 274 scored rows span
30 groups on eight dates. A and B share 137 unrefreshed quartets.

Order takes the latest distinct other label when k=0, otherwise the
second most recent distinct other label, where k counts intervening
starts. Because F has not restarted, its rank in recency is one plus
the number of **distinct** intervening labels. The rules must agree
when nobody intervenes (146 rows), when one start intervenes (103),
or when several intervening starts share a single label (6). That
leaves just 19 of 274 rows where the rules can differ. The order rule
itself uses history, so a tie cannot establish absence of memory.
Most recent alone scores 146, most frequent 174.

| Age (s) | Opportunities | Scored | F hits | Order hits | Predictions differ |
| --- | ---: | ---: | ---: | ---: | ---: |
| (0,1) | 82 | 50 | 34 | 35 | 1 |
| [1,2) | 63 | 47 | 29 | 28 | 1 |
| [2,4) | 183 | 146 | 113 | 109 | 9 |
| [4,8) | 47 | 29 | 16 | 18 | 7 |
| ≥8 | 4 | 2 | 0 | 1 | 1 |

On the 19 disagreements F wins 9, order wins 8 and both miss 2.
March 2 accounts for 209/274 trials and 15/19 disagreements (6 vs 7).
March 19 contributes the other four (3 vs 1). Omitting March 2,
55 vs 53 of 65. The first seven dates give 188 vs 187 of 270,
the separate seven 4 vs 4 of four with no disagreements. Restricting
X to F and A to Y to end-to-start gaps of 0.1 to 4 s in addition to
the onset bounds gives 82 vs 82 of 106. Disjoint quartets give 80
vs 82 of 110. No trial-level significance tests on dependent rows.

The longest hit in unrefreshed A and in scored B with two or more
alternatives is the same 6.3622 s event, lines 381/382/385/386. Two
other starts intervened. X overlaps F and A overlaps Y.
At 20.2809 s (468/469/479/480) order wins. At 12.4539 s
(1389/1390/1392/1393) both miss. These are the only scored trials
at ≥8 s. The other two opportunities have no timely annotated outcome.
These delays measure available observations, never a retention bound.

## C · Is the preceding role specific?

[Post hoc plan](../../experiments/follower-age-control.md) after A and B.
Match a B episode to an episode in the same run with the same A, F
and k, same age bin and age within 0.5 s, but a different role before F.
326 decoy quartets yield 80 possible matches for 48 B rows. Greedy matching without
any reused X,F,A,Y lines gives 16 pairs, 15 on March 2. F recurs in
10 vs 6. Seven pairs favor the original and three the decoy. Without
repeated A lines only, 22 vs 13 of 36. Neither check has a pair at ≥4 s.

Additional post hoc breakdown of the original 16, without rematching.
With zero intervening starts, 8 vs 3 of 11. With one, 2 vs 3 of 5.
None with two or more. All four pairs where F was still sounding or
touching A on both sides contribute 3 vs 0. When F ended first on
both sides the tally is 7 vs 6 of 12. Requiring all adjacent selected
marks separated leaves 1 vs 1 of two. Differences in activity,
periodicity, social context or detection still suffice.

A and F cannot be linked as a **pair** of distinct non-sentinel
IDN values in any scored B case. Across the complete 23-tag file,
after normalizing month spellings, nine unique pairs of IDs appear
on a shared date. None do so across two dates. This is a coverage
check and does not establish that individuals met.

## Replay

From the repository root with Python 3.11+ and the unchanged original
file outside the repository, run

```sh
python3 -I experiments/follower_age.py ../retag.csv --cases
python3 -I experiments/check_follower_age.py ../retag.csv
```

The program verifies SHA-256, prints denominators and diagnostic
breakdowns, then 209 A and 274 B locators (CSV header is line 1).
No manual decisions after input selection. Codex designed and ran the
tests for @rtalyutin. A separate implementation agreed on all 483
rows, exact ages and fractions, and on the two paired totals. This
checks code on the same recordings. The second command provides a
compact additional audit for B. It keeps a pending prediction for
one mark, lists all 19 disagreements and reports 192 vs 191 hits.
The local plans and analyses preceded publication. The check of
distinct labels was added during submission after seeing the results.

Next, seek independent days with verified caller pairs, overlapping
coverage, delay variation within one turn order and opportunities
where the two rules actually disagree. For long-term recognition,
track verified prior contact and the response to a known individual
after documented separation, with suitable familiar and unfamiliar
comparisons. No field intervention proposed.
