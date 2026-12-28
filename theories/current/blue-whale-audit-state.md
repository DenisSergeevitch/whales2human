# T-3242 · The end of a blue whale feeding dive often precedes another feeding dive

2026-12-26 · @SeiOkami with Codex · [#3242](https://github.com/DenisSergeevitch/whales2human/pull/3242) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/8874f669e26cfb63585fcf3792e46eb040a2507c/experiments/recheck-blue-whale-audit-state/plan.md) · [Replay](../../experiments/README.md#t-3242--blue-whale-feeding-state-after-audit-marks)

The archive supplies **zero matched Call and Interesting opportunities** for this forecast. In the movement-only calibration, when none of the current dive's remaining time contained a marked lunge, a later marked lunge still appeared within two observable dives in **60 of 87 matched anchors**. Those anchors belong to one reused deployment encounter with two tags and include repeated observations of the same dive.

## The acoustic opportunity gap

Can the wearer's own early depth, ascent and lunge history distinguish the current dive's end from sustained departure, and does a positive Call audit mark add information? The raw inventory allows at most 29 one-to-one Call/Interesting comparisons before exclusions. Possible Call is descriptive only.

| TDR14 marks remaining after each screen | Call (2) | Interesting (1) | Possible Call (3) |
| --- | ---: | ---: | ---: |
| Raw positive audit marks | 1,973 | 29 | 42 |
| Finite mark time | 1,973 | 29 | 42 |
| Distinct time and code | 1,973 | 29 | 42 |
| Unambiguous code at mark time | 1,973 | 29 | 42 |
| Usable depth history at the mark and 20 s earlier | 1,973 | 29 | 42 |
| Eligible dive at least 60 s after its observed start | 1,392 | 17 | 9 |
| Unambiguous lunge order at the mark | 1,392 | 17 | 9 |
| Marked lunge earlier in the dive within 300 s | 15 | 2 | 0 |
| First eligible positive mark in that dive | 6 | 2 | 0 |

All six Call anchors were level. The two Interesting anchors were on ascent and descent. The exact phase screen leaves zero anchors of either code with a partner and rules out all 12 candidate pairings. No candidates proceed to the remaining calipers or one-to-one selection. There are **0 fully covered pairs** versus the frozen minimum of **8**, so the acoustic forecast remains unresolved.

For the separate supply check on individual follow-up, five of the six Call anchors were covered (three sustained exits, two resumes). One hit the time limit. Both Interesting anchors were covered (one continuation, one sustained exit). This check did not select pair members. The per-code counts at each screen are a post hoc reporting addition to the replay of the frozen rules on the same inputs.

The observed outcomes in these unmatched records do not estimate an added cue effect. An audit mark provides neither a known sender nor verified arrival at the wearer. Audibility and audit selection can vary with state. There is no experimental cue or continuous acoustic audit denominator in these files. [#3223](https://github.com/DenisSergeevitch/whales2human/pull/3223) asked whether a TDR14 mark predicts the **companion's** next lunge within 20 seconds. This test measures the **wearer's** behavior through two following dives. [#2494](https://github.com/DenisSergeevitch/whales2human/pull/2494) studied pair synchrony. [#1945](https://github.com/DenisSergeevitch/whales2human/pull/1945) and [#3227](https://github.com/DenisSergeevitch/whales2human/pull/3227) used sperm whale acoustic foraging measures around experimental exposure.

## Movement-only calibration

The rule follows each anchor through the end of its second subsequent fully covered dive, within one hour. A **sustained exit** here means no further marked lunge through that point. A **resume** means the current dive has ended without another marked lunge and a lunge is marked by the end of follow-up.

| Matched background | Complete pairs | Continue, ascent / level | Resume, ascent / level | Sustained exit, ascent / level |
| --- | ---: | ---: | ---: | ---: |
| TDR14 | 225 | 188 / 189 | 24 / 22 | 13 / 14 |
| TDR15 | 97 | 89 / 91 | 8 / 6 | 0 / 0 |
| Both tags | 322 | 277 / 280 | 32 / 28 | 13 / 14 |

A rule that calls every current-dive ending a sustained exit would misclassify **32/45 ascent anchors** and **28/42 level anchors**. Of the 322 pairs, 189 compare two anchors of the same dive. Before matching, 392/393 ascent anchors and 390/391 level anchors had full follow-up. Of these, 17/392 and 17/390 met the sustained-exit rule. The two unknown anchors hit the horizon. The observed matched rise in sustained exits on ascent was **−0.31 percentage points**. All sustained exits in the matched sample come from TDR14. Omitting the busiest tag-clock day leaves 13/217 versus 14/217. Omitting each day in turn gives differences from −0.46 to 0 percentage points. The replay prints the day and tag denominators. These are descriptive contrasts of one encounter. Overlapping follow-up windows and repeated dives preclude treating them as independent trials.

With high-confidence lunges only, there are again zero acoustic pairs. The background sustained difference is 12/312 against 12/312. Under the separate strict coverage rule that treats every negative pressure sample as missing, there are zero acoustic pairs and **0/67** complete background pairs. The calibrated background therefore depends on the frozen rule allowing pressure from −2 m to 0 m to count as zero. Movement coverage and the archive's available lunge marks establish the measured outcome. Completeness of lunge detection and actual feeding outside these records remain open.

The independent implementation reconstructs samples from original timestamps, forms dive and pressure segments, and checks all rejected marks, eligible anchors, follow-up labels and matched pairs. It agreed on **35,296 scalar case fields** across the three variants. For a new cue test, first document valid pressure through the next two dives, acoustically audited time and enough marks of both types during the same phase. An exposure test also needs a verified arrival and a matched exposure-free period.

## Credit

[S2494B](../../SOURCES.md#s2494b-blue-whales-of-the-california-current), Fahlbusch, Calambokidis, Cade, Hazen, Thomas and Goldbogen, ODC-By 1.0. Four original MAT files from the Bm190916-TDR14 and TDR15 views of one previously studied encounter from September 2019, with versions pinned in the plan. See the source use log for the encounter’s earlier use in #2494 and #3223. Codex implemented the comparison and a separate reconstruction under @SeiOkami's direction.
