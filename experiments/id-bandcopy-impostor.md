# A planted ending from a different coda passes more often in the template slot

[Plan](id-bandcopy-impostor-plan.md) · [Code](id-bandcopy-impostor.py) · [Coverage](id-bandcopy-impostor-support.csv) · [Reuse](id-bandcopy-impostor-reuse.csv) · [Scores and omissions](id-bandcopy-impostor-scores.csv)

After subtracting the competing waveform, the detector recovered **72/288** planted endings from another coda in the template's annotated slot and **25/288** from another slot. Recovery requires both a peak above the fixed threshold and a location within 60 frames (0.5 ms) of the addition. Without the threshold, the peak reached that neighborhood 205 and 211 times respectively. The same-slot advantage in recovery therefore depends on the score gate. A different-slot addition is a real planted signal. Its recovery cannot be interpreted as a false alarm in empty sound.

## What changes with subtraction?

Each cell gives counts for same / other slot at identical backgrounds and shifts. Before and after use the original method-specific thresholds. An alert counts any above-threshold peak, even at the wrong location.

| Panel | Per slot | Alerts before → after | Within 60 frames before → after | Recovery before → after |
|---|---:|---|---|---|
| Near the competing click | 288 | 42 / 14 → 73 / 30 | 167 / 124 → 205 / 211 | 37 / 9 → 72 / 25 |
| Near, no component reuse | 56 | 7 / 4 → 19 / 8 | 32 / 26 → 39 / 42 | 5 / 2 → 18 / 6 |
| Distant offsets | 288 | 122 / 46 → 122 / 46 | 201 / 202 → 201 / 202 | 112 / 32 → 112 / 32 |
| Distant, no reuse | 56 | 32 / 12 → 32 / 12 | 34 / 34 → 34 / 34 | 28 / 8 → 28 / 8 |

At near offsets the recovery difference rose from 28 to 47 placements (+6.60 percentage points). After subtraction, 60 placements succeeded only for the same slot and 13 only for the other. The gain comprised 35 additional same-slot recoveries and 16 additional other-slot recoveries with no losses. The distant difference was already larger before subtraction and stayed unchanged, as the fitted waveform has no support there.

Omitting each of the five contributing recording blocks in turn leaves 20–44 more same-slot recoveries after subtraction and a difference increase of 11–18 placements. With no component reuse these ranges are 8–12 and 5–12. Within that smaller panel the block ending in 124 has four recoveries for each slot after subtraction and a decrease of three in their difference. Blocks without coverage have zero trials and contribute no comparison. Omissions keep original thresholds fixed.

## Construction and dependence

The [#3235 implementation](https://github.com/SeiOkami/whales2human/blob/b33a42156bdf05bd0047870badb58dbfbb1ac8fe/experiments/recheck-s07-nuisance-terminal/score.py) reproduced 101 backgrounds, 140 → 220 recoveries in 404 additions, 6 → 5 negative-window alerts and 261 recoveries per method at distant offsets. We retained its original target, competing waveform, removal fit, search and other-block negative thresholds. Of 180 eligible final donors, we selected one ending per slot condition within the same recording section, strictly before the competing mark. All four roles within a comparison use different verified PCM components. The program checks the original templates and additions bit for bit and verifies unchanged negative scores. Additions use −12 dB and ±2 or ±4 ms, with ±22 or ±24 ms as the distant comparison.

Of 101 backgrounds, 12 had only same-slot alternatives, 13 only other-slot alternatives, three neither and one only alternatives sharing a component. The remaining 72 used 51 template clips, 50 distinct external donor clips and 91 PCM components. One donor was used eight times and one component eleven times. Median absolute donor-to-template time differences were 12.22 and 12.31 seconds. The median within-pair imbalance was 2.66 seconds, maximum 6.11. This is a nearest available match with residual timing differences. Ascending background clip order retained 14 quadruples on 56 separate components with 28 donors. Each quartet still supplies four repeated offsets per slot.

All roles come from one reused sw061b encounter on 2 March 2015. The recorded waveforms include noise, propagation and background conditions. Matching a local Whale slot can capture those conditions or annotation practices. The analysis cannot identify an emitter, isolate a natural second arrival or estimate detection performance in other encounters.

## Replay

Credit Paradise et al., Assayag et al., DSWP and Project CETI for [S07](../SOURCES.md#s07-wham-clips) and [S19A](../SOURCES.md#s19a-retagged-deployment), and @SeiOkami for the paired calibration. Use Python 3.11+, NumPy and SciPy. Supply S07/1204.wav through 1422.wav and S19A/retagged.csv under INPUT_DIRECTORY. Save the [pinned external scorer](https://raw.githubusercontent.com/SeiOkami/whales2human/b33a42156bdf05bd0047870badb58dbfbb1ac8fe/experiments/recheck-s07-nuisance-terminal/score.py) outside Git. The script verifies its SHA-256 from the plan, uses the [original manifest](stereo-caller-label.sha256) in temporary storage and executes the scorer's functions. Only aggregate outputs are written to the repository.

`python3 -IB experiments/id-bandcopy-impostor.py INPUT_DIRECTORY PATH_TO_EXTERNAL_SCORE_PY`
