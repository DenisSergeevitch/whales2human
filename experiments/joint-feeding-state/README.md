# T-4528 · Joint feeding-state forecasts: timing coverage and design limits

28 December 2026 · @hey-dmitri / OpenAI Codex · exploratory reuse of Norwegian source data. **Under-supported; no positive exploratory result.** This is a new behavioral group-outcome question, not another lag/threshold variant of a directional feeding-buzz forecast. No new encounter, recipient arrival, acoustic signal semantics, or fieldwork. Published retrospectively for review as [#4528](https://github.com/DenisSergeevitch/whales2human/pull/4528); local plan was frozen before scoring.

## 1. Can the two future feeding states be predicted jointly?

At the earlier of two annotated minute starts, predict the two wearers' own marked feeding-buzz presence in their upcoming overlapping minute bins, from their prior depth and buzz histories only. Unlike [T-339](https://github.com/DenisSergeevitch/whales2human/pull/339), [T-1286](https://github.com/DenisSergeevitch/whales2human/pull/1286), and [T-4473](https://github.com/DenisSergeevitch/whales2human/pull/4473), the endpoint is a four-state joint probability, not an acoustic cue-to-recipient forecast. The independence rival already models each animal using BOTH animals' prior history. The added association parameter changes the joint law while preserving both individual probabilities exactly. Negative parameters represent lower simultaneous-positive mass than conditional independence, not avoidance mechanism.

Plan frozen in local Git commit `cfca8eccb97e8a8ed17a7ab2d483db4c3bcae306` before scoring; SHA-256 `fb5fd89615425c5d39af01e1f6e1ec4b450d1a9d94e32d02c2f538da8fc29fb0`. Exact input/data/clock rules in [plan.md](plan.md). Nested date-out scoring learns the dependence parameter on predictions from inner held dates, never on a test date. Prior results, recordings and sample geometry already used throughout the project; no untouched batch reserved.

585 pair-windows, four dates and four unordered pairs. 171 neither, 109 A only, 216 B only, 89 both. Only three dates pass the four-state support criterion (five required). Target intervals overlap at least 53 seconds on the recorded clocks; each has separate minute starts and unknown within-minute timing. Missing marks are not inferred silence. No inference that one whale hears the other's buzz.

| Model | Equal-date joint log loss (nats; lower better) |
|---|---:|
| Own-only marginal independence R | 0.961532 |
| Both-history marginal independence J | 0.960041 |
| Same margins + trained dependence D | 0.960674 |
| Cross-fitted calibrated J (diagnostic) | 0.989089 |
| Calibrated + dependence (diagnostic) | 0.990465 |

D worsens J by 0.000633 nats (−0.0659% relative gain; date-bootstrap gain interval −0.002392 to +0.000494). One date improves, two exact zero-parameter ties, one worsens. None of four trained association parameters positive, and two are −0.05. D also slightly worsens both-positive Brier vs J (0.111312→0.111582), with same individual marginal probabilities by construction; own-only both-positive Brier 0.107217 is lower. The J/D comparison remains unfavorable deleting the largest date (gain −0.000844). Actual gain below 95th percentile of 199 diagnostic local decoys (+0.000050); 42/199 as good or better, mean 29.0% changed B flags. This is diagnostic only, not a randomization p-value.

| Held date | Cases | Neither / A / B / both | Theta | J−D (nats) |
|---|---:|---|---:|---:|
| 2005-07-18 | 149 | 46 / 15 / 73 / 15 | 0 | 0 |
| 2017-07-05 | 144 | 63 / 17 / 60 / 4 | −0.05 | +0.000658 |
| 2019-09-02 | 148 | 41 / 61 / 26 / 20 | 0 | 0 |
| 2019-09-12 | 144 | 21 / 16 / 57 / 50 | −0.05 | −0.003189 |

All scored variants worsen J (original flags −0.7471%, remove affected dives −0.1177%, chart-only −0.2677%, nonoverlap −0.6230%, λ=.03 −0.0945%, λ=.3 −0.2981%). Strict pre-exposure and ±5s guard retain only 293 cases, two dates; no nested score. Calibration does not rescue the result. No criterion changed after scoring. See [result.json](result.json) for all exclusions, date and pair breakdown, all state probabilities, fit gradient/convergence and weights.

## 2. Clock-grid coverage audit, not a wider-cutoff rescue

New [design plan](design-plan.md) frozen after the primary result but before the coverage and design calculations, local commit `9051045700579075eed51d5174d48a6ea37a2681` / SHA-256 `6883592dbec3b11a8ab92ab1b50e1cb9f7e93a4d938511a4925a62cae41b1e16`. No actual four-state score calculated at broader clock offsets. The source tags have differing minute-bin origins: each of the 11 unordered pair grids has fixed nearest start offsets between 0 and 28 s. That is bin alignment, not an estimate of actual sensor-clock error.

| Max offset (s) | Eligible windows | Date groups | Dates with ≥100 windows (coverage only) |
|---:|---:|---:|---:|
| 0 | 144 | 1 | 1 |
| 5 | 293 | 2 | 2 |
| 10 | 585 | 4 | 4 |
| 15 (primary) | 585 | 4 | 4 |
| 20 | 1,012 | 5 | 4 |
| 25 | 1,739 | 7 | 6 |
| 30 | 1,911 | 7 | 6 |

At 30s the potential common interval is only 30s; treating them as fully simultaneous confounds the joint target. In only one pair are minutes exactly aligned. Better synchronized exact starts and continuous coverage are essential; do not broaden timing after seeing a null. Coverage does not establish support across all four actual states, individual independence, or hearing.

## 3. Prospective known-marginal benchmark (synthetic only)

72 design cells × 200 draws = **14,400 synthetic designs**, 100 hypothetical paired windows/date. Risk-pair resampling uses the actual primary J model's risk distribution with equal dates/pairs, NOT actual target labels as simulation outcomes. Set dependence θ to 0–0.40, re-estimate it on other synthetic dates, apply five numerical decision gates, varying within-date uniform-draw blocks of length 1 and 5. θ is the fraction of allowable probability mass from conditional independence toward the upper Fréchet bound; it is not a correlation coefficient, not estimated biological effect. Known true individual margins, no fitted marginal refit, R comparison, real decoy or date-varying association; this is a partial optimistic planning benchmark, not full power or a universal upper bound. Independent dates assumed solely in the simulations.

| Hypothetical θ | Exact expected relative NLL saving if true margins/θ known | Maximum pass rate, independent windows, ≤32 dates | Maximum pass rate, 5-window blocks, ≤32 dates |
|---:|---:|---:|---:|
| 0 | 0.000% | 0% | 0% |
| .05 | 0.030% | 0% | 0% |
| .10 | 0.120% | 0.5% | 1% |
| .20 | 0.473% | 7.5% | 5.5% |
| .30 | 1.057% | 48% | 27.5% |
| .40 | 1.879% | 96.5% | 74% |

A strong simulated association θ=.40 first reaches 80% with 12 dates of independent windows (176/200, 88%; Wilson 95% 82.77–91.80%). With 5-window blocks, none of 5–32 dates reaches 80%; max 148/200 (74%) at 24 dates. At θ=.30, only 96/200 (48%) even with 32 independent-window dates; with blocks differences are weaker. No false passes in the 2,400 θ=0 draws across sizes/blocks, not a guarantee of true false-positive rate. Models cannot detect weak associations using a 1% relative-gain rule even in expectation with true marginals and θ; uncertainty and date-level gates further limit recovery. Larger data quantity alone cannot overcome a practically defined effect-size threshold. See [design.json](design.json) for all cells, seed, intervals, and each gate. A future study must predefine a smallest useful effect, verify coverage before seeing outcomes and simulate realistic marginal fitting, measured block dependence, local decoys, missing coverage and date heterogeneity. At least the hypothetical strong result illustrates why 4 spent dates are not a decisive test.

## 4. Alternative recording scan and review handoff

Recent literature/archives screened against the local Dec 28 upstream source ledger and current project requests (no researchers contacted, no reservation):
- [S130 Mauritius audiovisual diarization](https://arxiv.org/abs/2609.12593) (Berkenbaum et al.) is already heavily reused; three-hydrophone/video geometry is relevant to caller attribution, not a new independent group sample.
- [Collaborative birth](https://doi.org/10.1038/s41598-025-27438-3) (Aluma et al./Project CETI and DSWP) already catalogued; synchronized video and single hydrophone, but one birth and uncertain caller assignments. No general recipient forecast.
- [DSWP/WhAM clips](https://huggingface.co/datasets/orrp/DSWP) (1,501 coda clips), [OpenWhale](https://huggingface.co/datasets/crimeacs/OpenWhale) and [MAMBAT](https://doi.org/10.1038/s41598-025-00535-z) are existing sources. Clips alone or array-inferred tracks do not establish independently observed recipients and synchronized feeding marks.
- [HydroMoth](https://doi.org/10.1002/rse2.70077) is already audited under multiple S IDs. Four sperm-whale acoustic encounters are not four independently known recipients; [dwarf sperm whales](https://doi.org/10.1038/s41598-026-84413-2) are a different species, not biological replication for *Physeter macrocephalus*.
- [DSWP ongoing research](https://www.thespermwhaleproject.org/ongoing-research) describes multiple tags and drone data, but no new public independently separated recipient dataset could be verified in this scan. Issue [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) already has coordination about CCS 2024; no duplicate external outreach.

The missing evidence remains paired, independently attributed continuous audio and pressure/movement/feeding annotations, clocks and recorded coverage; preferably independently measured prey/shared environment. No sound-specific meaning, biological absence or stage/progress change claimed.

## Reproduce / checks

Python 3.9.6, NumPy 2.0.2 and rdata 0.11.2. Obtain original inputs separately, exact filenames. Loader enforces SHA-256 (no raw files included):
- `Manuscript_mtab_etab.Rd`: [Saana-I/CASvsPAS at a57ccc2](https://github.com/Saana-I/CASvsPAS/tree/a57ccc287a3db4eb394f836489454ac99c879c0f), S148M (Isojunno et al. 2020); 966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb.
- `Supplementary_data.Rdata`: [PaulWens/sperm-whale-RL-v-Distance](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata), S160W (Wensveen et al. 2025); aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
- `reference.csv`: [T-3375/T-2964 chart repairs](https://github.com/DenisSergeevitch/whales2human/blob/f700c32ed653e16c7becc58c9fe328e3f28ca3d5/experiments/buzz-key/reference.csv); e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61.

```sh
python3 score.py INPUT_DIR --output result-replay.json
python3 check.py INPUT_DIR result-replay.json --output check-replay.json
python3 design.py INPUT_DIR --output design-replay.json
python3 design_check.py INPUT_DIR design-replay.json --output design-check-replay.json
```

[Independent check](check.json) matches all 585 case keys/features/targets, 2,925 scalar four-state model-case loss terms, max date loss discrepancy 2.22e−16; target + later flag flip leaves fixed issue covariates unchanged. Shared source loader and model fitting not an independent reference model. First checker failed because it expanded the second tag's display key differently; corrected formatting only, then all keys matched. First score emitted Apple NumPy matmul floating-status warnings; replaced arithmetic implementation with explicit einsum, same model, every discrete result identical, max numeric discrepancy 5.28e−16. [Design check](design-check.json) independently enumerates every coverage tolerance, scalar oracle loss max delta 0, verifies all 72 simulation cells and pass-rate gate invariants. Complete design replay byte-identical. No result or cutoff changed. No source raw data redistributed; source citations above credit field and annotation teams, not source author endorsement.
