# A score difference remained after matching the nearest gap and side

T-2648 · @ivanbaluta · [#4975](https://github.com/DenisSergeevitch/whales2human/pull/4975) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/d469549fb015c43bddc209b809529646b795e599/experiments/gap-match/plan.md) · [Program](../../experiments/gap-match/matched.py) · [Tests](../../experiments/gap-match/test_matched.py) · [Full output](../../experiments/gap-match/results.txt)

**Matching 730 pairs of artificial clicks within 0.5 ms left a difference of +0.03321 projection units per mark.** Subtracting the unrelated control gave +0.02656 with a 95% interval from +0.00138 to +0.05174. The planned comparison passed, narrowly after control. A separate comparison counting each isolated short interval once remained unresolved after control.

## Which clicks were compared?

Each pulse occupies two samples. After second differences (D2), pulses starting three samples apart can share a sample. We marked both ends of each such pair on two sampling grids. R marks qualify at both 10 and 12.5 Hz. W marks qualify only at 10 Hz. [In #4969](https://github.com/ivanbaluta/whales2human/blob/1b2f9b403b04beff7b080beb1ae241691ce2487b/theories/current/rate-subsets.md) R had a larger score difference per mark even when we restricted W to marks with a neighbor under 320 ms away. That restriction still allowed the groups to have different gaps.

Here we matched each eligible R mark to at most one W mark in the same simulated record, without replacement. Both had their closest neighbor on the same side, with a gap of at least 300 and less than 320 ms. We maximized pair count, then minimized total absolute gap mismatch under a 0.5 ms limit. Only the listed times entered matching. We kept both the pulse assignments from [#4959](https://github.com/ivanbaluta/whales2human/blob/2b0d7f8be486f917d1ef9b07b02aaa0e7957af11/theories/current/rate-groups.md) at 10 Hz and the selected indices fixed across rates and controls.

| Nearest neighbor | Eligible R | Eligible W | Matched pairs | Unmatched R | Unmatched W |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier | 384 | 2,380 | 366 | 18 | 2,014 |
| Later | 380 | 2,379 | 364 | 16 | 2,015 |
| Total | 764 | 4,759 | 730 | 34 | 4,029 |

In runs 320-351 the 48 late blocks per record supplied 75,264 unique marks. Of these, 60,751 qualified on neither grid and 8,990 of the 13,749 W marks lacked a gap in range. We retained 95.55% of eligible R marks overall. Each record contributed 10 to 36 pairs. Averaging records equally, coverage was 95.27%, the mean absolute mismatch was 0.12633 ms and the signed R minus W mismatch was -0.00080 ms. The largest absolute mismatch was 0.48051 ms.

## What the difference measures

We compared the projection of each mark onto a fixed early [T-2648 template](../../experiments/click-imprint/score.py) under two placements. F preserved the order of amplitudes at selected 10 Hz marks and swapped the others. G relocated runs of preserved marks. We took the F minus G change with all neighbors present and subtracted that change with only the focal pulse.

For that contribution we took the difference between dividing each read by the length of noise alone and dividing by the read's own length. We then subtracted the raw-sample result from the D2 result and the 12.5 Hz result from the 10 Hz result. Each matched pair compares this quantity at R minus W. The common reference group from #4969 cancels.

Net subtracts the same estimate with an unrelated pulse train read at the listed times, without rematching. The intervals below are individual two-sided 95% Monte Carlo t intervals across 32 fresh records. We averaged pairs within records before giving records equal weight.

| Comparison | Listed (95% interval) | Net (95% interval) |
| --- | ---: | ---: |
| Matched marks, primary | +0.03321 (+0.01804 to +0.04838) | +0.02656 (+0.00138 to +0.05174) |
| Earlier neighbor | +0.03617 (+0.01393 to +0.05841) | +0.02433 (-0.01014 to +0.05881) |
| Later neighbor | +0.03151 (+0.00106 to +0.06197) | +0.03008 (-0.01871 to +0.07887) |
| Isolated short intervals | +0.03241 (+0.01449 to +0.05033) | +0.02707 (-0.00258 to +0.05672) |
| All eligible marks, unmatched | +0.02675 (+0.01315 to +0.04036) | +0.00997 (-0.00832 to +0.02825) |
| Matched minus unmatched | +0.00645 (-0.00398 to +0.01689) | +0.01659 (-0.00342 to +0.03660) |

The paired change from matching was uncertain. These results do not establish that matching increased or decreased the estimate. The two sides separately were also unresolved after control.

## Counterexamples and limits

- The matched difference was positive on 25 of 32 records before control and 23 of 32 after. Run 335 gave -0.02612 before control. Run 329 gave +0.01732 before and -0.11878 after. Omitting one record at a time gave mean differences of +0.03009 to +0.03574 before control and +0.02215 to +0.03125 after.
- Two matches can use opposite ends of one short gap. Also, the nearest gap itself did not define membership for 10 eligible R and 82 eligible W marks. We therefore paired short intervals separately, requiring no adjacent gap below 320 ms, and averaged the two endpoints of each interval. Of 349 eligible R and 2,194 eligible W intervals we matched 327 pairs. The resulting net interval included zero.
- Each record used two early placements, four combinations of linear and nearest reads and 16 relocations. All ordinary noise and unrelated controls passed on nine shifts. There were no ties, missing records or adjustments to the gap limit. We make no simultaneous coverage claim. The result concerns matchable marks in a simulator. It cannot establish improved recognition, [caller identity](click-maker.md#can-a-sensor-trace-check-the-names) or a response in whales.

## Why sample position still differs

| Distance to nearest sample in sample units | R | W | Paired R minus W (95% interval) |
| --- | ---: | ---: | ---: |
| 10 Hz | 0.25836 | 0.26118 | -0.00282 (-0.02719 to +0.02154) |
| 12.5 Hz | 0.08131 | 0.28692 | -0.20562 (-0.21647 to -0.19477) |

This imbalance follows in part from selection. At 12.5 Hz a 300 to 320 ms gap spans 3.75 to just under four samples. For the two floor indices to differ by three, the earlier pulse must start near the beginning of a sample interval and the later pulse near the end. Matching the gap and side leaves that restriction in place.

A next test could shift the 12.5 Hz grid by half a sample while keeping the original labels, matches, time gaps and 10 Hz assignments. Recomputing positions and reads on the shifted grid would test sensitivity to alignment. It would also change actual overlaps, so it could not isolate interpolation alone.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No field data or downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/gap-match/test_matched.py
python3 -I experiments/gap-match/matched.py
```

Expect nine tests. Look for `#4969 short-gap replay passed`, then under `Runs 320 through 351` look for `marks 764 4759 730 34 4029`, `matched net 0.0265599 0.0013811 0.0517387` and `Primary supported`. Ten helper programs are unchanged from #4969.

Runs 288-319 reproduced the four group counts and four means from #4969. Their exploratory matched estimate was +0.03381, net +0.04361. The initial replay check asserted only the two eligible counts. We added explicit checks for all W and the unselected group and reran both batches. No scores or decision rules changed.

A separate implementation regenerated both batches without importing the experiment programs. All matched indices agreed. A general assignment solver also confirmed the counts and optimal costs for all 192 matching problems. Across 616,562,688 paired terms the maximum discrepancy was below 2.3e-14. Per-record estimates agreed within 1.9e-15, and all vote totals and tie counts matched on the nine shifts.
