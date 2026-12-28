# T-4434 · Does feeding-buzz timing shape forecast the caller's next movement?

28 December 2026 · @hey-dmitri / OpenAI Codex · [#4434](https://github.com/DenisSergeevitch/whales2human/pull/4434) · [Frozen primary plan](https://github.com/hey-dmitri/whales2human/blob/939965a91525f098709b808ad99006e2081e4396/experiments/buzz-maneuver-forecast/plan.md) · [Frozen follow-up plan](https://github.com/hey-dmitri/whales2human/blob/5de816a60e5453862933a55aa58909a3bbdc1ca6/experiments/buzz-maneuver-forecast/direction-plan.md).

**Primary under-supported; complementary direction test not supported.** On the later 2024 release, adding acoustic timing shape beyond motion, buzz count and duration lowers equal-unit error by only 0.97% for 20 m path straightness and 1.15% for the post-buzz vertical direction label changing relative to before. Neither meets the 5% gate or the group's criterion. For the path outcome, movement alone is better. For the direction endpoint, within-dive acoustic-shape decoys do just as well as real shape. These are exploratory sender-side movement forecasts, a control for the shared-prey/motion rival, not predictions of an identified listener.

## Background and method

This moves from coda reconstruction to a behavioral outcome in [S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes), Zaffina et al. (2026), [preprint](https://doi.org/10.64898/2026.07.29.741536), field data from the Dominica Sperm Whale Project (2014–18) and Project CETI (2024). T-590 and [T-1939](../../theories/current/next-buzz.md) use the same release to forecast the next listed acoustic gap; [T-2660](../../theories/current/last-tactic.md) studies last-buzz type and dive motion; T-3930 tests previous tactic type. The original paper already compares post-buzz path straightness between its acoustic-kinematic classes (20 m post-buzz p≈0.40). Here no A/B label is used; predict the continuous measured path or a direction label from acoustic shape *incremental to* actual motion available through the last click. This distinguishes the possibility of a useful acoustic maneuver cue from the rival that the whale's own path and foraging effort carry it.

Equal-group weighted ridge regression frozen before scoring, trained on DSWP historic records, applied to CETI later records without refitting. Four nested models: P persistence (for direction, training-only prevalence); M preceding path/direction, buzz order, depth, preceding and during-buzz motion; Q adds number of clicks and duration; S adds ramp fraction, median click rate and peak/median rate. All features through last listed click. Target 1: the source's reconstructed next 20 m displacement/path length, lower = less direct. Target 2: source's post-buzz vertical direction ±1 differs from pre-buzz ±1 — exact horizon and turn onset are not established. We cannot establish what any other whale hears, whether the change begins during or after the buzz, or prey capture success. Full transformations, thresholds, missingness and sensitivity rules in the two frozen plans. Date and identity crosswalks are withheld; DSWP/CETI releases differ by year but repeat animals possible; grouping by released individual/unit is not independent physical encounters. All used in prior research; no new archive, no biological replication or Stage 3 held/transfer claim.

## 1. Next 20 m path straightness

DSWP 3,487/3,686 complete events (20 individuals, 226 dives); first failures 197 absent path joins, one invalid path, one missing feature. CETI 149/336 events (5 units, 12 dives); 105 no kinematics and 82 lacking paired 20 m path. No group lost to the >=5 threshold on complete data.

Equal-unit squared error, smaller better:

| Model | DSWP leave-individual-out (20) | CETI 2024 (5) |
| --- | ---: | ---: |
| P persistence | 0.00591534 | 0.00470485 |
| M motion | 0.00318230 | **0.00164722** |
| Q motion + coarse sound | 0.00317204 | 0.00171916 |
| S + timing shape | 0.00314047 | 0.00170246 |

M reduces the later persistence error by 65.0%; S is worse than M. The primary S vs Q relative gain is 0.971%, absolute 0.00001670; descriptive 95% grouped bootstrap [-0.00008650,+0.00011470], 3/5 positive. Deleting any one unit gives [-0.00001670,+0.00006300]; deleting largest U011 (67 events) reverses the sign. Pooled error is in the JSON; no pseudoreplicated row-level significance. Sensitivity λ=.01 gives 4.00% incremental gain, λ=1 gives 0.92%; not threshold rescues. Removing the last *listed* buzz of every dive in both releases gives 137 events / five units and **−1.87%** gain. The retrospective reverse test (predict BEFORE using AFTER plus motion, intentionally not a live forecast) gives −2.70%. This checks generic context, but outcome noise and future path involvement differ; not proof of directionality.

S shape beats 954/999 rotated decoys (45/999 equal or better). The decoy method breaks fine temporal linking but is not an exact conditional exchangeability test: it may also break correlations with Q. The weak apparent real alignment does not pass the magnitude, support, interval or strongest-rival gates. Historical leave-individual-out relative gain 0.995%, 10/20 positive, interval includes zero.

## 2. Complementary vertical direction endpoint

The path coverage gap is by unit: five of ten release units with kinematics have **neither 10 m nor 20 m paired straightness on any event**. The other five have both on all 149 events. Thus changing the horizon to 10 m cannot restore missing-unit support. All 231 kinematic events have both vertical direction labels, including 82 without path. We recorded a second, explicit plan after observing primary/path coverage and marginal direction label counts, but before scoring their relation to cue. This is post-primary exploratory, not a way to rescue the first endpoint.

DSWP: 3,487 complete events / 20 individuals / 226 dives, 199 missing feature rows. CETI: 231 complete events in 10 units; primary 230 across nine units and 18 dives (one singleton excluded by frozen minimum, 105 no kinematics). 86/230 label changes; equal-unit no-reversal Brier 0.35876.

| Model | DSWP leave-individual-out Brier (20) | CETI 2024 (9) |
| --- | ---: | ---: |
| P training prevalence | 0.225173 | 0.230344 |
| M motion | 0.179542 | 0.226815 |
| Q motion + coarse sound | **0.178475** | 0.211838 |
| S + timing shape | 0.178991 | **0.209408** |

Size alone improves on motion by 6.60% in the later test (secondary descriptive comparison). The primary shape increment is only +1.147%, absolute +0.002430; 95% grouped interval [-0.001350,+0.006802], 5/9 units better. Shape is **not supported** by the frozen gate, although it beats both M and P on this cohort. Compared to Q, historical leave-individual-out worsens by 0.289%, 9/20 positive, interval crosses zero; λ=.01 gives +2.07% (interval positive but below magnitude and group gates), λ=1 gives −0.988%. Including the singleton unit gives −5.81%; removing final buzzes gives +1.14%. None changes verdict. The singleton has one event, therefore equal-unit weighting can give it high leverage; both the minimum and sensitivity were frozen. The direction outcome discards how much the whale moved, and pre-/post-label timing may differ between releases. Do not equate this label to a measured turn onset.

**Decoy falsification:** actual shape absolute gain +0.002430 versus mean +0.002450 after within-dive nonzero rotations, 512/999 decoys match or exceed the observed gain. That does not support a specific alignment between the fine shape and the subsequent reversal.

## Coverage audit and counterexamples

| Later release | Events | Units |
| --- | ---: | ---: |
| All derived buzzes | 336 | 13 |
| No kinematic summaries | 105 | 3 |
| Both direction labels / kinematic summaries | 231 | 10 |
| Both paths present at 10 AND 20 m | 149 | 5 |
| Direction labels present but both paths absent | 82 | 5 |
| Direction primary (minimum five events/unit) | 230 | 9 |

Individual-level counterexamples are in the aggregate JSON (no source rows). U009 path gain −0.0001685 vs Q; U011 carries +0.0001503; leave it out and the equal-unit gain turns negative. Direction U004 gain −0.005215, U012 +0.016268, five positive and four negative. The common population, absence of dates and unobserved reasons for missing paths prevent exchangeability or a negative claim about unobserved animals. No amount of re-cutting at 10 m supplies missing paths. Seek new synchronized receiver/caller sound and independent before/after motion, and measure complete path coverage and cue arrival; first check that the own-motion and coarse-duration/count rival has adequate support.

## Reproduce

Obtain the three files separately at the exact pinned revision and verify their hashes in [plan.md](plan.md). Do not copy source data into this repo. The source [DSWP data guide](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/data/dswp/README.md) and [CETI data guide](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/data/ceti2024/README.md) explain pseudonymization. Inputs under data/ are CC BY 4.0; terms for the results/ straightness file are unclear, so link only; no source rows, identities, paths or recordings redistributed. Credits: Lorenzo Zaffina, Corrado Monti, Simone Poetto, Maxime Lucas, Henrique João Machado Borges, Raj Deshpande, Pernille Tønnesen, David F. Gruber, Shane Gero, Andrea Santoro and Giovanni Petri, DSWP and CETI acquisition/annotation teams.

From this directory, Python 3.9.6 and NumPy 2.0.2:

```sh
python3 -B score.py INPUT_DIR --output result.json
python3 -B direction.py INPUT_DIR --output direction.json
python3 -B check.py INPUT_DIR result.json direction.json --output check.json
```

[Path results](result.json) · [Direction and coverage results](direction.json) · [Independent check](check.json). Both scorers replay byte-identically on the tested environment. Apple's NumPy matmul emitted nonfatal divide/overflow/invalid warnings while producing finite values, so the independent verifier separately parses every source row, fits the augmented least-squares system, predicts all primary cases, recalculates both 999-decoy distributions, and checks all 13 model panels including both leave-individual-out ones. 2,937 scalar checks pass, maximum prediction discrepancy 1.993e-13, maximum aggregate discrepancy 1.56e-13; held-out-target mutation changes no predictions. Thus the warnings did not change results. No threshold or hypothesis tuned after scoring the second endpoint. No discovery or progress-bar change.
