# When did the T-2748 listener directions qualify?

In the original T-2748 test cohort, **96 of 611 direction cases (15.7%)** could not yet meet the listener detector's 30-click gate when the first slow click reached the recorder. Another 185 cases passed both gates using only complete pre-onset bins from the published tables. The tables left 330 cases indeterminate. The count-gate failures give a lower bound on how often the retrospective direction lacked sufficient recorded evidence when the cue arrived at the recorder.

@SeiOkami with OpenAI Codex · [#3045](https://github.com/DenisSergeevitch/whales2human/pull/3045) · [Frozen plan](plan.md) · [Parent T-2748](../../theories/current/slow-two-ways.md) · [Original T-2038](../../discoveries/slow-click-listeners.md)

## Activity before and after the onset

In 2022 and 2024, 275 of 737 marked bouts pass T-2748's onset rules. In order, 41 fail the spacing rule, 184 the 60-second edge rule, 193 the longer window rule, and 44 the earlier-bout rule. There were no published listener rows at 29 eligible onsets. The other 246 onsets contribute 611 direction cases in 47 weeks. Each case uses complete five-second bins. The score subtracts the absolute change across the earlier boundary from the absolute change across the onset.

| Direction eligibility | Cases | Case-bearing weeks | Prior active fraction | Absolute change across onset | Absolute change earlier | Difference | Signed after minus before |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All published | 611 | 47 | 0.2664 | 0.1971 | 0.2095 | −0.0124 | −0.0108 |
| Certified | 185 | 38 | 0.4500 | 0.2266 | 0.2649 | −0.0383 | −0.0950 |
| Impossible by click count | 96 | 30 | 0.0451 | 0.1589 | 0.0807 | +0.0781 | +0.1311 |
| Indeterminate | 330 | 45 | 0.2278 | 0.1917 | 0.2159 | −0.0242 | −0.0048 |

Certified minus all is **−0.0259** of a minute (95% whole-week interval **−0.0571 to +0.0087**). Leaving out one week at a time gives −0.0336 to −0.0185. In 2022 the difference is −0.0282 (123 certified, 48 impossible, 184 indeterminate). In 2024 it is −0.0205 (62, 48, 146). The prior development season, 2023, gives +0.0061 (101, 53, 157). At the planned 0.030 scale, the leverage verdict stays open. The differences among classes are compatible with selection by prior activity. For example, directions that could not qualify were active in only 4.5% of prior bins, compared with 45.0% in certified directions. Duration and elapsed time also affect how much history a direction can accumulate.

T-2748 already reported 514 cases with at least 30 clicks before the onset step, a contrast of −0.0292 (−0.0521 to −0.0068), and a rotated null mean of −0.0201. Its plan explicitly notes that later clicks help select the published directions. Our guarded lower count bound gives the same 514 here. The additions are the explicit bounds under binning and rounding, the gap gate, and the three-way eligibility split. [T-2748 output](../slow-two-ways/test.txt#L72-L73) · [T-2748 plan](../slow-two-ways/plan.md#L255) Removing the 5 ms rounding guard changes zero classes across 922 cases. The certificates hold the published direction fixed. The tables give no way to reconstruct competing bearings, to recover omitted directions, or to determine arrival at a whale. The same recordings carry T-2038 and T-2748. The audit adds no independent encounters or response verdict.

## Post hoc rotation control

Review prompted a comparison with unrelated onset schedules, using the T-2748 rotation scheme. For each seed from 0 through 399, group recordings with any marked bout by season (2022 or 2024) and length (short <400 seconds, long ≥400 seconds). Sort recording names in each stratum, draw a nonzero cyclic offset with Python `random.Random(seed)` in sorted stratum order, and transfer all bout intervals from each donor to its paired recipient. Keep the recipient's own recorded duration and original published direction arrays. Rerun selection and both eligibility bounds at the transferred times. Compute all three metrics separately in each draw. Report the mean and central 95% of the 400 draws, the latter using zero-based indices 9 and 390.

| Metric | Observed | Rotation mean | Central 95% across draws | Draws ≤ observed |
| --- | ---: | ---: | ---: | ---: |
| Certified contrast | −0.0383 | −0.0178 | −0.0633 to +0.0223 | 64 of 400 |
| Certified minus all | −0.0259 | −0.0156 | −0.0513 to +0.0161 | 98 of 400 |
| Below 30 by recorder onset | 15.71% | 15.88% | 13.45% to 18.71% | 171 of 400 |

At transferred onsets, the certified contrast and its difference from all cases also tend to be negative. The observed shifts and count-gate failure share fall inside the rotation ranges. This weakens an onset-specific interpretation and leaves the planned leverage verdict open. The control keeps each original direction set and its full-recording selection, and rotates onset schedules within recorder season and duration class. It does not reproduce shared context or masking at genuine onsets.

## Replay

Run from the repository root with Python 3.10 or later and Git. The programs read and verify the nine pinned derived tables directly from Git, including in a sparse checkout. There is no manual input step.

```sh
python -I experiments/recheck-slow-listener-prefix/score.py
python -I experiments/recheck-slow-listener-prefix/check.py
python -I experiments/recheck-slow-listener-prefix/null.py
python -I experiments/recheck-slow-listener-prefix/check_null.py
```

Expect the primary split 185 / 96 / 330, a pooled contrast of −0.012411 and an unresolved leverage verdict. The SQLite recount matches all 922 eligibility rows and the exact signed and absolute numerator totals by week and class in 162 rows. Synthetic checks cover the inclusive 30-click threshold, six versus seven occupied pace bins, a capped boundary bin, and cutoff invariance.

[Aggregate replay output](score.txt) · [Verification output](check.txt) · [Rotation output](null.txt) · [Rotation verification](check-null.txt) · [Source and earlier uses](../../SOURCES.md#s-aeonl-aeon-slow-clicks)

Next, trace the same direction with timestamped marks available strictly before the onset, including rival bearings and the set of directions that never qualify. Verified arrival at a particular whale would also require independently validated recording geometry or paired tags.
