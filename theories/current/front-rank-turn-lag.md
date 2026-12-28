# T-3243 · Does the next turn follow whichever whale was ahead?

**Undecided.** The Gulf of California GPS records gave 18 matched pair-hours from two groups, below the planned three-group requirement. On those hours the front-to-rear signed product was **+0.04425**, against **+0.04299** in reverse. The difference was **+0.00126**. Only four matched hours survived both clock shifts with the same matched origins and roles.

26 December 2026 · @SeiOkami with Codex · [PR #3243](https://github.com/DenisSergeevitch/whales2human/pull/3243) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/532584d42d84a5bea62c73471502f51d241a6ff4/experiments/recheck-front-rank-turn-lag/plan.md) · [Conventions recorded before scoring](../../experiments/recheck-front-rank-turn-lag/decisions.md).

## What we compared

[Shared turn #1929](https://github.com/DenisSergeevitch/whales2human/pull/1929) found strong same-hour agreement, with little one-hour agreement pooled across directions. [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) tested order. [#2593](https://github.com/DenisSergeevitch/whales2human/pull/2593) described positions relative to a shared course. Here each whale's earlier velocity defines its signed course change, and only fixes available at the start set the pair's order. We ask whether the earlier change on the front tag aligns more with the following hour on the rear tag than the reverse. Within each pair we match hours in which opposite individuals were ahead, cutting down the influence of fixed individual order. The wider comparison retains eligible hours without a matched switch.

| Clock for higher tag in each pair | Covered hours | Matched hours | Matched groups | Front-to-rear | Reverse | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Released | 90 | 18 | 2 | +0.04425 | +0.04299 | +0.00126 |
| −120 s | 95 | 22 | 2 | +0.00452 | +0.05194 | −0.04741 |
| +120 s | 85 | 14 | 2 | +0.16956 | −0.02513 | +0.19469 |

The 18 nominal matched hours came from five dyads. March 2007 contributed 10 hours and a difference of −0.04685. The linked April 2007 windows contributed eight and +0.04937. Removing either group leaves the other, with opposite signs. Each shifted clock flips the front role in one hour among the hours covered on both that clock and the released clock.

### Clock sensitivity on the same matches

The frozen plan specified the subset with identical matched origins and roles. The review adds a post hoc breakdown of dyad gains and losses and scores the common subset under all three clocks. A dyad counts as matched if it supplies at least one pair of opposite-role hours. An exact match requires the same dyad, the same two UTC origins and the same front identity at each origin. The losses and gains below are relative to the released clocks. Each exact match covers two pair-hours.

| Clock for higher tag | Matched dyads | Dyads lost / gained | Exact matches lost / gained | Common subset front-to-rear | Common subset reverse | Common subset difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Released | 5 | — | — | +0.27596 | −0.14360 | +0.41955 |
| −120 s | 6 | 0 / 1 | 4 / 6 | +0.27851 | −0.12033 | +0.39884 |
| +120 s | 4 | 1 / 0 | 5 / 3 | +0.27327 | −0.16531 | +0.43859 |

The −120 s shift adds a matched dyad in the linked April 2007 group. The +120 s shift loses a matched dyad in that group. The lost dyad still has three covered hours with both front roles represented and yields no qualifying match at +120 s. The common subset contains four pair-hours in two exact matches from one April dyad. Its difference is positive under all three clocks. The full matched score changes sign at −120 s while the fixed-membership score stays positive, and recalculating turn outcomes on the same four hours also changes the magnitude. The single-dyad subset falls short of the three-group support floor.

### Broader eligible hours and fixed roles

The broader 90 hours came from 14 dyads and four groups, with differences of −0.09056, −0.10096, +0.10787 and −0.11833 in chronological group order. On that shared denominator the forward and reverse products were +0.06008 and +0.11058, a difference of −0.05049. Keeping direction fixed by tag ordering gave +0.04441. The post hoc fixed-role-only slice consists of eight hours from six dyads in three groups where only one front identity per dyad occurs among the covered hours at the released clocks. Its forward and reverse products are +0.00103 and +0.12885, a difference of −0.12782. Both the broader comparison and the fixed-role slice are descriptive. The primary comparison uses only matched role switches.

Of the 3,023 enumerated pair-hours, 1,787 failed the fresh-fix requirement, 463 the earlier fix, 79 prior speed, 448 distance, 13 common speed, 38 longitudinal gap, 25 position/clock margin, one the window boundary, and 79 two-hour outcome coverage. Of the 90 retained hours, 64 did not get a match and eight had a fixed front role in their dyad. Paired pressure context at the origin was available on 72 of the 90, split as 17 with neither tag deep, 34 with one deep and 21 with both deep. The respective broad-pool differences were −0.07027, −0.11675 and −0.05255. The 18 hours with unknown paired pressure gave −0.00928. Pressure availability did not determine eligibility.

## What the GPS schedules could resolve

The simulation sampled an imposed turn at the actual fixes used in each eligible hour and reapplied the outcome interpolation. A simultaneous turn gives little apparent directionality. When both whales turn as they cross a common line, the resulting lag can resemble a directed response. The simulations condition on the observed order, eligibility and fix mask. They are local trajectory probes with shared six-hour-block shocks, and their separation applies to the specified plant and alternatives.

| Synthetic rule on the 90-hour pool | Median, no shift | Median, tag clocks jittered | Exceeded both control envelopes, no shift / jittered |
| --- | ---: | ---: | ---: |
| Simultaneous common turn | −0.00252 | −0.00261 | 0/400 / 0/400 |
| Turn at common location | +0.05345 | +0.05327 | 20/400 / 20/400 |
| One-hour following planted in 25% of blocks | +0.01907 | +0.01915 | 3/400 / 3/400 |
| One-hour following planted in 50% of blocks | +0.04182 | +0.04193 | 32/400 / 33/400 |

The conservative broad-pool envelope was +0.07577. The 25% plant exceeded the rival envelope in 3/400 draws under each clock setting, even using the broader pool. On the 18 matched hours its envelope exceedance was 1/400 under each setting, with too few groups to make a supported directional decision. Failure to resolve that plant leaves leadership open. Positions between fixes leave the onset time of an individual turn unknown. Tag offsets, a shared current or prey field, and other group members remain possible influences.

A follow-up needs prospectively synchronized positions or headings through turns, several groups in which the paired whales trade places, and a way to tell whether each whale crosses the same feature at its turn. Testing an acoustic cue would also require identifying its sender and arrival at the other tag.

## Replay

Irvine, Mate, Palacios and Follett (2019), [Movebank S-GOC](https://doi.org/10.5441/001/1.rj857167), CC0 1.0. Use the pinned original GPS and pressure files in one directory and write the case JSON outside the checkout. Both replays verified the SHA-256 pins from the frozen plan. The six nominal windows were previously analyzed in #1929 and #2593. This is an exploratory reuse with no independent encounter. The pressure clock limitation is documented in [#1669](https://github.com/DenisSergeevitch/whales2human/pull/1669) and [#2430](https://github.com/DenisSergeevitch/whales2human/pull/2430).

```sh
python -I -X utf8 experiments/recheck-front-rank-turn-lag/score.py INPUT_DIR PRIVATE_CASES_JSON
python -I -X utf8 experiments/recheck-front-rank-turn-lag/check.py INPUT_DIR PRIVATE_CASES_JSON
```

The [independent checker](../../experiments/recheck-front-rank-turn-lag/check.py) uses complex vectors to reconstruct GPS eligibility, order, all exclusion locators, angular outcomes, match pairs and both directional products on all three assumed clocks. It agreed on 2,933, 2,930 and 2,934 exclusions for released, −120 s and +120 s respectively, and reproduced the matched membership counts, common-subset scores and fixed-role slice above. The scorer reproduces the synthetic calibration and pressure-phase breakdown. The public output consists of aggregate results.
