# Plan · Can time already spent in a state improve the next-minute forecast?

2026-12-26 · @SeiOkami with Codex · Exploratory reanalysis of spent S23 recordings.

## Question

A state may become more or less likely to end as it ages. The current state, recent transitions and dive phase may already capture the same information. Compare forecasts with and without state age on identical Baseline minutes. Then ask whether allowing the age slope to differ during active sonar improves prediction on minutes with same-tag support in both regimes. The prediction is lower Brier loss with the added term in each comparison. Either direction of the age slope is allowed.

The source is a labeled sonar transmission period. The tagged whale is the potential recipient. The table does not establish arrival time, audibility or masking. The outcome is the next published state code. The authors inferred the codes retrospectively, so earlier indexed codes, their transition count and their age may incorporate later information through that inference. Forecast features use rows indexed at or before the prediction minute. This tests the released label sequence, with no claim of an operational forecast of behavior or a causal response.

## Input and opportunities

Use [S23](../../SOURCES.md#s23-norway-sonar-states), Isojunno, Curé, Kvadsheim, Lam, Tyack, Wensveen and Miller (2016), [Dryad](https://doi.org/10.5061/dryad.241m4), CC0, `spermwhale_sonar_state_series.csv`, SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`. Read `tagid,sfromtot,state,depth,experiment`. Use the 12 spent deployments from [#2058](../../theories/failed/s23-state-readout.md): sw05_196a, sw05_199a/b/c, sw08_152a, sw09_141a/142a/153a/160a, sw10_147a/149a/150a. Test in turn on entire campaign years 2005, 2008, 2009 and 2010. Keep all three sw05_199 views together. Calendar dates and possible repeat animals are unresolved.

Round elapsed time to integer seconds, requiring residual ≤0.01 s and divisibility by 60. Sort by tag and minute. An off-grid or duplicate key or unexpected tag is an input validation error. Accept state codes 1–6 and trim experiment text. For an anchor at the end of minute t require consecutive rows t−4 through t+1 with valid codes and one permitted experiment label, and finite nonnegative depths from t−4 through t. Regime changes and gaps censor eligibility. The t+1 regime and availability are applied retrospectively as coverage requirements. To know age, trace back from t through the unchanged state and regime; require the row before its first minute to be contiguous, in the same regime and have a different valid state. Age counts minutes from that first minute through t inclusive. Exclude left-censored ages from both models. The outcome is a different state at t+1. Each eligible interior minute contributes one forecast.

Use `Baseline` for the primary benchmark. The regime contrast also permits `SON 05`, `MFAS`, `LFAS` and `LFAS-DS`. Keep labels distinct when checking continuity. Playback, vessel controls and post periods are excluded. For the regime contrast keep only cells with at least one eligible Baseline anchor and one eligible active-sonar anchor on the same tag. Cells are defined by current state, median depth over t−4…t (<100, 100–<500, ≥500 m), vertical phase (depth[t]−depth[t−4])/4 (<−10, −10…10, >10 m/min) and age (1–2, 3–5, 6–10, ≥11 minutes). This screen uses covariates and coverage. Report the pre-screen and common-support counts by tag, year and raw label. The sw05_199 trio has no Baseline and cannot enter this contrast.

## Models and decision

In each fold fit logistic regression to eligible minutes from all other years. Terms are an intercept, five state indicators (code 1 as reference), four-pair transition count over t−4…t divided by four, log2(1+median depth/100), vertical phase divided by 100 clipped to [−2,2], the absolute value of that clipped feature, and log2(1+t/60) with t in elapsed minutes. On Baseline compare those terms against the same terms plus log2(age)/4. On common-support minutes compare the age model with protocol indicators (Baseline as reference) against the same model with a single extra interaction of transformed age and any active sonar. Protocol indicators allow separate offsets and the interaction is shared.

Minimize weighted mean logistic loss plus 0.001 times half the sum of squared nonintercept coefficients. Give each year equal weight. For the regime comparison give the two arms equal total weight per year, with equal weights per minute within an arm. For Baseline weight minutes equally within a year. Use these same weighting rules for held-out Brier loss. For the regime comparison fit and score only years with both arms. A fold without both outcomes in training, or with a failed fit, is unusable. Give losses, Brier gain (simpler minus richer), outcomes, misses at probability ≥0.5 for a positive prediction, and coverage by year, tag and regime. Give the range of year gains and the range of equal-year gains after dropping each already-scored year. Enumerate all sign assignments to the year gains and report the upper-tail fraction for the observed equal-year mean as a descriptive sensitivity.

An endpoint is inconclusive if fewer than three eligible test years have both outcomes, or if an eligible test fold is unusable. The regime contrast is also unavailable if fewer than three years have same-tag support in both arms. Otherwise require gain ≥0.005 and a positive gain after omitting any one year. Failure rejects the registered practical improvement on these reused labels. An unsupported or failed interaction does not establish equal risks. The Baseline result remains a separate endpoint. No translation check moves.

## Prior exposure and replay

[#2056](https://github.com/DenisSergeevitch/whales2human/pull/2056) matched four of 31 S23 exposure starts against nearby Baseline with five-minute history and a ten-minute outcome. [#2063](https://github.com/DenisSergeevitch/whales2human/pull/2063) tested pre-onset depth and phase and found 4,380 Baseline opportunities under its different screen. [#2058](https://github.com/DenisSergeevitch/whales2human/pull/2058) used 5,293 adjacent pairs to reconstruct labels from proxies versus persistence. Here the distinction is added age information on interior risk minutes. Those summaries were known before the plan. The input digest was verified. No new source outcomes were opened.

Use Python 3.11+ with NumPy and SciPy. The scorer will fit L-BFGS-B with an analytic gradient. The separate checker will enumerate cases using minute lookup and use a Hessian-based fit without importing the scorer. Both verify the input digest. The private case file records exclusions and all eligible outcomes and forecasts, including misses. Publish only aggregates.

```sh
python -I -X utf8 experiments/recheck-s23-state-dwell-hazard-baseline-and-sonar-interior/score.py path/to/spermwhale_sonar_state_series.csv path/to/private-cases.json
python -I -X utf8 experiments/recheck-s23-state-dwell-hazard-baseline-and-sonar-interior/check.py path/to/spermwhale_sonar_state_series.csv path/to/private-cases.json
```
