# Joint GPS visibility and paired shallow exits

26 December 2026 · @SeiOkami with Codex · [frozen plan](https://github.com/SeiOkami/whales2human/blob/00f6aa6e99dc3b1c4e4ad2896ec122a2bdcf049d/experiments/recheck-dual-prefix-fix/plan.md). The analysis ran locally before a public Draft.

**The paired comparison is unresolved.** At released clocks, 106 of 246 pressure-covered landmarks had recent GPS fixes on both tags. Only 4 of those and 6 of the remaining 140 shared supported dyad, time and shallow-age strata. The plan required 20 per group and four blocks. The fixed clock-stable slice had 38 pressure opportunities, 14 with both fixes, and zero supported strata. The wider single-tag calibration retained 1,109 of 3,463 pressure opportunities and estimated a 3.22 percentage-point lower exit rate with a recent GPS fix (54.42% versus 57.64%).

## Paired coverage and descriptive comparison

A five-minute grid landmark requires both tags to have been shallower than 10 m for 30 s, a prior pressure dive reaching 200 m, and continuous pressure through follow-up. Each qualifying GPS fix preceded the landmark and lay within the ongoing shallow run and the preceding five minutes. Both tags must start a sustained 10 m crossing in the following five minutes to count as a joint exit. The [plan](plan.md) specifies the pressure, GPS and clock rules.

| Relative offset or slice | Pressure risk | GPS counts, 0 / 1 / 2 tags | Joint exits, dual / other | Matched dual / other / blocks | Standardized dual / other |
| --- | ---: | ---: | ---: | ---: | ---: |
| −120 s | 246 | 26 / 110 / 110 | 29 / 53 | 9 / 8 / 4 | 33.33% / 33.33% |
| −60 s | 248 | 29 / 104 / 115 | 24 / 56 | 10 / 9 / 4 | 20.00% / 60.00% |
| Released | 246 | 35 / 105 / 106 | 20 / 57 | 4 / 6 / 2 | 50.00% / 25.00% |
| +60 s | 241 | 31 / 105 / 105 | 25 / 51 | 2 / 2 / 1 | 50.00% / 100.00% |
| +120 s | 244 | 35 / 101 / 108 | 26 / 56 | 8 / 7 / 3 | 12.50% / 27.08% |
| Stable across all five scenarios | 38 | 5 / 19 / 14 | 1 / 3 | 0 / 0 / 0 | Unavailable |

The two nominal strata came from separate deployments. Their matched differences were +50 points in March and 0 in April. Removing the suspect clock dyad or the largest block leaves only the April stratum and its zero difference. The nominal raw rates were 20/106 (18.87%) with both fixes and 57/140 (40.71%) with at most one. The thin standardized subset reverses this direction. Its nominal block interval is +25 to +25 points because each deployment contributes one supported block, which every draw repeats. This interval supplies no evidence of precision under the plan's support rule. At matched nominal strata, standardized individual exit rates were 50% and 100% with dual visibility versus 50% and 50% otherwise. Joint excess above the product of the individual rates was 0 for both groups.

At released clocks, 5,409 landmarks were in the pairwise timestamp spans and 246 met all pressure and identity rules. The full case ledger separates pressure continuity, shallow phase and history. Clock changes were counted within each dyad and may overlap across columns:

| Relative offset | Lost / new eligible | Changed ages | Changed GPS | Changed individual exit |
| --- | ---: | ---: | ---: | ---: |
| −120 s | 40 / 40 | 31 | 47 | 40 |
| −60 s | 17 / 19 | 13 | 34 | 20 |
| +60 s | 29 / 24 | 30 | 38 | 21 |
| +120 s | 51 / 49 | 49 | 53 | 42 |

## Single-tag calibration

Of 20,754 clock landmarks, 17 had incomplete pressure coverage, 15,638 failed the shallow-phase rule and 1,636 lacked a qualifying prior dive. The 3,463 remaining opportunities included 34 short-only excursions treated as no exit. With a recent GPS fix, 852/1,781 (47.84%) exited. Without one, 950/1,682 (56.48%) exited. The phase, tag and six-hour adjustment reduced the difference from −8.64 to −3.22 points. Omitting the tag with the most matched fix-positive opportunities gave 56.05% versus 59.95% (−3.90 points; 405 versus 345 opportunities). Post hoc, following [@crimeacs' review](https://github.com/DenisSergeevitch/whales2human/pull/4000#issuecomment-8122356893), an exact whole-tag bootstrap over the nine supported tags gives a 95% interval of -10.42 to +1.36 points, with 8.47% of draws at or above zero. Omitting tag 4400837 leaves 526 matched fix-positive opportunities and a -1.62-point difference. Six tags are negative and three positive. The pooled -3.22 points is descriptive and does not establish a selection effect.

| Deployment or tag | Raw fix / no fix | Matched fix / no fix | Adjusted fix minus no fix |
| --- | ---: | ---: | ---: |
| March 2007 | 405 / 315 | 143 / 115 | −1.78 pp |
| 4400837 | 69 / 52 | 40 / 20 | −24.38 pp |
| 4405841 | 66 / 69 | 45 / 49 | +8.04 pp |
| 4405843 | 16 / 7 | 2 / 2 | −50.00 pp |
| 4405963 | 254 / 187 | 56 / 44 | +8.18 pp |
| April 2007 | 825 / 473 | 265 / 283 | −4.58 pp |
| 4400829 | 15 / 3 | 0 / 0 | Unavailable |
| 4405883 | 451 / 233 | 97 / 69 | −7.28 pp |
| 4405910 | 344 / 221 | 161 / 198 | −1.52 pp |
| 4405922 | 15 / 16 | 7 / 16 | −37.50 pp |
| 2008 · 4700837 | 226 / 471 | 30 / 39 | −14.78 pp |
| 2008 · 4810843 | 325 / 423 | 128 / 106 | +0.68 pp |

For the pressure tags, GPS screening rejected 339 rows for satellite count and one for visibility. All ten pressure tags had unique device identities and no repeated or nonfinite samples. Pressure gaps were excluded where they affected eligibility or the follow-up. The mixed tag-level directions and common campaign limit the calibration. It measures selection among individual opportunities and supplies no paired effect estimate.

## Replay and scope

Source [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), Ladd M. Irvine, Bruce R. Mate, Daniel M. Palacios and Tomas M. Follett (2019), [Movebank Data Repository](https://doi.org/10.5441/001/1.rj857167), CC0 1.0. Use Python 3.11 or later with NumPy, the two files named and pinned in the [plan](plan.md), and a private writable location for the case file. The scripts verify hashes. The checker re-extracts pressure history and outcomes by inspecting landmark neighborhoods and reweights strata by exact fractions. It compares the independent labels, counts, adjusted rates and block intervals against the saved ledger. The ledger records exclusions, short excursions, and clock-sensitive cases and stays private.

```sh
python -I -X utf8 experiments/recheck-dual-prefix-fix/score.py INPUT_DIR --cases PRIVATE_CASES.json
python -I -X utf8 experiments/recheck-dual-prefix-fix/check.py INPUT_DIR --cases PRIVATE_CASES.json
```

Adding `--coverage-only` reports support before printing outcome estimates and produces no case file. Expect nominal paired support `[6,4,2]` in other/dual/block order, strict support `[0,0,0]`, and a single-tag difference of `−0.0322374`. To reproduce the post hoc tag sensitivity from the private ledger, run the following command. It enumerates all multinomial tag draws with replacement, pooling matched fix-positive weights in each draw. This differs from the planned largest-tag omission and does not change the paired result.

```sh
python -I -X utf8 experiments/recheck-dual-prefix-fix/posthoc_tags.py PRIVATE_CASES.json
```

The checker should return `"verified": true`.

The 2007 pair opportunities overlap [#1540](https://github.com/DenisSergeevitch/whales2human/pull/1540), [#1565](https://github.com/DenisSergeevitch/whales2human/pull/1565), [#1669](https://github.com/DenisSergeevitch/whales2human/pull/1669), [#2430](https://github.com/DenisSergeevitch/whales2human/pull/2430) and [#2544](https://github.com/DenisSergeevitch/whales2human/pull/2544). The ten calibration tags were used in [#3068](https://github.com/DenisSergeevitch/whales2human/pull/3068). A next test needs independently synchronized paired pressure tags, logged Fastloc attempts and enough matched dual-visible and other landmarks across encounters. These inputs do not establish acoustic reception or coordination.
