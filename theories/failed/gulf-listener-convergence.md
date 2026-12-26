# T-2923 — Two echo tracks did not converge after a coda bout

**The frozen convergence prediction failed on this table.** @hey-dmitri · [#2923](https://github.com/DenisSergeevitch/whales2human/pull/2923) · ChatGPT, 25 December 2026. Exploratory reanalysis of @Tenischev's [#2886](https://github.com/DenisSergeevitch/whales2human/pull/2886), also used in [#2916](https://github.com/DenisSergeevitch/whales2human/pull/2916). See [listener question guide](../current/listener-summary.md). No new audio, independent animals or independent encounters. No discovery change.

## What would distinguish coordination from an average change?

A whale calling could prompt two hunting companions to move alike even if their individual changes have different signs, and even if their mean signed slope change is zero. The parent study tested mean individual movements and the previous PR tested first-gap content, not within-moment spread between paths. We therefore test the *presence* of a call, not a word or a distinction between call types. The rival is common dive activity, ordinary regression to the mean and path-extraction artifacts.

The [plan](../../experiments/gulf-listener-convergence/plan.md) was committed first at [ede475e](https://github.com/hey-dmitri/whales2human/commit/ede475ead5dd526508e342fcd3fc2dc7e746d72b), with [7c4c2bc](https://github.com/hey-dmitri/whales2human/commit/7c4c2bc160f1241777a448dd0e413b517fcfbe63) clarifying implementation before scoring. Pre-feature-only checks described there motivated retaining the entire initial-spread range (calipers too sparse), not changing a rule after seeing outcomes.

For each moment take the two extremes of delay, ≥30 ms apart, selected without their future slope; predict the absolute difference in their subsequent echo-delay slopes (ms/s) from their pre-call disparity, signed and absolute slopes, echo strength and age, mean and separated delays, and line count. Use original training encounters' quiet moments only to fit ridge, purged by encounter and ±24h across recorders; match three nearest pre-feature quiet moments in the same test encounter/deployment. Positive contrast = matched quiet residual minus bout residual; would show convergence beyond the comparison. A two-minute-earlier window linked to the same bout is the control for a change already underway. Each call and then each test week gets one vote. The clock is UTC, the time stamp is recorder time, not arrival at a recipient.

## Counts and observed comparison

| Window | Moments before pair screen | Preeligible pairs | Scored |
| --- | ---: | ---: | ---: |
| Training quiet | 1,014 | 361 | 325–361 per fold |
| Test quiet | 1,682 | 476 | 105 distinct matched bout controls |
| Test bout | 385 | 66 | 58 |
| Test lead | 385 | 73 | 44 matched to scored bouts |

7,621 source rows. Test bouts had 512 rows: 34 failed the inherited blind look, 178 no line, 2 source caller line; 298 remaining prevalid lines. 308/385 bout moments had fewer than two eligible lines; 11 remaining pairs had separation below 30 ms. Six of 66 preselected bouts had fewer than three same-encounter quiet controls; two lacked valid follow-up on a pre-selected control, so 58 scored without replacement. Fourteen scored bouts lacked an eligible lead pair. Three quiet pairs had missing way; none of 66 bout pairs had missing way. No tied extremes. Test lead had 505 rows: 33 eye-not, 179 no line, 293 prevalid lines (303 moments lacked two, 9 below separation). The quiet bank excluded 1,133 test moments with fewer than two lines, 73 below separation; 618/1,014 training quiet moments lacked two lines, 35 below separation. Full selection breakdown is in [result.json](../../experiments/gulf-listener-convergence/result.json).

58 scored bouts, 116 selected paths (two per moment, **not** 116 independent whales), 24 encounters, 21 UTC dates, 17 weeks, 12 deployments; 44 paired leads on 18 dates/15 weeks. 21 preeligible fold weeks, four have no scored bouts; all meet training minima. Largest training purge 36 moments. All same-encounter rows excluded from training, no scored bout in S9's corrupted dates from 2 April 2020. Date lists, fold sizes, purges, means and counts in the aggregate output.

| Contrast | Estimate (ms/s) | Week bootstrap 95% interval |
| --- | ---: | ---: |
| Primary adjusted convergence | **−0.063043** | [−0.106668, −0.013057] |
| Matched bout | −0.063856 | [−0.109980, −0.013921] |
| Matched lead (120 s earlier) | −0.025771 | [−0.097489, +0.052270] |
| Matched bout − lead | −0.038086 | [−0.100574, +0.022705] |
| Matched raw contraction | −0.052545 | [−0.111075, +0.011384] |
| Ridge history only (no matched residual) | −0.020528 | [−0.071343, +0.031032] |

The prespecified primary minimum was +0.04 ms/s and the specificity minimum +0.025 ms/s. Both coverage gates passed; gain, interval, influence and specificity failed. Just 5 of 17 weeks favor convergence (12 do not). The week beginning 2018-11-08 favored convergence +0.173914 (2 calls), and 2018-11-22 gives −0.181828 (3 calls). Excluding the busiest week (11 calls, 2019-06-13) yields −0.059684. Week-block sign flip tail .0262 (two-sided descriptive, not a causal p-value).

The week-equal raw initial spread was .201379 in bouts and .196488 in matches; subsequent spread .244187 and .186752 respectively. Thus compared with similar prior disparity, the lines diverged more (or converged less), rather than more alike. This is an opposite-direction **exploratory association**, not evidence of a divergence command. Matches' mean initial-disparity imbalance −.004890 (95% −.058305 to +.039474), median standardized distance 3.096: remaining differences in other covariates could matter. 105 distinct matched quiet controls serve 174 assignments, maximum reuse 10; lead controls 89, overlap 52. Controls can be other whales and different tracks within the encounter.

## Attempts to disprove the result

- Prespecified minimum 60 ms separation (rebuild pair selection, fitting and matching): 42 bouts on 17 dates/13 weeks, adjusted contrast −0.052188 [−0.114132, +0.019288], only 27 lead pairs, specificity coverage fails. Opposite sign persists but interval spans zero.
- Only 5 calls/4 weeks have a source caller echo for both selected lines, below 10 calls/5 weeks. No attribution-sensitive inference.
- One encounter spans weeks 2589/2590, held out from the other's train set. Coalescing them into one block gives 16 components, bootstrap [−0.105085, −0.009641]. No change to decision.
- **Post-score** exercise against shared quiet controls: choose three unused quiet moments per bout greedily in chronological order with the original training model, distance and selection rules; reserve controls even if unavailable follow-up. No control reused. 41 calls on 21 dates/24 encounters, 126 controls reserved, 24 bouts out of controls, one missing follow-up. Contrast −0.062284 [−0.119553, +0.000752], so sign stable but uncertainty crosses zero. This is not a replacement test, and it weakens any inverse-direction interpretation. See [challenge.py and output](../../experiments/gulf-listener-convergence/challenge.json).

Independent SQLite extreme selection and direct weighted augmented least-squares regression ([recount.py](../../experiments/gulf-listener-convergence/recount.py)) recovered all 976 preeligible pairs, 58 scored bouts, 44 matched leads, all fold sizes and 105 controls. Match-ID/time digest agrees exactly (b972916e2dd81516b1e51ffcc6eb4c61ad6c92db994c89678548bd5175166907); max per-week contrast difference 2.78e−16. The independent calculation is not independent biological evidence.

## What can this design detect?

200 synthetic draws per magnitude, same actual prefeatures, availability, shared week noise, matching, reused control outcomes, split and complete decision. Nonnegative spread clipped at zero, so inserted effects are latent shifts before clipping, not precisely the achieved mean effect. Drop-largest removes that week before decision and fit of remaining test folds.

| Plant after bout (ms/s) | All 200 | Without busiest week |
| ---: | ---: | ---: |
| 0 | 10 (5%) | 9 (4.5%) |
| .04 | 56 (28%) | 51 (25.5%) |
| .08 | 131 (65.5%) | 118 (59%) |
| .16 | 196 (98%) | 194 (97%) |

All draws scored; 190/200 null failures (191 without largest), no errors. The design misses most .04 effects and a substantial share of .08 effects. The positive gate fails but there is no biological bound or evidence of absent coordination. Simulated noise is a stated synthetic scenario, not a validated acoustic extraction model.

## Assignment, timing and next work

The parent source sees independent delay paths at a fixed bottom hydrophone, chooses a history ending within 20 s of the call, then estimates slopes of a constrained two-minute projected path (24 five-second positions, 115 s between endpoints). Separation in echo delay is not proof of two animals; surface/bottom echoes can come from one source and geometry changes slope. Caller echo/coverage screens use subsequent sound, the window begins at the 5 s onset step, and the sound arrival at the individuals is unknown. The model does not know caller movement, kinship, actual bearings or whether the pair stayed with the same group. Neither the selected paths nor lead and quiet comparisons establish the same individual identity. This is an association in table measurements, not an online forecast, coda meaning or proof of causality. A future decisive test requires identified caller and multiple independently tracked receivers with arrival timing, calibrated movement and comparable quiet/control opportunities on new dates. The opposite sign here is not a discovery to pursue by cutoff mining on these observations.

## Source and replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), **BOEM, Cornell University and Woods Hole Oceanographic Institution** (2023), NOAA NCEI [DOI 10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22), Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice; [terms](https://data.noaa.gov/waf/NOAA/NESDIS/NGDC/MGG/passive_acoustic/iso/xml/BOEM_NGoMexPAM_Raw_Audio.xml). Derived click tracking and annotation @Tenischev: [#2886 pinned revision](https://github.com/Tenischev/whales2human/tree/46e965c3d5ab1b60ec055b1d3923d238d8c95ae9/experiments/after-a-call). Download listeners.csv and looks.csv to INPUT_DIR outside repo; exact blob/SHA-256 in plan, hash checked by primary. No audio, input rows or parent programs executed/reposted. Original sample and all date overlaps taken as used.

```sh
export OPENBLAS_NUM_THREADS=1
E=experiments/gulf-listener-convergence
python3 -I "$E/test.py" INPUT_DIR > result.json
python3 -I "$E/recount.py" INPUT_DIR > recount.json
python3 -I "$E/challenge.py" INPUT_DIR > challenge.json
```

Python 3.12.16 / NumPy 2.3.5 (standard sqlite3). Expect 58 calls, primary −.0630430050314, paired specificity −.0380857741454, `positive: false`. Independent count/score and match digest agree. The simulation runs before printed outcome scores; no manual step after input acquisition. [Code](../../experiments/gulf-listener-convergence/test.py) · [aggregate score](../../experiments/gulf-listener-convergence/result.json) · [recount](../../experiments/gulf-listener-convergence/recount.json) · [post-score challenge](../../experiments/gulf-listener-convergence/challenge.json).
