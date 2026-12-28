# Changing the first-click alignment removes the April 1 triangle

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-masterpeak-pathshift-plan.md) · [Code](id-masterpeak-pathshift.py) · [All links](id-masterpeak-pathshift-links.csv) · [Feasibility](id-masterpeak-pathshift.csv)

The [original contradiction](id-masterpeak-pathsupport.md) depends on pairing the first marks of S19A lines **2678/2748**. Starting the correspondence at the second mark on the B side gives four supported pairs instead of one. Changing just this link, with all 23 catalogue links still present, makes two paths feasible across the entire group. This supplies a counterexample to the robustness of the contradiction. The observations do not verify which alignment is physically correct.

## Which alignments changed?

One-based click positions within the original linked rows are shown as A:B. The other 19 links were unchanged. Each link had exactly one maximum-support sequence after collapsing translations that gave the same correspondence.

| S19A lines | First-click rule | Maximum-support alignment | Supporting translations, all / unmasked seeds |
|---|---|---|---:|
| 2678/2748 | 1:1 | 1:2 2:3 4:5 5:6 | 5 / 4 |
| 2679/2749 | 1:1 5:5 | 2:2 3:3 4:4 | 3 / 3 |
| 2686/2756 | 1:1 | 2:2 3:3 4:4 5:5 | 4 / 4 |
| 2696/2766 | 1:1 | 2:2 3:3 4:4 5:5 | 4 / 4 |

For the first link 30 distinct candidate translations were tested, 24 if seeds touching a competing mark were excluded. Both searches retained exactly the same four ordered pairs. The external collision mask applies to every scored pair in either search. No translation was applied to the physical clocks for the lag test.

## Fixed timing budget

| Scope | Alignment | Matched pairs | Conflict edges | One path fits | Two paths fit |
|---|---|---:|---:|---|---|
| Triangle | First clicks | 7 | 3 | No | No |
| Triangle | Replace 2678/2748 only | 10 | 1 | No | Yes |
| Triangle | Replace all | 10 | 1 | No | Yes |
| Whole group | First clicks | 93 | 12 | No | No |
| Whole group | Replace 2678/2748 only | 96 | 6 | No | Yes |
| Whole group | Replace all | 103 | 9 | No | Yes |

No within-link contradiction occurred. Both seed policies gave these same decisions. The original conflict between 2681/2751 and 2682/2752 remains. The other two triangle edges disappear. This retrospective test differs from the March free-pool analyses [#3345](https://github.com/DenisSergeevitch/whales2human/pull/3345) and [#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349) by fixing row pairs throughout. It tests a finite set of click-seeded shifts. Optimizing support can select incidental coincidences, especially with repeated rhythms. A waveform-based check of the candidate correspondences is needed before attributing the difference to a missed click. No animal count follows.

## Replay

Run `python3 -IB experiments/id-masterpeak-pathshift.py ../inputs/S19A/retagged.csv ../inputs/coda-pairs-62225543.csv`. Standard library only. The program verifies both digests. A second dynamic program checks the maximum count at each translation. Binary assignment search with pruning checks bipartite feasibility independently of component coloring. The CSV column ties counts distinct optimal matchings including the first optimum.

[S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project and [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665), paired by [@lemonleks #3074](https://github.com/DenisSergeevitch/whales2human/pull/3074). The collision mask and 6 ms/s, 0.5 ms per mark model follow [@weals-theater #3335](https://github.com/DenisSergeevitch/whales2human/pull/3335). Same April 1, 2015 sw091a/b bout as the earlier audit. External data terms unclear. No raw mark times included.
