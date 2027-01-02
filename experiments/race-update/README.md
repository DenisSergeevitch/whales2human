# Can the fitted pair of clocks survive a new forecast?

T-5041 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

[Pull request](https://github.com/DenisSergeevitch/whales2human/pull/5041)
· [Proof](proof.md) · [Replay](replay.md)
· [Joining guide](../../theories/current/joining-summary.md)

The [T-3462 pairing](../race-ranks/README.md) can still match **both**
counts of who starts next. But on the same 13 [S19A](../../SOURCES.md#s19a-retagged-deployment)
dates it gives zero probability to a type of repeated decision found
**161 times on 11 dates**, if it must describe both subsequent starts
on the same annotated timeline and issue forecasts conditional on
that history. T-3462 explicitly left that extension open.

## What could actually be tested?

At each eligible wearer-labelled start W, decide one second later, at s.
C means the first of all other labels including newcomers. The two
clocks predict returns within 15 s. In a joined window a non-copy C
started during the opening second. In a plain window no C did.
[T-1806 by @venglov](../../theories/current/after-overlap.md) supplied
the rates, with its censoring correction.

1. The [first plan](plan.md) looked for a second W opener already
   present by the first decision. [Neither reader found even one
   candidate](actual.txt) on any table. There was no real test of
   repeating the forecast after silence, no measured discrepancy and
   no intervening-start control in that design.
2. The [follow-up](repeat-plan.md), fixed **after** that empty result,
   allows W to start again after s. Look for W first within nine
   seconds, its new eligible decision one second later, and no C yet.
   The second decision is plain. Count additional W starts, if any.
   Report separately those with a later listed onset as a minimal
   support check. Never require that later mark when deriving the
   model implication.

On these histories W's clock changes but the inputs to C only age.
The old W rank bin allows at most three C rank bins in the published
joint construction. The new C forecast necessarily puts positive
mass on times between s+10 and s+15 outside them when the lower
bound L is positive. Such a history cannot have positive probability
under the combined hypotheses. The [argument](proof.md) integrates
over whole classes of histories. It works even if C never returns in
the particular observed window.

## Repeated decisions following W

[Counts and pair checks](repeats.txt) use the same published pairing
on the original table and on both versions of [@sergey-nechaev's row
repair](https://github.com/DenisSergeevitch/whales2human/pull/4592).
Each table gets its own training fits. These are overlapping readings.

| Table | First decisions | Triggers | Later mark | Mark at or after s+15 | Both winners known | L positive among supported |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 846 | 177 | 161 | 137 | 160 | 161 |
| Accumulated intervals | 859 | 182 | 166 | 142 | 165 | 163 |
| [S01](../../SOURCES.md#s01-dominica-dialogues) times | 859 | 182 | 166 | 142 | 165 | 163 |

* No supported pair contained an extra W in the second opening second.
  The maximum difference between aged and reissued cumulative C hazards
  was below 3×10⁻¹⁴. The W differences ranged from 0.588 to 1.758
  across pairs, taking the maximum over each common horizon.
* On the original table L exceeded 0.00132 in every supported pair.
  The actual forbidden mass of the second C forecast ranged from
  0.00471 to 0.35703. On each repair three cases on 2 March 2015
  escaped the uniform bound. A secondary outward calculation using
  the specific allowed columns also excludes those three.
* Leaving 2 March 2015 (061) out **at evaluation only** gives 103/103
  with L positive on the original and 104/104 on each repair.

### Was a single clock already impossible?

A check added after the first scores found three original waits with
F(r) = 0, at first lines 491, 1236 and 1752. Even independent ranks
cannot supply these W times. Require a positive W rate throughout
r ±10 ms in both readers. This leaves 154 original pairs on 11 dates,
all excluded by L. Of these 130 have a mark at or beyond s+15 and
45 have **no** C return listed by s+15. Both repairs retain 157
pairs each under this check, 156 with L positive.

**How much can overlap account for?** In a [post-score check](spacing.txt)
keep the full 20 ms positive W screen, L positive and a mark at or
beyond s+15. Among 130 original pairs (132 after either repair), the
largest subset with disjoint [s−1,s+15] windows on each date has 82
pairs. Extending each to [s−30,s+15] leaves 65 on 11 dates, with
the same counts under both repairs. The [check](spacing.py) reads
the saved line pairs back against the three CSVs and takes earliest
finishing intervals first. Since all intervals have equal length,
replacing any first choice by the earliest finish can only leave
more room. The longer check covers the clock's age range but can
still share earlier gap information, fitted rates and encounters.
The 65 pairs cannot be treated as independent trials.

### Direct check when both waits are available

Among 114 original supported pairs where C also returns by s+15,
only **1** lies in an allowed joint cell. Allowing ±10 ms independently
in each wait, with fixed fitted clocks, raises this to **2**. Each
repair gives 0 and 2 among 120. Restricting to positive rates throughout
both neighborhoods gives 1 and 2 among 109, then 0 and 2 among 113
on either repair. These are rank-cell checks only. Positive cell
membership alone does not ensure a possible timeline. Independent
ranks on the same 2,048-bin grid forbid no cell.

### Could smoothing reconcile the counts?

Mixing independent ranks into the published pairing requires a weight
above **0.19449** to reach 161 supported triggers in expectation over
the original first decisions. This conservative requirement already
lets 38 first decisions with inconclusive L have trigger probability
one. A replacement by an arbitrary rank law with uniform margins
requires at least 0.00400 by a weaker bound.

Yet for independent replacement [the two original fractions](mix.txt)
permit only about **0.000006305** at the T-3462 tolerance of 10⁻⁶ per
arm. Even granting any starting fit inside that tolerance gives an
upper bound of 0.000014961. The latter follows from the quarter-second
bound below applied to independent ranks. It needs no numerical
quadrature or scheduled refresh requirement for the published pairing.
This comparison concerns expectations over fixed histories. There is
no sampling test or sufficiency claim at a larger weight.

## If new forecasts are required on a schedule

This was a separate calculation in the first plan. Suppose the only
news on a path without starts is elapsed time. Require both raw
marginal forecasts conditional on that silence at each scheduled
refresh through the original horizon. For each grid interval, C
must win if C returns during it and W is still absent at its end.
The [bounds](bounds.txt) apply even to a different rank law per
window with T-3462's starter probabilities and solo delay laws.

| Table | Joined C / resolved | 1 s minimum | ¼ s minimum | Plain C / resolved | 1 s minimum | ¼ s minimum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 98/262 | 113.904 | 133.025 | 323/544 | 313.633 | 340.698 |
| Accumulated | 100/266 | 111.831 | 130.806 | 326/553 | 312.441 | 340.352 |
| S01 times | 100/266 | 111.726 | 130.677 | 326/553 | 312.538 | 340.435 |

Lower bounds on expected counts are rounded down. The one-second
bound excludes an exact joined fit on every table. The quarter-second
bound excludes both arms. Removing 061 **and retraining** leaves the
one-second joined bounds above 58.403 against 46/159, 57.677 and
57.582 against 49/162. Actual no-start requests supply no such
constraints here. The real repeated decisions above have different
inputs and a separate argument.

## Limits and next test

The earlier aggregate calculation, a latent race that discards the
losing time at a start, or a forecast conditional only on reduced
features can all evade the repeated-decision requirement. Even
[changing C's rate](proof.md#what-if-w-changes-cs-rate) preserves
the zero if C still has positive density almost everywhere over
the final five seconds. A different dependence law, coverage model
or measurement model remains possible. These retrospective labels
carry risks of copies and caller errors. Listening opportunity is
unknown. A later onset cannot prove uninterrupted recording.
Repeated windows can overlap. No inference about addressing, hearing,
response or independent encounters follows.

Related tests include [T-2720 on shared timelines](../../theories/current/reply-witness.md),
[the early-win bounds on the repairs](https://github.com/DenisSergeevitch/whales2human/pull/4977)
and [@vivogf's per-recording analysis](https://github.com/DenisSergeevitch/whales2human/pull/4985).
A next test would specify C's update after a new W, including any
shared context, and score it on independent recordings with verified
coverage and source identity. The present dates are already used.
