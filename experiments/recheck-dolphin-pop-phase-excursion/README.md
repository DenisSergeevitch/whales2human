# T-2526 · Relative phase excursions in dolphin pop trains

The released dolphin pop trains missed the registered ordering criterion. On 10 eligible trains from four alliances, the equal-alliance mean phase excursion was **0.14502 cycles**, compared with **0.12931** for the median of within-train orderings. Smaller values indicate tighter relative timing. The improvement was −0.01570 cycles (one-sided conditional reference p=.893). The calibration detected its planted phase-restoring process in **0 of 200** panels, so this miss leaves phase correction unresolved.

The [fixed plan](plan.md) was committed before scoring. Scoring took place locally before a public draft. @SeiOkami with Codex implemented the test and used an independent algorithm and input representation to check the paired results. This exploratory reanalysis uses the 21 previously scored trains from [#2526](https://github.com/DenisSergeevitch/whales2human/pull/2526) and [#3046](https://github.com/DenisSergeevitch/whales2human/pull/3046). No encounter was reserved.

## Paired results

The score measures cumulative phase deviations after removing endpoint drift. It uses the entire train and cancels a constant unknown start offset. The reference reorders intact paired intervals within each half, preserving same-index agreement, each half's tempo, and feasibility of alternating for some offset. There is no required separation or terminal proximity. Eleven of 21 trains (28 of 96 paired intervals) had fewer than four intervals. All 10 remaining trains (68 paired intervals) met the overlap and mobility rules. All 1,372 attempted reference orders across those 10 trains were compatible with strict alternation. The per-train moving fraction ranged from 91.7% to 99.8%.

| Alliance | Qualifying trains / released | Paired IPIs | Actual RMS (cycles) | Reference RMS (cycles) |
| --- | ---: | ---: | ---: | ---: |
| AC | 1 / 1 | 13 | 0.15865 | 0.13387 |
| KS | 3 / 4 | 16 | 0.07205 | 0.06950 |
| PB | 0 / 3 | 0 | — | — |
| RR | 3 / 10 | 21 | 0.23724 | 0.20444 |
| SB | 3 / 3 | 18 | 0.11213 | 0.10944 |
| Equal-alliance aggregate | 10 / 21 | 68 | 0.14502 | 0.12931 |

Dropping one alliance at a time kept the improvement negative (−0.02009 to −0.01000 cycles). Without RR, the observed/reference pair was 0.11427/0.10427, p=.782 and 7 trains. Without train 14, which contains the long interval discussed in #2526, it was 0.11992/0.10324, p=.947 and 9 trains. The long interval was left as released.

## Calibration

The published lone-train frame contains 279 trains and 2,413 intervals. The panel lengths supported 238 distinct donors. The 200 shared donor draws for each scenario used all 238 at least once, with 4,000 total donor selections. Only the 10 adequately long slots in each panel could enter. Every panel met the minimum real-test coverage despite individual omissions. The common tempo plus autonomous rhythms had 47 no-overlap slots and one immobile slot. The planted restoring process had four no-overlap slots and one immobile slot. The common phase clock had one immobile slot.

| Scenario | Eligible slots / 2,000 | Eligible IPIs | Median improvement (cycles) | p ≤ .05 alone | Full criteria / scorable |
| --- | ---: | ---: | ---: | ---: | ---: |
| Autonomous rhythms, shared tempo | 1,952 | 13,094 | −0.02093 | 0 | 0 / 200 |
| Planted phase restoration | 1,995 | 13,558 | −0.00638 | 1 | 0 / 200 |
| Common phase, independent jitter | 1,999 | 13,594 | +0.00029 | 22 | 0 / 200 |

No panel in any case reached the +0.05-cycle improvement. The common phase clock crossed the nominal tail threshold in 22 of 200 panels, despite having independently generated caller jitter.

The calibration is a check of the whole decision rule under specified constructed trajectories. Its failure to recover phase restoration prevents using the observed miss to exclude the planted mechanism. Actual selection can depend on a finer shared tempo trajectory, caller histories or unresolved missing pops. There is no linked direct-arrival clock or independently established receiver. Published train keys identify the units used here, with unresolved encounter dates and individual overlap. These results concern a selected sample of allied bottlenose dolphins and do not change the sperm whale evidence.

## Replay and input rights

Use the original three files named and SHA-256 pinned in the [plan](plan.md). Bronte L. Moore, Richard C. Connor, Simon J. Allen, Michael Krützen and Stephanie L. King released the [tables and code under CC0](https://zenodo.org/records/4943486) for their [2020 article](https://doi.org/10.1098/rspb.2019.2944). The article is cited under its separate terms. This contribution distributes original code and aggregates.

Python 3.10 or later, standard library only. Run from the repository root:

```sh
python -I experiments/recheck-dolphin-pop-phase-excursion/score.py DATA --cases PRIVATE_CASES.json
python -I experiments/recheck-dolphin-pop-phase-excursion/check.py DATA --cases PRIVATE_CASES.json
```

Both programs can omit the optional case-file argument. With it, scoring writes a private list of all real cases and all simulated exclusions and missed panels, and the check validates real train records against it. Scoring uses exact decimal offset bounds from the CSV; the check finds alternating orders by sorting pop times within cells bounded by all cross-role ties. The check verifies corresponding alliance and train lengths in first-appearance order between the CSV and workbook sheet 5. The workbook and CSV number their trains differently. All 192 matched intervals agree to within 1e−17 s, despite 141 differing at their final stored digits. The independent computation keeps the workbook precision and agrees on all real train classifications, the excursion and reference summaries, and p values in the overall, without-RR and without-train-14 analyses. This is an independent calculation on the same observations.


## Post-score threshold sensitivity

[The contributor](https://github.com/DenisSergeevitch/whales2human/pull/3950#issuecomment-8123303329) tested a separate phase-error model after seeing the score. Their simulation reported gains of at least 0.05 cycles in 2.3% of full-correction panels and 0% with half or no correction. The model's noise and within-alliance lengths were their assumptions. The local calibration above uses a different planted process and reached the full criterion in 0/200 panels. We did not reproduce the contributor's simulation.

For scale, the observed reference of 0.12931 cycles would require an excursion of at most 0.07931 cycles to gain 0.05, a reduction of about 39% of that reference. This arithmetic holds the reference fixed. It does not establish an absolute lower bound for all trains or models. The short trains and the calibration's low sensitivity limit the interpretation of the failed criterion. The frozen threshold and results remain unchanged.
