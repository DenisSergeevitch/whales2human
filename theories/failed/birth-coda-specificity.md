# No tested coda reliably identified the delivery or immediate care window

**None of 40 acoustic rules passed the exploratory specificity screen.** The nine rules with at least 20 delivery hits and 10% sensitivity flagged at least 6.86% of routine comparison calls on an average date. The best modeled delivery precision was 2.77% at a hypothetical 1% prevalence. Long, slow calls were enriched around delivery, yet the apparent enrichment depended heavily on one file. These results offer no basis for choosing a playback cue.

## Specificity for the estimated delivery interval

| Rule | Delivery, n=625 | Other retained S05, n=4,379 | S01, n=2,746 | Mean date flag rate | Proxy specificity | PPV at 1% | PPV at 10% |
|---|---:|---:|---:|---:|---:|---:|---:|
| W03 split five | 177 | 1,008 | 395 | 10.06% | 89.94% | 2.77% | 23.83% |
| Five, mean gap 100 to <200 ms | 174 | 2,516 | 345 | 11.49% | 88.51% | 2.39% | 21.22% |
| Four, mean gap ≥200 ms | 76 | 198 | 257 | 6.86% | 93.14% | 1.76% | 16.45% |
| Duration ≥1 s and mean gap ≥200 ms | 212 | 401 | 1,354 | 55.55% | 44.45% | 0.61% | 6.35% |
| Any five clicks | 477 | 3,629 | 2,033 | 77.91% | 22.09% | 0.98% | 9.82% |

Re-generating the complete 760-comparison table outside the checkout via `python3 -I experiments/birth_specificity.py "$HOME/whales2human-inputs" --out /tmp/birth_coda_specificity_760.csv` produces all 760 comparisons, misses, counterexample source lines, each day's numerator and denominator, deletion checks and alternate time buffers. The sample mix would distort raw precision. Each S01 date has equal weight in the comparison flag rate f. With target sensitivity s and assumed target prevalence p among annotated codas, modeled PPV = ps / [ps + (1−p)f]. Both prevalences are scenarios. S01 is a proxy for ordinary dialogue, with mixed behavioral states and incomplete coverage. It lacks independently verified negative labels for care or approach, so actual behavior PPV and alarms per hour remain unknown.

## Repertoire by approximate context

| Context | Calls | Five clicks | Split five | Long and slow | Median span, ms | Best modeled PPV at 1% among supported rules |
|---|---:|---:|---:|---:|---:|---:|
| Before fluke emergence | 462 | 354 | 178 | 115 | 824 | 3.73% |
| Delivery | 625 | 477 | 177 | 212 | 884 | 2.77% |
| Immediate post-delivery through noon | 202 | 134 | 36 | 25 | 821 | 3.12% |
| Pilot whale sighting to cluster separation | 408 | 270 | 70 | 22 | 723 | 3.81% |
| Intervening recordings | 1,329 | 1,159 | 216 | 142 | 703 | 5.21% |
| Late recordings | 1,978 | 1,712 | 508 | 97 | 706 | 5.40% |
| Whole encounter including uncertain times | 5,727 | 4,633 | 1,352 | 693 | 734 | 4.34% |

Long and slow calls fell from 33.9% during delivery to 12.4% immediately afterward and 5.4% in the pilot window. File 278 supplied 203/212 delivery hits, or 203/495 calls there versus 9/130 in file 279. Removing 278 lowers delivery sensitivity to 6.9%, below the 9.2% other-phase rate. Conversely, split fives appeared in 108/495 and 69/130 respectively, and were already common before delivery (178/462). Split fives occurred on **all seven** S01 dates in chronological order (10/175, 3/51, 7/114, 275/1,282, 46/245, 43/431, 11/448). Removing March 2 leaves an 8.16% mean flag rate. Source line 3159 in S01 is one counterexample.

The two-minute buffer retained 5,004 calls. One- and three-minute buffers retained 5,182 and 4,841, with 212/641 and 212/588 long, slow delivery calls. No rule passed in either scenario. A zero count among rare features would not establish specificity. With one birth and seven comparison dates these are descriptive sensitivities, with no meaningful between-birth interval or independent validation. The choices were exploratory and no hypothesis tests were selected by rank.

### Additional clock sensitivity after review

The observed fluke emergence at 11:12:45 appears to fall in an audio gap. No coda is assigned to that instant. After review (local pre-PR plan commit `c69fabd`), we kept the two-minute exclusions and allowed each early file start to vary from the earlier of two estimates minus 30 seconds to the later plus 30 seconds. The alternative readings use Fig. 6 gap shading and the supplementary Fig. S4 for 282. Relative seconds for 277–283 and 285 are −3070, −1758, −320, 485, 818, 1185, 1618 and 2332. These are scenario inputs with no second-level validation.

Between 600 and 633 calls could qualify for delivery. Giving every feature all its possible hits and dividing by only the guaranteed denominator overstates its attainable sensitivity. Even this upper bound yields at most **2.95% modeled delivery PPV** at 1% prevalence among potentially supported rules. The minimum comparison flag rate remains 6.86%. No timing-dependent phase passes, even allowing calls within one file to move independently. The later file groups remain fixed. This sensitivity does not resolve unknown common clock errors.

## Timing and eligibility

