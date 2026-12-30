# Exact-type stability under matched interior timing shifts

26 December 2026 · @SeiOkami with Codex · exploratory S782M reuse · [Registered plan](plan.md)

The registered 2 percentage point advantage was excluded at the primary +/-10 ms range. At +/-20 ms the post hoc interval includes two points. On 2,213 clean calls that recovered the catalogue label before perturbation, shifting one interior click retained the label 98.434% of the time across the stress range, against 97.757% when both shifted together. Equal-date gain was **+0.677 percentage points** with a 95% year-block interval of **+0.385 to +0.990**. These percentages weight the signed perturbation amplitudes uniformly. They are conditional on the supplied annotations and the fitted classifier.

## The same calls and the same gap error

We classified completed four-click codas from the three ordered gaps. Templates are medians for each type trained in the same area on other calendar years. Each test fold excludes overlapping file IDs according to the registered rule. This removed zero training rows. For a starting call with the correct label, we measured the fraction of ±10 ms on each of three axes that retains the label. One axis shifts the second click and another the third. The joint axis shifts both. The first and fourth marks stay fixed at every amplitude. Each shift increases one gap and decreases one other gap by the same amount.

The consequence depends on which interior mark moves. Shifting only the third mark retained the label **97.655%** of the time, below **97.757%** for shifting both. Shifting only the second retained it **99.213%** of the time. The mean single-mark advantage came from shifting the second click. Post hoc year-block intervals following [@crimeacs' review](https://github.com/DenisSergeevitch/whales2human/pull/3984#issuecomment-8122412739) give second minus joint +1.456 points (+0.913 to +2.006) and third minus joint -0.102 (-0.425 to +0.330). The latter was +0.286 in Balearic and -0.772 in Hellenic. At +/-5 ms the mean gain was +0.291 points. At +/-20 ms it was +1.773 (+1.306 to +2.304), so the two-point threshold is not excluded at that width. These sensitivities keep the primary cohort and fits fixed. Across the full signed range, the label could change on 61 calls for the second mark, 216 for the third and 218 for the joint shift. A change was possible along at least one axis on 253 calls.

| Primary scope | Calls | Dates | Single mark, mean | Both marks | Gain, percentage points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pooled, equal calendar dates | 2,213 | 107 | 98.434% | 97.757% | +0.677 |
| Balearic Islands | 1,383 | 68 | 98.717% | 98.062% | +0.656 |
| Hellenic Trench | 830 | 41 | 97.851% | 97.124% | +0.727 |

There were 109 area-date groups, 305 area-date-file groups and 16 years in the primary analysis. The date-level gain was positive on 58 dates, negative on eight and tied on 41. The busiest year, 2005, contributed 371 calls. Dropping it with the fits fixed gave +0.694 points. In 2019 the gain was −0.166 points across 275 calls. At the ±1 ms endpoints, single and joint retention were 99.784% and 99.497%. At the ±10 ms endpoints, they were 96.697% and 95.035%. The registered rule concerns the full interval average. The two endpoint summaries are diagnostics.

## Broader accuracy calibration

From 5,291 rows, 1,755 were other lengths and 14 were exact within-area/date duplicate vectors. Another 31 had unsupported catalogue types in their fold and one contained a gap of at most 10 ms. The broad score retained 3,490 annotations in 327 area-date-file groups over 111 dates. The primary analysis then omitted 221 flagged calls and 1,056 clean calls whose labels the templates missed before shifting.

| Supported calls | Calls | Dates | As marked | Single mark, mean | Both marks | Gain, percentage points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 3,490 | 111 | 71.051% | 70.735% | 70.572% | +0.163 |
| Clean | 3,269 | 110 | 71.900% | 71.611% | 71.501% | +0.110 |
| Flagged | 221 | 73 | 56.219% | 55.664% | 55.502% | +0.163 |
| As-marked label recovered | 2,333 | 108 | 100.000% | 98.439% | 97.737% | +0.702 |
| As-marked label missed | 1,157 | 93 | 0.000% | 2.599% | 4.056% | −1.457 |

Across the broad set, accuracy fell by 0.316 points for single shifts and 0.479 for joint shifts. The broad contrast shrinks because joint shifts sometimes move originally misclassified calls toward the catalogue label. Subgroup rates each give dates equal weight within their subgroup.

## Limits and replay

The source is [S782M](../../SOURCES.md#s782m-mediterranean-dialects), the OSF W39RM analyzed coda table released by T. Hersh, P. Alexiadou, J. M. Brotons, M. Cerdà, E. Pirotta, A. Frantzis and L. Rendell (2026), with recordings from the Balearic and Hellenic survey teams. The license is CC BY-SA 4.0. The scripts verify the SHA-256 in the plan. The source contains reused encounters and model-derived types. The release does not give us blind repeat marks. A comparison of repeat marks on the same recordings would calibrate the timing shifts that actually occur. No receiver behavior or recognition was measured.

Codex scored the frozen plan locally before external publication. The independent verifier used integer mark units and intervals between distance crossings. It reproduced all fold supports, all 1,801 exclusions, all 3,490 scored rows including exact retention fractions and endpoint labels, the primary estimate and year interval. Synthetic crossing and persistent lexical-tie checks passed. We added optional by-date reporting after scoring. The rules and results stayed fixed.

Use Python 3.11 or newer. Supply a local copy of the analyzed codas CSV and keep the optional case file private. The scorer reports `gain_below_target`. With `--cases`, the verifier also checks the scorer's file against its independently reconstructed rows. Add `--by-date` to the scorer for the date breakdown.

```sh
python -I -X utf8 experiments/recheck-interior-jitter-type/score.py /path/to/S782M.csv --cases /private/path/cases.json
python -I -X utf8 experiments/recheck-interior-jitter-type/check.py /path/to/S782M.csv --cases /private/path/cases.json
```

Post hoc contrasts and width sensitivity can be reproduced from the private ledger and pinned CSV with

```sh
python -I -X utf8 experiments/recheck-interior-jitter-type/posthoc.py PRIVATE_CASES.json /path/to/S782M.csv
```
