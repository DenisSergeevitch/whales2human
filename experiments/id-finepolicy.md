# Five common alignment policies avoid broad errors but differ by 198 hits

No tested policy produced a false broad offer. **Correct issues ranged from 440 to 638 across the same 1,753 slots.** The original 615 hits and all original decisions were reproduced exactly. These results concern a finite family of label-free tie-breaks. The individual choices in [the earlier counterexample](id-audioguardwitness.md) remain admissible.

| Policy, scale then offset | Changed center sets / 231 | Feb 3 hits | Feb 7 hits | Broad refusals | Unmixed hits / errors / refusals |
|---|---:|---:|---:|---:|---:|
| Original, high / high |0|600|15|1138|13 / 5 / 16|
| High / low |34|577|21|1155|13 / 7 / 14|
| Low / high |44|619|19|1115|13 / 5 / 16|
| Low / low |62|415|25|1313|13 / 5 / 16|
| Minimum gap residual |54|415|25|1313|13 / 5 / 16|

All unmixed errors are outsider issues. The 34 slots involve six queries on February 3. Broad results reuse 19 queries on February 3 and two on February 7. The smallest-scale, smallest-offset rule and minimum residual disagree on nine clips and 61 slot distances, but give identical thresholds and offers. The residual uses original S01 gaps without scale adjustment, summing across missing positions. Equal losses use the original high/high choice.

## The two vulnerable comparisons

Query 216 is labelled 5561. All five policies leave 5560 nearest and withhold the offer in both comparisons. The closest case misses the inclusive cutoff by 0.002410 samples against 172 / 185.

| Policy | Distance | Limit, 172 / 185 | Limit, 172 / 196 |
|---|---:|---:|---:|
| Original |1.255545|0.749596|0.729181|
| High / low |0.830275|0.751322|0.738644|
| Low / high |1.255545|0.822948|0.811999|
| Low / low or residual |0.830275|0.827865|0.811999|

Low / low and minimum residual both select row 136 for reference 172, as in the local five-change example from [fineminimal](id-fineminimal.md). They also select row 24 for historical clip 33 where that witness used row 23. Other historical choices differ too. The margin cannot be attributed to that clip alone.

## Verification

Start with the three [replay inputs](id-fineminimal.md#replay) and save [the tied center sets](https://github.com/alitsvin/whales2human/blob/b5058e110ffde82155a208275bdce4dc98db8bb9/experiments/id-markambiguity-sets.csv) in `../inputs/`. Supply the original [S01](../SOURCES.md#s01-dominica-dialogues) catalogue at `../inputs/S01/DominicaCodas.csv` and the 362 numbered mono WAV files from [S07](../SOURCES.md#s07-wham-clips) in `../inputs/S07/`. Use the same Python environment with SciPy 1.17.1.

[Plan](id-finepolicy-plan.md) · [Code](id_finepolicy.py) · [Grid choices](id-finepolicy-choices.csv) · [Slot decisions](id-finepolicy-slots.csv) · [Date totals](id-finepolicy-summary.csv). The full [#1399](id-pulse.md) named panel contains 231 clips. Rebuilding the grid yields 3,637 maximizing positions and the exact 312 distinct clip and center-set combinations in markambiguity b5058e110. The replay verifies each fractional lag from raw [S07](../SOURCES.md#s07-wham-clips), the original #2144 anchors, all historical memberships and original [audioguardfine](id-audioguardfine.md) thresholds, distances, winners and decisions. Original and high_high rows are separate implementation checks of one policy.

Each policy is applied throughout historical calibration and evaluation. Use the same strictly earlier dates, component exclusions, threshold medians and tie refusals. The supplied [S01](../SOURCES.md#s01-dominica-dialogues) timing and inherited paired support limit interpretation. These comparisons do not verify physical identity or estimate the chance of arbitrary joint changes.

Replay with local S01/S07, id-markambiguity-sets.csv, id-audioindependence-components.csv, id-audiolink-triples.csv and id-audioscreen-clips.csv in the input directory. @alitsvin with Codex, local exploratory analysis.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_finepolicy.py ../inputs
```
