# T-73 · Does a change of pace predict another, in either direction?

**The proposed update missed its target.** The next opening changed after
**1 of 6** changed openings from the other role and **10 of 83** steadier
ones. Adding the cue reduced date-averaged Brier error from **0.088618 to
0.088247**. That gain of **0.000371** fell short of the planned **0.005**.
Leaving out 2 March reversed the gain. Six flags on two dates give little
information about a biological effect.

[@pereponkin, PR #73](https://github.com/DenisSergeevitch/whales2human/pull/73) ·
[Frozen plan](https://github.com/pereponkin/whales2human/blob/968954039a3d562824e99da1c5e79050dd3b8d15/experiments/instability-plan.md) ·
[Replay](../../experiments/README.md#opening-changes) ·
[Sharma et al. 2024](https://doi.org/10.1038/s41467-024-47221-8),
Project CETI and Dominica Sperm Whale Project [S01](../../SOURCES.md#s01-dominica-dialogues)

## What was predictable in time?

[W03](../../discoveries/paired-starts.md) includes entries too early to wait
for the other opening. Here we ask a narrower [T02](../current/shared-rhythm.md)
question about later entries. Unlike [#65](https://github.com/DenisSergeevitch/whales2human/pull/65),
the voices can change in opposite directions. We use the first three clicks
of a call, irrespective of total length. Compare that span with the same
role's previous span. The larger must be at least 1.25 times the smaller.

At role 2's (A's) third arrival, forecast a change in the next annotated
role 1 (B) start 0.1–10 seconds later. An earlier B start disqualifies
that opportunity. Never skip to a more convenient return. The baseline uses
B's own prior change, recency and local call density. Within each history
group, raise the forecast by 0.10 times the difference between A's binary
change flag and its estimated prevalence. Fit all rates on other dates.
The [plan](../../experiments/instability-plan.md) fixes eligibility, smoothing,
clipping and the failure rule. This is a conditional forecast given an
observable return. Missing marks tell us nothing about silence.

Use one deployment per development date, chosen by role 1 count. Neither
other views nor the six spent dates enter training or scoring. The 89 distinct
target rows in 35 REC groups draw on 376 distinct rows with 2,125 annotated
clicks, including history. Calls recur as history. REC groups need not be
separate encounters. These are exploratory reuses of seven recording days.

## What survives the controls?

Positive gain means lower squared probability error. Each date has equal
weight. Rotate the test flags through all other positions in each REC,
keeping outcome order and the trained forecasts fixed. Leave singletons
in place. Of 74 rows in non-singleton groups, just **10 in three groups**
belong to groups with both flag values. The control is weak.

| Date | N | A changes | B changes | Baseline | Updated | Gain | Shifted gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | 2 | 0 | .010401 | .016920 | −.006519 | −.007162 |
| 2014-04-24 | 4 | 0 | 0 | .013301 | .012027 | .001274 | .001274 |
| 2014-04-29 | 3 | 0 | 1 | .243261 | .243001 | .000260 | .000260 |
| 2015-03-02 | 44 | 4 | 8 | .169904 | .167541 | .002364 | −.001018 |
| 2015-03-19 | 12 | 0 | 1 | .086323 | .084119 | .002204 | .002204 |
| 2015-03-26 | 13 | 0 | 1 | .083842 | .081864 | .001978 | .001978 |
| 2015-03-31 | 7 | 0 | 0 | .013294 | .012256 | .001037 | .001037 |
| Equal dates | 89 | 6 | 11 | .088618 | .088247 | .000371 | −.000204 |

The update won on six dates, but on five of them there was **no flagged
call**. Simply lowering the probabilities helped. Deleting one date and
refitting gave gains from −0.001080 (without 2 March, 45 left) to +0.001426
(without 16 April). This range measures influence, not a confidence interval.
The planned near-copy screen excluded zero cases.

## Where the forecast went wrong

Of 1,033 A starts, exclude in order 485 without history, 2 with unusable
input, 180 with unfinished history, 177 with competing starts and 57 repeat
forecasts for the same last B. Of 132 remaining, 33 lacked follow-up and
10 had too little lead. No target ties or malformed targets. At a 0.5
threshold both forecasts missed every change and made no false alarms.
The 11 misses (A → B, header counts as line 1) were 15→17, 35→38, 52→53,
213→214, 327→328, 744→745, 887→888, 1256→1257, 1318→1320, 1800→1803 and
3417→3419. The primary metric uses probabilities, not this threshold.

Only 52→53 had both changes. A's opening shrank from 596 to 184 ms
(rows 49 and 52), while B's expanded from 89 to 555 ms (51 and 53).
B started 137.275 ms after A's third click, during A's 21-click call.
The other flags were 129→130, 180→181, 236→237, 3134→3136 and 3138→3139.
For instance 3134 left 2.75 seconds of lead but B's span stayed near 86 ms.

**Post hoc overlap check.** After seeing 52→53 we [recorded a separate
audit](https://github.com/pereponkin/whales2human/commit/62e1c0d).
Dropping all ten B starts during A's call left **0/4 vs 10/75** and
a refitted gain of **−0.001030**. This uses future duration. It cannot
serve as a live filter or establish that any particular label is wrong.

## What remains open

The input supplies local labels independently of this scoring rule. We
did not verify individuals, echoes or direct paths from audio. The warnings
in [#21](https://github.com/DenisSergeevitch/whales2human/pull/21) and
[#71](https://github.com/DenisSergeevitch/whales2human/pull/71) matter even
on one tag. We used the reported decimal times on one recorder. Actual
arrival uncertainty and propagation to B are unknown. No motion data enter
this comparison. A shared activity change or a pooled voice could explain
the coincidence.

Codex independently enumerated consecutive B triples from the source,
looked backward for eligible A pairs and recomputed rates as fractions.
All 89 sets of five row IDs, flags, outcomes and probabilities agreed to
the displayed precision. This checks arithmetic on the same recordings.
Retire this particular update. A stronger test needs independently localized
voices, concurrent motion and both changed and steady openings within many
new encounters.
