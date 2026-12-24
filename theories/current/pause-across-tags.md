# Does a short gap on one recorder flag a change of voice on the other?

[T-1316](https://github.com/DenisSergeevitch/whales2human/pull/1316)
by @Doma-Sapiens with OpenAI Codex, 22 December 2026.
[Plan before scoring](https://github.com/Doma-Sapiens/whales2human/blob/3794389f018e9d26f6a91af60f569dd11b0345f5/experiments/pause-across-tags-plan.md)
and [replay](../../experiments/README.md#pause-across-tags).

**Yes for local labels, with an important limit.** At 250 paired
starts, both recorders put the gap on the same side of 2.5 seconds
every time. They disagreed on whether the voice changed 13 times.
The rule scored 77.39% against 69.10% for local shifts, averaging
five dates equally. Exchanging recorders gave exactly the same
accuracy as scoring on each recorder alone. For calls that had
clearly finished before the next start, the gain fell below our
5 percentage point bar.

## Why link only the current call?

[Schulz et al.](../../SOURCES.md#s-schulz-2008) studied overlaps and
matching codas. [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
studied dependencies between call sequences. On these annotations,
[@kolascoco](pause-and-role.md) found a pause effect at known starts.
[@ashtukaturov](https://github.com/ashtukaturov/whales2human/blob/5cbe02c38e5422a171226a4fc8ddacd0afb2a0c8/theories/current/shared-pause.md)
reported a flattening near 2.5 s after scoring. We took that cutoff
as given. [#1262](https://github.com/DenisSergeevitch/whales2human/pull/1262)
asks whether recent repeats modify timing effects.

Requiring [two consecutive linked calls](switch-flag.md) can remove
cases where a recorder marks a different history. We link one target
and keep both histories as recorded, including intervening calls
seen on just one side. This avoids having to [translate role numbers](../failed/role-permutation.md)
or [identify a wearer](../failed/role-one.md).

## One prediction per view at an observed onset

Within each tag and REC take the immediately preceding start within
10 s inclusive. Abstain on tied starts or after a tie. Reconstruct
clicks from TsTo and successive positive intervals up to the declared
count, stopping at the first missing or future click. Require two
visible clicks and a positive time since the last visible one.
This gap can occur **inside** a call. It need not be silence.

If the gap is under 2.5 s, predict that the other tag's local Whale
label changes from its own immediate predecessor. Otherwise predict
a repeat. Reverse the tags and give both directions half weight.
No labels enter the decision. The target start is already known.

The [Dominica Sperm Whale Project recordings retagged by Assayag,
Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment)
give 3,933 rows and 22,365 declared clicks on 23 tags in 233 excerpts.
We used all [14 dates](../../experiments/pause-across-tags-plan.md#one-reused-sample),
including the six already used for F04. No fitting, fresh holdout
or replication. [Other views and annotations](../../SOURCES.md#which-recordings-overlap)
share the encounters. The 3,177 decisions include 1,430 short and
1,747 long gaps. We excluded 233 first starts, 21 tied or immediately
following a tie, 78 beyond 10 s and 424 without a valid gap. All
Whale values were positive. We did not require Focal or attachment.
This differs from the selection and task in #1246 and
[#1268](https://github.com/DenisSergeevitch/whales2human/pull/1268).

Only evaluation uses later evidence. We reused
[@weals-theater's timing helpers](../../experiments/pulse_portability.py)
and the [#1271](https://github.com/DenisSergeevitch/whales2human/pull/1271)
link rule. Of 3,863 complete rows with at least four clicks, same-day
cross-tag pairs with equal counts and every interval within 2 ms gave
366 candidates. Requiring one partner overall and untied onsets left
307. Corroborating the offset to 100 ms with another such pair within
60 s on both clocks left 304 distinct targets. Neither side qualified
for a gap on 52, only one did on two (both short), leaving 250. This
selects distinctive, well-marked sequences. Other starts may differ.

## Comparison and errors

Within each tag pair and pair of REC values, keep the flags and
rotate the opposite outcomes through every offset including zero.
This keeps local rates and circular runs among scored starts. For
n starts, w short gaps and y changes, the mean correct count is
`(w*y + (n-w)*(n-y))/n`. Average both directions within date, then
the dates. A wrong switch and a missed switch cost the same.

| Recording date | Links | Scored | Informative | Correct directions | Accuracy | Rotated | Gain in points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 71 | 64 | 30 | 108/128 | 84.38% | 78.33% | +6.04 |
| 2015-03-19 | 12 | 8 | 0 | 10/16 | 62.50% | 62.50% | 0 |
| 2015-03-31 | 172 | 138 | 108 | 217/276 | 78.62% | 61.29% | +17.33 |
| 2015-04-01 | 40 | 33 | 28 | 50/66 | 75.76% | 57.67% | +18.09 |
| 2016-05-12 | 9 | 7 | 0 | 12/14 | 85.71% | 85.71% | 0 |

Only 17 of 38 cells allow variation in both flag and opposite
outcome in a direction. Rotations can change the score in all 17.
The other 84 targets stay in the comparison. Support exceeded
the planned 50 targets on three dates and 20 informative targets
on two dates. Always predicting a repeat scored 71.18% and beat
the rule on three dates. Even an optimal joint rearrangement
within each cell could reach only 78.60% given these margins.

The gain of **8.29 percentage points** passes the planned 5 point
criterion. Dropping any one date leaves +5.84 to +10.36 points.
Only three dates can move the score relative to rotations. The range
measures influence. Adjacent events share calls, some wearers recur
across dates and two directions on the same call are dependent.
Treating the 500 directions as independent trials would be wrong.

| Both flags | Targets | Both labels change | One changes | Neither changes |
| --- | ---: | ---: | ---: | ---: |
| Short | 70 | 55 | 4 | 11 |
| Long | 180 | 34 | 9 | 137 |

That gives 114 hits, 26 false alarms, 77 misses and 283 correct
repeats across directions before date weighting. Perfect agreement
on the flags makes within-date accuracy identical after exchanging
sides. It cannot resolve a label dispute.

- On 29 April, CSV lines 3510 to 3511 and 3605 to 3606 both change
  after about 2.68 s. The rule misses both. The next starts at lines
  3512 and 3607 repeat after about 2.22 s. Both warnings are wrong.
- On 31 March, lines 2046 to 2047 change locally while 2331 to 2332
  repeat after about 7.51 s. Even the predecessors link. Seven of
  13 disagreements occur with linked predecessors, six without.
  Eleven disagreements come from 31 March and two from 19 March.

## Where the gain weakens

Recompute the reference in each planned subset. None changes the
primary verdict.

| Subset | Targets | Accuracy | Rotated | Gain in points |
| --- | ---: | ---: | ---: | ---: |
| Predecessors linked to each other | 184 | 76.05% | 71.71% | +4.35 |
| Other predecessors | 66 | 80.86% | 72.34% | +8.52 |
| Both complete before the new starts | 220 | 74.70% | 70.67% | +4.03 |
| No row reused across transitions | 160 | 72.40% | 64.59% | +7.81 |

Failure to link does not establish different histories. For 42 of
the 66, gaps agree to 2 ms. Even at lines 1456 and 1471, where they
differ by 3.47 s, both are long. The last check greedily keeps the
earliest available transitions on the first tag without sharing a
row in either view. It leaves shared encounters.

**All 29 targets with preceding clicks continuing past the onset
on both tags were short and changed role on both.** One more target
had an incomplete predecessor on one side (line 3641). Removing these
30 retrospectively changes both the sample and the control. The gain
on finished calls misses the bar and always repeating scores 76.83%.
Calling the full result an effect of quiet time between calls would
therefore be misleading.

Short gaps may reflect recovery, local rhythm or an annotation rule
that separates overlapping voices. Shifts preserve excerpt rates but
break local timing. They cannot separate these explanations. Full
targets and nearby calls help select pairs. Echoes, propagation,
clocks and shared boundaries could affect both views. No waveform
check, independent source position, listener, hearing or response is
established. Missing marks cannot establish silence.

**Next test.** Freeze this rule on fresh continuous encounters with
independently timed direct arrivals and localized callers, with the
second team blind to the first. Score completed predecessors separately,
match both callers' recent pace and keep cases where views disagree.
A gain confined to overlaps would count against an explanation based
on an interval of silence.

Codex wrote the plan, analysis and report. A separate SQL and decimal
recount from the CSV checked all paired rows and gaps, the label
transitions, explicit rotations, optimal permutations and date deletions.
The [tests](../../experiments/test_pause_across_tags.py) replay all
3,933 decisions or abstentions with future marks removed. After the first
score we added agreement counts, completion flags and checks. No cutoff,
selection rule or score changed.
