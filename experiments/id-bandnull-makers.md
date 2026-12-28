# #3170 supplies no event-level labels for these panels

The [#3170 inventory](https://github.com/sergey-nechaev/whales2human/tree/bdd05f6b3f0db94ad95577a054ffbdea6c92b348/experiments/coda-makers) overlaps [#2214](https://github.com/DenisSergeevitch/whales2human/pull/2214) on three AMAR384 files verified by SHA-256. No listed click is within the original ±1 ms search around a matched interval endpoint. No AMAR705 counterpart overlaps. The minimum differences on November 2, 2019 are 1317.1 and 2873.65 ms in the two transfer files, and 49.6 ms on November 5 in a clock-screen file.

For [#2225](https://github.com/DenisSergeevitch/whales2human/pull/2225), 12 of 68 earlier files and 12 of 68 later files share a recorder-day. For [#2227](https://github.com/DenisSergeevitch/whales2human/pull/2227), 16 of 107 queries and 18 of 100 distinct earlier candidates do. No actual excerpt shares a filename or contains a #3170 click by nominal UTC. The April 14, 2020 AMAR705 primary file at 09:59:56 overlaps the catalogue, but the measured candidate starts at 09:58:57 in a separate file.

These are deliberately broad checks including every listed split and event kind. The [#3170 species evidence](https://github.com/sergey-nechaev/whales2human/blob/bdd05f6b3f0db94ad95577a054ffbdea6c92b348/discoveries/coda-makers.md) itself uses within-click pulse spacing, related to the retrieval feature. Even an exact overlap would require independent caller evidence. No species or individual labels were transferred.

[Plan](id-bandnull-makers-plan.md) · [Code](id_bandnull_makers.py) · [Coverage](id-bandnull-makers.csv). Python 3, local Git objects 9544140db, 9fd607ff2 and 1ae506a00. Place sound.csv and sets.csv from the linked inventory together. Use the [#2222 scalar table](https://github.com/DenisSergeevitch/whales2human/blob/6199c3ac02a1cb99457d34ab0731019e24602125/experiments/adeon-wideband-ipi-days.csv) with the [local deployment mapping](id-bandnull-lagrival-coverage.csv). Date, file and time columns count objects matching each condition. Credit to @sergey-nechaev, @rskvazh, UNH and JASCO via NOAA ADEON. No audio or external program was used.

```sh
python3 -IB experiments/id_bandnull_makers.py /path/to/coda-makers /path/to/inputs
git diff --exit-code -- experiments/id-bandnull-makers.csv
```
