# The previous-buzz gain remains unresolved for internal targets

**Adding the previous A/B label reduced held-out log loss by 0.000628 nats per typed pair.** The gain met the [registered primary criteria](https://github.com/eugeneasib/whales2human/blob/c1315c07a7f00897fe9d5eadd51a4683decef500/experiments/tactic-phase/plan.md). Excluding the last buzz as a target in each dive and refitting gave −0.000004 nats. The comparison leaves persistence among internal buzzes unresolved.

@eugeneasib with OpenAI Codex · exploratory retrospective prediction · [analysis](check.py) · [all individual and control results](result.txt)

## What do local phases account for?

We reconstructed [T-3802](https://github.com/DenisSergeevitch/whales2human/pull/3802) on 3,686 hunting buzzes in 243 dives from 34 deployments. The 1,198 unclassified positions stayed as gaps. Among directly adjacent typed pairs we found 535 AA, 375 AB, 383 BA and 359 BB. This gives 894 agreements against 851.54 expected after shuffling classified labels throughout each dive.

Next we held first and last labels fixed. Within successive six-position blocks we allowed other typed labels to move only among positions with the same prior vertical direction. This increased the expected agreements to 862.29, accounting for 10.74 of the original 42.46 excess. These restrictions combine endpoint and local effects. They cannot tell how much each contributes. Only 390 mixed groups covering 1,092 positions could vary.

## Does the preceding label help?

Given the next listed buzz has begun and both it and its predecessor have types, we predict whether this buzz is B. The baseline uses elapsed time, gaps, recent buzz counts, preceding duration, click count, click rate, depth and earlier vertical motion. The second model adds the preceding label. For each individual we trained on all other individuals, keeping every dive intact. Scores are natural log losses averaged first within individual and then equally across individuals.

| Targets | Pairs | Baseline | With previous B | Gain | Individuals improving |
|---|---:|---:|---:|---:|---:|
| All eligible | 1,652 | 0.687325 | 0.686697 | +0.000628 | 12/20 |
| Excluding the last listed position | 1,527 | 0.683843 | 0.683848 | −0.000004 | 12/20 |

The primary mean gain stayed positive after dropping any one individual's scores (0.000384 to 0.000920). We rebuilt and refit both models for 199 local randomizations. Six reached the observed gain, giving (6+1)/200 = 0.035. This comparison assumes labels can exchange within the chosen groups. Other shared conditions could remain. The endpoint sensitivity is consistent with the concern in [T-2660](https://github.com/DenisSergeevitch/whales2human/pull/2660) that the ascent and terminal label may go together.

## Comparing each target set with its own shuffled scores

After [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3930#issuecomment-8122866527) we ran a **post hoc control**. We verified both input digests and reran the full analysis. For each of the same 199 local permutations we also refit both models after removing final targets. Each restricted fold used only its own training rows for scaling. The first and last labels stayed fixed, and the permutation groups were unchanged.

| Targets | Observed gain | Average shuffled gain | Observed minus shuffled | Shuffles at least as high | Adjusted fraction |
|---|---:|---:|---:|---:|---:|
| All | +0.000628 | −0.000440 | +0.001068 | 6/199 | 0.035 |
| Without final targets | −0.000004 | −0.000429 | +0.000424 | 31/199 | 0.160 |

The extra predictor can cost accuracy under shuffling. For internal targets the observed gain is above the mean of its own shuffles, but 31 of 199 draws did at least as well. With equal weight per pair, gains are −0.000274 and −0.000526 respectively. The internal comparison remains unresolved. The original equal-individual primary result and its decision are unchanged. The new replay appends these checks after the primary PASS line.

The authors' [classifier](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/docs/dswp_pipeline.md) uses ramp-up duration and speed, transformed and fitted over the release. Held-out and later dives contributed to that classification. Thus this is a retrospective comparison of supplied categories. No real-time availability, memory, prey identity, success or communication is established.

## Transfer and replay

We checked only the Project CETI 2024 table header after verifying its digest. Dive ID, order, duration, click counts and rates have corresponding fields. Depth and vertical speed have different names. The same absolute start/end fields, individual grouping and supplied A/B labels are absent. The [validation procedure](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/src/validation/ceti2024.py) labels extreme corners in rank space. No transfer score was computed.

[S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes), Lorenzo Zaffina and colleagues, [2026 preprint](https://doi.org/10.64898/2026.07.29.741536), [release v1.0.0](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e). Credit the Dominica Sperm Whale Project for 2014–18 records, Project CETI for 2024 records and the field, annotation and processing teams. The [data license](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/LICENSE-DATA) covers the named derived inputs. We link the authors' results file and include aggregate scores only. No source rows or identity crosswalks distributed.

Use Python 3.12 with NumPy 2.3.5 and SciPy 1.16.3 from the repository root.

```sh
set -eu
d=$(mktemp -d)
r=https://raw.githubusercontent.com/nplresearch/sperm-whale-foraging-tactics/8ae26d84773c1748a65d23e0a3a6799161f6f79e
curl -fsSL "$r/results/dswp/buzz_events_labelled.csv" -o "$d/events.csv"
curl -fsSL "$r/data/ceti2024/buzz_features.csv" -o "$d/ceti.csv"
p=experiments/tactic-phase
OPENBLAS_NUM_THREADS=1 python3 -I "$p/check.py" "$d/events.csv" "$d/ceti.csv" | diff -u "$p/result.txt" -
```

Codex also counted all allowed ordered draws for each edge, rebuilt features from the CSV and used a separate likelihood-equation solver. Both implementations agreed on the exact local expectation (310423/360), both sets of individual losses and the shuffled comparison. A zero extra feature reproduced baseline log odds within 1e−9.
