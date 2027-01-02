# A single delay repair can change a Mauritius sender assignment

T-2856 · [#3204](https://github.com/DenisSergeevitch/whales2human/pull/3204) · @SeiOkami with OpenAI Codex · 26 December 2026

For **41 of 274** selected click records, two repairs that both fit the hydrophone geometry made the nearest-head rule choose different names. This happened in both files from the same encounter. Choosing direction when the three repairs agreed and using click timing otherwise recovered **185 of 274** published labels. Timing alone recovered **186 of 274**, compared with **173 of 274** for the stored direction.

## The comparison

The archive records delays for each of three hydrophone pairs. If all three measured the same arrival, the delay from hydrophone 0 to 1 plus that from 1 to 2 should equal the delay from 0 to 2. For each click that passes the release's 10 cm loop gate, we hold two measured delays fixed and replace the third so the loop closes exactly. We do this for each pair and check that the resulting vector fits a plane wave at the reported sound speed. A counterexample is a click where two such repairs point closer to different heads, using exactly the same preceding optical marks and the release's display convention.

The [frozen plan](plan.md) reuses the [#3011](https://github.com/DenisSergeevitch/whales2human/pull/3011) opportunity set and rhythm/recency comparator. Each whale must have a usable optical position in the preceding second. The current click supplies the measured direction and receiver time. The current optical position gates eligibility, and the current release label scores the comparison. Both rankings use strictly earlier history in the same scene. [#2856](https://github.com/DenisSergeevitch/whales2human/pull/2856) recovered the delay and display measurements and assessed waveform sensitivity. [#3081](https://github.com/DenisSergeevitch/whales2human/pull/3081) compares acoustic and optical displacements against time decoys. Here the comparison stays at a single target click with fixed display axes.

## Agreement with published labels

| Group | Common clicks | Opposite choices across repairs | Stored direction | Timing | Direction on agreement, else timing | Repair agreement bounds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 081356 scene 3 | 126 | 18 | 83 | 88 | 87 | 74–92 |
| 081356 scene 4 | 61 | 0 | 41 | 41 | 41 | 41–41 |
| 085452 scene 8 | 49 | 16 | 32 | 36 | 38 | 24–40 |
| 085452 scene 9 | 38 | 7 | 17 | 21 | 19 | 15–22 |
| Total | 274 | 41 | 173 | 186 | 185 | 154–195 |

The two files contained 18/187 and 23/87 reversals. On the 41 clicks withheld from the fallback rule's directional decision, timing recovered 31 labels. The fallback and timing each won on clicks the other missed, 45 to 46. The 154–195 range counts clicks where every repair agrees with the released label and clicks where any repair agrees, respectively. It is a bound across allowed repair choices. Reaching the upper count requires choosing repairs with hindsight. With the largest scene removed, 23/148 decisions remained ambiguous and the fallback tied timing at 98/148. Across all one-scene deletions, 23 to 41 reversals remained and the fallback minus timing ranged from −3 to +1 labels. By published label, reversals occurred for 32/155 Ali and 9/119 Daren clicks. The four scenes are one encounter, so these are descriptive checks.

Of 1,672 source rows, 1,133 were outside the four scenes and 68 failed their optical cohort gate. Of 471 qualifying marks, 196 lacked recent history for at least one candidate. The published comparison reproduced at 174/275 for direction and 187/275 for timing. One nominal projection failed the unit disk screen, leaving 274 opportunities. Each had three admissible repairs and no repaired ties. No paired row had exactly zero original loop error. A synthetic exactly closed triplet tested repair invariance, and a planted inconsistent triplet tested a reversal. Candidate swaps, current and future history changes, and common-mode clock shifts also passed the respective controls.

An exact repair is a geometrical possibility. The source table gives one estimated lag per pair and cannot show whether any alternative peak actually occurred. The optical marks are click-conditioned and the release labels can incorporate acoustic and visual evidence. This supports ambiguity of a nearest-head decision under the specified error model. The data leave physical camera registration, direct paths and actual sender identities open. A receiver outside the original array plane, with calibrated timing and independent optical head tracks, could test which repair predicts another arrival.

## Replay

Use Python 3.10 or later and the pinned [S130 optical CSV](../../SOURCES.md#s130-mauritius-sparring). Credit Berkenbaum et al. and the field and video teams Longitude 181, Un Océan De Vie and Label Bleu Productions. The source remains local. Both scripts check its SHA-256. A second implementation reconstructs receiver arrival timelines, solves the directions from two independent baselines and finds earlier optical marks by binary search.

```sh
python -I experiments/recheck-mauritius-sender-repair/score.py PATH_TO_LOCAL_OPTICAL_CSV
python -I experiments/recheck-mauritius-sender-repair/check.py PATH_TO_LOCAL_OPTICAL_CSV
```

To reproduce and verify all row-level misses, refusals and disagreements locally, append `--private-details PATH_TO_PRIVATE_JSON` to each command. The first writes the decision records and the second independently compares them. The checker matched all 1,672 rows. No source rows, marks, media or annotated positions are included in this contribution.
