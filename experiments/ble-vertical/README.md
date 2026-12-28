# Two array orientations on the same recordings

[Plan](plan.md) · [Code](tilt.py) · [Counts and exceptions](result.txt) · [570 decisions](windows.csv)

University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020 ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), see NCEI for terms). Daily annotations via [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), Bruce Martin and Jennifer Miksis-Olds, [v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. [@lemonleks’s T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) supplies the screened tracks and array geometry. Credit @alitsvin [T-1600](https://github.com/DenisSergeevitch/whales2human/pull/1600) and @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) for clock and orientation work. [@GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025) supplied the original manifest and alternative grouping description. No raw audio or source click rows included.

Run [the T-3238 replay](https://github.com/eugeneasib/whales2human/blob/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/README.md) from its pinned revision through the detector step. Keep the same shell, versions, input directory `$d`, local audio and delay caches. Copy the pinned helper into that directory as shown below. There is no need for a second extraction if the same verified cache is already present.

```sh
p=experiments/ble-vertical
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/regroup.py -o "$d/regroup.py"
python3 -I "$p/tilt.py" "$d" "$d/tilt.csv" > "$d/tilt.txt"
python3 -I "$p/tilt.py" "$d" "$d/literal.csv" --literal > "$d/literal.txt"
diff -u "$p/result.txt" "$d/tilt.txt"
diff -u "$p/windows.csv" "$d/tilt.csv"
diff -u "$d/tilt.txt" "$d/literal.txt"
diff -u "$d/tilt.csv" "$d/literal.csv"
```

Expect four empty diffs. Blank quartet fields mean no selection. Raw fields apply only to the original 228 candidates. A blank delay with a quartet means insufficient measurable bins. Old and new mean each setting applied across the whole interval. Published uses the date-specific setting. The two printed exceptions use the signed difference of lags in group order. Compare magnitudes when directions reorder.

**Coordinate convention, 26 December.** The plan gives the axes used by [lander.azel](https://github.com/DenisSergeevitch/whales2human/blob/a2aac97bdf342700b94b5f4587fc325d2dbad2a6/experiments/adeon/lander.py). During implementation we found that [tables.compass](https://github.com/DenisSergeevitch/whales2human/blob/a2aac97bdf342700b94b5f4587fc325d2dbad2a6/experiments/whale-minutes/tables.py) stores that bearing plus 90° wrapped. We subtract 90° before inversion and add it again after projection. The literal variant interprets the stored angles directly as azel. Both give identical decisions and delay columns. Actual intermediate azimuths differ. A first replay also exposed empty files and a difference below 10⁻⁹ ms from the order of median and unit conversion. We retained empty windows and use that tolerance only in the replay assertion. No score threshold changed.

[Orientation estimates](https://github.com/DenisSergeevitch/whales2human/blob/a2aac97bdf342700b94b5f4587fc325d2dbad2a6/experiments/whale-minutes/lean.txt) · [Independent assessment of the calibration](https://github.com/DenisSergeevitch/whales2human/pull/2986#pullrequestreview-6510816173) · [T-3063 evidence](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/audit/README.md). Keeping IDs fixed isolates the downstream angle screen. Re-forming groups from the same T-3034 detector outputs measures sensitivity to that step. We do not rerun the upstream T-2986 tracking and echo removal. Consecutive windows and microphones are correlated.
