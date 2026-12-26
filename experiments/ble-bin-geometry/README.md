# Rebuild the BLE intervals and test their geometry

[T-3415](https://github.com/DenisSergeevitch/whales2human/pull/3415) · @eugeneasib with OpenAI Codex · 26 December 2026 · [Plan](plan.md) · [Program](check.py) · [Output](result.txt) · [Interpretation](../../theories/current/ble-bin-geometry.md)

## Replay

From the repository root with Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and PyArrow 25.0.1. Keep about 122 MB of derived click data outside the checkout. No audio or source branch program is executed.

```sh
set -eu
p=experiments/ble-bin-geometry
d=$(mktemp -d)
u=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for id in BLE2018-384 BLE2019-705
do
    curl -fsSL "$u/$id.parquet" -o "$d/$id.parquet"
done
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 scipy==1.16.3 pyarrow==25.0.1
"$d/env/bin/python" -I "$p/check.py" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

The [input digests](check.py#L15-L19) pin the two Parquet files to [T-3063](../two-track-minutes/plan.md#immutable-inputs-sha-256). The program reads [windows.csv](../two-track-minutes/audit/windows.csv) from the checkout unless a matching copy is supplied in the data folder. It stops on a hash mismatch. Expect identical output in the pinned environment. The last printed digits of a numerical solution can vary across systems.

## What is checked

- The input fixes file and track IDs. We repeat the peak search and one-to-one timing match for those tracks and compute directions of the matched clicks at B. We do not rerun original track selection or treat a non-echo label as proof of a direct path.
- We check that all 141 available minute medians, including both horizontal coordinates, reproduce the original table. Recomputing the relaxed fit after removing the known pair gives 121.589808 m of excess as in [T-3325](https://github.com/DenisSergeevitch/whales2human/pull/3325). After the initial run we made the planned finite-height check explicit also for unused clicks of the selected tracks. The results were unchanged on two repeat runs.
- With three intervals, take the cross product w of the two horizontal columns. Their contributions cancel in the weighted sum. Let z be the vertical column and y the vector of delay contrasts multiplied by 1500. The smallest possible worst absolute residual is max(0, |w·y| − H |w·z|) / sum(|w|), with H = 14 m or 0. The bound is attainable because the rank-two columns span the plane normal to w and the residual can take the signs of w. This separate calculation checks all 120 triples under all three models. Artificial directions test the sign convention.
- A separate local implementation paired clicks with an all-pairs Boolean matrix, reconstructed 696 intervals and solved the three-row signed problem at both height limits for all eight residual sign patterns, checking first for an exact fit inside the limits. It confirmed zero compatible triples and the minimum and maximum excess to 0.000001 m. These are arithmetic checks on the same recordings.

## Credit

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020, archive access and citation terms. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [presence worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, via the original day screen. Credit @lemonleks for the [click release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) and [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @alitsvin T-1600 and @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) for file alignment and calibration, and @eugeneasib [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) for the fixed panel and matching rules. No source clicks or coordinates distributed.
