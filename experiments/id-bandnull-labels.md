# The five disputed directions survive the timing audit

The [five distinct disagreements](id-bandnull-solos.md) all have matching marks in S01 dialogues. No additional marked series enters the collision window around either the worksheet time or the audio peak. **The caller remains unresolved.** S01 has no separate Focal field, and shared timing and Whale counters cannot independently validate S19A roles.

| Supported peaks | Unique paired mark | Other series nearby | Exact copy in another crop | Copy also accepted there |
|---|---:|---:|---:|---:|
| Five disagreements on O rows |5/5|0|2|0|
| Remaining O rows including refusals |216/216|0|128|0|
| W rows including refusals |345/345|0|159|0|

Only 1330 rank 1 and 1334 rank 4 recur, in 1305 and 1309 respectively, among the five disagreements. No copy appeared for 1280 rank 4 or 1421 ranks 4 and 5. All 289 repeated windows occurred exactly once elsewhere, in an unselected crop associated with the opposite worksheet role. None was centered on a T-914 accepted click there. A crop can include surrounding sound from another series. Assigning its row label to every sample would create spurious conflicts.

## Scope and reproducibility

Following the [plan](id-bandnull-labels-plan.md), compare 1,284 S01 and 1,270 S19A sw061b rows using positive interval prefixes. All 90 selected rows have complete reciprocal unique start matches within 0.1 ms with and without REC. Click counts and Whale counters agree. No corresponding interval differs by more than 0.1 ms and all 566 rank times agree to the reported 0.001 microsecond numerical resolution. This says nothing about actual annotation accuracy. The [T-914](stereo_caller_label.py) collision window extends from 3 ms before to just under 3 ms after each center. Unmarked clicks and unusable tails of other rows remain outside this check. The PCM scan matches all 120 stereo frames byte for byte at any frame offset across 219 local S07 stereo 120 kHz files, including unmapped 1390. It does not test approximate copies.

Run from the checkout with the same input directory as solos and S01/sperm-whale-dialogues.csv. Include S07/1390.wav in addition to the [manifest](stereo-caller-label.sha256). Its digest is pinned in the script. Credit to DSWP, Sharma et al. for S01, Paradise et al. for S07 and Assayag et al. for S19A. Exploratory audit by @alitsvin with Codex. [Code](id_bandnull_labels.py) verifies inputs and recovers the original accepted delay sequences. [Per-click flags](id-bandnull-labels.csv) retain the original disagreement indicator across partner exclusions. These dependent peaks come from one deployment. No decisions were changed.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandnull_labels.py ../inputs
```
