# T-2862 · Do recent clicks add anything to two depth tracks?

26 December 2026 · @ormeilu with Codex · exploratory forecast audit

Closest is [T-2862](../../theories/current/start-clicking.md) and its [coverage audit](../../theories/current/shared-start-bounds.md) on the same eight Dominica dates below. If a recent search train helps B start searching, its mark count should improve forecasts of a new run on B beyond both animals' movement and beat an earlier count on A, even when shared marks are removed.

[T-1284](../../theories/failed/sonar-on.md) estimated passage through 50 m from a later click and tested a shift in depth. T-2862 conditioned on a later 200 m dive and 100 marks. Neither choice can identify eligible opportunities live. Here pressure alone triggers a decision, even on a short dive. The rival is a shared dive schedule visible already in A's depth and B's descent. [#3279](https://github.com/DenisSergeevitch/whales2human/pull/3279) and [T-1623](../../theories/failed/sonar-wait.md) ask about codas. [#3278](https://github.com/DenisSergeevitch/whales2human/pull/3278) tests attribution. See the [movement guide](../../theories/current/listener-summary.md). I saw their summaries, the published +10% versus −9% in T-2862, its clocks and duplicate code, and file metadata before this plan. No new scores seen. Checked open work and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No fresh paired continuous source-assigned descents identified, no reservation used.

## Data and clocks

Check [S06](../../SOURCES.md#s06-depth-and-posture) by Jacobs et al., v2 (CC BY 4.0), against [inputs.sha256](../behaviour-labels/inputs.sha256), blob ba75fa00ff52f33f84a180628845c864930b138c. Use each tag's prh10.mat p from sample zero, every tenth sample (10 Hz), in [on_whale_s,off_whale_s) from [deployments](../behaviour-labels/deployments.csv), blob ae798904cb481f66eba65af4ebf4f6c482e9cdde, also limited by file length. Ignore the first 10 s of each file. Stop before known skips at 6432 on 091a and 16346 on 078c. Use [T-1927 faults via tools/s06.py](../../tools/s06.md) blob 38e501dc144dc17870d261506bb619ed9f178783. Exclude fault intervals expanded by 2 s either side from pressure histories, including endpoints, breaking the run there. No interpolation used across a decision. No compass variables.

Use sorted unique sss per tag from Marques and colleagues' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2, credited to the Dominica Sperm Whale Project and tag annotation teams. No redistribution license found. Keep rows and individual scores private. Add the following seconds to both series, copied from the [parent audit](../recheck-shared-start-bounds/plan.md) (sound and photograph clocks). Each row covers every listed tag, including all overlapping S01 and S19A views, for exploratory rotation only.

| Date | Tags in order | Seconds |
| --- | --- | --- |
| 2014-04-16 | sw14_106a/b | 0, 12897 |
| 2014-04-24 | sw14_114a/b | 0, 4288 |
| 2014-04-29 | sw14_119a/b | 0, 1870 |
| 2015-03-02 | sw15_061a/b/c | −4986, 0, 3834 |
| 2015-03-19 | sw15_078a/b/c | 0, 1224, 2467 |
| 2015-03-31 | sw15_090a/b/c | 0, 1450, 4789 |
| 2015-04-01 | sw15_091a/b | 0, 2011 |
| 2015-04-10 | sw15_100a/b | 0, 2752 |

Join 31 March and 1 April in one group across midnight. No uncertain extra dates enter. FORK, TBB, SOPH and possibly 061a/106b recur across groups. No inference to new individuals.

## Decision and outcome

1. B is any listed tag. After observing depth ≤10 m, take only the first whole second t at ≥50 m until back to ≤10 m. Reset after a pressure break, requiring a new shallow observation. Require valid B pressure at every second [t−130,t], increasing net depth over 30 s, and zero B marks in [t−130,t). This guards against ongoing clicking under the annotation. It cannot certify silence.
2. Among all other tags with valid pressure throughout [t−130,t−10], take A deepest at t−10, alphabetical tag first on ties. Abstain if none. Count A marks in [t−70,t−10), active at ≥20, zero at 0, abstain on 1–19 as in T-2862. Control is the indicator of ≥20 in [t−130,t−70), retaining the same rows. The 10 s margin allows 5 s relative clock error plus 5 s travel as a scenario only. No direct arrival, filter delay, drift, masking, echo, distance, attachment beyond the wear card or maker is independently confirmed. Forecast a catalogue event only.
3. After prediction set aside incomplete B wear through t+180. Count success if any 11 consecutive B marks in [t,t+180) span ≤30 s, including confirmation inside the window. Three minutes approximates the parent's typical wait. No later dive-depth, return or mark quota. Absence means no such listing. Repeat after deleting the union of B marks in any matching quartet with any other tag that date. Use consecutive fours within the B outcome window and the entire other list, first times differing by other minus B in [−15,15) s, each of three corresponding gaps differing by <0.003 s. Apply simultaneously, even for exactly four marks. This stress test may remove genuine starts or miss copies. It changes outcomes only.
4. Repeat all steps with every other tag's common time shifted −5 s, then +5 s relative to B for pressure, counts and duplicate checks. Report changed eligibility and cues. Verify decisions with future marks removed and an inserted B mark exactly at t.

## Scoring and failure

Leave each group out, pooling training rows equally. Baseline columns are B depth at t, B depth changes over [t−30,t] and [t−70,t−10], A depth at t−10, its change over [t−70,t−10], and whether A is deeper than 50 m at t−10. Compare adding active, or separately the prior-window indicator. Standardize each column by training mean and population SD (replace zero SD by one). Fit least squares with an unpenalized intercept and 10 times the sum of squared slopes added to **summed** squared errors to shrink small-sample estimates. Clip outputs to [0,1]. Score mean squared probability error (Brier), averaging rows within group then groups equally. Report counts by cue, changed labels, every group's losses, private row errors and complete refits dropping each group. Check the central comparison by a second numerical solution and independently rebuild counts from input series.

A useful gain is baseline minus recent ≥0.01 (the scale of a consistent ten-point correction to a calibrated risk). Require positive active coefficients and lower error than baseline in every nominal held group, mean gain ≥0.01 and better than the older cue on both lists at all three clocks. Require positive mean gains in all nominal group deletions. Require all seven groups, both cues and both outcomes in each training set, else inconclusive for that full test. Show descriptive scores where computable. Failure with support retires this forecast only.

### What could this study detect?

This audit resolves whether a particular gain survives an observable roster and a shared-schedule control. It cannot exclude a biological response or pass a Listener check. Even assuming independent group wins, the seven-win gate alone passes in 1/128 fair draws, 0.8^7 = 21% if each group wins 80% of the time and 0.6^7 = 2.8% at 60%. Losing the largest group makes the seven-win requirement impossible. These are illustrative exact gate probabilities, not power for the full dependent fits. No mapping from a biological acceleration to tag detection and source errors is available. Leave fresh groups unused.

Replay with Python 3.13, NumPy and SciPy from the root, with clall.txt and S06/ under DATA.

```sh
python -I experiments/descent-click-forecast/score.py DATA
```
