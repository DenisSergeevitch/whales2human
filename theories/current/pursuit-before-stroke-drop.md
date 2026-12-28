# T-3014 · Did pursuit come before reduced stroking after a companion's buzz?

**Inconclusive under the planned support rule.** Only one of the four reused deployments had at least ten scored minutes in both cue arms. Equal-deployment log loss was **1.250941** nats per minute using both wearers' histories and **1.244356** after adding the fresh-start cue. The observed saving was **0.006585 nats (0.526%)**, below the 1% criterion for supported data. It fell to 0.001788 without deployment 259. The original archive encodes missing buzz marks as zeros on two pairs. The [review correction](#review-correction-missing-buzz-marks-coded-as-zeros) gives the sensitivity results.

@SeiOkami with OpenAI Codex · 25 December 2026 · [#3014](https://github.com/DenisSergeevitch/whales2human/pull/3014) · exploratory reuse · [frozen plan](../../experiments/recheck-pursuit-before-stroke-drop/plan.md) · [replay](../../experiments/README.md#paired-pursuit-and-stroke-drop-order)

The question extends [T01](partner-fluke.md) and [#1114](https://github.com/DenisSergeevitch/whales2human/pull/1114). In [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), one wearer's prior completed minute contained a marked feeding buzz start or an explicit zero after two zero-start minutes. At B's issue boundary both whales were at least 100 m deep, A's minute had ended 30–89 s earlier on the recorded grids, and the last two detected B stroke counts were positive and nondecreasing. The response variables are annotations. On both tags the authors' baseline masks and observations prior to the first common study session delimit the analysis. The forecast ranks B's first marked buzz against the first drop below its pre-issue stroke floor in the next two minutes.

## Four ways the next two minutes could look

Each cue cell below lists buzz first / stroke drop first / same minute / neither. A same-minute tie stays unordered. Marks represent the beginning of a rapid series of clicks the field team associated with an attempted capture. A zero-start minute leaves other activity possible.

| Deployment | Continued zero on A | Fresh start on A | C → F log loss | Cases where F raised loss |
| --- | ---: | ---: | ---: | ---: |
| 241a/b | 16 / 17 / 4 / 13 | 2 / 2 / 0 / 2 | 1.239489 → 1.236877 | 22 / 56 |
| 244a/245a | 18 / 23 / 3 / 17 | 1 / 1 / 0 / 5 | 1.269125 → 1.263349 | 26 / 68 |
| 255b/c | 41 / 25 / 21 / 18 | 3 / 2 / 0 / 0 | 1.292458 → 1.295482 | 51 / 110 |
| 259a/b | 12 / 11 / 4 / 6 | 9 / 1 / 3 / 3 | 1.202694 → 1.181717 | 18 / 49 |
| **Total** | **87 / 76 / 32 / 54** | **15 / 6 / 3 / 10** | **1.250941 → 1.244356** (equal deployment) | **117 / 283** |

Scoring had 34 fresh starts and 249 zero-start opportunities. Two other issued forecasts lacked full follow-up, one in each cue arm. The first exclusion was B history for 4,326 boundaries, B depth or strokes for 2,816, A alignment or history for 702, and A depth or recent starts for 645. The largest group by opportunities, 255, lost 0.003024 nats when adding the cue. Omission savings across all four choices ranged from +0.001788 to +0.009788. Only 259 had enough fresh starts to meet the local coverage threshold. The full rule needed at least three supported groups including 241.

## Review correction: missing buzz marks coded as zeros

[#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964) documents **257 minute flags recorded as zero despite buzzes drawn in the field team's plots**: 140 on sw19_244a and 117 on sw19_255b, including ten dives with no marked buzzes in the table. The cells for 244a/245a and 255b/c above use the published codes. Zeros on the affected tags can represent missing marks, so they cannot establish absence of a start. This can alter cue eligibility, histories, outcome order and training even for another pair's forecast. The primary table retains the frozen original-archive run.

In the [review by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3014#issuecomment-8074621319), the reviewer reran the two programs with restored marks and with affected dives excluded, changing the pinned digest for each input:

| Table | Scored | Fresh start / zero cue | Equal-deployment saving | 244a/245a saving (nats) | 255b/c saving (nats) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published | 283 | 34 / 249 | 0.526% | +0.0058 | −0.0030 |
| Marks restored, reviewer run | 235 | 38 / 197 | 0.155% | −0.0055 | −0.0066 |
| Affected dives excluded, reviewer run | 175 | 28 / 147 | 0.401% | +0.0024 | −0.0016 |

The reviewer reported that the 244a/245a zero-cue cell changed from 18 / 23 / 3 / 17 to 17 / 7 / 4 / 5 when marks were restored. Only one deployment met the coverage rule in each of those three runs. Our independent source check described below covered the original table. The corrected and dive-filtered inputs and results here are the reviewer's reported checks.

For a separate post hoc check on the pinned original file, we omitted both affected deployments from training and testing, then fit the same rule on each remaining deployment and scored the other. On 105 windows (22 fresh starts and 83 zero codes), mean log loss was 1.340337 nats with the two histories and 1.321384 with the cue, a 1.414% saving. This comparison uses fewer test windows and only one training deployment per fold. Only 259 cleared the cue-arm floor and only two deployments remained, so the support requirement of three including 241 was still unmet. See the [replay](../../experiments/README.md#paired-pursuit-and-stroke-drop-order).

## Timing and the alternatives

On the earlier-window subset, the signed cue contrast (proportion buzz-first less proportion drop-first after a start, minus the same difference after a zero) changed from −0.074 to +0.126 on 241, from −0.083 to +0.625 on 244/245, from +0.363 to +0.137 on 255, and from +0.286 to +0.407 on 259. Only 5, 3, 3 and 7 fresh starts, respectively, were retained for this comparison. The already large contrast on 255 illustrates the shared-activity rival. Rotating the cue residuals within direction and hour produced at least as much saving in 12 of 499 draws (add-one fraction 0.026). Shifting the first device in each pair by −20/+20 s gave savings of 0.004938/0.006419 nats overall, with the closest pair 241 reversing at −20 s (−0.005670). Those exploratory diagnostics do not remedy the coverage gap or rule out shared prey, shared movement, and stroke or buzz annotation differences.

Independent code rebuilt all 285 issued opportunities from source rows, including outcome abstentions and the earlier comparison. The maximum discrepancy across forecast probabilities was 1.11×10⁻¹⁶. The [aggregate output](../../experiments/recheck-pursuit-before-stroke-drop/output.json) preserves the group counts, shift checks and misses by group. The source-derived case and miss list is generated into an external location by the replay command.

The study team identified the separate wearers before this analysis. The two minute grids do not show direct arrival or reception, and a minute with both marks gives no event order. The stroke detector records counts rather than a continuously observed locomotor decision. The recorded temporal pattern remains unresolved. A decisive test needs more independently observed paired encounters with verified received buzzes and consistently timed kinematics, and a coverage check before scoring.
