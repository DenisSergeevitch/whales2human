# Correcting prior assignments reduced false links but lost repeat hits

[T-3496](../theories/failed/id-daygate.md) · [#3496](https://github.com/DenisSergeevitch/whales2human/pull/3496) · [Plan](id-daytruth-plan.md) · [Code](id_daytruth.py) · [All dates, steps and omissions](id-daytruth-summary.csv) · @alitsvin with Codex

**The narrow prediction held on the reused additional BLE dates.**
With correct prior labels supplied after every decision, false
assignments on 137 unseeded marks fell from seven to two at 0.95
and from three to one at the transferred cutoff. Neither comparison
introduced a new false assignment to an unseeded mark. Both rates
fell below 2%, while correct assignments also fell by 157 and 83.
This diagnostic needs labels that the running system lacks.

## Fixed targets and frozen fits

The [one-step comparison](id-daycontrol.md) changed the evaluated
population. Here we retain all five marks of every two-seed block
from the [cutoff test](id-daygate.md). The reference trajectory
(`oracle`) uses the same fitted scores, age rules and gates as the
original trajectory (`own`). Only the history update differs. After
each decision, append the mark to its true initial track even if the
model withheld or picked a rival. For an unseeded mark, leave both
histories unchanged. Predictions never see the current answer before
scoring. The supplied previous labels come from offline directional
tracks that include the test hydrophone.

[#1570](id-adeonline.md) compared feedback with true updates under a
different model. [#1584](https://github.com/alitsvin/whales2human/blob/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments/id-many.md#five-step-feedback)
included larger lists in its aggregate 0.95 comparison. The present
comparison pairs decisions on the same marks at both frozen gates.
The calibrated cutoff is strictly above 0.8061309124177962 for SAV
and strictly above 0.9765498087634704 for BLE and its repeat. The
baseline accepts at or above 0.95.

| Test | Gate | Own hits / issues | Correct-history hits / issues | False on unseeded, own → corrected | Hits gained / lost | Exact blocks, both |
|---|---|---:|---:|---:|---:|---:|
| BLE | 0.95 | 1,257 / 1,260 | 1,316 / 1,318 | 1 → 0 of 129 | 156 / 97 | 77 / 501 |
| BLE | Calibrated | 940 / 941 | 1,041 / 1,042 | 0 → 0 of 129 | 194 / 93 | 39 / 501 |
| SAV | 0.95 | 338 / 338 | 355 / 355 | 0 → 0 of 78 | 87 / 70 | 6 / 339 |
| SAV | Calibrated | 843 / 846 | 853 / 854 | 1 → 0 of 78 | 108 / 98 | 50 / 339 |
| Original | 0.95 | 1,595 / 1,598 | 1,671 / 1,673 | 1 → 0 of 207 | 243 / 167 | 83 / 840 |
| Original | Calibrated | 1,783 / 1,787 | 1,894 / 1,896 | 1 → 0 of 207 | 302 / 191 | 89 / 840 |
| Additional BLE | 0.95 | 2,312 / 2,338 | 2,155 / 2,167 | 7 → 2 of 137 | 385 / 542 | 43 / 1,452 |
| Additional BLE | Calibrated | 1,678 / 1,689 | 1,595 / 1,600 | 3 → 1 of 137 | 346 / 429 | 25 / 1,452 |

## How the repeat result depends on date and step

| Date | Unseeded | Removed / persistent at 0.95 | Removed / persistent calibrated | Hit change at 0.95 | Hit change calibrated |
|---|---:|---:|---:|---:|---:|
| 2019-05-17 | 0 | 0 / 0 | 0 / 0 | −90 | −65 |
| 2019-10-28 | 1 | 0 / 0 | 0 / 0 | −65 | −20 |
| 2020-01-26 | 60 | 3 / 1 | 1 / 1 | +5 | −3 |
| 2020-07-06 | 76 | 2 / 1 | 1 / 0 | −7 | +5 |

Introductions were zero on every date. Two dates provided 136 of
137 unseeded marks. The first date had no rate. Dropping each repeat
date in turn left 1.30–1.64% false assignments with corrected history
at 0.95 and 0–1.64% at the calibrated cutoff. Both still removed
more than they introduced after each omission. These small counts
cannot certify a 2% risk bound on new recordings.

The paths must agree through the first mistake because each correct
decision makes the same update. We checked this for all 2,292 blocks
at both gates. A perfect block stays perfect and an earlier error
cannot be undone. On repeat, corrections removed two baseline false
issues at step two, one at step three and two at step five. The
calibrated removals occurred at steps three and five. At step two the
hit changes were −109 and −87, compared with +16 and +43 at step five.
A refreshed history can alter both eligibility and confidence. The
paired counts alone do not identify which change mattered or establish
animal identity or a causal response.

## Where did the changes occur?

The [date audit](id-daypair.md) separates added and lost hits under
the evaluation exclusions. The [age check](id-daypath.md) found that
four of five removals at 0.95 and both removals at the calibrated cutoff
occurred while both histories still permitted assignments. A later
breakdown of hits showed that age eligibility mattered more for the
loss of correct assignments.

## Replay

Credit the University of New Hampshire, JASCO Applied Sciences,
the ADEON team and NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [SAON](../SOURCES.md#saon-adeon-onsets). First run the
[primary replay](id-daygate.md#replay) with the pinned #1584 directory.
The new script checks the hashes of the local own decisions and
calibration table. It reconstructs the original Weight fits without
recalibrating. Keep daytruth-blocks.csv outside the repository. In
the summary, step zero counts all marks and whole-block success.
Steps one to five count individual positions. Persistent false issues
can involve different chosen tracks.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -IB experiments/id_daytruth.py ../research-id-many/experiments ../inputs
python3 -IB experiments/id_daytruth_verify.py ../research-id-many/experiments ../inputs
python3 -IB experiments/id_daypair.py ../inputs
python3 -IB experiments/id_daypath.py ../inputs | cmp - experiments/id-daypath.csv
git diff --exit-code -- experiments/id-daytruth-summary.csv experiments/id-daypair.csv
```
