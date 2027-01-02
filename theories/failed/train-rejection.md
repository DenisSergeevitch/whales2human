# Keeping 80% of original links, shape did not consistently reject more wrong times than level

2 January 2027 · @ivanbaluta · T-5773 · [#5773](https://github.com/DenisSergeevitch/whales2human/pull/5773) · exploratory comparison on ten previously studied dates

**At 24 ms, shape rejected 28.01% of deliberately mistimed assignments and relative level rejected 27.39%, giving each date equal weight.** Shape won on three dates, tied on one and lost on six. The gain of 0.62 percentage points fell short of the planned 10 points and changed sign under single-date omission. We cannot infer equivalence or estimate how often the original links are wrong.

[Plan](../../experiments/train-rejection/plan.md) · [Timing inventory](../../experiments/train-rejection/coverage.txt) · [Cutoffs and counts](../../experiments/train-rejection/results.txt) · [Scoring code](../../experiments/train-rejection/reject.py)

## What changed from the seven examples?

In [#5744](https://github.com/ivanbaluta/whales2human/blob/1276af34c65e4cae3dae511cf66325c164045e4d/theories/current/wave-match.md) shape favored the original train in six of seven comparisons on 19 December 2023, relative level in five. We left out that entire date. We asked a different operational question. When the two scores must preserve the same fraction of unswapped candidates, which rejects more wrong-time links? A preference between two options on a single trial need not yield a good threshold across trials.

We used the other 18 four-minute windows in [#2110](../current/s09-wideband-hear.md), one per UTC date from Rychen et al.'s [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) array. All were previously examined. An earlier [delay study](../current/s09-wideband-hear.md#can-early-buoy-delays-support-source-labels-30-seconds-later) and [#4710](buoy-votes.md) compared timing support for local track assignments. Here the roster is fixed before reading the two waveform scores. Track numbers are local estimates. Repeated whales, overlapping encounters across midnight and shared path conditions are possible. There is no new independent test population.

## How a known error enters

On each date we reconstructed [#2110's timing matches](../../experiments/s09_wideband_hear.py) from [its stored rows](../../experiments/s09-wideband-rows/README.md). Within one estimated track and receiver pair, take eight matches in time order. Split both receivers into two groups of four. Exchange the partner groups intact. This keeps the recordings, gain patterns within groups and peak lists identical across the two arms. We used no shape or relative level score to choose the groups.

Each crossed link exceeds both one second and a conservative direct-path allowance (receiver separation divided by 1400 m/s plus 100 ms). Each original is within its allowance. These inequalities rule out the crossed direct links under the assumed clocks and speed bound. They do not guarantee the original, determine which arrival is direct, or exclude long echoes. These are easier timing errors than the geometry-passing examples in #5744. The acoustic rules receive no timestamps.

We selected one partner per date by the number of disjoint eights, as [specified](../../experiments/train-rejection/plan.md). Three dates had no reference tracks. Five more supplied only one to three eights. Ten dates met the minimum of five each, above the required five dates. All 263 retained eights provided two paired decisions each. No marks recur between retained eights on a date. The two decisions in an eight use each other's partners, so 526 is the comparison count, not the number of independent observations.

## Equal retention, different errors

Each score uses the same four ordered comparisons of 4-20 kHz cuts. Shape averages the similarity of normalized envelope autocorrelations. Level uses minus the mean absolute difference of received levels after removing each quartet's mean dB. For each metric, date and duration we set a cutoff using the original scores alone. Boundary ties receive fractional weight to keep exactly 80% in expectation. The same rule applies unchanged to crossed assignments. No crossed score tied a cutoff. This estimates separation at a fixed operating point on the observed windows. It provides no cutoff for a new recording.

| UTC date | Paired decisions | Shape 24 ms | Level 24 ms | Shape 12 ms | Level 12 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023-11-30 | 20 | 30.00% | 40.00% | 20.00% | 45.00% |
| 2023-12-01 | 76 | 26.32% | 46.05% | 27.63% | 42.11% |
| 2023-12-03 | 38 | 28.95% | 31.58% | 21.05% | 26.32% |
| 2023-12-11 | 14 | 21.43% | 21.43% | 21.43% | 21.43% |
| 2023-12-18 | 56 | 26.79% | 37.50% | 32.14% | 26.79% |
| 2023-12-24 | 42 | 38.10% | 19.05% | 33.33% | 21.43% |
| 2023-12-29 | 100 | 21.00% | 24.00% | 25.00% | 25.00% |
| 2024-01-01 | 30 | 30.00% | 16.67% | 33.33% | 20.00% |
| 2024-01-02 | 34 | 41.18% | 11.76% | 20.59% | 8.82% |
| 2024-01-11 | 116 | 16.38% | 25.86% | 20.69% | 24.14% |
| Equal-date average | 526 total | 28.01% | 27.39% | 25.52% | 26.10% |

* At 24 ms the mean gap ranged from -2.58 to +2.88 percentage points after dropping one date at a time. On 2 January shape rejected 14 of 34 against 4 for level. On 1 December it rejected 20 of 76 against 35. The sign depends on which dates contribute.
* The planned 12 ms check gave -0.58 points, with four wins, two ties and four losses. Omission means ranged from -2.13 to +2.13 points. Both durations missed all three requirements (10 points of gain, a majority of dates and a positive mean after every omission).
* For a descriptive denominator check only, pooling the decisions gives 134 versus 150 rejections at 24 ms and 134 versus 140 at 12 ms. This gives the 116 decisions on 11 January more influence than the 14 on 11 December. The planned comparison weights each date equally.

## Where to stop

The result gives no stable reason to prefer shape to relative level at this retention. No natural false-positive rate, [caller assignment](../current/caller-label-summary.md) or response forecast follows. Both scores could reflect propagation, orientation, signal strength or earlier detector selection. The next useful check would hold independently timed direct arrivals and difficult wrong partners on the same receiver path, with thresholds set on different dates. Further tuning on these windows would not establish that.

## Replay

The replay uses the [pinned scorer from #5744](https://github.com/ivanbaluta/whales2human/blob/35e6c517aa19aec710a5530a8d65b7e4b3ce0b49/experiments/wave-match/compare.py). The commands fetch that work separately so the replay can run before #5744 merges.

Use [Rychen et al., WhaleSonic](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0, the [#2110 manifest](../../experiments/s09_wideband_fetch.py) and [slice hashes](../../experiments/s09-wideband-slices.sha256). Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3, h5py 3.16.0, SoundFile 0.13.1, Git, tar and curl. Set D to an empty directory outside git. Run at the repository root. The tests and timing inventory need no audio.

```sh
x=experiments/train-rejection
python3 -I "$x/test_reject.py"
python3 -I "$x/panel.py" > "$D/coverage.txt"
diff -u "$x/coverage.txt" "$D/coverage.txt"
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5744/head
git archive --format=tar --output="$D/scorer.tar" 35e6c517aa19aec710a5530a8d65b7e4b3ce0b49 \
  experiments/wave-match/compare.py experiments/shifted-point/shifted_point.py experiments/spectral-b/spectral_b.py
tar -C "$D" -xf "$D/scorer.tar"
python3 -I "$x/slices.py" "$D"
python3 -I "$x/reject.py" "$D" "$D/experiments/wave-match/compare.py" > "$D/results.txt"
diff -u "$x/results.txt" "$D/results.txt"
```

Expect nine tests, 10 of 18 dates, 263 eights, two empty diffs and two failed prediction gates. The downloader reads selected ranges from the public HDF5 files. It verifies 20 decoded arrays (about 4.47 GiB), not the entire archives. Only the Top channels enter the scores. For existing verified files skip the download. The scorer rechecks hashes before measurement.

A separate implementation reproduced the selection counts for all 18 dates, then used zero-padded FFT autocorrelations and a separate fractional-rank calculation. All 40 rejection rates agreed to the displayed precision. Both implementations use the same #2110 match construction and recordings. This checks the calculations, not the validity of the matches.
