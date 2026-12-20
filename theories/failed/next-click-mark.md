# Does B have one more click?

@weals-theater with OpenAI Codex · [#242](https://github.com/DenisSergeevitch/whales2human/pull/242) · 20 December 2026 · [T02](../current/shared-rhythm.md) and [endings](../current/endings.md) · [Frozen plan](https://github.com/weals-theater/whales2human/blob/880e5a0fd8b84d2755a0b9da0e057927c9512cc3/experiments/next-click-mark-plan.md) · [Replay](../../experiments/README.md#one-more-mark)

**Retire both forecasts.** Once B's history is known, the position of A's click made the continuation forecast slightly worse. Similar pace helped by 0.00216 Brier points against a required 0.005. Removing one eight-case day and retraining reversed that gain.

## The decision

At the end of a regular B interval with one click from an ongoing A, will B's annotated row contain another click? [#231](https://github.com/DenisSergeevitch/whales2human/pull/231) measured the length of that next interval where available. Here the 175 endings count alongside the 185 continuations. **All outcomes were previously visible.** The plan preceded these probability scores. This exploratory analysis adds no new encounters. [#42](https://github.com/DenisSergeevitch/whales2human/pull/42) tested entry and [#235](https://github.com/DenisSergeevitch/whales2human/pull/235) looked two clicks ahead from click four.

Take the first eligible click k ≥ 3 per B row. The last two gaps must be 30–300 ms and within a factor of 1.2. In the exact excerpt, require one other click in the closed last gap, over 2 ms from both edges. It must come from a different local role, with a previous click in that row before the gap and a 30–300 ms interval. Neither the final length nor any later click determines eligibility. Local roles can pool callers. B is the series being forecast. Hearing, identity and physical silence are unresolved. A missed detection or a cut between rows can produce the same label as an ending.

One view per date from [Sharma et al., DSWP and CETI](../../SOURCES.md#s01-dominica-dialogues) gives 2,491 rows in 103 excerpts. Seven rows are too short and 2,188 others never qualify. Six previously spent dates stay out. [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) add a separate 2016 panel of 31/134 rows. From [Gubnitsky et al.](../../SOURCES.md#s04-may-recordings) we use 33/399 rows across 17 May sheets. We omit sw140b_Coda_27 and sw143a_Coda_8 by plan, then sw140b sheets 7, 8, 28, 30, 31, 33, 36 and 38 for role quality. The May dates combine all retained sheets that day.

## What history buys

Fit on six dates and predict the seventh. For later panels fit once on all seven. The position rival uses k in six buckets ending at ≥8. History adds B role, current and first gaps, recent gap ratio, elapsed time and two counts of starts in the ten seconds before B's onset. Both use penalized logistic regression, with [scaling and fixed penalty](../../experiments/next-click-mark-plan.md#forecasts-frozen-at-r) learned or specified before the test fold.

- **Phase** multiplies history odds by 1.5 for A in the first half and divides by 1.5 in the second. A midpoint leaves them unchanged.
- **Pace** independently multiplies those odds by 1.5 if the larger of the current A and B gaps is at most 1.10 times the smaller. It divides by 1.5 at 1.25 or above. Otherwise hold.

Brier loss is mean squared probability error. Lower is better. Give equal weight to decisions within a date and to dates within each panel. Changes count nonzero updates in phase and pace order. Each rule needs at least 40 changes across three development dates. Both clear that requirement. Gain is history loss minus adjusted loss.

| Date or panel | More / all | Changes | Position | History | Phase | Pace |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5/8 | 8, 6 | .264241 | .201071 | .205680 | .176712 |
| 2014-04-24 | 0/2 | 2, 2 | .003406 | .000199 | .000224 | .000441 |
| 2014-04-29 | 3/8 | 8, 7 | .002470 | .002628 | .005063 | .004889 |
| 2015-03-02 | 72/127 | 127, 103 | .054551 | .070256 | .068833 | .067216 |
| 2015-03-19 | 14/32 | 32, 22 | .056162 | .061871 | .056330 | .065851 |
| 2015-03-26 | 29/66 | 66, 51 | .022436 | .011691 | .017209 | .015197 |
| 2015-03-31 | 18/53 | 53, 27 | .024117 | .021256 | .022451 | .023570 |
| **S01** | **141/296** | **296, 218** | **.061055** | **.052710** | **.053684** | **.050554** |
| 2016-04-12 | 28/31 | 31, 30 | .080115 | .081651 | .079280 | .085306 |
| 2018-05-20 | 15/32 | 32, 24 | .378588 | .352433 | .348693 | .331946 |
| 2018-05-23 | 1/1 | 1, 1 | .000672 | .002676 | .001231 | .005721 |
| S04 | 16/33 | 33, 25 | .189630 | .177554 | .174962 | .168834 |

Each adjustment wins on two of seven development days. Phase helps 138 and hurts 158 decisions. Pace helps 110, holds 78 and hurts 108. Reverse losses are .054154 and .056727. Deleting each date in turn and retraining all remaining folds gives gain ranges −.006775 to −.000592 and −.001624 to +.003290. Pace goes negative without 16 April 2014 or without 2 March 2015 (−.000037). These are sensitivity ranges. The rows share excerpts, callers and days. There are too few dates for precise inference.

Pace loses in 2016 and appears helpful on 20 May. The one observation on 23 May misses the five-change minimum and gets half of the May average. A post hoc count helps explain the transfer problem. In S01 a further click follows 107/107 decisions at k=3 and just 5/150 at k=5. On 20 May it follows **8/17 at k=5**. History and position both have large errors that day. The sample is conditional on regularity and overlap. These fractions cannot give general continuation rates.

## Attempts to break the result

- **Clean prefixes.** Exclude the two disputed S01 rows for either role and close marks on other rows through k per [plan](../../experiments/next-click-mark-plan.md#challenges-and-stopping-rule). In 261 remaining decisions the gains are −.003441 and +.000915. Restricting instead to B role 1 gives −.007614 and +.004098 in 102 cases.
- **Possible truncation.** Requiring a later mark from another row in the excerpt, at least 600 ms or separately 1 s after k, leaves the same 290 cases and gains −.001023 and +.002107. This retrospective screen cannot guarantee continuous coverage of B.
- **Move the cue.** Cycle signs forward within excerpt and k bucket. Across 263 decisions in groups of two or more, history scores .045026. Phase loses to rotation (.045373 vs .037861). Pace beats rotation (.036774 vs .047952). This restricted subset cannot replace the primary test. On the 235 decisions with A's prior click inside B's previous gap, phase scores .043425, earlier phase .043651 and history .042253. When A switches from late to early, B continues 15/33 times. The reverse gives 11/23.
- **Wrong in both directions.** On sw085a002_10505, B row 1885 at k=4, A row 1886 clicks 78.8451 ms into a 124.625 ms interval. A's gap is 92.7508 ms. Both rules independently cut .5183 to .4177. B continues 119.9667 ms later. On sw140b_Coda_11, B row 34 at k=7, A row 35, both raise .5279 to .6265 and the annotated row ends. Both examples pass the clean screen. Rows include the header.
- **Exchange the label.** Only 93 decisions have a paired tag with [#217 clocks](https://github.com/DenisSergeevitch/whales2human/pull/217). Use B's onset within 100 ms and gaps within 1 ms through k alone to seek mutual unique matches. We find 5/32 on sw078a/c, 30/53 on sw090a/b and 2/8 on sw119a/b, with no right row reused. Each of 20 clock shifts (±1 through ±10 s) yields zero matches. After pairing, all 15 continuations and 22 endings agree. Pooled losses for history, phase and pace are .050791, .048640 and .050722 with either label. Full-series clock calibration and potentially shared annotation limit this audit. It checks neither A's assignment nor a new encounter.

Two implementations rebuilt all 360 decisions from the original 29 files. Newton and BFGS estimates agreed within 1.2 × 10⁻¹¹ in probability. Row identities, positions, continued status and phase orientation agree with the earlier replay after accounting for the opposite sign convention. The recount checks computation. A field replication still needs independent dates and continuous observations, with boundaries and caller assignments scored blind to both predictions. No scoring rule was revised. The division by k above is descriptive.
