# Does a repeated opening predict a return after a missed turn?

T-1074 · [#3754](https://github.com/DenisSergeevitch/whales2human/pull/3754)
· @ormeilu with OpenAI Codex · 27 December 2026 · exploratory

**There was no comparison within the same local caller.** Of 38 occasions
when B was overdue, A repeated its opening 37 times. The catalogue lists
a return by B within four seconds on 10 of those 37 occasions and on
zero of the one changed opening. The change came on a different local
caller label from every repeat. Even the sign of a repetition effect
remains open.

**A single lost mark can make an ordinary turn look like a skip followed by
a return.** We hid known B starts one at a time. In 28 cases the resulting
false gap passed both the depth check and the check for other clicks in
B's slot. In 20 of those, the catalogue then showed a return.

## A concrete false gap

On 2 March 2015, use the two starts on lines 480 and 483 of
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
to predict B's next turn. Relative to line 483, the slot ran from
2.469 to 3.704 s. B was right on time at 2.747 s (485).
Hide that one row. The repeated opening on 486 now qualifies as coming
after a missed turn. We issue at 5.052 s. Line 487 follows **268 ms**
later. The apparent return survives both checks on the slot even
though the original table shows the turn was filled.

The exercise measures vulnerability to omission. It cannot tell how
often such omissions occurred. The hidden rows and later returns can
belong to the same run of calls. On 26 March, for example, lines 1798
and 1800 each serve as both a return in one test and the deletion in
another.

## The forecast on the unmodified table

[The parent test](silent-repeat.md) asked whether A would repeat. Here
we follow B, the local wearer label. Following [#1498](bout-opening-repeat.md),
we compare the first two intervals of consecutive openings by local A
within the same recording and annotated conversation. Each must stay
within a factor of 1.25 for a repeat. We require A's first opening
before B was due and the second after B's predicted slot closed, using
the last B period ±20% as in the short [skipped-turn check](skipped-turns.md).
At the third click of A's second opening plus 100 ms we ask whether
**any** B start is listed in the next four seconds, even across a
conversation boundary or after some other voice. No future mark required.

The [plan](../../experiments/overdue-repeat/plan.md) fixes the neighbours
used to estimate probability from B's last two forms, pace, elapsed
wait, depth and depth change, A's timing and recent activity. Holding
out all dates connected by named wearers, we added ten probability
points on a repeat. Equal-date Brier loss rose from **0.193397 to
0.215672** (lower is better). The cost ranged from 0.0091 to 0.0345
leaving out each connected group and refitting. Rotating the flag within
A gave exactly the same predictions. No local label had both conditions,
even before matching on elapsed wait and period. The plan required five
matched groups. The update failed as a forecast, but it amounted almost
entirely to raising every probability. It cannot isolate form.

For example, the update on line 519 changed 0.25 to 0.35 and B followed
3.940 s later. On 1536 it changed 0.333 to 0.433 with no listed return.
Both B histories consisted of two five-click 1+1+3 forms. The only change
(2869) had pressure corresponding to about 280 m depth at issue, outside
the 2–200 m band used for the coverage check.

| Date | Tag | Listed returns after repeat / issues | History loss | With repeat | False skips from one deletion | Passed slot checks | Later return among passes |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | — | — | — | 0 | 0 | — |
| 2014-04-24 | 114b | — | — | — | 5 | 0 | — |
| 2014-04-29 | 119a | 1/2 | .337 | .305 | 0 | 0 | — |
| 2015-03-02 | 061b | 4/14 | .210 | .223 | 49 | 8 | 7 |
| 2015-03-19 | 078a | 2/4 | .323 | .300 | 6 | 2 | 1 |
| 2015-03-26 | 085a | 1/7 | .159 | .207 | 15 | 11 | 7 |
| 2015-03-31 | 090a | 1/4 | .170 | .188 | 3 | 3 | 1 |
| 2015-04-01 | 091b | — | — | — | 4 | 2 | 2 |
| 2015-04-07 | 097a | 0/1 plus 0/1 change | .063 | .093 | 2 | 0 | — |
| 2015-04-10 | 100b | 0/2 | .111 | .188 | 5 | 1 | 1 |
| 2016-04-12 | 103a | 1/2 | .257 | .250 | 2 | 1 | 1 |
| 2016-04-24 | 115b | — | — | — | 0 | 0 | — |
| 2016-05-12 | 133a | 0/1 | .111 | .188 | 0 | 0 | — |
| 2016-05-13 | 134a | — | — | — | 2 | 0 | — |

The 38 decisions span 34 local A labels, 38 distinct preceding B marks,
ten distinct returns, nine dates and five connected groups. Omitting
the group supplying the most false skips that passed (078, 085, 090)
leaves 11 later returns among 12 such false skips. Removing 2 March,
which supplies most deletions, leaves 13/20.

## What the two windows can establish

The [replay](../../experiments/overdue-repeat/result.txt) starts from
3,933 marks and keeps 3,080 on one tag per day, 1,181 B and 1,899 others.
Of the latter 253 already had B starting during the prefix. The replay
gives every first exclusion, then B history, A openings, return (0 if
unlisted), warnings and deleted line for each case. All 38 decisions
survived hiding subsequent clicks and adding a B start exactly at issue,
which counted as a return.

- **Missed slot.** Across repeat/change, depth warned on 1/37 and 1/1,
  competing clicks on 20/37 and 1/1. Both checks passed on 16 repeats
  (six returns) and zero changes. In the deletion test 93 newly eligible
  cues had a real B start inside the inferred slot. Of these 80 passed
  depth alone, 34 competition alone and 28 both (19/27 returns for
  repeats, 1/1 for changes). These are separate counterfactuals.
- **Response.** Depth warned on 2/37 and 1/1, competition on 36/37 and
  1/1. Nine repeats had a shared opening click within 2 ms. No quality
  flag for double credit or the two known damaged rows fired. No issue
  passed every screen. If a missing B mark can hide a return in either
  arm, the raw repeat-minus-change contrast can range from −73 to +100
  percentage points, even assuming every listed hit is correct.
- **After scoring** we noticed that the planned response screen counts
  A's own trailing clicks. [Removing only that source of competition](../../experiments/overdue-repeat/recount.txt)
  leaves 3/10 returns on repeats and still zero changed openings to
  score. Eleven false skips pass this revised full screen, seven with
  returns. Of the 28 false slots above, 27 survive checking the removed
  B itself for valid gaps, label, dual credit and clicks shared within
  2 ms. Even dropping the overdue requirement gives both openings on
  just two of 51 local A labels (three repeats and two changes out of
  66 opportunities). These diagnostics do not replace the first score.

## Limits and replay

See the [pause](pause-summary.md) and [choice](coda-choice-summary.md)
guides. These are spent Dominica Sperm Whale Project observations.
[S19A](../../SOURCES.md#s19a-retagged-deployment), retagged by Maor
Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), overlaps
S01. Separate dataset terms unclear, link only. Depth comes from
[Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture) (2024,
CC BY 4.0), with [fault repair](../../tools/s06.md) and
[attachment limits](../../experiments/behaviour-labels/deployments.csv).
We used [T-3074](../../tools/coda-pairs.md) to check dual credits.
Depth and the absence of competing marks cannot certify audio coverage.
Roles may follow loudness, especially during overlap. We assume local
labels available at onset and completed B labels available at issue.
No waveform, echo separation, independent source identity, or arrival
bound at B. A listed return may already have been in preparation.

Use the 15 files named in the plan under D, Python 3.11+, NumPy and SciPy.
From the root, no manual decisions:

```sh
python3 -I experiments/overdue-repeat/score.py D
python3 -I experiments/overdue-repeat/recount.py D
```

The scorer checks all 15 digests. Codex wrote both programs. The
[second implementation](../../experiments/overdue-repeat/recount.py)
uses decimal timestamps, rational slot limits, raw pressure and explicit
B-history indexing. It checks all 131 rows against the saved replay,
including flags and outcomes, and reproduces both losses and every group
deletion. Its first draft also counted deletions at already eligible
cues. Enforcing the planned *newly eligible* rule fixed that assertion.
Same observations, no independent replication.

**Next test.** On new synchronized pairs, check the entire predicted
slot against independent continuous audio on B, including weak starts
under A. Require repeated and changed openings from the same localized
A at similar elapsed waits, with both B histories and no selection on
whether B eventually called.
