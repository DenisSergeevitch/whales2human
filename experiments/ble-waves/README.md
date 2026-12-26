# Measuring tails on AMAR384

[Plan](plan.md) · [Scores and exclusions](result.txt) · [Acoustic summaries](minutes.csv) · [ERA5 point values and checksums](sea.csv)

## Recount from the published summaries

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. No network or audio needed.

```sh
p=experiments/ble-waves
python3 -I "$p/score.py" "$p" | diff -u "$p/result.txt" -
python3 -I "$p/score.py" "$p" --daily | diff -u "$p/daily.txt" -
```

## Rebuild both tables

Run [the T-3238 replay](https://github.com/eugeneasib/whales2human/blob/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/README.md) from its pinned revision through the detector step. Keep the same shell, versions, input directory `$d`, local audio and delay caches. Copy the pinned helper into that directory as shown below. There is no need for a second extraction if the same verified cache is already present. Also install numcodecs 0.18.0. [sea.py](sea.py) reads 72 one-hour chunks, extracts one grid cell and records the SHA-256 of each chunk. The table preserves the exact inputs if the public mirror changes. The row UTC is the corrected start, the weather index is hours since 1900-01-01 UTC.

```sh
p=experiments/ble-waves
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/regroup.py -o "$d/regroup.py"
python3 -I "$p/tails.py" "$d" "$d/minutes.csv"
python3 -I "$p/sea.py" "$d/windows.csv" > "$d/sea.csv"
python3 -I "$p/score.py" "$d" > "$d/wave-results.txt"
diff -u "$p/minutes.csv" "$d/minutes.csv"
diff -u "$p/sea.csv" "$d/sea.csv"
diff -u "$p/result.txt" "$d/wave-results.txt"
```

Expect empty diffs on these versions. The three workers in [tails.py](tails.py) process separate recording pairs. The original table uses seconds since the start of the file. Matched A times in the reconstructed groups are minute-relative. We add the minute offset before measuring. Blank ratios indicate insufficient usable marks. Edge, clip and low count sequential exclusions for incomplete windows, clipping and nonpositive core energy. Retain negative excess in the tail. Round ratios to ten decimal places before scoring. No weather enters extraction.

Training uses one median per date for each class and for wave height. [score.py](score.py) predicts held-out minute thresholds at the local three-hour mean. A post-score sensitivity run (--daily) substitutes the omitted date’s median height in every test minute. Accuracy is the within-date mean of correct classifications of both minute medians, then an equal-date mean. A raw pair is flagged if either link exceeds a threshold and both are measurable. These links need not be the same as the original tracks. No individual flags are ground truth.

## Sources

University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020 ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), see NCEI for terms). Daily annotations via [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), Bruce Martin and Jennifer Miksis-Olds, [v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. [@lemonleks’s T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) supplies the screened tracks and array geometry. Credit @alitsvin [T-1600](https://github.com/DenisSergeevitch/whales2human/pull/1600) and @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) for clock and orientation work. [@GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025) supplied the original manifest and alternative grouping description. No raw audio or source click rows included.

Adapted from [@Tenischev’s T-2891](https://github.com/DenisSergeevitch/whales2human/pull/2891). Its Gulf of Mexico decay fit differs from the short fixed-window tail ratio here. [SERA5G](../../SOURCES.md#sera5g-hourly-wind-and-waves-of-era5) · Hersbach, Bell, Berrisford et al. (2020), [ERA5](https://doi.org/10.1002/qj.3803), Copernicus Climate Change Service / ECMWF, CC BY 4.0 via [Google ARCO-ERA5](https://github.com/google-research/arco-era5), accessed 26 December 2026. Contains modified Copernicus Climate Change Service information 2026. The ERA5 reanalysis grid is a regional estimate, not a local measurement at each reflection point.