[Maalouf, DelPreto et al. (2026)](https://doi.org/10.1126/science.ady9280) describe four behavioral phases. Their [analysis notebooks](https://github.com/Project-CETI/whale-birth-data-and-analysis-suite/tree/440ccab6c877b757a44e358330eaecb01fa42494/network_analysis/notebooks) anchor completion at 11:45:45 local time on July 8, 2023. We used the same landmark and finer time windows from [Aluma et al. (2026), Fig. 6 and Table S1](https://doi.org/10.1038/s41598-025-27438-3). These are coarse temporal proxies. We cannot assign individual actions or reproduce the exact drone-frame sample.

- Flukes appeared at 11:12:45. Noon marks a nearby pilot sighting in the article. Exclude noon to the first pilot in the drone frame at 12:09:03, then follow to initial separation at 12:30:46. Do not infer absence of pilots from video gaps.
- The [published Fig. 6](https://media.springernature.com/full/springer-static/image/art%3A10.1038%2Fs41598-025-27438-3/MediaObjects/41598_2025_27438_Fig6_HTML.png) shows one-minute bars by file and omits partial final bins. In the 2008×1294 image, manually read first bar centers x = 232, 371, 520, 601, 637, 675, 719, 794 for 277–283 and 285 in sequence. Assign a start at (x−552)/6.22−0.5 minutes relative to completion, then add TfS. The first four 277 minute counts (47, 26, 35, 61) align approximately with the plotted bars. This assumption has no measured error bound. Exclude any coda touching a two-minute buffer either side of each boundary, including its full span. File 284 is absent. Pool 286–289 and the retained end of 285 as intervening, and 290–294 as late, well after the first fluke-up at 13:39. The last plotted cluster appears near +206 min versus +223 min for the last recording start in Table S1. No fine timing claim follows.
- S05 includes 5,731 annotations across 17 files in **one** encounter. One short and three internally nonpositive sequences were excluded, leaving 31,351 clicks in 5,727 calls. The main phase analysis abstained on 723 additional calls. S01 used only the seven development dates in experiments/README.md. Of 3,030 annotations, exclude 13 shorter than three clicks and one with an invalid gap. Keep the first view for cross-tag same-date equal-length sequences with all gap differences below 2 ms, removing 270 views. Retain 15,581 clicks in 2,746 calls. Gaps use nearest microsecond precision. No role or caller inference uses these matches.
- At coda completion classify counts 3–10 or ≥11, each count crossed with mean interval <100, 100 to <200 or ≥200 ms, duration ≥1 s, mean gap ≥200 ms, their conjunction, and W03 split five. The latter has exactly five clicks with two 200–320 ms gaps followed by two 100–200 ms gaps and first-pair sum ≥1.4 times the last. These are timing proxies. They do not reproduce Aluma’s named rhythm classes or variable-length Markov model.
- Frozen exploratory screen required ≥20 target hits, ≥10% sensitivity, ≤1% equal-date S01 flag rate, ≤1% flag rate in other retained S05 phases where applicable and ≥80% modeled PPV at 1% target prevalence against S01. No feature learning or split within a date. Annotation method, recording platform, group composition, prior activity and other species can all shift repertoire. No direct-path, caller, listener, or pre-existing movement evidence supports a next-action inference. Related [PR 64](https://github.com/DenisSergeevitch/whales2human/pull/64) targets turns and [PR 25](https://github.com/DenisSergeevitch/whales2human/pull/25) targets coda continuation on the same birth.

## Reproduction and credit

Run from the repository root with Python 3.11+ and the original files under `$HOME/whales2human-inputs/S01` and `$HOME/whales2human-inputs/S05`, passing an explicit `--out` path outside the checkout so no derived CSV is written into the git tree. Local pre-PR plan commits `1739634` and `e65910e` (not in this branch) preceded feature scoring; the script committed in this branch is `experiments/birth_specificity.py` (originally named `castra2_word_specificity.py` in the pre-PR plan), and an independent local Decimal-arithmetic check also verified the decisive counts during development.

```sh
python3 -I experiments/birth_specificity.py "$HOME/whales2human-inputs" --out /tmp/birth_coda_specificity_760.csv
```

S01 comes from [Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024)](https://doi.org/10.1038/s41467-024-47221-8), Project CETI and the Dominica Sperm Whale Project. S05 comes from Aluma et al., the same field teams and the University of Haifa annotators. The script verifies both SHA-256 values against the [source ledger](https://github.com/DenisSergeevitch/whales2human/blob/b97006fdce07f7216b0df52837241671efb828f9/SOURCES.md). S01 repository license unresolved. S05 paper CC BY-NC-ND 4.0. [Table S1](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-025-27438-3/MediaObjects/41598_2025_27438_MOESM9_ESM.docx) SHA-256 eab22ab5bf8dbe7fee8eb9cc8638710ea30918c4d04330cde029bc56c23d290d, Fig. 6 SHA-256 140d0341f835d75f1d3acf228858f22494fbaa445b7806308d273ba99f2a6aee. Maalouf code consulted as text only. Only original code and aggregate summaries in the patch.

NEXT: Obtain independently synchronized caller-resolved observations of support and approach, with matched routine periods from the same group and recorder. Test the frozen rule across separate encounters against each recipient’s prior course and ongoing group motion. No field playback is warranted.
