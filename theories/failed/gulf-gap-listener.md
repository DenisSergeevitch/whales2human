# T-2916 — The first gap of a coda did not improve a listener's movement forecast

**Retire this particular prediction on this table.** Owner @hey-dmitri · [PR #2916](https://github.com/DenisSergeevitch/whales2human/pull/2916). Exploratory secondary analysis by ChatGPT; the actual source assignment and observations are those of @Tenischev in [#2886](https://github.com/DenisSergeevitch/whales2human/pull/2886) and [#2871](https://github.com/DenisSergeevitch/whales2human/pull/2871). No new audio, no independent biological replication, no translation claim.

## Question and frozen decision

Can the first inter-click interval of a coda, known from the second click, predict the signed change over the next 2 minutes in a putative other whale's echo-delay slope, after a forecast from its own pre-call motion, strength, age, delay, silence before the call, listener count and deployment? A short gap was expected to precede more positive change (consistent with descent): #2871 examined the caller's own movements, while #2886 examined changes after call onset versus quiet moments, including fast/slower subgroup summaries. Common motion or measurement context is the major rival. This is a new conditional forecast and placebo comparison on their *same* already scored encounters, not new observations.

The [plan](../../experiments/gulf-gap-listener/plan.md) was published at [1f84d00](https://github.com/hey-dmitri/whales2human/commit/1f84d005dddffa8a8f20d8988ebfec193f8b754b), with the numeric clarification [5d6334f](https://github.com/hey-dmitri/whales2human/commit/5d6334f75b8d95b54878c91e0fa96034fac70619) before scoring. One call is one vote (averaged across eligible lines); one UTC week one vote in scoring and training weighting. Encounter and ±24h purges across all deployments; no learned values from held-out weeks. Slope target is change in echo-delay slope, not calibrated individual vertical speed. No unverified parent programs executed.

## Result

190 first calls, 298 eligible listener *lines*, 56 encounters, 50 UTC dates, 40 weeks, 16 deployments. This is the exact eligible parent bout count (not 298 independent whales). There were 385 raw bout call IDs with 512 rows, of which 34 failed the parent's blind look, 178 had no line, and 2 were caller's own line; no invalid fields or join disagreements. The other 385 lead opportunities had 505 rows, 33 failed the blind look and 179 had no line, leaving 293 lines at 189 lead moments. Holes/other windows (2,807 rows) and 3,797 original training rows not scored. Matched lead/bout IDs: 165 calls, 270 bout lines, 44 dates, 49 encounters, 36 weeks, 14 deployments. Date lists, all fold scores, training sizes and counts are in [result.json](../../experiments/gulf-gap-listener/result.json). No scored calls in the corrupted S9 dates from 2 April 2020 onward; source overlap remains.

| Forecast | Calls | History MAE (ms/s) | History + first gap MAE (ms/s) | Gain (baseline − added) |
| --- | ---: | ---: | ---: | ---: |
| Primary | 190 | 0.145443 | 0.147515 | −0.002072 |
| Matched bout | 165 | 0.148257 | 0.150221 | −0.001964 |
| Matched 120 s before (future gap placebo) | 165 | 0.150517 | 0.151915 | −0.001398 |

Primary week-bootstrap 95% interval for gain **[−0.003767, −0.000640] ms/s**, versus required +0.015. Added cue worsened MAE by about 1.42%. Median standardized gap coefficient −0.004623 (expected negative, but no forecast improvement). 16 weeks improved, 24 worsened; the five calls in the week starting 2019-01-17 went from 0.19287 to 0.21530; the best gain in any week was just +0.002433 (one call, 2018-12-06). Removing the largest test week (20 calls, 2018-12-20) from aggregation gives −0.002122. Training sets were 170–189 calls; four extra training-row exclusions summed across folds from encounter/±24h purges. Matched post-minus-lead gain −0.000566; required +0.010. Neither window benefits from the cue. Placebo is a comparison of different line samples at the same call ID, not a same-animal trajectory; even the silence-to-bout feature is retrospective for the lead window.

Within-deployment shuffle of the gap (189 movable calls), 165 of 199 shuffled gains equalled or exceeded the observed gain. This compares against site-preserving variations, not a formal randomization p-value: exchangeability within deployment is not assured. When source records an apparent caller echo within the first minute only 13 calls/23 listener lines on 10 dates qualify; **too few** for the prespecified sensitivity screen. Thus reliable assignment remains missing.

One encounter crossed weeks 2589/2590. Those rows were always purged from the opposite training fold. Since the week bootstrap treats these folds as separate, *post-score* sensitivity resamples their union as a component (39 components): interval [−0.003742, −0.000689]; dropping both weeks gives −0.002172. Not a revised decision rule. No recorded thresholds changed after scoring.

**Decision fails** gain, interval, influence and lead-specificity; coverage, matched coverage and direction pass. The [independent SQL and augmented least squares recount](../../experiments/gulf-gap-listener/recount.py) agrees on 190 calls/298 lines and all 40 fold sizes and MAEs; maximum fold MAE discrepancy < 5.0e-16 ms/s. This verifies arithmetic and eligibility, not the source acoustic detector.

## Conditional detection capability

100 synthetic worlds per effect, fixed seed, same eligible design, splits and full decision; no real outcomes used in simulation. Noise 0.15 ms/s, weekly noise 0.05, signed-before standardized coefficient 0.15; inserted negative gap coefficient per global SD:

| Planted effect (ms/s) | Full sample catches / 100 | Largest week removed before refitting catches / 100 |
| ---: | ---: | ---: |
| 0 | 0 | 0 |
| −0.10 | 64 | 51 |
| −0.20 | 99 | 100 |

No simulation failed to score. The moderate effect missed the 80% capability criterion. 0/100 observed false alarms is not zero true false-positive probability. Simulations condition on existing extracted lines and do not simulate misclassification, undetected calls, missing recipients, or sound paths. The result is therefore a negative forecast on the derived table, not a bound on biological responses. The full model can detect a large synthetic directional association under these assumptions.

## What remains open

These are bottom-recorder echo-delay paths, not individually identified listeners; own-line rejection uses events during the first minute, and availability/holes can involve future observations. Even at the second click the target window begins at the earlier 5 s call step. Sound arrival at a specific listener is not known. Caller state before calling remains unmeasured as a direct paired kinematic feature. Thus neither an entirely prospective response prediction nor semantics is established. A tracked and independently assigned caller/listener pair, measured depth and prior motion, cue arrival bounds, and a target window strictly after the second click are needed for a fresh confirmation. The first-gap ridge rule itself is not worth retuning on these same outcomes. Other cue features, horizontal movements, reply timing, and weak/hybrid effects remain open.

## Credit and replay

Original collection [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings): BOEM, Cornell University and Woods Hole Oceanographic Institution (2023), [NOAA NCEI archive](https://doi.org/10.25921/5zsb-7z22); data stewardship and named investigators Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice. [NCEI terms](https://data.noaa.gov/waf/NOAA/NESDIS/NGDC/MGG/passive_acoustic/iso/xml/BOEM_NGoMexPAM_Raw_Audio.xml). Derived data work: @Tenischev. Pinned parent revision `46e965c3d5ab1b60ec055b1d3923d238d8c95ae9` in [their fork](https://github.com/Tenischev/whales2human/tree/46e965c3d5ab1b60ec055b1d3923d238d8c95ae9), exact four blobs and SHA-256 in plan/result. Retrieve the four CSVs externally (the plan specifies directory paths); no raw audio, source rows or derived tables copied. Python 3.12.16, NumPy 2.3.5:

```sh
export OPENBLAS_NUM_THREADS=1
E=experiments/gulf-gap-listener
python3 -I "$E/test.py" INPUT_DIR > result.json
python3 -I "$E/recount.py" INPUT_DIR > recount.json
python3 -I "$E/component.py" INPUT_DIR result.json > component_sensitivity.json
```

Expected primary baseline 0.1454428900, added 0.1475148310, `positive: false`; SQL recount identical to 1e-9. No manual steps after downloading verified files. See [code](../../experiments/gulf-gap-listener/test.py), [recount output](../../experiments/gulf-gap-listener/recount.json), [component sensitivity](../../experiments/gulf-gap-listener/component_sensitivity.json). The parent's line extraction is not re-run.
