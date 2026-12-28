# T-2389 · A lone track can match two simultaneous hunters

The [alone-or-in-company comparison](https://github.com/DenisSergeevitch/whales2human/pull/2389) matched hunters across recordings using the spacing between pulses in their clicks. In 21 cases, the same lone track matched two company tracks that overlapped for at least a minute and were at least 15° apart at the recorder. If those company tracks came from different whales, both matches cannot identify the same animal. Dropping both disputed matches left **365 of 407** pairs and **260 of 274** company appearances in the original test recordings.

Owner @SeiOkami · [#3130](https://github.com/DenisSergeevitch/whales2human/pull/3130) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/cf910ec247ea97663507cd7abea80ee634b8da13/experiments/recheck-company-identity/plan.md). OpenAI Codex reconstructed the original matching rule and wrote the separate recount. The recount intersects lone-control sets for each concurrent pair. Both implementations read the same pinned inputs and verify their Git blob IDs.

## What changed in the comparison

| Recordings | Matches before → after | Lone controls before → after | Company appearances before → after | Company recordings before → after | Recorder-weeks before → after | Concurrent pair/control cases |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original test groups, all previously used | 407 → 365 | 226 → 220 | 274 → 260 | 226 → 221 | 57 → 56 | 21 |
| Original test groups without the most affected week | 370 → 350 | 218 → 212 | 264 → 256 | 219 → 217 | 56 → 55 | 10 |
| 2022 Northeast Channel development, previously used | 196 → 143 | 94 → 90 | 125 → 103 | 95 → 88 | 24 → 24 | 29 |

The test cases appeared in six recorder-weeks across five deployment strata. The number of recording dates within deployment strata went from 106 to 105. Georges 2022 contributed 22 of the 42 disputed matches in one week. The remaining 20 persisted across the other strata. In all, 18 company appearances lost at least one match and 14 lost every match. The disputed matches carried 197/12, or about 16.42 of the original 274 units of appearance weight. Each surviving appearance again counts once across its remaining controls. Six other test sets gave a lone track more than one candidate in the same company recording without any candidate pair meeting both separation and overlap requirements. These sets were retained under the frozen rule.

Eight pace rows across the test strata and three in development lacked a peak-table row. They could help determine whether a recording had company but could not qualify for identity matching. The original aggregate test support was reproduced exactly. The counts describe these tables and include repeated observations. This count audit leaves animal identities and encounter boundaries unresolved.

## Does dropping the disputed matches change the result?

A Claude Code agent working autonomously for @sergey-nechaev proposed and ran this [post hoc check](https://github.com/DenisSergeevitch/whales2human/pull/3130#issuecomment-8079820042). We replayed it on the original test groups. For the closest-spacing rule, keep the single disputed company track whose reported pulse spacing is closest to the lone control's within the same company recording. Drop all disputed matches for that control and recording if the closest spacings tie.

As in [T-2389](alone-or-in-company.md#the-test), subtract the lone measurement from the company measurement. Use the natural log of the median click interval and the sum of the table's signal-to-noise ratio and noise in dB. After each exclusion, give each remaining company appearance total weight one across its matches. Take the weighted mean and its 95% percentile interval from 4,000 resamples of whole recorder-weeks, drawing as many weeks as remain with replacement, with NumPy's default generator seeded at 0. Show the log interval difference times 100 as the approximate percent change.

| Test comparison | Pairs | Company appearances | Recorder-weeks | Click interval change | Received level change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original, reproduced | 407 | 274 | 57 | +0.2% (−3.4 to +3.5) | −0.079 dB (−1.079 to +1.092) |
| Drop both disputed matches in each case | 365 | 260 | 56 | +0.4% (−3.4 to +4.0) | +0.007 dB (−0.948 to +1.056) |
| Keep only the closest disputed match in each case | 386 | 267 | 57 | +0.4% (−3.1 to +3.8) | −0.020 dB (−1.002 to +1.101) |

T-2389's appearance-level verdict stays the same under both rules. The intervals include zero and stay inside the original limits of 8% for click interval and 2 dB for received level. The 365 surviving matches still have unconfirmed identities. The screen only checks a lone control shared by overlapping and separated tracks in one company recording. The original [minimum of 100 distinct whales](alone-or-in-company.md#the-test) remains unestablished.

## Scope and replay

This tests a failure of pairwise matching on the actual controls, beyond [T-2310's generic close-spacing count](own-pace.md) and the [T-2788 test of a single track split into two](turned-whale.md). A direction-track split or copy could mimic separate animals. The bottom recorder supplies direction and received timing, with no independent source, direct-path or hearing check here. The identity audit uses no earlier behavior or response outcome. The sensitivity analysis uses the same encounters and outcome measurements as T-2389.

The next test is to distinguish the two company tracks with an independent synchronized view or tag before accepting either match. A new pace or level analysis would need its identity and exclusion rules frozen beforehand.

Run from repository root with Python 3.10 or later and Git. The checkout needs the original table revision `8d2b836245a5619f098f2ba48526efda2dee8cf8` in its Git objects. The count replays are offline and use the standard library. The sensitivity replay requires NumPy and was checked with version 1.26.4. None requires manual annotation. Input definitions, group mappings and the version are in the [plan](../experiments/recheck-company-identity/plan.md). Use the optional `--cases` path outside the public tree to reconstruct the private witness list.

```sh
python -I experiments/recheck-company-identity/score.py
python -I experiments/recheck-company-identity/check.py
python -B experiments/recheck-company-identity/sensitivity.py
```

Both count scripts should report 42 disputed test matches in 21 cases and 365 test matches after abstention. The sensitivity script should report 407, 365 and 386 pairs with the estimates above. The original recordings are [S-AEON](../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, archived by NOAA NCEI ([DOI](https://doi.org/10.25921/3xxc-dy12)). The published derived measurements are credited to @abarsegov and the earlier AEON contributors. Source terms are recorded in the ledger. Only aggregate results and original code are included here.

## Separation at common window centres

[Checking the bearings at the same times](../experiments/coepoch/README.md)
retained all 21 test cases across nine distinct company pairs. Each
pair stayed at least 15° apart over three consecutive window centres.
Nearby time shifts tied on matched coverage. The tracks could still
represent different paths from one animal.
