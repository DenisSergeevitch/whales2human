# The ten-event run survives an outer-gap check

[Plan](id-bandcopy-blindpath-plan.md) · [Code](id-bandcopy-blindpath.py) · [Coverage](id-bandcopy-blindpath-coverage.csv) · [Horizontal span brackets](id-bandcopy-blindpath-spans.csv)

**All ten events and nine switches in the longest [#3201](https://github.com/DenisSergeevitch/whales2human/pull/3201) run pass the [#3207 correspondence rule](https://github.com/SeiOkami/whales2human/blob/40a7435ebb63f9d916513e2081e34c72f7f23eaf/experiments/recheck-interior-gap-covariance/plan.md).** At zero drift the smallest required horizontal span remains 1.056126–1.056218 m for listed roles and 40.388143–40.388244 m for reversed roles. These are tighter computational bounds on unchanged inputs. They measure compatibility with a model, without observing the distance or verifying a caller.

| Original events | Views linked across tables | Events passing | Retained switches | Both clock references from this run | Minimum span listed / reversed |
|---|---:|---:|---:|---:|---|
| 8 | 16/16 | 8 | 7/7 | 6/8 | 0 / 0 m |
| 10 | 20/20 | 10 | 9/9 | 8/10 | 1.0562 / 40.3882 m approximately |
| 3 | 6/6 | 2 | 1/2 | 1/2 | Below the two-switch requirement |

## Separating correspondence from selection

On 1 April 2015 all 42 S19A views have a unique reciprocal S01 dialogue match by recording and onset within 1 ms. In fact, all starts, counts and gap vectors agree exactly. Count and gap comparisons followed the crosswalk. The same recordings underlie both releases.

Reconstructing #3207 on this date yields 98 and 118 five-click targets and 46 unique cross-tag matches across six excerpt pairs. Require first and last gaps to agree within 2 ms and use the projected start from two local clock references. Exclude both target views from calibration. The projection uses neither middle interval of the target after completeness screening. The one loss among our 21 events is a missing two-sided reference bracket within 180 seconds. No event was replaced or stitched to a new neighbor. The remaining 17 switches include one isolated switch.

All 20 passing events use at least one full-gap reference from their own original run, and 15 use two. The initial #3201 selection already required all gaps. Passing this additional test shows that target-level correspondence survives withholding the two middle intervals from each target match. It cannot establish independent selection of the entire run, independent recordings or independent source information.

## Excluding all views of a run from clock calibration

After the first audit we [froze an additional comparison](id-bandcopy-blindpath-plan.md#whole-run-calibration-exclusion-after-the-target-level-audit). For each run separately, omit both views of every event in that run from the reference bank before comparing calibration gaps. Rebuild the clock bracket for every possible pair, always excluding the two candidate rows as well. Keep all 98 by 118 candidate combinations in the reciprocal uniqueness check, with unchanged outer-gap, section and 180 s requirements. At either shift of the projected start by 30 s, **no candidate anywhere on this date passes** under any of the three masks.

| Run masked | Withheld views | Unique links on date | Retained run events | Retained run switches |
|---|---:|---:|---:|---:|
| 8 | 16 | 46 | 8 | 7 |
| 10 | 20 | 46 | 10 | 9 |
| 3 | 6 | 43 | 0 | 0 |

All three losses on the shortest run occur because no following unique calibration reference remains within 180 seconds on A. Earlier references are available. The [full masking counts](id-bandcopy-blindpath-masked.csv) separate both sides and all later checks. Each of the two larger runs uses a single shared pair of bracketing reference links across all its targets. One reference for the ten-event run uses rows of a different run. This masks one run at a time, without holding out the encounter.

The program checks that the two qualifying ordered event lists are identical to the ones used for the span calculation above. The longer run therefore retains the same listed and reversed bounds even with no middle gaps from that run in the clock calibration. Neither the known mask nor the original roster was constructed blind. These are repeated checks of the same observations.

## Replay

Supply the [#3201 inputs and helpers](id-bandcopy-jointpath-drift.md) and [S01](../SOURCES.md#s01-dominica-dialogues) sperm-whale-dialogues.csv in the S01 subdirectory. Credit Sharma et al., Project CETI and DSWP for S01 and Assayag et al. for S19A. This script uses the pinned [first-mark loader](id-bandcopy-jointpath.py) and the [variable-distance solver](id-bandcopy-jointpath-drift.py) at zero drift. It checks the original intervals and recomputes only qualifying runs. It implements correspondence independently and computes no covariance.

`python3 -IB experiments/id-bandcopy-blindpath.py INPUT_DIRECTORY PATH_TO_CODA_PAIRS_CSV`
