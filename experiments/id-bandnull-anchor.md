# No unaffected BLE pair remains under the mast-height screen

[The #3162 inventory](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies.csv) left both studies open. Neither test manifest intersects the 18 other-animal recorder-days. Every pair includes BLE2018-384 during one of two periods flagged for mast height. The #3162 bearing screen alone removes none. This is a conservative exposure audit, without evidence that any particular assignment was wrong.

| Test manifest | Oct 28 regime | Nov 5 regime | Remaining if height-flagged pairs excluded |
|---|---:|---:|---:|
| [#2214](https://github.com/DenisSergeevitch/whales2human/pull/2214), including screen |16|4|0|
| [#1657](https://github.com/DenisSergeevitch/whales2human/pull/1657), detector disagreement |16|14|0|

The [#1600 extraction](https://github.com/alitsvin/whales2human/blob/9544140dbedf3a4aa47b080d0901be3af796cff0/experiments/id_twoarrays_extract.py) calibrates arm length or uses the extra-set lengths. The [listener](https://github.com/alitsvin/whales2human/blob/9544140dbedf3a4aa47b080d0901be3af796cff0/experiments/adeon_listener.py#L577-L638) treats the mast as vertical. A rigid rotation preserves 3D angular distances but can change azimuth grouping and the lowest elevation chosen among competing paths. The #3162 native-mast height differences for 384 are 13.71° and 22.54°, compared with 1.08° for 705. The stored marks retain times and final track labels only. They cannot reconstruct suppressed paths or correct the underlying assignments. #1657's test support can be recounted from its marks, but this does not repair tracking or validate its separate SAV training data.

## One conditional check on #2214

The published transfer ledger reproduces 296/530 intervals and five shifted matches. Channel 2 mean disagreement at 10 ms reproduces 1840.59 µs for the envelope and 1863.53 µs for the absolute peak. At 5 ms the values are 972.05 and 945.21 µs. **All 247 tighter matches retain identical endpoints and measurements.** None is new. The change in absolute minus envelope loss is entirely a selection and weighting change.

| Regime | Common intervals | Lost | 10 ms contrast µs | Removal at original weights | Change of retained weights | 5 ms contrast µs |
|---|---:|---:|---:|---:|---:|---:|
| All six dates |247|49|+22.94|−26.23|−23.54|−26.84|
| Oct 28 through Nov 4, five dates |193|34|+12.28|−29.08|−39.65|−56.45|
| Nov 5, one date |54|15|+76.23|−11.98|+56.97|+121.22|

Each gate averages equally up the hierarchy of intervals, links, blocks, files and dates. Dropped intervals contribute their negative original weighted contrast. Each retained interval contributes its contrast times the difference in weights. The gate reversal appears even within the earlier mast regime. Date, movement, path and track selection remain confounded. This does not isolate a tilt effect, establish arrival accuracy or change the original failure to find a stable winner.

[Plan](id-bandnull-anchor-plan.md) · [Code](id_bandnull_anchor.py) · [Manifest exposure](id-bandnull-anchor-exposure.csv) · [Gate accounting](id-bandnull-anchor-gates.csv). Python 3, local Git objects 9544140db and 8a2cbab25, with [days.csv](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/days.csv) and [verticals.csv](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies/verticals.csv) together. Credit to @lemonleks, @rskvazh, UNH and JASCO via NOAA ADEON, Martin and Miksis-Olds for the hourly detections. No audio read.

```sh
python3 -IB experiments/id_bandnull_anchor.py /path/to/screens
git diff --exit-code -- experiments/id-bandnull-anchor-*.csv
```
