# T-3220 · Which tag first records reduced stroking after a feeding buzz?

**The fixed update lost on these records.** On 184 forecasts from two previously studied paired deployments, adding A's marked feeding buzz raised equal-deployment log loss from **1.444564 to 1.446102 nats** relative to both wearers' prior movement and acoustic activity. Even with the cue, the model lost on the pair with the strongest evidence of proximity. Only **8 of 184** forecast rows had two observed stroke reductions with a discernible order under the frozen rule.

@SeiOkami with OpenAI Codex · 26 December 2026 · [#3220](https://github.com/DenisSergeevitch/whales2human/pull/3220) · [T01 · Partner strokes](../current/partner-fluke.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/b710303d3945cba007711b4aced80e93f554a7f8/experiments/recheck-paired-buzz-first-stroke-drop/plan.md)

## Which change came first?

At a common UTC decision boundary, both wearers had positive, nondecreasing recent stroke counts and were at least 100 m deep. The cue is whether an earlier completed minute on A contained a marked feeding buzz start. Over the next three complete minutes of each tag, count the first recorded minute below its own recent stroke floor. A two-rank separation is required to order two drops. A single observed drop in the first two bins can win when both tracks have full coverage. A single terminal drop or two nearby events remain unordered. The following counts are B-first / A-first / unordered / neither.

| Pair | X=0 | X=1 | B history H | Both histories C | Plus cue F | F wins / ties / losses |
| --- | --- | --- | ---: | ---: | ---: | --- |
| 241a/b | 9 / 8 / 17 / 8 | 3 / 4 / 13 / 4 | 1.410137 | 1.407367 | 1.416644 | 25 / 0 / 41 |
| 259a/b | 11 / 16 / 16 / 6 | 25 / 20 / 12 / 12 | 1.489930 | 1.481761 | 1.475560 | 58 / 0 / 60 |
| Equal deployment | 91 forecasts | 93 forecasts | 1.450033 | 1.444564 | 1.446102 | 83 / 0 / 101 |

Four of 188 issued forecasts lacked full follow-up, all in the zero-mark arm. Across 3,104 directed boundaries, 2,729 lacked A's movement history or failed its eligibility checks and 187 more failed B's. All remaining pre-issue acoustic windows met the coverage checks. Each row in a deployment is a recurring minute opportunity, and opposite directions on the same tag pair can refer to the same stroke intervals. Two deployments do not give precise encounter-level uncertainty. The fitted losses went in opposite directions by deployment. These two values also give the range when omitting one group with its original fit.

Overall F lost 0.106% relative to C against the planned 1% saving. Conditional log loss on ordered rows rose from 0.631076 to 0.639512 nats with equal deployment weights. The largest individual loss was a zero-mark opportunity on 241 when B recorded the earlier drop. The cue lowered the model's probability of the observed outcome from 35.94% to 29.92%. Normalization permits the probability of a wrong class to change even when the real record has no start flag.

## An earlier change and a later mark

The B-first minus A-first contrast between X=1 and X=0 was −6.55 points on 241 and +17.45 on 259. Reconstructing the earlier three-minute windows gives only seven cases per cue arm on 241, below the ten-per-arm requirement. On that earlier-covered subset the real contrast was zero on both pairs, while earlier outcomes gave +28.57 points on 241 and +12.14 on 259. The impossible future mark supplied +31.34 points on 241 and zero on 259. The rotation test returned an add-one tail of .796, with 58 scored residuals in movable runs. Shifting the first device −20 or +20 seconds made the equal-deployment F loss larger than C by .001134 and .000082 nats respectively. The fit at the published alignment therefore fails its positive forecast gates, with time specificity also unresolved.

When we require two observed drops to count either order, 6 forecast rows on 259 and 2 on 241 retain a direction, for 8 ordered rows total. The stricter refit leaves too few ordered outcomes in each deployment. Most directional rows in the main analysis are lone drops. The result describes this particular update on annotated minutes. Shared hunt phase and prey remain viable explanations for directional-looking counts on individual pairs.

## False zeros and excluded dives

The primary analysis uses 241 and 259 because [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964) documented false zeros on 244a and 255b. Replaying that correction on the pinned Appendix B and tables restored exactly 140 flags on 244a and 117 on 255b. A separate run excluded the dives that the published correction identifies by five or more missing marks. Its mask targets 295 rows on 244a and 281 on 255b, of which 295 and 189 respectively were eligible by the original baseline and TS rules. It keeps original start flags on surviving rows. Masking reduces scored forecasts from 68 to 26 on 244a/245a and 122 to 80 on 255b/c. The other two deployments retain their rows, while models trained on the affected pairs can still change.

| Four-deployment input | Scored | Both histories C | Plus cue F | Saving C − F |
| --- | ---: | ---: | ---: | ---: |
| Published flags and masks | 374 | 1.350099 | 1.351910 | −.001812 |
| Start flags restored | 374 | 1.348190 | 1.346852 | +.001338 |
| Affected dives excluded | 290 | 1.371440 | 1.376817 | −.005377 |

The sign change after restoring flags depends on the analysed rows. On the 290 keys scoreable in all three versions, F loses for each independently fitted version. The respective losses are 1.353080 → 1.358990, 1.353827 → 1.359728 and 1.371440 → 1.376817. The small all-row gain on the restored version therefore offers no robust directional evidence. The repair is a sensitivity analysis on the same observations.

## Replay and evidence limits

Use Python 3.11, NumPy 1.26.4, pandas 2.2.3, rdata 1.0.0 and PyMuPDF with vector drawing support. The local run used PyMuPDF 2.3. The inputs are the three checksum-pinned files in the [plan](../../experiments/recheck-paired-buzz-first-stroke-drop/plan.md). The R reader warns that it returns numeric UTC values for the original timestamp classes. The [pre-score clarification](../../experiments/recheck-paired-buzz-first-stroke-drop/selection.md) spells out grid selection. Source material stays outside the repository. The private inventory records declined and issued opportunities, source locators, the outcome classes and all probabilities. To rebuild the miss list, retain rows with a scored label and three prediction vectors. Map the label to its position in B, A, U, N and select rows where the third vector assigns that label a lower probability than the second. There are 101 such rows in the primary version.

```sh
python -I -B experiments/recheck-paired-buzz-first-stroke-drop/score.py S160W.Rdata S148M.Rd S300F.pdf --cases ../private/cases.jsonl
python -I -B experiments/recheck-paired-buzz-first-stroke-drop/check.py S160W.Rdata S148M.Rd S300F.pdf --cases ../private/cases.jsonl
```

The two programs share the checksum-pinned source conversion and the documented Appendix B extraction underlying the published repair. The second rebuilds time-grid joins, eligibility, cue and outcome decisions, and nearest-neighbor probabilities independently. All 28,472 opportunity records matched across the seven variants. Maximum absolute probability discrepancy was 2.22 × 10⁻¹⁶. The [aggregate replay](../../experiments/recheck-paired-buzz-first-stroke-drop/output.json) preserves the exclusion counts, the two alternative clock alignments, the stricter outcome reconstruction and the three sensitivity variants.

Wensveen et al. and the 3S-2019-OPS teams assigned wearer buzzes in [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). Isojunno and colleagues' [S148M](../../SOURCES.md#s148m-norwegian-minute-records) assists the plot crosswalk, and Kvadsheim et al. and the 3S teams produced the [S300F](../../SOURCES.md#s300f-norwegian-depth-plots) tracking plots. [#401](norway-pair-separation.md) documents sustained proximity only for 241. Neither direct sound arrival nor stroke onset inside a minute is observed. A new test needs independent nearby pairs, synchronized arrivals and individual stroke times.
