# T-4473 · New companion buzz × recipient recent inactivity

**Not supported.** Exploratory reuse of 7 historical date clusters, not an independently replicated result. [Frozen plan](plan.md) was pushed at b158b5f63dd5ebd9d972695b1bb651995c69076d before scoring. The proposed mechanism was that a fresh marked feeding-buzz minute by one tagged whale forecasts another tagged whale's upcoming feeding-buzz minute particularly when the latter has no marked buzz in its own previous two minutes. These are annotated self-produced feeding buzzes, not verified received signals, coda semantics, prey positions or demonstrated listening.

## What the data say

2,139 eligible directional minute forecasts (931 target-positive; 22 ordered pairs, 7 date clusters; 23,100 candidates before complete-history, baseline, depth and cue-predecessor screens). Five dates had the specified four-stratum coverage. Lower Brier is better; equal directions within date, equal dates across dates. Each held date predicted by the other dates only. Source rows repeat in directional or overlapping windows and dates may share individuals.

| Model | Held-date Brier |
| --- | ---: |
| Training prevalence P | 0.24884673 |
| Recipient history and depth R | 0.15834252 |
| Joint prior motion and histories J | 0.15884479 |
| Joint plus new cue C | 0.15886893 |
| Joint plus cue and inactivity interaction G | 0.15842906 |

The gate improves on C by 0.00043987 Brier (0.277% relative; threshold 1%), but loses to recipient-only R by 0.00008654. It improves 5/7 dates (required 6), with positive interaction slopes in 7/7 overlapping training fits, and descriptive date-bootstrap 95% interval [0.00008733, 0.00078982]. One-sided exact sign calculation: 29/128 = .22656 (descriptive; dates not known independent). Removing the largest date leaves +0.00046580; all fixed-prediction delete-one gains remain positive (range +0.00033996 to +0.00055224). The gate is not supported despite a positive interaction coefficient and descriptive interval. No causal inference or claim of no communication.

| Date cluster | Forecasts | G benefit vs C (Brier difference) | Four-cell coverage |
| --- | ---: | ---: | --- |
| 2005-07-18 | 592 | +0.00028428 | yes |
| 2017-07-01 | 103 | +0.00083639 | no |
| 2017-07-05 | 200 | +0.00103933 | no |
| 2019-08-29/30 | 473 | -0.00023436 | yes |
| 2019-09-02 | 181 | +0.00030505 | yes |
| 2019-09-12 | 456 | -0.00012393 | yes |
| 2019-09-16 | 134 | +0.00097233 | yes |

Pooled unweighted raw counts (not independent or adjusted): recently active recipient, C0 562/873 vs C1 208/333; inactive recipient, C0 118/707 vs C1 43/226. An apparently favorable subgroup contrast is not a robust held-date forecast. Model scores, not these rates, govern the result.

## Attempts to disprove

- 199 local cyclic-shift decoys, refit on each shifted panel. None matched observed incremental C−G (+0.00043987); 2.5/50/97.5 percentiles −0.00041568/−0.00016526/+0.00008507. On average 25.86% of cue labels changed, 376/596 cells rotatable. This is not a calibrated randomization p-value: conditioning and serial structure may make rotations nonexchangeable. Positive signal in this control does not rescue the gate.
- **Future cue** starts only after the target minute ends. On the common 1,506-row subset, adding the interaction to the past cue worsens Brier by 0.397% (C .16697534 → G .16763879); future cue worsens by only 0.031% (.16638395 → .16643561). Future G also improves over the same J by 0.226%, whereas past G worsens by 0.495%. Past G loses to future G and recipient-only R (.16534779). Future cues cannot elicit an already-completed target; either reverse ordering, common drivers, autocorrelation or other selection can explain this. Both panels under-supported (3/7 past, 4/7 future); not a proof of reverse causation. It undermines time-direction specificity.
- Repair, coverage, exposure and overlap matter. Report every sensitivity without using them to rescue the primary.

