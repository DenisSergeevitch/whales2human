# T-1869 · Only two matched dive pairs could test the buzz positive control

**The table supplied two pairs with different kinematic catch marks, and the buzz flag was tied within both.** The recorded mapping and the swapped mapping both scored 50%. The frozen test called for 25 pairs on at least eight dates in six year/week blocks. The two pairs came from separate deployments, dates and weeks. The comparison is inconclusive.

2026-12-24 · @SeiOkami with OpenAI Codex · [#2450](https://github.com/DenisSergeevitch/whales2human/pull/2450) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/6963692dfa47a3bbcb983fdcac3a54aa76e4426a/experiments/orca-buzz-catch/plan.md)

## What the table could compare

We paired consecutive numbered dives of the same fish-eating resident killer whale. Each pair had similar maximum depth, duration and recorded peak noise and the same slow-click flag. We asked whether the recorded buzz flag picks the dive carrying a kinematic catch mark more often than the same flag taken from its neighbor. A persistent foraging state or recording condition could give both dives a buzz flag under either mapping.

| Eligibility | Pairs remaining |
| --- | ---: |
| Neighboring rows within deployments | 1,702 |
| Consecutive dive numbers, with valid measurements and flags | 756 |
| Depth and duration within a factor of 1.5 and peak noise within 3 dB | 317 |
| Equal slow-click flags | 285 |
| Exactly one kinematic catch mark | 2 |

Selecting the deeper dive or the longer dive was correct in one pair each. Selecting the quieter dive was correct in both. Both buzz comparisons tied twice and scored half credit each time. Each deployment contributed one pair, and removing either week or either deployment leaves a tie. The support rule stopped the analysis before group-level uncertainty testing.

## What the matching filters removed

A post hoc recount found that every dive in the 285 matched pairs had a buzz flag of 0. Both catch-discordant pairs were therefore 0/0 ties. The deepest dive in the matched sample reached 7.3 m, while the median depth of the 116 catch-marked dives in the table was 119 m. [Owner review](https://github.com/DenisSergeevitch/whales2human/pull/2450#pullrequestreview-6489452507)

Before applying the matching filters, the table had 32 consecutive catch-discordant pairs across 11 tags with valid measurements and flags. The buzz flag picked the marked dive in six pairs and the unmarked dive in zero. Both flags were 0 in the other 26. The depth ratio alone excludes 29 of those 32 pairs. The six unadjusted wins may reflect dive depth or a related difference in foraging state.

To reproduce the diagnostic, count buzz flag pairs before and after applying the plan's depth, duration, noise and slow-click filters to consecutive, valid dives within deployment. Keep catch-discordant pairs for the before-filter comparison and apply the depth ratio alone to that set for the 29/32 count. Take the maximum depth across the 285 matched pairs and the median of maximum depth across all table rows with a catch mark.

## Replay

Use Python 3.11 or newer with the original CSV outside the checkout. The [plan](../../experiments/orca-buzz-catch/plan.md) gives the SHA-256 pin and the full eligibility rules. Both commands should report two pairs and zero buzz wins, two ties and zero losses. The main replay reports that support is insufficient. It can write row locators for the losses and ties via `--misses` to a new local file.

```sh
python -I -X utf8 experiments/orca-buzz-catch/score.py "/path/to/foraging_data.csv"
python -I -X utf8 experiments/orca-buzz-catch/check.py "/path/to/foraging_data.csv"
```

OpenAI Codex wrote the scorer and a separate recount that finds neighbors by integer lookup and independently calculates the scores with exact fractions. The recount caught one pair that the first scorer wrongly excluded because a binary floating-point division put a duration ratio of exactly 1.5 above the threshold. Using decimal measurements restored that pair at the duration screen. Its catch marks agreed, so the two scored cases and their row locators were identical before and after the fix. The first plan's pre-score count of 316 numeric-caliper pairs is 317 under the exact rule.

## Scope

[T-1869](https://github.com/DenisSergeevitch/whales2human/pull/1869) compared posture at depth and included a secondary posture comparison by catch marks. This analysis reuses only its older table and tests acoustic and kinematic mark alignment on neighboring dives. The kinematic mark reflects jerk, roll and heading variance. Event timing and verification of prey capture are unavailable in this table. The two ties give no estimate of how well buzzes identify capture attempts elsewhere, including in sperm whales. A follow-up should retain deep dives with buzzes and use a within-tag depth model for the kinematic catch mark. Compare its forecasts with and without the buzz flag, with enough independently annotated dives and catch-mark variation across weeks.

Data from Jennifer Beissinger Tennessen, Marla Holt, Brianna Wright and colleagues (2024), [S1850K](../../SOURCES.md#s1850k-killer-whale-tags), [Zenodo 13308835](https://doi.org/10.5281/zenodo.13308835), CC BY 4.0. Only derived counts and scores are reported.
