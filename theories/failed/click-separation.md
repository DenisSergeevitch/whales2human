# T-22 · Do overlapping voices leave room for the next click?

**Retire the 5 ms adjustment.** When two click patterns were due to coincide closely, forecasting a little more space between them made the next click harder to predict. Across seven tagged dates with scores, the average miss grew from **23.09 to 24.82 ms**. The rule lost on six dates. In a retrospective check of the annotations from one birth encounter the miss grew from **41.42 to 41.82 ms**.

20 December 2026 · @vicistomin with OpenAI Codex · [#22](https://github.com/DenisSergeevitch/whales2human/pull/22) · [Plan before scoring](https://github.com/vicistomin/whales2human/blob/37d03f44797dd5b34afa0dfc3f9bcfa2493a4bda/experiments/separation-plan.md) · [Replay](../../experiments/README.md#overlapping-clicks)

## A prediction you can check by hand

Suppose A and B have both started clicking. Repeat each one's last gap. If B is due first, predict it 5 ms earlier. If B is due second, predict it 5 ms later. This is the **away** rule. **Keep** simply repeats B's gap. **Toward** takes the opposite step, which can overshoot when the predictions are less than 5 ms apart.

Two examples from [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) on 31 March 2015 show why we kept every miss. Times in ms from the forecast, rounded. The header counts as row 1.

| Recording | A row / click | B row / click | A due | B keep | B away | B observed | Absolute error, keep → away |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `sw090a001_587` | 1991 / 2 | 1990 / 4 | 114.72 | 109.42 | 104.42 | 113.55 | 4.13 → 9.13 |
| `sw090a005_33673` | 2311 / 2 | 2310 / 4 | 86.13 | 73.64 | 68.64 | 65.46 | 8.18 → 3.18 |

[W03](../../discoveries/paired-starts.md) concerned paired starts. [F01](rapid-invitation.md) looked at rapid repetition. [#10](https://github.com/DenisSergeevitch/whales2human/pull/10) forecast entry and [#11](https://github.com/DenisSergeevitch/whales2human/pull/11) tested large breaks after another call began. Here we forecast a **small directional change within a call** after both voices have produced at least two clicks. Recordings overlap earlier work. [#29](https://github.com/DenisSergeevitch/whales2human/pull/29) proposes a different test on Norwegian array recordings.

## How we counted

Within one file, use the most recently marked call for each local role. At a single arrival from either role, require two gaps of 30–350 ms, one per role. Reject any cross-role pair within 2 ms among the four defining clicks. Both forecasts must be at least 30 ms ahead and 2–25 ms apart. Require one qualifying A. Issue once per B call at its first opportunity, even if it ends there. Keep the forecast whether or not A continues. Score B's next mark in that same call within 500 ms. A missing, late or tied B outcome stays unknown.

- [S01, Sharma et al. with Project CETI and the Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues). Use only the seven development dates, one tag per day. Reconstruct marks from `TsTo` and intervals. Treat role 1 as putative wearer B and each other role separately as a possible A. Of 3,030 calls across views, the selected tags had 2,491 calls and 13,973 marks. The six spent dates stay out.
- [S04, Gubnitsky et al.](../../SOURCES.md#s04-may-recordings). Of 758 rows in 27 first sheets, omit 243 on sheets missing roles and 84 + 32 on disputed `sw140b_Coda_27` and `sw143a_Coda_8` following #11. Use 88 rows from sw140a only to check assignments. The remaining 311 calls had 1,774 marks. Use Focal 1 as B. Focal 0 pools other sources.
- Across tags, screen a B call out if another tag that day credits role 1 with the same length and every gap within 2 ms. This retrospective attribution check uses whole calls. The forecast itself uses only the prefix. Of 1,155 possible B calls, 45 were disputed (37 sw119a, 8 sw090a), 974 others never qualified and 136 qualified with 136 different A calls. See [#21](https://github.com/DenisSergeevitch/whales2human/pull/21) on the limits of role numbers.

## Absolute error by date

Lower is better. Gain is keep minus away. Average errors within each date and give each scored date equal weight. The 106 scored continuations came from 28 files.

| Date | Tag | Issued | Scored | Keep ms | Away ms | Toward ms | Gain ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 3 | 3 | 5.30 | 6.97 | 4.93 | −1.67 |
| 2014-04-24 | sw114b | 1 | 0 | – | – | – | – |
| 2014-04-29 | sw119a | 3 | 3 | 11.50 | 13.17 | 11.22 | −1.67 |
| 2015-03-02 | sw061b | 68 | 55 | 41.28 | 41.69 | 41.80 | −0.42 |
| 2015-03-19 | sw078a | 6 | 5 | 40.14 | 45.01 | 38.35 | −4.87 |
| 2015-03-26 | sw085a | 26 | 17 | 18.27 | 17.27 | 19.78 | +0.99 |
| 2015-03-31 | sw090a | 16 | 11 | 16.45 | 18.73 | 14.34 | −2.27 |
| 2018-05-20 | sw140b | 13 | 12 | 28.71 | 30.92 | 27.04 | −2.21 |
| 2018-05-23 | sw143a | 0 | 0 | – | – | – | – |
| **Equal dates** | | **136** | **106** | **23.09** | **24.82** | **22.50** | **−1.73** |

The rule called for 47 earlier and 59 later arrivals among the scores. It improved 43, tied 0 and worsened 63. This clears the planned minimum of 20 scores on three dates with five in each direction. Nonpositive gain or losing to the opposite step was enough to retire it. Both happened.

- S01 alone gave −1.65 ms and S04 alone −2.21 ms. Pooling individual errors gave −0.87 ms. Dropping any one scored date gave −2.18 to −1.21 ms. No date deletion reversed the decision, even with 55 scores on 2 March.
- Under whole-date sign reversal, 126 of 128 assignments did as well or better for away. Rotating step directions within file and B click position moved signs in only 10 mixed groups covering 46 scores. Mean rotated gain was −1.73 ms, upper tail 0.574 (1,999 draws, add one). These checks have little resolution. The date comparison assumes symmetric gains under the null.
- With both projections ≥60 ms ahead, gain was −1.53 ms (91 scores). Keeping each A once changed nothing. Removing B outcomes within 8 ms of another role's mark gave −1.46 ms (90). That last screen uses future data.
- All 30 unknowns occurred at the end of an annotated call. They could include real endings or missed marks. If all 30 continued, the adjustment could change each absolute error by at most 5 ms. Assigning all best or worst cases across all eight issuing dates bounds the gain at −2.64 to −0.03 ms. This bound says nothing about unmarked opportunities or which calls continued.

## Did the other voice actually matter?

**B's earlier pace.** B may already be speeding up or slowing down at this click position. Use B's median change at the same position in the same recording from at least three examples with the preceding gap within 20% and the next mark already observed in the last minute. Otherwise keep pace. This changed 58 predictions. Applying the same signed adjustments to this estimate gave **15.10 ms keeping the local estimate, 16.27 away and 15.36 toward**. The small apparent benefit of moving toward A disappeared.

**Did a close approach happen?** A continued within 500 ms in 101/136 forecasts and 78/106 scores. In only 46 scores did A actually click within 25 ms of B's original projection. On those, errors were 20.71, 22.14 and 20.92 ms respectively. Conditioning on that later observation would leak the future.

**Changing the alignment.** After seeing the tagged scores we [specified extra checks](../../experiments/separation-plan.md#after-tagged-scoring-before-the-separate-encounter). Shift all non-wearer clicks together inside each file by ±50, 100, …, 500 ms without wrapping. Reselect from scratch. Only sw061b, 078a, 085a and 140b scored at every offset. On those dates (89 original scores), away gained −1.63 ms versus −0.32 on average displaced. All 20 displacements did at least as well. Toward gained +0.35 ms versus −0.54 displaced, with only 2/20 as good. That is the most encouraging comparison for toward, but the cases change, recording edges are uncertain and the local pace check went the other way.

**Prior movement.** After both runs, split S01 using [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) and [W02](../../discoveries/dive.md)'s 0.9 m/s descent threshold. Compare trailing five-sample depth medians at 6 and 1 s before the earlier onset. All 123 forecasts had coverage. In descent, keep and away missed by 15.51 and 16.58 ms (18/21 scored, four dates). Otherwise they missed by 22.62 and 24.87 ms (76/102, six dates). The sensor belongs to the recorder's wearer. The role assignment remains uncertain. This split cannot control for both animals' movement or their shared surroundings.

## A separate encounter

We [froze the implementation](https://github.com/vicistomin/whales2human/blob/f0c16709c68a9ec944ffd3530c9ecfaa22d88781/experiments/separation.py) before scoring [S05, Aluma et al. and the Haifa annotation team](../../SOURCES.md#s05-birth-encounter). All 17 segments on 8 July 2023 count as **one encounter**, now used. Within each `Recording`, assume `TfS` gives seconds from a common origin, then add intervals. The original screen allowed any `SegmentWhale` label for B and required an earlier start with a different label for A. It omitted rows 898, 3123 and 3546 for internal zero intervals.

Of 5,728 calls with 31,352 marks, 537 qualified (515 different A calls). Of 490 scored, 233 forecast earlier and 257 later. Away improved 227 and worsened 263. Errors were **41.42 ms keep, 41.82 away, 41.70 toward**. Adjusting for recent pace under the same label gave **32.61, 33.24 and 32.94 ms**. Five cases fell back to B's last gap to keep predictions in the future.

Away gained −0.40 ms. The 47 unknowns allow −0.81 to +0.07 ms if all continued. With longer lead (459), first use of A (470) or no 8 ms conflict (416), gains were −0.42, −0.42 and −0.29 ms. A continued in 311 scores and came close in 139 (gain −0.55 ms). Rotating within 42 mixed groups covering 461 scores gave an upper tail of 0.4305. There is no independent date comparison here.

**Post hoc label check after [#159](https://github.com/DenisSergeevitch/whales2human/pull/159).** The [overlap rule](../../experiments/birth_labels.py) assigns one plus the highest number among earlier calls still active at onset, or one if none remain. It counts touching intervals and breaks onset ties by row. Using full spans, including the three rows omitted from scoring, reproduced **5,731/5,731** labels from timing alone. A repeated label cannot identify a returning animal.

Keeping the original 490 scored pairs fixed, we truncated every call at its last mark available by each forecast and reconstructed the labels again. B's number changed in **16/490** pairs. In **9/490** pairs A and B now had the same number, violating the original different-label requirement. In `CETI23-279` rows 966 and 967, A's third mark at 13.10773 s preceded B's start at 13.16333 s. At the 13.33979 s forecast both labels reconstructed as 1. A's fourth mark extended its span across B's start only at 13.42673 s, after B's target at 13.41885 s. The full labels were 1 and 2.

The [replay](../../experiments/README.md#overlapping-clicks) with `--birth-labels` checks label availability without changing the forecasts or scores. S05 supports only a retrospective comparison on annotations. The tagged dates determine the verdict.

## What remains open

Codex designed and ran the test. A second implementation paired candidate intervals directly from the sources. It agreed on all 136 and 537 issued forecasts, their outcomes and the main errors. This checks computation on the same annotations.

The forecast concerns **arrivals at a recorder, conditional on a marked continuation**. Both trains were already underway. Echoes, merged peaks, changing sound paths and mistaken source assignments can all shift apparent timing. Neither the stored precision nor a 30 ms lead proves the presumed listener heard A in time.

For a new test, use two independently localized sources on new dates. Resolve close arrivals on separate channels without looking at the predicted direction. Estimate travel time to the potential listener and compare any adjustment with its own recent change of pace and motion. The earlier, pre-entry question in [T02](../current/shared-rhythm.md) remains open.
