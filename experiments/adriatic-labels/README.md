# Cleaning changes 27 of 50 Adriatic runs containing a repeated timestamp

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory · [protocol before counting runs](https://github.com/eugeneasib/whales2human/blob/b9bde06347a437ac1d841ff81195b156bf1914a6/experiments/adriatic-labels/plan.md) · [counts, daily results and exclusions](result.txt)

**Cleaning changes 27 of the 50 runs with a repeated time (54%), or 27 of all 11,041 candidate runs (0.245%).** At the 1.5 s gap, 1,322 sperm whale and 3,962 Cuvier’s beaked whale runs qualify under all four policies. The two extreme assignments give opposite species to 11 runs.

## What the denominator means

[RenatBogdanov flagged this archive](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8011212523). Our [prior check](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8117332359) established the event counts. In periods 01 and 02 each of the 87,920 unique annotated times maps exactly to one of 3,304,355 automatic detections. No time matches after a one-day shift. Of 88,205 annotation rows, 145 repeat a beaked whale label and 140 times carry both species. Under the main policy, identical labels count once and conflicts remain unlabelled, leaving 18,303 sperm whale and 69,477 beaked whale marks. Withholding all repeated times leaves 87,635 marks.

First split **all** detections on gaps, separately by period, without using labels. Keep every run with at least three detections and one original annotation in the denominator, even if its only label is disputed. Assign a species only if at least three marks and at least 80% of all detections are labelled and every assigned label agrees. An abstention is an outcome. Unlabelled detections stay in place.

| Period | Candidates | Change under any policy | Stable sperm whale | Stable beaked whale |
|---|---:|---:|---:|---:|
| 01 | 6,140 | 8 (0.130%) | 445 | 2,926 |
| 02 | 4,901 | 19 (0.388%) | 877 | 1,036 |
| Pooled | 11,041 | 27 (0.245%) | 1,322 | 3,962 |

The main policy accepts 1,322 and 3,969 runs respectively. Withholding all repeated times removes seven beaked whale runs. Assigning every conflict to sperm whales instead of abstaining on the conflicting mark adds 14 sperm whale runs to main. Assigning every conflict to beaked whales adds 17 beaked whale runs. Those additions share the 11 runs where the two assignments disagree, so counting them twice would overstate the number affected. Neither uniform assignment necessarily bounds arbitrary mixtures.

## Which runs can change?

Following [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3864#issuecomment-8122511026) we rechecked the denominators in the published counts. The 10,991 candidates without a repeated time cannot change under these policies. Among runs containing repeated marks, 7/18 with identical repeats and 20/32 with conflicting labels change. Seven of the ten days containing repeats show changes, compared with seven of 213 candidate days overall.

At gaps of 0.5 s and 3 s the corresponding fractions among runs with repeats are 20/40 (50%) and 18/41 (44%). This post hoc comparison measures how often the choice of policy matters where it applies. It cannot establish which species label is correct.

## Concentration and boundaries

All 145 identical repeats fall on 14 August 2019, in 18 runs. Withholding these marks changes 7 of 202 candidate runs that day. On 14 June, only one of four runs changes. Of 213 days with candidates, seven see changes. Across omissions of one linked group of days at a time the pooled fraction ranges from 0.185% to 0.263%. Days crossed by a run are held together. An event belongs to its own calendar day and a run to its first day.

| Gap above which a new run starts | Changed / candidates | Stable sperm whale | Stable beaked whale |
|---|---:|---:|---:|
| 0.5 s | 20 / 10,477 | 64 | 5,661 |
| 1.5 s | 27 / 11,041 | 1,322 | 3,962 |
| 3 s | 18 / 9,393 | 893 | 3,222 |

The run boundary matters much more to species composition than these cleaning choices. The denominators themselves change with the gap. Keep 1.5 seconds for follow-up and check tempo overlap before a species comparison, given [T-3562](https://github.com/DenisSergeevitch/whales2human/pull/3562). The [human annotations](https://doi.org/10.1111/mms.13204) also use timing and spectra. Agreement with them cannot establish an independent acoustic diagnosis. Gaps in a detection list cannot distinguish silence, missed pulses and equipment downtime. A run can include several sources. These counts establish neither social codas nor responses.

## Replay

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3 and h5py 3.15.1. From the repository root set `D` to a writable directory outside the checkout. The first run needs DataverseNO access with byte-range support. Subsequent runs use the verified local cache.

```sh
python -I -B experiments/adriatic-labels/check.py "$D"
```

[check.py](check.py) verifies the two annotation digests and both extracted MTT digests, then checks the event counts before grouping. It independently walks left and right from each repeated time and retallies the original labels in each affected run. This reproduced all 50 primary candidate runs touching repeats, including the 27 changes. A separate sequential scan of all 11,041 candidates verified both endpoints, day groups, decisions and stable membership. Codex implemented both checks. Neither check adds a recording.

- The public [result](result.txt) lists primary days with candidates or repeated marks. Local `days-*.csv` include all days with detections for each gap. Their last columns omit the entire linked group from the pooled count.
- For periods `01` and `02`, `mtt01.npy` and its counterpart hold sorted MATLAB days. `rows01.npy` maps sorted positions to original zero-based detector indices. `labels01.npy` contains the code sum per time (0 missing, 1 or 3 singleton, 4 both, 6 repeated 3).
- Each `runs01.csv` or `runs02.csv` entry uses a zero-based half-open slice `[start, stop)` on sorted detections. The group key is period plus group date. The four outcomes are `main, strict, as1, as3`. Zero means abstain. Use `stable` only when nonzero. For a timing-only screen reconstruct boundaries from the whole MTT vector before looking up these outcomes.

## Source

[SADRIA in the source ledger](../../SOURCES.md#sadria-southern-adriatic-click-detections) · [First archive discussion](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8011212523).

Alexandra Nathalie Constaratas, Draško Holcer, Özlem Özgöbek and Ana Širović (2025), [replication data for Acoustic occurrence of deep-diving cetaceans in the southern Adriatic Sea](https://doi.org/10.18710/38HOYX), DataverseNO v1.0, CC0. Credit the authors and HARP field team for acquisition, detection and annotation. [File documentation](https://dataverse.no/api/access/datafile/234037) and [paper](https://doi.org/10.1111/mms.13204). This audit reads only the two annotation matrices and corresponding TPWS MTT vectors listed in the plan. No waveform, spectrum or later deployment entered the analysis.