| Sensitivity | Rows / dates | Supported dates | Relative C→G gain | G vs recipient-only R | Positive dates |
| --- | --- | ---: | ---: | --- | ---: |
| Repaired primary | 2139 / 7 | 5 | +0.277% | worse | 5 |
| Original flags | 2232 / 7 | 5 | -0.114% | worse | 3 |
| Omit affected dive windows | 1907 / 7 | 5 | +0.151% | better | 5 |
| Strict pre-first-exposure proxy | 895 / 3 | 1 | -0.149% | worse | 1 |
| Chart-covered acoustic histories | 1674 / 6 | 4 | +0.141% | better | 5 |
| Greedy nonoverlap (300 s) | 701 / 7 | 3 | +2.219% | worse | 5 |
| Ridge .03 | 2139 / 7 | 5 | +0.381% | worse | 5 |
| Ridge .3 | 2139 / 7 | 5 | +0.115% | better | 5 |

Nonoverlapping subset crosses the relative threshold but fails coverage, consistency and recipient-only comparator. The original annotation reverses the small gain; corrected primary is justified by independently documented chart repairs, not selected for effect. Omission interval end minutes are inclusive at their stated UTC minute starts. The chart filter is S160W only; earlier S148M has no chart support requirement. Strict exposure proxy is not guaranteed exposure-free. All source and model decisions were frozen; no new lag search.

## Reproduce

Use Python 3.9.6 with numpy==2.0.2, pandas==2.2.3 and rdata==0.11.2. Download these files using the immutable links below, under one private input directory. Do not copy raw input or row-level data into this repo.

- [S148M original workspace](https://github.com/Saana-I/CASvsPAS/blob/a57ccc287a3db4eb394f836489454ac99c879c0f/Manuscript_mtab_etab.Rd) (Isojunno et al. 2020, DOI 10.1242/jeb.219741, 2005 and 3S field/acoustic teams, CC BY 4.0).
- [S160W original workspace](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) (Wensveen et al. 2025, DOI 10.1016/j.marpolbul.2025.117742, 3S-2019-OPS field/acoustic teams; supplemental reuse terms unclear, link-only).
- [T-3375/T-2964 repair and coverage reference](https://github.com/DenisSergeevitch/whales2human/blob/f700c32ed653e16c7becc58c9fe328e3f28ca3d5/experiments/buzz-key/reference.csv) (140 corrected flags on sw19_244a, 117 on sw19_255b).
- SHA-256 pins in plan and script checked before read; compressed R workspace is parsed inertly, no R code evaluated.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install numpy==2.0.2 pandas==2.2.3 rdata==0.11.2
python score.py /path/to/private/input --output replay.json
python check.py /path/to/private/input --output verification.json
cmp result.json replay.json
```

[Full aggregate results](result.json) preserve pair and date losses, exclusion counts, strata, all decoy draws and sensitivities; [independent verification](check.json) matches every one of 2,139 independent dictionary-reenumerated ordered-pair keys, cue and target, max feature difference 2.22e-16, max forecast difference 9.58e-14 across five models. XDR2/XDR3 decoder is a separate inert read adapted from repository buzz_rdx.py, not rdata; estimator is augmented weighted least squares rather than normal equations; mutation of one target mark leaves its forecast inputs unchanged, while later rows can legitimately change. Same machine replay was byte-identical. BLAS on the tested macOS/NumPy combination emitted floating-point status warnings despite finite output and agreement with independent least squares; no precision guarantee across platforms beyond expected floating-point tolerance.

## Limits and next step

Separate tagged whales assumed from prior encounter inventory, not verified acoustic receivers. Minute-bin clock separation doesn't establish signal arrival; regular click and other activity within no-buzz minutes are unobserved by the gate. Shared foraging phase/prey, unknown spacing/received level, annotation and source windows, repeated animals and overlapping windows are unresolved. Only seven previously used date clusters, no unseen encounter or progress check, no changed discovery. Next decisive experiment: new closely monitored paired tags with measured direct sound arrivals, independent movement/prey annotations, synchronized clocks and sufficient inactive/active cue-positive/no-cue coverage. Test one frozen interaction on untouched encounters before comparing semantic interpretations.
