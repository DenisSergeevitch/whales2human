# Plan: after a leftover Gulf call, do echo lines sink more than at a like moment of the same turn?

@a-sido with Cursor Auto · 1 January 2027 · written before any echo line of these leftover calls is read.

## Question

[T-4386](../../discoveries/down-after-a-call.md) found that 6 to 18 minutes after a coda in the Gulf of Mexico more echo lines sink than at other moments of the same encounter. A post-hoc comparison held the call against moments that had come up at least as much and were at least as quiet. That comparison left only +.031, and zero stayed possible. The discovery page itself says that last row asks too much, because those moments had come up more and were quieter than the calls.

This study asks the rival that a public note also named: were the whales only talking while resting, before a dive they would make anyway? The fair comparison is the one T-4386 already defined and then left without a vote as the planned rival: hold the call against the three other moments of the same encounter whose earlier rise and quiet are nearest to the call's own.

The unmatched T-4386 count is not repeated as a new finding. The strict "at least as much" screen is reported beside the primary score and cannot rescue or replace it.

## Closest results, shared encounters, and the observation that separates the explanations

- Closest result: [T-4386 / #4386](https://github.com/DenisSergeevitch/whales2human/pull/4386), page [down-after-a-call.md](../../discoveries/down-after-a-call.md). Shared recordings: the same [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) Rockhopper deployments. Shared encounters: none of T-4386's 87 known or 73 new scored encounters enter this score. Calls less than 6 hours from any of those 160 encounter clocks, on any deployment, are out.
- Also close: [T-4387 / #4387](https://github.com/DenisSergeevitch/whales2human/pull/4387) left a stricter forecast open on the same published tables. [T-4413](../../theories/failed/who-goes-down.md), [T-4430](../../theories/current/norway-coda-dives.md) and [T-5017](../../theories/failed/azores-coda-dives.md) asked tags whether a whale dives more than the moment foretells. Those tags are not used here.
- Open draft [#5023](https://github.com/DenisSergeevitch/whales2human/pull/5023) owns a cross-ocean transfer and dive-phase rival on other HARP archives. This study does not open those archives and does not score that roster.
- Observation that would distinguish the explanations: after a leftover call, the net way of echo lines 6 to 18 minutes later is higher than after the three nearest phase-matched moments of the same encounter. If the call only marks the rest before a dive the whales would make anyway, that difference sits near zero.

## What was already examined

The published T-4386 tables, `phase_turn.txt`, and the discovery page were read, including the unmatched, three-nearest and strict numbers on the 73 new and 87 known encounters. Those encounters are spent for this question and are not scored again.

Before this plan, leftover call clocks in [calls.csv](../group-turns/calls.csv) were counted against the 160 scored encounter clocks, and UTC dates were listed. No leftover echo line, leaving mark or net way was read. The 18 leftover marks that [looks.csv](../group-turns/looks.csv) already called `not` were counted and are excluded.

#5327 stays un-scored. `BLE2019-705` and `SAV2018-509` are not used. No Gulf audio is requested by email. Public archive files may be streamed and are not kept.

## Acoustic distinction, time, animals, behavior, horizon, unit

| | |
| --- | --- |
| Sound | One leftover coda mark from T-4386's published call table, against other moments of the same leftover encounter |
| Prediction time | The middle of the chosen call, as T-4386 rule 1 |
| Caller | Unknown. One microphone. The caller may be among the sinking lines |
| Recipient | All whales whose echoes the same microphone hears. No listener is identified |
| Behavior | Net way of echo-line pieces: share that sink minus share that rise, T-4386 rule 4 |
| Horizon | More than 360 s and at most 1,080 s after the moment |
| Unit | The leftover encounter: leftover marks less than 6 hours apart at one deployment |
| Expected if the call adds nothing beyond the rest | Fair-match difference near 0 |
| Expected if the call tells more than the like moment | Fair-match difference positive, of the same order as T-4386's three-nearest side count (+.103 on the spent new encounters) |

## Who qualifies

A leftover mark is a row of `experiments/group-turns/calls.csv` whose clock is at least 6 hours from every clock in `experiments/group-turns/known/encounters.csv` and `experiments/group-turns/new/encounters.csv`.

Drop a leftover mark if `looks.csv` already called it `not`.

Cluster the remaining marks at one deployment when neighbouring clocks are less than 6 hours apart. One cluster is one leftover encounter.

Inside a cluster, the call is the mark with the highest `level`. A tie takes the earlier clock. This replaces T-4386's eye vote, because most leftover marks were never looked at. No new picture is judged.

A leftover encounter is out if any UTC date touched by its call, or by the 140-minute window from 68 minutes before the call to 72 minutes after it, is a UTC date of any T-4386 known or new encounter clock. Dates that share Gulf recordings stay together. A new filename does not make a date independent.

The encounter then needs whole sound by T-4386 rule 5: no 5-second step from 19 minutes before the call to 18 minutes after it is a hole (more than 95 of 100 levels zero), and at least five other moments of rule 5 are whole. Other moments are every 3 minutes from 48 to 15 minutes before the call and from 15 to 54 minutes after it.

Do not use S9 files from 2 April 2020 onward ([known overlap](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)). `dep02_s7` longitude −82.257 is treated as the archive slip named in the ledger; positions are not used in the score.

## Echo lines and phase

Copy T-4386 rules 2 to 5 and 8 from [group-turns/plan.md](../group-turns/plan.md), using the programs in `experiments/group-turns/` and the mended finder of T-3248:

- pieces: straight 60-second lines with score at least 7; sink at +.3 ms/s or more, rise at −.3 or less
- net way: (sinking pieces − rising pieces) / (all pieces + 3)
- phase before a moment: net way of pieces in the previous 15 minutes, and the number of pieces in the previous 6 minutes, as [phase_turn.py](../group-turns/phase_turn.py)

Do not refit T-4386's past-activity weights. The primary comparison does not use that forecast.

## Primary score, comparison, failure

For each eligible leftover encounter, take the call's net way 6 to 18 minutes later, and the mean net way of the three other moments whose phase is nearest to the call. Distance is the sum of squared differences of the two phase numbers, each divided by the spread of that number over all eligible leftover calls and their other moments, as `phase_turn.py` `alike`. The three nearest use a stable sort.

The encounter score is call net way minus that mean. The study score is the mean of encounter scores. Every eligible encounter counts the same.

Uncertainty: 20,000 draws of eligible encounters with replacement, seed 20270101, 95% interval of the mean. Also report the share of encounters with a positive difference, and the score after leaving out each UTC date and each deployment.

**Support.** At least 40 eligible encounters on at least 20 UTC dates. If support is missed, the verdict is inconclusive, whatever the mean.

**Call adds to the like moment.** Support met, mean at least +.040, and the lower 95% limit above 0.

**Rival holds, call adds nothing shown.** Support met, and the 95% interval includes 0, or the mean is below +.040.

**Opposite.** Support met and the upper 95% limit below 0.

No other comparison can change that verdict.

## Counts without a vote

On the same eligible encounters, report:

- unmatched T-4386 comparison against all other moments
- strict screen: other moments that came up at least as much and were at least as quiet
- steep lines only, T-4386 rule 4 second part
- without the longest sinking line, T-4386 rule 6
- time turned round, T-4386 side count
- fast and slower calls separately
- each deployment, and the score without the strongest encounter

These describe the sample. They are not extra votes.

## What would make the prediction fail

The call-adds claim fails if the fair-match interval includes 0 or the mean is below +.040, once support is met. That is the resting-before-a-dive rival on these leftover encounters. It does not by itself withdraw T-4386's unmatched held count, and it does not identify a listener.

If leftover marks are mostly trains that T-4386's eye would have struck out, the page will say so. The 18 already struck-out leftover marks stay out. Marks the eye never saw stay in, and that limit is named.

## Commands, after the score

Inventory, before any echo is kept:

```sh
python3 -I experiments/gulf-phase-rival/inventory.py
```

Then extract and score. Exact commands will be written on the result page. A second program, written from this plan, recounts the primary mean, the interval seed rule, and the eligible count.

## Progress bar

Unchanged. A timing pattern on one microphone, even against a like moment, does not pass a listener check.
