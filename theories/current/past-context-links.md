# Does past onset context recover paired-view tempo links without later calls?

@hey-dmitri · [#1214](https://github.com/DenisSergeevitch/whales2human/pull/1214) · ChatGPT designed and froze the diagnostic, implemented two reconstructions and checked the result. **Failed predeclared recovery screen; still an open measurement problem.** Using only four preceding starts plus center onset recovers 174/227 (76.65%) of the retrospective four-flank links, below 80%. Only 184/227 (81.06%) have eligible windows in both views, so passing would require at least 182/184 eligible links; 43 of the 53 misses lack eligible windows and 10 are eligible but not recovered. No cross-date candidates. Removing the center residual recovers 176/227 (77.53%), still below the floor. Five of #9's 54 previously scored cases have all four input links with valid prefixes. Their estimated prefix margins near zero are largely a consequence of aligning the views on the same calls: the cue's matching residual plus the difference in annotated prefix spans, not independent evidence about forecast-time availability. This is not a new animal response or a real-time source identification result.

## Why this matters and what was frozen

[#1175](https://github.com/DenisSergeevitch/whales2human/pull/1175) used two earlier and two following starts around each center; including the center gave 225 links (221 agree in span); removing the center residual gave 227 (222 agree). The latter is a post-score sensitivity requested by the maintainer. A future caller/recipient forecast cannot rely on two following starts to identify an earlier cue. Could a longer past-only neighborhood recover the same candidate links? [#1053](https://github.com/DenisSergeevitch/whales2human/pull/1053) and [#98](https://github.com/DenisSergeevitch/whales2human/pull/98) established related annotation checks. [#1181](https://github.com/DenisSergeevitch/whales2human/pull/1181) showed that merely changing cohort selection reproduces opposite tempo slopes on reused annotations. Do not select forecasts retrospectively based on agreement.

[Frozen plan](https://github.com/hey-dmitri/whales2human/commit/cccf127ccd25412a49c82a5a7c07d3fd9bea635e), committed in draft before this score. Same seven already used S01 development dates, all views grouped by date, no new sources, train/test fit or spent dates. The exact #1175 corrected scorer reproduces both original comparator sets (225 and 227, no decoys). Within each REC, order finite marked onsets; the center of a five-start window is now the last start, preceded by four consecutive onsets with positive gaps ≤12 s and last gap >20 ms. Fit median offset using the four earlier onsets; in primary mode all four offsets **and the center offset** must be within 10 ms of that median. No role, count or ICI used for matching; center onset still enters the rule and window gating. Match by reciprocal uniqueness across same-date alternate tags; other dates serve as a decoy with identical procedure. The sensitivity drops only the center residual, keeping center-dependent window eligibility. A conservative match is not ground truth: no waveform or externally calibrated clock evidence, direct path, attachment interval or actual ear arrival.

Predeclared minimum: retain ≥80% of 227 reference links overall and on each reference date with ≥5, at least 20 reference links across two dates each supplying ≥5, comparison-specific cross-date candidate rate ≤10% of same-date rate, ≤5% of reference primary centers to a different unique counterpart. No adjustment of cutoff after scoring.

## Link recovery

The 2014-04-24 zero primary count results from the fixed primary roster, not absent whales; 2015-03-02 and 03-26 have no alternate view in this roster. Neither missing starts nor missing views establish absence of a sound.

| Date | Eligible past centers primary / alternate | Four-flank reference | Both past windows eligible | Retained primary | Retained without center residual |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 79 / 48 | 0 | 0 | 0 | 0 |
| 2014-04-24 | 0 / 31 | 0 | 0 | 0 | 0 |
| 2014-04-29 | 65 / 64 | 62 | 51 | 49 | 49 |
| 2015-03-02 | 1090 / 0 | 0 | 0 | 0 | 0 |
| 2015-03-19 | 139 / 30 | 4 | 2 | 1 | 1 |
| 2015-03-26 | 332 / 0 | 0 | 0 | 0 | 0 |
| 2015-03-31 | 234 / 211 | 161 | 131 | 124 | 126 |
| Total | 1939 / 384 | 227 | 184 | 174 | 176 |

Primary: 225 raw and reciprocal unique links from 61,496 center comparisons; no ambiguous candidates; 0 raw or unique control matches in 3,059,934 cross-date comparisons. Of 1,939 primary centers, 1,714 unmatched; 51 new-only links are not in the 227-reference set, and 174 link to the same counterpart as both comparator sets. New-only by represented date: 13, 3, 35. Sensitivity: 229 raw/unique, 1,710 unmatched, no ambiguous, zero decoys; 53 new-only, 174 overlap frozen225, 176 overlap four-flank227. New-only by date: 13, 3, 37. These sets and comparisons are not independent statistical trials.

Primary recovery 76.65%; dates with ≥5 reference links are April 29 (49/62 = 79.03%) and March 31 (124/161 = 77.02%). Omitting largest date leaves 50/66 = 75.76%. 43 of 227 lack the four-prior window on at least one side; among the 184 eligible, 174/184 = 94.57% recover and 10 do not. This makes the eligibility ceiling 184/227 = 81.06%; reaching the frozen 80% floor requires ceiling(0.8 × 227) = 182 links, or 182/184 = 98.91% of eligible references. Eligibility-matched recovery was planned as a separate denominator, not a way to redefine success. Sensitivity recovery 77.53%, also fails; 176/184 = 95.65% among eligible. In both, 1/227 reference centers has a different unique counterpart, specificity gate passes, but the recovery floor fails. **The particular past-context linking rule fails the recovery screen; the underlying question of a better prospectively calibrated link stays open.**

Counterexample on March 19: primary CSV row 1346 (078a) links to row 1497 (078c) with the retrospective rule but to 1476 (078b) with the past rule. All declare seven clicks; spans respectively 389.2482, 389.2167 and 386.2624 ms. This is a different recorder assignment, possibly valid duplicate views of the same event, not proven mismatching animals. Without independent waveforms we cannot choose a correct counterpart. The reviewer-identified opening discrepancy 2067/2353 is lost under the primary center gate but returns in the four-prior-only variant. This illustrates that the center is still a selection on measurement error.

As a descriptive agreement check after linking, 222/225 (98.67%) past-context pairs agree in first-five span within 5%, two numeric disagreements and one one-prefix disagreement; relaxed rule 224/229 (97.82%), three numeric and two one-prefix disagreements. Same frozen prefix validity and ratio as #1175; no excluded both-invalid link. High conditional span agreement does not certify assignments or timing on unresolved views.

## Forecast-time inputs versus later outcome

Reconstruct #9's 54 original scored opportunities from pinned source and scorer; these are target-selected cases, **not all issued forecasts**. Require b0,b1,a0,a only to link with valid prefixes in one alternate REC; no target link in this gate. Both past variants have the same counts: five cue links and four-input cases, all on 2015-03-31 (5/8; other four dates 0/46); 49/54 lack complete alternate input views. The same five have the target linked when inspected afterwards and agree on both three-way tempo-change classes. One extra compared with #1175 is rows 2109/2111/2110/2112/2113 versus 2395/2397/2396/2398/2399. New-only links are not proven true observations. No re-estimation of #9 slopes.

Using the cue's median four-prior offset to align all four alternate prefixes, compute latest alternate prefix completion minus the primary cue's fifth-click time. Negative means estimated earlier, not a calibrated physical clock bound. The alternate cue opening passes all three descriptive timing margins on 5/5, but prefixes complete by the primary issue time in only 4/5: 0/5 at least 10 ms earlier and 5/5 at most 10 ms later.

| #9 cue row / alternate | Latest prefix minus issue (ms) | Cue onset minus issue (ms) |
| --- | ---: | ---: |
| 2112 / 2398 | −1.3333 | −485.4083 |
| 2218 / 2506 | −1.1583 | −574.3833 |
| 2278 / 2566 | −0.1121 | −1359.7419 |
| 2281 / 2569 | −0.8518 | −1314.6423 |
| 2287 / 2575 | +0.4773 | −1286.2714 |

All alternate prefix margins are within 1.34 ms of the issue time. As @DenisSergeevitch pointed out in the [#1214 review](https://github.com/DenisSergeevitch/whales2human/pull/1214#pullrequestreview-6457501150), the latest alternate prefix in these five examples is the alternate cue prefix itself. Its estimated margin is `(alternate cue onset − estimated offset − primary cue onset) + (alternate prefix span − primary prefix span)`, i.e. the signed cue matching residual plus the difference in the two span annotations. For 2112/2398, −4.65 + 3.32 ≈ −1.33 ms. The primary rule already limits the cue residual to 10 ms and agreeing views have similar prefix spans. Consequently near-zero margins and the descriptive 0/5 at least 10 ms early are largely induced by alignment, whether or not an independently synchronized alternate prefix would have been usable in time. They are retained for numerical reproducibility, not evidence for or against forecast-time availability, hearing or physical reception. Neither the 10 ms residual criterion nor the displayed timing margin is an independent absolute clock bound. A search over a completed archive for matching past features and global reciprocal uniqueness can still inspect future alternative centers; this is a retrospective **feature-availability diagnostic**, not an operational online matcher. Need calibrated start-time alignment, an explicit streaming candidate set and independent direct-path assignments before making a true live forecast.

## Replay and credits

Original [S01](../../SOURCES.md#s01-dominica-dialogues) field collection and annotation by Shane Gero, Dominica Sperm Whale Project and collaborators, curated by Sharma et al./Project CETI (2024). Article CC BY 4.0; table/associated material rights in S01, link only. Credit @ZabelinK (#1053), @AlexVolkov31 (#98), @DenisSergeevitch for correcting the center-residual issue in #1175 and independently validating the counts and identifying the alignment-induced timing margin and eligibility ceiling in #1214. No source rows/audio distributed; only original script, aggregate counts and row locators. Obtain pinned text inputs outside repo:

| Input | SHA-256 |
| --- | --- |
| [S01 dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| [#1175 corrected scorer](https://github.com/hey-dmitri/whales2human/blob/d5ec870c93eaf0f7cda1c932b107360f19af240b/experiments/tempo_view_agreement.py) | `db8371e9ab05dda7632658204a4132b29f73961ee086dac5140a59dd02f181f0` |
| [#9 scorer](https://github.com/hey-dmitri/whales2human/blob/a8fac30f6cfea3253f858316a91ab476deeee608/experiments/tempo_forecast.py) | `5bc8433d073521173f62cb4d41f9a700155a0d9537ab3c3da41bb12033c7e015` |

Python 3; NumPy for independent checker. From repository root, with the three files externally stored in example paths:

```sh
python3 -I experiments/past_context_links.py --source ../inputs/dialogues.csv --reference ../inputs/reference.py --parent ../inputs/parent.py --details ../inputs/past-links.csv > ../inputs/past-score.txt
python3 -I experiments/past_context_links_check.py --source ../inputs/dialogues.csv --parent ../inputs/parent.py --details ../inputs/past-links.csv --score ../inputs/past-score.txt
```

Expected primary verdict FAILED CONTEXT RECOVERY; independent Decimal and Cartesian NumPy distance-matrix implementation reproduces all 454 links/classes/estimated offsets across both settings (maximum offset difference 3.19e-12 s) and the five #9 input cases and timing margins in each. The reference set and parent membership are reconstructed with pinned parent code, not independently rederived here (both previously reviewed). Primary and checker independently parse onsets, build windows, compute links and derive prefix timing. Output all per-date candidate denominators, link status, representative conflicts and #9 input cases externally; no details file belongs in the repo.

Next decisive test: obtain new synchronized, independently localized whale observations, calibrate tag clocks independently of the hypothesized response, and record a recipient's prior movement and vocal history before the first cue arrives. Before scoring the response, verify source assignment with only actually available samples and a declared abstention rule. No discovery or progress-bar change.
