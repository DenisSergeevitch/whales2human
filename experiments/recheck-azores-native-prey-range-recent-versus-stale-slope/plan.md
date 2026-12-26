# Does a fresh echo improve the forecast of the next marked range?

26 December 2026 · @SeiOkami with OpenAI Codex · exploratory · T-624 follow-up

A focal sperm whale's regular search clicks produce the marked potential-prey returns. Test whether the newest measured change in range predicts the next marked range better than the preceding change. The rival is a persistent range rate with noise in the latest measurement. Both forecasts start with the same latest range. The test concerns the tag's annotated acoustic record. The whale is a possible receiver of its own echo. No independent observation establishes what it heard, a prey identity, or a change in the whale's behavior.

[#2398](https://github.com/DenisSergeevitch/whales2human/pull/2398) replayed transitions between echo labels using knots on both sides. [#2487](https://github.com/DenisSergeevitch/whales2human/pull/2487) compared the original assignment of two returns with swapping their endpoints. [#2451](https://github.com/DenisSergeevitch/whales2human/pull/2451) used the first two knots to forecast a buzz within 15 seconds. This test forecasts the fourth range under one native label, comparing two rates computed before that outcome. [#3077](https://github.com/DenisSergeevitch/whales2human/pull/3077) used retrospective slopes of surface and seabed traces to recover vertical direction.

## Inputs

One spent July 2017 Azores deployment, 27 dive records from tag sw17_196a. Tønnesen, Oliveira, Johnson and Madsen (2020), [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces), [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg) / Zenodo 3981161, CC0 1.0. Credit field collection and trace annotation. All dives remain one encounter across possible midnight boundaries. Published results and schemas above were seen before freezing this plan. The new range outcomes were left unread. No calibration or reserved data.

| File | SHA-256 |
| --- | --- |
| `sw17_196a_data.mat` | `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004` |
| `sw17_196a_dive.mat` | `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6` |
| `sw17_196a_echo.mat` | `e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf` |

## Opportunity and clock

1. Verify hashes, 27 records per input, sequential one-based dive IDs in `whale` and `echo`, the tag name in `diving`, and equality and strict increase of both `CLclean` clocks after removing nonfinite padding. Use native seconds. Require finite ordered dive bounds, 25 Hz pressure and agreement between pressure array length and 25 times dive duration within one sample plus 0.00001 sample. Use the intersection of the dive interval and the closed span of actual pressure sample times, starting at `dive_start`. Tabulate rejected dive records.
2. Within each dive, read native `echo.prey` cells in source order. Count empty or scalar-NaN cells, cells of other than two-dimensional three-column shape, and cells with fewer than three rows. Do not merge cells or skip within a cell. A history row uses columns one and two as credited emission time `u` and two-way delay `d`. Require finite values, positive delay and exactly one match to `CLclean` within 1 ms inclusive, indexed by the cleaned time `t`. Require `t` in the dive's `CLreg` by exact timestamp and an immediate successor in `CLclean`. Require `a=u+d` strictly between `t+0.001` and that successor minus 0.001 s. These conditions all concern the authors' annotation clock.
3. For the first three rows in each eligible cell, require successive `t` differences between 0.15 and 3 s inclusive, and strictly increasing arrivals. Let `a3` be the forecast issue time. Require the closed window from the first `t` to `a3+3` within the coverage span. Keep disjoint closed windows greedily within each dive by increasing `a3`, then increasing first `t`, then native cell index. This selection uses only the first three rows and coverage. Count eligible histories, overlap rejections and issues before evaluating any fourth row.
4. Inspect the fourth native row in each issued cell. It must meet the same row checks, with `t4>a3` and `a4<=a3+3`. Earlier, missing, invalid or later rows are unscored and recorded by reason. The comparison is conditional on an eligible fourth mark within the horizon. The author may have used later audio to build a trace cell. These inputs provide neither online trace membership nor evidence that an unmarked return was absent.

## Comparison and decision

Convert delay to slant range by `r=750*d` in metres. Freeze the recent slope `(r3-r2)/(t3-t2)`, stale slope `(r2-r1)/(t2-t1)`, and persistence slope zero at issue. For each slope `s`, predict `r3+s*(t4-t3)` and score absolute error against `r4`. This is a forecast of range conditional on a later query emission time. Only the elapsed prediction horizon uses that time. Do not use later data to choose the event, slope or intercept. Do not clip the forecasts. A replay with fourth and later rows removed must give identical issues and frozen forecasts as functions of emission time.

Average each error within dive, then equally over contributing dives. Report pooled results alongside these means, per-dive counts, losses, recent-model misses and the range of each paired gain under deletion of each contributing dive. A descriptive motion check repeats the contrasts on cases whose measured depth varies by at most 1 m over the closed first-emission-to-issue window on the 25 Hz grid. Require at least two native samples in that window and all finite. No pressure after issue enters a prediction or a stratum.

Require at least 40 scored windows and eight contributing dives. With sufficient coverage, support requires the mean recent-slope error to be at least 0.5 m below both comparators, with both gains positive after every single-dive omission. Otherwise the stated gain fails. Below coverage retain the denominators and call the forecast comparison unresolved. The dive-deletion check describes dependence within this deployment. Shared body motion and retrospective tracing can explain an advantage.

From the worktree root, run offline with Python, NumPy and SciPy. The second implementation reconstructs the native joins, disjoint issues, fourth-row exclusions and paired losses independently. Keep the case and miss lists private and report only aggregates.

```sh
python -I -X utf8 experiments/recheck-azores-native-prey-range-recent-versus-stale-slope/score.py INPUT_DIR
python -I -X utf8 experiments/recheck-azores-native-prey-range-recent-versus-stale-slope/check.py INPUT_DIR
```
