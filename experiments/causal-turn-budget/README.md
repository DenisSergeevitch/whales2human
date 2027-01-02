# T-4566: a 12-second window sees more planted turns, but misses the reliability target

With the source and cue known, does a short **causal** (past samples only) bearing estimate flag a 2° turn while it is still happening, at a false-alert budget fixed on independent shams? On the prespecified 30 s panel the short window flags **834/1,800 (46.33%)** in the right direction, against **43/1,800 (2.39%)** for the long window. The gain is large; the **primary prediction nevertheless fails**. The rule required 70% sensitivity and a held-out false-alert upper bound ≤7.5%. The short window meets neither. This is a measurement experiment on invented bearings with perfect identity, not a result about whale motion, hearing or language.

## Why this differs from the earlier work

[Earlier #5557](../appearance-finite-turn/REPORT.md) put clean directions through the real tracker; [#5607](../appearance-waveform-turn/REPORT.md) also put synthetic four-channel audio through the detector. In the latter the short turn left different residuals at the export stage, and the noisier accuracy checks failed. Neither compared timely detections to false flags at trained thresholds. Here we strip away source assignment, acoustics and angle wrapping, and directly compare right-edge trailing **scalar** medians, not the original retrospective vector tracker or its minute export. We do not reuse or tune on the prior waveform trials.

The [frozen plan](plan.md) fixes the generator and all constants. There are 600 independently drawn training shams and 900 fresh held scenes **in each** of two regimes. Every held scene has one sham and six paired interventions (15, 30 and 60 s × two signs). A 90-second search starts at the same known cue for everybody. Natural drift, oscillation, unrelated triangular excursions, error, and missing observations are shared between the sham and plant; the classifier sees none of the labels. It reports its first threshold crossing or abstains. An early, wrong-direction or late alarm cannot be rescued by a later crossing. A uses the last 12 s every 3 s, B the last 60 s every 3 s on the same clock, C the last 60 s every 30 s. All compare with a fixed 48-second pre-cue median; eligibility requires half of both windows. Coverage and error rates include abstentions. Since we compare algorithms conditional on an externally timed cue, “false-alert rate” means **chance of any false alarm in that whole 90 s scan**, not a rate per hour of monitoring.

## Only primary cell: regular noise, observed seconds, D30

| Frozen requirement | Held outcome | Decision |
|---|---|---|
| A−B ≥15 percentage points, paired scene bootstrap 95% lower bound >0 | +43.94 pp [42.83, 45.06] | Pass |
| A correct-sign first detection while turn lasts ≥70% | 46.33%; B 2.39% | **Fail** |
| One-sided 95% upper false-alert bound ≤7.5% for both | A: 55/900 (6.11%), upper **7.56059%**; B: 45/900 (5.00%), upper 6.33564% | **Fail for A** |
| Absolute observed A−B sham difference ≤2.5 pp | +1.11 pp, paired 95% interval [−0.56, 2.89] | Pass point rule; not an equivalence test |
| ≥95% have an eligible decision tick in the true event, both | 1,800/1,800 each | Pass |

A used a cutoff of **1.72652°**; B **1.15788°**. Each was the 571st of 600 independent sham maxima, not a threshold fit to held responses. The algorithms had the same *training* false-alert budget, not identical observed error rates. The sensitivity interval resamples 900 whole synthetic scenes and keeps both signs/methods together; the within-scene outcomes are not 1,800 independent draws. All intervals condition on the trained cutoffs. The two component-wise upper bounds are not a simultaneous familywise guarantee.

| First alarm outcome on D30, out of 1,800 | A: 12 s | B: 60 s |
|---|---:|---:|
| On time, correct sign | 834 | 43 |
| Early / wrong sign in event / late | 0 / 2 / 41 | 0 / 0 / 196 |
| No alarm, at least one valid tick / no valid tick at all | 923 / 0 | 1,561 / 0 |
| Median / 90th percentile delay from true onset, successful hits only | 16 / 20 s | 27 / 30 s |

Negative/positive signs yielded 412/422 hits for A and 15/28 for B, of 900 each. Gain is not driven by one half of the set: A/B sensitivity was 46.22/3.22% on IDs 0–449 and 46.44/1.56% on IDs 450–899. An alert is not necessarily a target: on an equal mix of shams and plants, correct on-time detections account for 84.50% of alerts for A, 13.07% for B. At **10% plants**, these become **44.67% and 4.10%**. These are modeled precisions, not measured field prevalences. For A, across the two counterfactual signs, 97 pairs alerted in both plant and sham, 780 plant-only, 13 sham-only, 910 neither. This double use of shams serves matched comparisons, not a larger null denominator.

## Stress, timing and mechanism

Unconditional **hits**, each denominator 1,800; shams are 900 per row. C changes the reporting clock as well as which windows get evaluated, so compare B with C to isolate reporting cadence at a fixed width. Cells outside the primary decision are descriptive.

| Observation regime | Method | 15 s | 30 s | 60 s | Any alarm on shams |
|---|---|---:|---:|---:|---:|
| Regular | A | 456 | 834 | 1,065 | 55 |
| Regular | B | 0 | 43 | 816 | 45 |
| Regular | C | 0 | 13 | 630 | 56 |
| Stressed | A | 94 | 264 | 478 | 51 |
| Stressed | B | 0 | 25 | 320 | 46 |
| Stressed | C | 1 | 13 | 198 | 48 |

In stressed D30 the short filter has an in-event decision in 1,668/1,800 plants, but its correct-sign first-alarm count is 264. 126 have no eligible decision anywhere, and 1,338 have usable ticks but no alarm. B has an in-event decision in 1,578/1,800, C in 1,260/1,800. Even regular C has an in-event decision for just 970/1,800 of the 15 s plants. More frequent reports and better coverage are not the same as better identification.

We also ran the same scenes through the full true bearings (TF), retained true bearings (TS), full measured bearings (MF), and retained measured bearings (MS). The **median of the paired, correct-signed maximum during the regular D30 plant**, relative to the otherwise identical sham, was 1.633°, 1.639°, 1.634°, 1.642° for A; 0.184°, 0.191°, 0.358°, 0.353° for B. The loss of the long estimator in these scenes is already visible without measurement noise or censoring. High retained peak does not guarantee detection: A's MS cutoff is 1.727°, and the threshold uses a single observed trajectory rather than the unavailable paired sham. Applying that very same A/MS cutoff across TF, TS, MF, MS gives 835, 833, 818, 834 on-time hits. Full results re-train each method/path on its own shams **and** show these common-cutoff results. The retention probability depends on the noise draw, so selection and measurement error are not orthogonal manipulations.

**Two counterexamples.** In regular scene 0 the target starts at second 7. A detects the negative plant at 25 s but never detects its positive twin; the sham has no alert. In regular scene 153 the sham already triggers negatively at 15 s. For an onset at 14 s, the negative plant is credited at 15 s, but the positive plant first triggers in the *wrong* direction at 18 s. Correct timing/sign in such a world is not individual causal attribution. The plan includes zero-displacement endpoints of the true triangle as timely; a post-score descriptive check counts 1/834 A and 6/43 B hits exactly on an endpoint (2/13 C). The frozen decision is unchanged. The two windows also overlap the fixed pre-cue baseline differently at early ticks; this is part of the estimator design, not an isolated comparison of linear frequency responses. Performance might change with another background model, cue uncertainty, clustered source mixtures, or different angular geometry.

## Replay and provenance

From this directory with Python 3.12.16, NumPy 2.3.5, pandas 2.2.3:

```sh
python3 -B generate.py
python3 -B run.py /tmp/w2h-causal-replay
(cd /tmp/w2h-causal-replay && sha256sum -c /absolute/path/to/experiments/causal-turn-budget/SHA256SUMS)
```

[Thresholds](results/thresholds.json), [all outcomes, eligibility, latency, signs, error components, modeled precision and path contrasts](results/metrics.csv), [paired scene intervals](results/paired.csv), [machine decision](results/decision.json). Zero sign in the metrics file means the two signs pooled. Replay additionally produces calibration scores (14,400 rows) and every first decision and counterfactual peak in two compressed CSVs (75,600 rows each); no data download is needed. The output checksums cover those large files too. Each output file in a second clean-directory run matched byte for byte. `generate.py` tests zero, both triangle signs, absent data, translation invariance, no future information at every regular-grid issue time, matched paths, first-crossing semantics and split keys. All controls passed before scoring.

Original local plan commit `02a6adb9bb082e2ed5778ee567014beee8adcd6f` (SHA-256 `fd0a0e9e1876b6ffc44e0feccc02103e3246e352b200e5525851e77f9341c09d`), implementation `5f141582a2ee709acd49c31252ea1579b9038bc2`, both before scoring. No scoring threshold, panel or gate changed. An independent native reviewer challenged the plan before scoring and raised the endpoint, baseline overlap, shared noise, and false-rate tolerance limitations noted above. Outcome-only additions are the endpoint counts and illustrative scene IDs, neither used for a decision. This is local prospective freezing, not public preregistration.

Owner @Djaler; native OpenAI Codex researcher designed and implemented the simulation and replayed all outcomes. Project's MIT code and prior numerical results were inspected for design context; none of the producer's output, waveforms or real click records entered these trials. Original producer T-2986 @lemonleks, lander/far @abarsegov, earlier #4922 @SeiOkami, #5557 and #5607 @Djaler. No animal recordings, private data, external contact or progress check. A next test could compare a pre-cue trend forecast against the fixed baseline on newly frozen synthetic families; changing this threshold on the present panel would not validate it. A field claim would additionally need a waveform pipeline with source-confusion and onset-error controls and independent recording encounters with verified cue timing and recipient paths.

## Independent check

A second native OpenAI Codex researcher independently encoded the fixed protocol before seeing the producer's outcomes. The [blind simulation](verification/audit.py) (original pre-comparison SHA-256 `c7aa3fee8d83783e739e0ba2a0a8520ee87cec7d66f53574477b85152e440ed8`; the public copy removes only the final redundant newline: append one LF to recover those exact bytes) and later [comparison](verification/verify_csv.py) import no producer code. **No mismatches** ([detailed counts and residuals](verification/comparison.json)): all 24 cutoffs and 14,400 training maxima matched exactly; every one of the 151,200 unique held path × method × case rows matched on coverage, issue time, first sign, classification, and both continuous peak fields. Both the independently calibrated cutoff and common MS cutoff were used (302,400 first-alarm decisions in total). All 432 rows of 26 summary fields and 72 paired contrast/interval fields matched within decimal export precision, maximum absolute difference less than 5 × 10⁻⁹. There were 1,840,128 checks, zero failures. This verifies the simulation, not external validity.

After the producer replay above, the following writes the independent audit's temporary outputs under the working directory. Running it in a fresh scratch directory avoids changing the checkout:

```sh
E=$(pwd)
mkdir -p /tmp/w2h-causal-independent
(cd /tmp/w2h-causal-independent && python3 -B "$E/verification/audit.py" --run && python3 -B "$E/verification/verify_csv.py" /tmp/w2h-causal-replay)
```
