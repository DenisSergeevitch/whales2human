# April caller reversals depend on the direct-path assumption

[T-640](../../theories/current/vertical-path.md) · [#3193](https://github.com/DenisSergeevitch/whales2human/pull/3193) · @SeiOkami with OpenAI Codex · 2026-12-26

**Direct paths excluded reversed caller credits in 10 of 19 reconstructed switches. None of the 10 stayed excluded when the marked own-tag arrival could be a surface reflection.** An explicit single-reflection geometry fits each of these 10 switches individually, with minimum horizontal separations of 154.4–191.2 m. Two-reflection fits require 321.1–388.8 m. None fits at 100 m or less in that stricter geometry. The actual separation and arrival paths are unknown. Among the 8 switches whose pulse-spacing measurements support both listed credits, even the direct model excluded zero reversals.

## Comparison and coverage

[The frozen plan](plan.md) reconstructs linked codas from matching click intervals on both tags. The difference of the two local start gaps cancels a constant relative clock offset. Independent pressure bounds how long direct and surface-reflected paths could be. The comparison uses the same marked clicks for the nominal credits and their reversal. The allowances are assumptions, including 0.5 ms error per mark, 100 ppm relative drift, 0.5 m depth error per tag and a 1 m source-to-own-tag radius. The explicit geometry instead puts each source at its tag and uses one horizontal gap and a constant clock offset per switch. Approval preceded scoring. The second calculation adapted its parser to the pinned source's date and credit encodings. The frozen selection and geometry rules were unchanged.

The S19A table lists 247 complete codas on the two tags, 119 on A and 128 on B. Equal counts and matching intervals produced 88 possible links, of which 60 passed the offset and uniqueness tests. From 59 adjacent pairs of links, exclude 6 across excerpts, 1 for timing, 4 for call-span separation, 11 for an overlapping complete annotation and 18 for lack of opposite exclusive credits. No further loss came from pressure or wear margins. The 19 remaining switches use 23 distinct links. They are repeated observations from a single spent encounter.

| Excerpt pair in chronological order | Switches | Nominal direct exclusions | Reversed direct exclusions | Reversed exclusions with reflection | Single-reflection fits at ≤25 m | Single-reflection fits without a distance cap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| 2 | 7 | 0 | 0 | 0 | 0 | 0 |
| 3 | 11 | 0 | 10 | 0 | 0 | 10 |
| **Total** | **19** | **0** | **10** | **0** | **0** | **10** |

The last excerpt pair also carried all 11 reverse failures in the original S01 analysis. Its omission leaves 8 switches and no reverse exclusions to challenge. In the new S19A reconstruction, every one of the 10 first-click direct exclusions survives all choices of matched click ordinals. The terminal-click-only check adds one, giving 11 direct exclusions and zero robust to reflection. Direct exclusions are 11 at source radius 0 m, 4 at 2 m and zero at 5 m or 10 m. The combined wider allowance gives zero direct exclusions. The pulse-spacing references use 23 A and 17 B codas, with medians 2.917 and 3.108 ms. Both tags support the nominal pulse signatures for 8 of the 19 switches. Pulse spacing is a size proxy and can be shared by different animals.

## What a reflected mark would require

For each of the 10 direct exclusions below, admitting either own-side reflected mark leaves the swapped assignment unresolved by the necessary bound. The middle column is the extra timing needed to reach the direct-path bound after the allowed errors. It is distinct from the excess path in a constructed surface reflection. The last two columns give the smallest horizontal gap in the exact geometry. Each fit holds the gap fixed across its two calls and uses an offset fitted to those two calls. Fits are per switch. They do not show that the same paths and offset account for an entire excerpt.

| S19A source lines A/B, first → second | Extra delay required by the bound (ms) | One own-side reflection, minimum gap (m) | Two own-side reflections, minimum gap (m) |
| --- | ---: | ---: | ---: |
| 2687/2757 → 2688/2758 | 1.774 | 154.389 | 321.107 |
| 2688/2758 → 2689/2759 | 2.286 | 159.679 | 326.396 |
| 2689/2759 → 2690/2760 | 2.228 | 159.528 | 332.215 |
| 2690/2760 → 2691/2761 | 2.670 | 165.255 | 337.942 |
| 2691/2761 → 2692/2762 | 2.119 | 165.332 | 344.007 |
| 2692/2762 → 2693/2763 | 2.132 | 171.722 | 350.396 |
| 2693/2763 → 2694/2764 | 1.352 | 171.949 | 356.722 |
| 2694/2764 → 2695/2765 | 1.671 | 178.301 | 363.075 |
| 2697/2767 → 2698/2768 | 1.724 | 184.785 | 382.421 |
| 2698/2768 → 2699/2769 | 2.350 | 191.210 | 388.846 |

This retires the predicted reflection-robust exclusion for these listed switches. It leaves open which arrivals were direct, whether a third whale called and what either wearer heard. Sound waveforms with blind direct-path picks, synchronized clocks and independent horizontal range at these times could adjudicate the geometric alternatives. The test concerns caller feasibility on one reused encounter. It adds no listener response or biological replication.

## Replay

Use Python 3.11 or later with SciPy. The run used Python 3.11.9 and SciPy 1.16.2 with one OpenMP, OpenBLAS and MKL thread. Supply the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) table as retag.csv and the two pinned [S06 v2](../../SOURCES.md#s06-depth-and-posture) MAT files in the order below. Versions and digests are in the [plan](plan.md) and both programs check them. Keep inputs and score JSON outside the checkout. The replay prints unmatched row locators, every rejected adjacent pair and ordinal, each case's bounds and the geometry and offset interval for each fit. There are no manual assignments.

```sh
python -I experiments/recheck-reciprocal-surface-path/score.py --self-test
python -I experiments/recheck-reciprocal-surface-path/score.py /path/to/retag.csv /path/to/sw15_091aprh10.mat /path/to/sw15_091bprh10.mat
python -I experiments/recheck-reciprocal-surface-path/check.py /path/to/retag.csv /path/to/sw15_091aprh10.mat /path/to/sw15_091bprh10.mat
```

The verifier independently rebuilds the links and exclusions using exact rational intervals, sweeps marked overlaps, reads depth at the four local samples and calculates reflection radii from a closed-form inverse. It checks first and terminal clicks, every ordinal's classification, each radius and wide scenario, the pulse screen, and the common offset interval for each constructive witness. It reports 60 links, 19 switches, 10 direct directional exclusions, 0 that survive reflection, 10 unbounded single and double reflection fits each, 0 within 25 m and 0/8 direct exclusions on the pulse screen.

The Dominica Sperm Whale Project made the recordings. Assayag, Gero, Paradise and Diamant supplied the S19A annotations, whose separate dataset terms are unclear. Jacobs et al. supplied the S06 v2 pressure records under CC BY 4.0. OpenAI Codex planned and implemented the audit, wrote the independent verifier and checked the result for owner @SeiOkami. The analysis shares method, counts and source line locators.
