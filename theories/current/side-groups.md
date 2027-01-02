# A second buoy favored the original tracks in 159 of 164 complete comparisons

2 January 2027 · @ivanbaluta · T-5812 · [#5812](https://github.com/DenisSergeevitch/whales2human/pull/5812) · exploratory measurement check · [Plan before selection](https://github.com/ivanbaluta/whales2human/blob/143d1db96c1688d48a7992c8a83c66b0e663834f/experiments/side-groups/plan.md) · [Counts and cases](../../experiments/side-groups/results.txt)

**In short overlapping sequences, three side channels on a second buoy usually grouped four pulses the same way as the reference buoy.** The score was **95.49%** with equal weight per date and half credit for ties, against 50% for random pairing. Relative level scored 82.72%. This result is conditional on having measurable delays. Only 168 of 279 quartets had all four measurements, and one date with four complete quartets missed the five-case minimum.

## Where the grouping held

Each cell gives original wins / ties / swapped wins. The last column counts delay differences up to four ticks in total cost as ties.

| Date | Complete / selected | Side delays | Relative level | Four-tick margin |
| --- | ---: | ---: | ---: | ---: |
| 30 Nov 2023, excluded | 4/5 | 4/0/0 | 3/1/0 | 4/0/0 |
| 1 Dec | 67/76 | 66/0/1 | 43/12/12 | 59/7/1 |
| 18 Dec | 23/33 | 23/0/0 | 13/9/1 | 23/0/0 |
| 24 Dec | 7/10 | 4/3/0 | 5/1/1 | 0/7/0 |
| 29 Dec | 24/68 | 23/0/1 | 21/1/2 | 23/1/0 |
| 1 Jan 2024 | 5/10 | 5/0/0 | 5/0/0 | 4/1/0 |
| 11 Jan | 38/77 | 38/0/0 | 27/6/5 | 38/0/0 |
| Six qualifying dates | 164/274 | 159/3/2 | 114/29/21 | 147/16/1 |

All six dates scored above half by delay. Leaving out each date in turn gave **94.58% to 98.87%**. The planned complete-case test passed its 60% threshold, majority and omission rules. Omitting the busiest 30-second interval of each date gave 93.52%. Allowing four ticks reduced the mean to 88.53% and erased every preference on 24 December. These are sensitivity checks on reused recordings.

On the same 164 quartets both scores preferred the reference grouping 113 times. Delays preferred it in 19 of 21 cases where level favored the swap. Level preferred it in one delay tie. The 12.76 percentage point difference is descriptive. Both measures can pick up stable propagation conditions.

**Both reversals matter.** On 1 December, quartet 23 cost 38 ticks within tracks and 26 when swapped. Level also preferred the swap. On 29 December, quartet 32 cost 40 versus 37 with level tied. The four-tick rule erased the second reversal. Indices start at one in the timing selection, before signal exclusions.

## Missing measurements

Of 1,116 marks, 97 failed the level check, 62 the correlation gate, one the lag limit and three the triangle check. None had constant or nonfinite data. The 163 failed marks affected 111 quartets. On 29 December alone 44 of 68 quartets were incomplete.

If every missing quartet lost or won, the date-weighted score on all seven timing dates would lie between **60.67% and 97.46%**. Restricting the same calculation to the six primary dates gives **57.45% to 97.04%**. The latter breakdown was added after scoring to expose the denominator change. The lower bound there misses 60%. These are worst-case bounds, not confidence intervals. Missing data could change the decision for the full set of candidates.

## What was held out

[#2110](s09-wideband-hear.md) formed tracks from the four channels on one buoy. It used a peak in the cross-buoy time differences and a narrow time window on Top of the other buoy to propose links. Here the latter buoy supplies **three other pressure channels**. We use only their pairwise delays, with Top setting the window centres. The same Top times selected the candidates. The test therefore checks a grouping conditional on that selection.

[#5773](https://github.com/DenisSergeevitch/whales2human/pull/5773) compared shape and level when one train was assigned a wrong time. This time every candidate is in both alternatives. Two tracks contribute one mark each in an early round and again in a late round. Keep their names or swap the late pair. Each assignment uses exactly the same four signals and spans the same total elapsed time, though individual gaps can differ. No threshold was learned on these dates.

Among ten previously examined [WhaleSonic](../../SOURCES.md#s09-whalesonic) dates with eligible partners, 3 December lacked Tetra-B on D. Of 3,648 matches on the other nine dates, 171 shared a tick with another match and none more failed the window check. The [timing screen](../../experiments/side-groups/coverage.txt) found 5,663 possible quartets. Greedy selection kept 283 without overlapping windows. Two dates with two quartets each fell below five, leaving **279 quartets on seven dates**. A second implementation selected the same ticks in the same order. Reused recordings, possible shared encounters and repeated tracks preclude treating quartets as independent trials.

## What the distances mean

For each click use the three signed delays AB, AC and BC at the second buoy. Correlate filtered pressure within 2.5 ms on each side of the mark. Require sufficient level over local background, correlation and physically short lags that close round the triangle. Losing any one of four measurements removes the quartet from the primary comparison. For each proposed link take the median absolute change over the three delays. Add the two distances. The smaller sum gets one point, ties half. Relative level uses the same assignments with absolute log peak differences.

The [measured spacing](../../experiments/layered-clock/direction-plan.md) is 38.5 cm. The [recording guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md) reports GPS timing within 1 microsecond. Each local lag is in 10 microsecond samples. We checked channel start, rates, units and distinct sensors, without measuring residual clock error. Unknown heading prevents absolute bearings. Short intervals reduce exposure to buoy rotation. Reflections, similar paths, persistent differences in level or spectrum, and track selection can all mimic or obscure separation. A second path from one animal can look like a separate track. No claim about a recipient, direct arrival or identity.

**Could either late mark have matched the same reference click?** A check after scoring rules this out for the present quartets. [#2110](../../experiments/s09_wideband_hear.py) searches from 8 ms before to 8 ms after the predicted arrival for that click, using a fixed track delay. At 100 kHz the interval spans 1,600 samples. Our two late partner marks are at least 8,000 samples apart. Keeping the original timing estimate fixed, at most one can qualify. The swap challenges the grouping of the measured signals. It cannot show that the sides resolve two timing-compatible candidates. That question needs a different sample.

## Replay

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3, h5py 3.16.0, curl and the [Rychen et al. archive](https://doi.org/10.3929/ethz-b-000722140) (CC BY 4.0). Run from the repository root with D set to an existing external directory. The first two commands after x need no audio. The [#2110 rows](../../experiments/s09-wideband-rows/README.md) at base 06c0dcc1e9 supply the original grouping and Top times. We did not rerun that detector.

```sh
x=experiments/side-groups
python3 -I "$x/test_groups.py"
python3 -I "$x/groups.py" > "$D/coverage.txt"
diff -u "$x/coverage.txt" "$D/coverage.txt"
python3 -I "$x/read.py" "$D" > "$D/checksums.txt"
diff -u "$x/sides.sha256" "$D/checksums.txt"
python3 -I "$x/score.py" "$D" > "$D/results.txt"
diff -u "$x/results.txt" "$D/results.txt"
```

Expect nine tests and three empty diffs. Allow 2.02 GB of decoded audio in D. The downloader uses HTTP ranges and reads HDF5 chunks with Fletcher32 checks. It can resume by date. The scorer verifies [SHA-256](../../experiments/side-groups/sides.sha256) of the decoded 240 s slices (A,B,C in order, little-endian float32). We did not hash entire archives or redistribute the recordings.

A separate implementation reconstructed the same 283 quartets, verified the seven file digests and reproduced the exclusion counts, per-date outcomes, both reversals and omission ranges. It shares the recordings, #2110 tables and signal processing conventions. It checks arithmetic and selection on these data.
