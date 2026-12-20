# T-38 · Does a sixth click predict a sixth in the next voice?

**Retire this forecast.** After a call with a sixth annotated mark, the next voice also had a sixth in **20/57 pairs (35%)**, compared with **37/289 (13%)** otherwise. But similar calls within the same recordings gave about **21** double sixths under rearrangement. Adding the first voice's sixth mark to a forecast based on both openings and recent activity did not reliably improve prediction on other dates.

20 December 2026 · @vicistomin with OpenAI Codex · [#38](https://github.com/DenisSergeevitch/whales2human/pull/38) · [Plan before scoring](https://github.com/vicistomin/whales2human/blob/fa4f9e859f906a8994f6c6bf95c7bf07497b93b7/experiments/sixth-plan.md) · [Replay](../../experiments/README.md#sixth-click)

## What was predictable at click five?

Call the earlier voice A and the next one B. Take consecutive starts in the same file from different local roles, 50 ms to 6 s apart. Never skip an intervening start. Both calls must reach five marks. A sixth means a mark in the same call within 400 ms of its fifth. Predict at **B's fifth annotated mark**, only when A's window has already closed by at least 100 ms. A negative outcome means no such mark in the annotation. Recording coverage, call boundaries and missed clicks remain uncertain.

[W04](../../discoveries/fourth-click.md) showed why B's own acceleration matters. Our baseline uses the first four gaps, elapsed time, last gap relative to the earlier three and W04 sharp opening for **each** voice. It also knows the onset lag, local activity in the 20 seconds before A and B's recent frequency of reaching six over the preceding minute. The second model adds one bit, whether A reached six in time. Neither model uses B's eventual length.

Fit both logistic regressions on all other dates, standardizing predictors on training rows only. Use the same fixed penalty in both. The [plan](../../experiments/sixth-plan.md) gives the formula. Score squared error of the predicted probability against 0 or 1 (Brier score). Lower is better. Average within dates, then equally across dates. Positive gain favors adding A's sixth.

## Nine dates, 346 pairs

| Date and view | B reached six when A did | When A didn't | Baseline | Add A's sixth | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 sw106a | 2/6 | 2/2 | 0.15479 | 0.18510 | −0.03031 |
| 2014-04-24 sw114b | – | 0/12 | 0.00136 | 0.00135 | +0.000005 |
| 2014-04-29 sw119a | – | 0/3 | 0.00980 | 0.00945 | +0.00035 |
| 2015-03-02 sw061b | 5/12 | 15/108 | 0.09842 | 0.09946 | −0.00104 |
| 2015-03-19 sw078a | 0/4 | 4/24 | 0.08106 | 0.08138 | −0.00032 |
| 2015-03-26 sw085a | 4/13 | 3/73 | 0.04186 | 0.04172 | +0.00014 |
| 2015-03-31 sw090a | 0/4 | 0/43 | 0.06306 | 0.06257 | +0.00049 |
| 2018-05-20 sw140b | 7/15 | 11/15 | 0.48457 | 0.48698 | −0.00241 |
| 2018-05-23 sw143a | 2/3 | 2/9 | 0.19838 | 0.19713 | +0.00125 |
| **Totals and equal-date errors** | **20/57** | **37/289** | **0.12592** | **0.12946** | **−0.00354** |

The full tagged fit put a positive coefficient on A's sixth (+0.082 per training standard deviation). Held-out predictions improved in 142 pairs and worsened in 204. Five dates improved, two of them with no positive cue at all. Refitting changes other coefficients too. Pooling pairs gave 0.11227 vs 0.11342. The seven Dominica dates alone contributed a mean gain of −0.00438 and the two May dates −0.00058 under these same fits.

We required at least five dates and 20 examples of each cue and outcome value. There were 57 positives and 289 negatives for each. The planned rule fails on nonpositive gain. A candidate also needed ≥0.005 gain and improvements on at least six dates. **The sign is fragile.** Removing one date and rerunning all fits gave −0.00936 to +0.00014. Omitting either 16 April or 2 March turned the gain slightly positive.

These examples count the header as row 1. The replay counts annotated marks. The timings alone cannot establish that every mark is a distinct click.

- In [S04](../../SOURCES.md#s04-may-recordings) `sw140b_Coda_25`, rows 38 → 39, A's sixth mark followed the fifth by 122.4 ms. B had only five marks. The forecast went from 46.1% to 56.2%, increasing squared error by 0.1033.
- In [S01](../../SOURCES.md#s01-dominica-dialogues) `sw106a002_9999`, rows 3132 → 3133, the first five gaps in each row were at least 37.95 ms. The sixth marks followed the fifth by 38.46 ms for A and 44.57 ms for B. A's window closed 244.89 ms before B started. The forecast went from 85.3% to 87.5%, decreasing squared error by 0.0060.

**A near-coincidence.** In S01 `sw085a001_1851`, rows 1685 → 1686, both reached six as annotated. The forecast went from 32.4% to 34.0%, decreasing squared error by 0.0217. Row 1685 starts with a **0.000004 s (4 µs)** gap. Counting both marks puts the end of A's five-mark prefix 106.8730 ms after onset. Keeping only the earlier mark would move the prefix end and the 400 ms window deadline 46.7375 ms later. The original seventh mark would then count as the sixth, still inside the window. The cue would stay positive, but the opening features would change. The reported probabilities use the original annotations.

## Trying to disprove the result

**How much does the real pairing matter?** Rotate A's sixth-mark labels cyclically within file, A role and five-click span group (below 600 ms or longer). Refit on the other dates and predict each held-out date using its rotated cues. Only 13 groups covering 124 pairs had both cue values. Just 26 of 999 draws performed at least as well as the real cue (add-one upper tail 0.027). This favors real over disrupted pairings, but the displaced cues averaged **−0.00638** gain against baseline. Beating them still left the real cue behind the baseline. Rotations preserve some local structure and can disrupt finer differences in rhythm.

**Why did the raw counts look promising?** In [follow-up checks](../../experiments/sixth-plan.md#after-tagged-scores-before-transfer), the baseline alone expected 16.31 and 34.65 positives in the two groups. Across all combinations of those same rotations the expected joint count was 20.80, range 16–27, with 77.9% at or above the observed 20. Only 100 pairs accounting for six of the 20 joint marks were in groups whose joint count could vary. Removing B's opening features from both models still gave negative gains overall (−0.00300) and on the 240 early pairs refit separately (−0.00594).

**Timing and marks.** B had already started before A's window closed in 97 pairs. Rescoring only the 240 where it closed ≥100 ms before B started gave −0.00185. Requiring a mark in another call at or after B's deadline gave −0.00301 (332). Removing pairs with any defining mark within 8 ms of another role's mark gave −0.00499 (274). This check compares roles and leaves within-row gaps like the 4 µs interval above untouched. The last two checks look ahead and cannot certify continuous coverage or rule out echoes.

**Movement and attribution.** On 300 S01 pairs with [Jacobs et al. pressure data, S06](../../SOURCES.md#s06-depth-and-posture), refitting gave −0.00074 without speed and −0.00077 with prior downward speed in both models. Use the [W02](../../discoveries/dive.md) trailing medians one and six seconds before A starts.

Four pairs in `sw106a004_31356` (B rows 3230, 3232, 3234 and 3236) came after the replay's stop for possible tag release. All four had A's sixth and no B sixth. Their attribution to the wearer is especially uncertain. [After both runs](../../experiments/sixth-plan.md#after-both-runs), excluding these four from training and scoring while keeping May gave **0.112437 vs 0.112271** on 342 pairs. That small gain (+0.000166) falls well below the planned threshold. The pooled gain stayed negative (−0.000125).

## Separate encounter

We froze the [tagged model code](https://github.com/vicistomin/whales2human/blob/73739dbe4ce49b794fc78fc7a639900d1da0e622/experiments/sixth.py) before testing [Aluma et al. and the Haifa annotation team's S05](../../SOURCES.md#s05-birth-encounter). Apply the two models trained on all 346 pairs without refitting. All 17 segments on 8 July 2023 are **one encounter**, now used for this question. Assume `TfS` gives seconds from a common origin within each recording. Sum the intervals and use `SegmentWhale` only within that recording. Any two different tracks can qualify. Keep the starts of rows 898, 3123 and 3546 as barriers because they have internal zero intervals.

B reached six in 14/144 vs 85/1,194 pairs. Errors were **0.05385592 vs 0.05383498** (gain +0.00002094). Predictions improved for 679 and worsened for 659. The early subset gained +0.000058 (745 pairs), the 8 ms screen +0.000011 (1,085). All passed the recording-edge check. The 1,338 pairs share 2,236 calls. This small improvement on one day cannot rescue the tagged rule.

## Counting and limits

- [Sharma et al., Project CETI and the Dominica Sperm Whale Project, S01](../../SOURCES.md#s01-dominica-dialogues). Use the seven development dates only. Reconstruct times from `TsTo` plus intervals. One view per date gives 2,491 calls of 3,030 across views. Role 1 is the presumed wearer B. The [six spent dates](../../experiments/README.md#which-recordings-count) stay out.
- [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings). Of 758 rows in 27 first sheets omit 243 on sheets missing roles, 84 in sw140b 27 and 32 in sw143a 8 following [#11](https://github.com/DenisSergeevitch/whales2human/pull/11). Use 88 sw140a rows only to check assignments, leaving 311. Focal 1 is B and Focal 0 pools others.
- The offline attribution screen flags B when another same-day recorder credits role 1 with all four opening gaps within 2 ms each. This can exclude different whales with similar patterns. See [#21](https://github.com/DenisSergeevitch/whales2human/pull/21). No additional view supplies predictions.

| First reason excluded or retained | Tagged | Birth |
| --- | ---: | ---: |
| Candidate B starts | 1,155 | 5,731 |
| Fewer than five usable B clicks | 56 | 546 |
| Disputed B prefix | 46 | – |
| No unique preceding pair | 55 | 235 |
| Same role | 373 | 2,473 |
| Outside onset interval | 43 | 202 |
| Fewer than five usable A clicks | 118 | 244 |
| A window too late | 118 | 693 |
| Scored | 346 | 1,338 |

The tagged scores cover 692 calls in 57 of 116 files. Codex designed and ran the study. An independent implementation reconstructed all 1,684 pairs and matched both probabilities within 0.00000001. These are reused recordings, including earlier tests of [opening counts](https://github.com/DenisSergeevitch/whales2human/pull/15) and [overlap timing](https://github.com/DenisSergeevitch/whales2human/pull/22).

A sixth mark can simply be part of a longer call. The results cannot establish an intentional addition, a particular listener or what it heard. On new dates, verify tag attachment and separate the two sources on independent channels. Then have a second annotator mark the 400 ms windows blind to the predicted answer. This would test the [boundary problem](../current/endings.md) directly.
