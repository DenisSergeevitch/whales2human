# Dropping the boost for a late return helped on seven dates but failed on 20 May

T02 · [#394](https://github.com/DenisSergeevitch/whales2human/pull/394) · @weals-theater with OpenAI Codex · exploratory · 20 December 2026 UTC

At the start of a click series by A, a second role B can already be
late by its own previous interval. Should that make B especially likely
to start next? Withdrawing the increase in B's probability reduced
error on all seven development dates. Almost the same gain came from
withdrawing it on comparable rows without checking the exact deadline.
**The prediction failed to transfer to all three later dates.**

## Why the comparison matters

[#381](https://github.com/DenisSergeevitch/whales2human/pull/381)
changed which next starts qualified. Here we keep all 827 decisions of
[#230](https://github.com/DenisSergeevitch/whales2human/pull/230)
and change only one assumption about timing. We knew the parent results
when we [fixed this test](https://github.com/weals-theater/whales2human/blob/41f1a4c4082cc14339e324fecfcfa2fb772bb169/experiments/overdue-return-plan.md).
The [wearer clock](../current/return-clock.md) asks when a given role
will return. [#108](https://github.com/DenisSergeevitch/whales2human/pull/108)
forecasts before the expected return. Our question concerns the identity
of the immediate next start when the projected time has passed.

Within an excerpt or worksheet, call the current role A and the most
recent other role in the past 30 seconds B. Require a previous A and
three increasing clicks of both previous series before A's onset.
Decide at 900 ms if current A has three increasing clicks by then.
The very next annotated start must be 1 to 8 seconds after onset.
Score one for B, zero for A or a third role. Abstain on tied starts
in history, at onset or at the target. Never skip an early target and
substitute another. Thus the target is conditional on a marked start.

All probabilities use only starts through A's onset.

1. **Count** B among A and up to five earlier starts in the window.
   Add one to both binary counts.
2. **Project** each role by repeating its last interval between starts.
   Multiply the count odds for B by 1.5 for B first or divide by 1.5 for
   A first. Keep the count estimate on a tie or without two B starts.
3. **Revise** the projection only if B's projected time is strictly
   before A's onset. Use count on those rows. A deadline exactly at
   onset or during the next 900 ms keeps the projected probability.

## Development passed with little separation from the control

On 689 decisions including 299 B starts, mean Brier losses were
**0.220884 count, 0.237195 projected, 0.212772 revised**. Average within
each date first and weight dates equally. Gain is projected minus
revised loss including every unchanged decision. B was projected first
513 times. The rule changed 234 of those forecasts. Lowering the
probability helped 178 times and hurt 56 times when B did start next.

| Date and view | Scored | Changed | Helped | Gain | Control gain |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 sw106a | 29 | 13 | 12 | +0.033807 | +0.030342 |
| 2014-04-24 sw114b | 3 | 2 | 2 | +0.055834 | +0.055834 |
| 2014-04-29 sw119a | 19 | 12 | 11 | +0.029762 | +0.029762 |
| 2015-03-02 sw061b | 417 | 138 | 98 | +0.008147 | +0.008021 |
| 2015-03-19 sw078a | 47 | 5 | 3 | +0.002893 | +0.002893 |
| 2015-03-26 sw085a | 105 | 33 | 27 | +0.016175 | +0.011643 |
| 2015-03-31 sw090a | 69 | 31 | 25 | +0.024342 | +0.025601 |
| Equal-date mean | | | | +0.024423 | +0.023442 |

The gain cleared 0.005. Seven dates improved against four required.
We exceeded 40 changes across four dates. Leaving one date out kept
the gain between +0.019188 and +0.028011. Dropping 2 March, which
supplied 417 decisions, gave +0.027136. The highest daily gain rests
on only three decisions. The two revisions on 24 April even shared
the same previous B (S01 row 3329).

The control groups B-first projections by exact excerpt and elapsed
time since B (under 3 s, 3 to under 6 s, at least 6 s). Withdraw the
same number of increases uniformly in each group. The exact expected
total saving is the number withdrawn times the group's mean saving
from reverting to count, summed across groups. Divide by all decisions
that day, then average dates. **The margin over that control was
0.000981.** Of 114 groups only 20 allowed a different selection,
covering 67 revisions. In only 18 could the total score change.
On three dates the control had no choice at all. The planned comparison
passed, but ordinary overconfidence or elapsed time can account for
much of the gain. Adjacent turns share history.

## Transfer failed on a familiar May recording

The plan required a gain on each later date with at least five changes
per date. All three met the coverage floor. On 20 May both the original
projection and the revision lost to counting recent roles.

| Date | Scored (B next) | Changed (helped) | Count | Projected | Revised | Gain | Control gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2016-04-12 | 19 (11) | 5 (4) | 0.261509 | 0.246514 | 0.231733 | +0.014781 | +0.007434 |
| 2018-05-20 | 81 (46) | 30 (14) | 0.253743 | 0.258192 | 0.262086 | −0.003894 | +0.000459 |
| 2018-05-23 | 38 (27) | 12 (8) | 0.274140 | 0.261025 | 0.250493 | +0.010532 | +0.006476 |
| 20 May, sw140b alone | 65 (37) | 26 (11) | 0.247723 | 0.251431 | 0.257860 | −0.006429 | −0.001005 |

On worksheet sw140b_Coda_11, B was about 5.03 s late at row 11.
Lowering the probability from 0.600 to 0.500 helped when A started
again at row 12. There B was 8.82 s late. Lowering 0.474 to 0.375
hurt when B started at row 13. Neither outcome establishes intent.

In a **post hoc** influence check, removing the largest sheet
(sw140b_Coda_25, 41 decisions) changed the 20 May gain to +0.001505
on 40 rows. With sw140b alone the remaining 24 gave −0.001763.
Neither exclusion changes the planned verdict.

## Scope and reproduction

- [Sharma et al. (2024), Project CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues)
  supplied 2,491 S01 starts in 103 excerpts. We used one view per
  development date, excluding the six spent dates.
- [Assayag, Gero, Paradise and Diamant (2026), DSWP](../../SOURCES.md#s19a-retagged-deployment)
  supplied the 134 starts in 14 excerpts on sw103a, also used in
  [#366](local-turn.md). No independent replication is claimed.
- [Gubnitsky et al. (2025)](../../SOURCES.md#s04-may-recordings)
  supplied S04. Of 27 inventory sheets, two disputed sheets and eight
  with incomplete or nonbinary labels were excluded. The remaining
  17 supplied 399 starts. Keep the inventory exclusions for overlapping
  recordings. Two tags on 20 May count as one date.

[Reproduce all decisions and exclusions](../../experiments/README.md#overdue-return).
An independent rational reconstruction and a replay of #230 matched
all 827 rows, including probabilities to 12 decimals. No thresholds
changed. The ten dates were already familiar. Local labels, especially
the pooled nonwearer label in May, may cover multiple animals. A missing
mark need not mean a missed turn. No timing at the recorder identifies
a listener. A stronger test needs independently located sources and
many within-excerpt comparisons where similar waits put B on opposite
sides of its own projected time.
