# T03 · Only one of twelve missed triples has a feasible peak choice at .70

[Original May audit](../../theories/current/may-boundaries.md) · [Plan and prior knowledge](plan.md) · [Ending guide](../../theories/current/ending-guide.md) · [S04 credits and terms](../../SOURCES.md#s04-may-recordings)

**Neither missed control in [#7](https://github.com/DenisSergeevitch/whales2human/pull/7) can be recovered by changing which peak wins at .70.** At least one target in each lacks a passing sample within 2 ms, before the 15 ms separation rule is applied. The original search still recovers 2/3 matched and 5/6 broader positives, with no triple at .70 in the four W01 windows. These comparison sets overlap.

## The two original misses

Both are in sw140b_Coda_28, worksheet row 57, counting the header as row 1.

- After click 9 the nearest retained peaks to marks 10–12 are **201 samples early in all three cases** (3.35 ms, individually rounded absolute marks). That preserves the intervals but fails the absolute timing check. The approximate shift was already reported in #7.
- After click 17 the missing middle target, mark 19, is **two samples later** than the first mark in row 58, about 33 μs. Both ±1 ms searches select the same filtered maximum. Across the target's ±2 ms window the highest single-template score reaches .519044. The highest second-best score reaches .446197, below .70. The two maxima are taken separately. Three raw samples reach the negative limit and one the positive limit within ±182 samples (a descriptive check covering ±3 ms around either mark). This mono channel cannot tell us how many sources contributed.

## What if we could choose peaks with the answers in hand?

In a separate, exploratory comparison, start at click five on each row with at least five marks. Run the [original waveform search](../boundary.py) with just that prefix and the recording. Then reveal the next three marks if all are within 600 ms. For each target, list all samples within ±2 ms that clear both gates at the same position. Pick the earliest possible first sample, then the earliest remaining sample at least 900 samples later, twice. If that fails, moving any earlier choice later cannot make more room. This gives an upper bound, using the answers to place peaks.

| Date in 2018 | Rows with five marks | Covered | Marked triples | Recovered | Upper bound |
|---|---:|---:|---:|---:|---:|
| May 20 | 499 | 499 | 27 | 20 | 21 |
| May 23 | 131 | 130 | 15 | 10 | 10 |
| Total | 630 | 629 | 42 | 30 | 31 |

Only **sw140a_Coda_16 row 9** allows a gain. For mark 7 the earliest feasible sample scores .884410, seven samples early. A stronger peak scores .983708, 193 samples late. It falls outside the tolerance and blocks the earlier choice, just 200 samples away. Omitting that file gives 26 of 37 with either rule. At .60 the total is 31 of 42 with a bound of 33. At .80 it is 30 with a bound of 31.

## Could the other recorder settle that one case?

**Unresolved.** The first calculation above preceded the [plan commit](https://github.com/vivogf/whales2human/blob/3d6d24f3da153cc334567f506b4051465272903a/experiments/may-control/plan.md). The second-view check was fixed in that commit before scoring it. We used the two [overlapping scenes from #749](../../theories/current/two-tag-labels.md) and only the first five marks to link rows. The sole onset candidate for a16 row 9 is b21 row 4. The four gap differences in samples are +307, −308, 0 and +13. The first two exceed the limit of 120. We abstain.

Of 17 and 13 prefixes on a15 and b19, nine link uniquely. Of eight and five on a16 and b21, three link uniquely. All 12 have search coverage on both sides. **None** has three more a marks by 600 ms. Thus there are no paired scores, shifted comparisons or transferred competitors. The extra views do not increase the 27-file denominator. Neither scene covers the two misses in row 57.

These are reused annotation rows from two dates, possibly one encounter. A second tag can hear the same sound. Neither peak choice nor a failed timing link identifies a caller or a listener. W01 remains a forecast of a marked boundary. An independent test needs new, localized recordings with blind boundaries and enough known continuations to measure misses.

## Repeat

From the repository root, set `D` to your external data directory. Put the 27 [original pairs](../README.md#may-waveform-audit) in `$D/S04`. Also put sw140b_Coda_19 and sw140b_Coda_21 (both .xls and .flac) there. Each command reads only its declared inputs. Verify the original [sheet](../inputs.sha256), [audio](../may-audio.sha256) and [paired scene](../sensor-shape.sha256) hashes with the built-in checks.

```sh
python3.12 -m venv "$D/may-control-env"
P="$D/may-control-env/bin/python"
"$P" -I -m pip install numpy==2.6.0 scipy==1.18.1 soundfile==0.14.0 xlrd==2.0.2
"$P" -I -B experiments/may-control/test_audit.py
"$P" -I -B experiments/may-control/audit.py "$D"
"$P" -I -B experiments/may-control/paired.py "$D"
```

Expect nine synthetic tests, the original replay followed by the counts above, then 9 and 3 links with zero qualifying triples in each scene. The parent reader parses the full pinned sheets, while only the prefix times reach the waveform search. The last program stops at that empty cohort and rejects a different one. For independent verification, a separate local implementation used FFT correlations and assigned peaks from the last target backwards. It agreed on the first-window decisions and bound. A second link implementation agreed on all 12 prefix pairs. Both checks used the same public inputs.

Gubnitsky, Mevorach, Gero, Gruber and Diamant ([2025](https://doi.org/10.1038/s41598-025-97009-z)) provide the May recordings and worksheets. See the [ledger](../../SOURCES.md#s04-may-recordings) for DSWP fieldwork, CETI, R/V Balaena crews, processing and annotation credits. Separate dataset terms remain unclear. Retrieve the originals from the linked folders outside the repository.
