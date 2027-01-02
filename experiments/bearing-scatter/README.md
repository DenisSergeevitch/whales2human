# T-5034 · Reproduce the bearing comparison

[Result](../../theories/failed/bearing-scatter.md) · [Plan](plan.md) · [Versions](inputs.sha256)
· [Daily totals](daily.csv) · [#5034](https://github.com/DenisSergeevitch/whales2human/pull/5034)

From the repository root, Python 3.12.13 with NumPy 2.6.0 is enough
for the date bootstrap. Expect +0.08192° and +0.03381°, then RETIRE.

```sh
python3 -I experiments/bearing-scatter/replay.py
```

## Rebuild from click lists

University of New Hampshire and JASCO Applied Sciences (2020),
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI, [SADEON and access terms](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
We used [T-2986](../../tools/whale-minutes.md) by @lemonleks with
@abarsegov's methods, [release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
accessed 29 December 2026. Separate redistribution terms unclear.
Keep the click files and case list outside the checkout. No audio,
retracking or manual picks required. Add PyArrow 27.0.0 for scoring
and DuckDB 2.0.1 for the independent check.

```sh
E=experiments/bearing-scatter
D=$(mktemp -d)
url=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for r in SAV2018-509 BLE2019-705; do
  curl -fLsS "$url/$r.parquet" -o "$D/$r.parquet"
done
python3 -I "$E/score.py" "$D"
cmp "$E/daily.csv" "$D/daily.csv"
python3 -I "$E/check.py" "$D"
```

The scorer verifies all nine SHA-256 pins. The [original manifest](https://github.com/AlexandrYZ/whales2human/blob/1b2a144bf8cfc91a28e2630d38b2095bb861b207/experiments/bearing-scatter/inputs.sha256)
used days.csv before [a Virginia Canyons update](https://github.com/DenisSergeevitch/whales2human/commit/da8c1cd875).
After scoring we updated that pin for the merged table. Only nine
Virginia rows changed. The two runs produced byte-identical counts,
cases and daily sums. No change to the rule or sample.

Each cases.csv row gives site, screen, UTC start, order of B relative
to A, local B ID and sample t, local A ID and sample u, B deviation,
control sample and control deviation. Blank control means abstention.
Samples start at zero. Both deviation columns and their sums in daily.csv
are in twentieths of a degree. The daily denominator counts matches.
The independent check uses SQL windows and vector means, then scans
for controls and compares all rows including misses, allowing for order.
Expect `Verified 9198 cases including unmatched, 86 daily rows`.
This checks arithmetic on the same inputs. The two arrays supply
independent observations.

## Sequential exclusions and matched counts

| Stage | Savannah | Blake | Savannah ≥20 dB | Blake ≥20 dB |
| --- | ---: | ---: | ---: | ---: |
| Listed recordings | 543 | 1,784 | 543 | 1,784 |
| Excluded dates / midnight | 0 / 0 | 435 / 21 | 0 / 0 | 435 / 21 |
| Excluded day kind / fit / slow | 270 / 0 / 2 | 720 / 80 / 13 | 270 / 0 / 2 | 720 / 80 / 13 |
| Too few tracks | 209 | 328 | 244 | 454 |
| Retained files / local tracks | 62 / 167 | 187 / 595 | 27 / 79 | 61 / 165 |
| Assigned non-echo clicks | 51,391 | 214,394 | 25,580 | 64,834 |
| Triples | 51,057 | 213,204 | 25,422 | 64,504 |
| Excluded gaps / flanks | 19,566 / 18 | 86,247 / 107 | 9,171 / 8 | 22,797 / 3 |
| Possible controls | 23,748 | 83,829 | 11,912 | 30,228 |
| Excluded lag / separation | 6,093 / 810 | 33,717 / 3,123 | 3,404 / 461 | 9,109 / 638 |
| After, matched / unmatched | 378 / 27 | 2,874 / 216 | 217 / 18 | 809 / 40 |
| Before, matched / unmatched | 396 / 21 | 2,923 / 168 | 218 / 13 | 863 / 17 |

The loud columns rescreen the same files. A click can change category
when a quieter competing track is removed. Never add the two screens.
