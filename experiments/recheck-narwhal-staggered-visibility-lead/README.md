# Buzzing before local vessel visibility

2026-12-26 · @SeiOkami with Codex · Exploratory reuse of S2797N · [Registered plan](plan.md) · Parent [T-2797](../../theories/current/narwhal-control.md)

**The registered relative decline was unsupported.** The predicted decline was at least 10 percentage points larger in the focal whales than in contemporary comparisons. In 13 onsets from five focal tags and six ship periods, the change before local visibility was **+9.03 points** in focal tags and **+2.35** in tags outside the vessel's line of sight (LOS) at the same seconds. The equal-period difference was **+6.68 points**. This compares the last 30 minutes before LOS with the 30 minutes preceding them.

| Ship period | Focal change (pp) | Contemporary change (pp) | Difference (pp) |
| --- | ---: | ---: | ---: |
| 1 | +14.17 | +5.00 | +9.17 |
| 2 | 0.00 | 0.00 | 0.00 |
| 3 | 0.00 | +8.61 | −8.61 |
| 4 | 0.00 | −1.20 | +1.20 |
| 5 | 0.00 | +1.67 | −1.67 |
| 6 | +40.00 | 0.00 | +40.00 |
| **Equal period mean** | **+9.03** | **+2.35** | **+6.68** |

The negative-direction descriptive sign tail was 50/64. Omitting a period gave +0.02 to +9.74 points, with the smallest value after removing period 6. Omitting a tag from both roles and recalculating gave −5.52 to +10.69 points. The planned direction held in two of six period means. A post-score coverage diagnostic counted zero focal buzz-minutes in the earlier half-hour in **12/13** paired onsets, including **9/13** with zero in both half-hours. Those earlier windows had no room for an absolute decline in this measure. The registered score retained them.

## Clock comparisons and coverage

- **Paired specificity:** only one of the 13 onsets had a valid ±1 or ±2 day clock shift for every comparison tag. It gave +16.67 points at the actual time versus +40.00 at shifted times. One period and one focal tag fall short of the four-period, three-tag guard.
- **Wider same-tag panel:** 15 of 25 LOS onsets qualified for matching, across six periods, with zero buzz-minutes in the earlier [−90,−60) activity stratum for all 15. Only two matched, in two periods and two tags. Their real and shifted changes were +8.33 vs +48.33 points (contrast −40.00; individual period contrasts −23.33 and −56.67). Post-onset occupancy was 8.33% vs 58.33% in the same shifted matches. The estimate from these two cases principally reflects a rise in the comparison windows. Four possible clock shifts per eligible onset gave two usable shifts out of 60. Of the other 58, 33 had ship visibility or active airguns in the quiet buffer, 12 reached a record boundary, eight reached the first recorded day, four overlapped uncertain coverage and one failed the prior-activity match.
- **Primary losses:** 25 onsets and seven periods were reconstructed. Three onsets were later in the same tag-period, three runs missed their assigned period, three had uncertain coverage, two crossed an airgun change and one lacked any contemporary comparator. The retained onsets had 32 comparator windows from 70 checks. The others were excluded for visibility (25), uncertainty (7), early record (4) or record boundary (2). In the wider panel, six onsets lacked certain coverage, three crossed an airgun change and one failed the stable LOS rule.

The comparator shares clock time and airgun status. It can differ in local prey, movement, vessel distance or received sound. The table lacks received levels, arrival times, unannotated audio and depth. A vessel may be audible outside LOS. The test addresses the final hour leading up to the geometric boundary, so an earlier decline or a shared reduction remains possible. T-2797's post-score deficit against distant conditions remains a separate comparison. This single campaign cannot establish a listener response, causality or transfer to sperm whales.

## Replay

Use the pinned [S2797N](../../SOURCES.md#s2797n-narwhals-ship-and-air-guns) source with Python 3.11 or later. The scorer uses the standard library; the independent checker uses NumPy (tested with 1.26.4). Use one thread. The plan was committed before local scoring, which preceded external publication. The checker independently reconstructs the masks, clock, period boundaries and windows using dense corrected arrays rather than the scorer's spliced byte sequences. It compares all 25 case records and seven boundaries and independently agrees on the paired and shifted aggregates and omission checks. Use a private output path. The case file contains source-relative tag and time locators plus every disposition and is excluded from the repository.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -I -X utf8 experiments/recheck-narwhal-staggered-visibility-lead/score.py /path/to/data_BiolLet_Tervo_etal_2021.txt --cases /path/to/private-cases.json
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -I -X utf8 experiments/recheck-narwhal-staggered-visibility-lead/check.py /path/to/data_BiolLet_Tervo_etal_2021.txt --cases /path/to/private-cases.json
```

The specificity subset preserves all original comparisons at each included onset. Clock-shift refusals use the first applicable reason in the file. The floor diagnostic was added after the score and does not enter either decision. The original data and annotation credit remains with Outi M. Tervo, Susanna B. Blackwell, Susanne Ditlevsen, Alexander S. Conrad, Adeline L. Samson, Eva Garde, Rikke G. Hansen and Mads Peter Heide-Jørgensen. The pinned table is CC0 1.0. The approach count and gap audit come from @NikitaZhidkov's T-2797. No original rows, audio or locations are redistributed.
