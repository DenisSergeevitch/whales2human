# Environmental and social context for Galápagos sperm whale codas

[T-686](https://github.com/DenisSergeevitch/whales2human/pull/686) · [Sources, credits and terms](SOURCES.md) · [Study](../README.md) · [Original result](../../../theories/failed/galapagos-sst.md) · 21 December 2026

**Start with [daily.csv](daily.csv).** It has 96 columns on 103 recording dates from nine survey years, covering **10,598 codas**. Each date has one assigned clan in this subset. Join on ISO `date` to [daily coda lengths](../data/codas.csv). A date associates observations from the same region. It cannot identify a whale, a conversation, a listener or even a shared encounter.

The [original test](../PROMPT.md) found that adding a three-day surface temperature anomaly raised prediction error by 3.90% across seven held-out years. We compiled these extra fields **after** seeing that result. No new associations were scored. A new search on these dates would be exploratory.

## What overlaps

- [Coverage by year and clan](coverage.csv) gives the denominators for 25 groups. The 75 dates marked `primary=1` are the original analysis sample of 7,927 codas. The other 28 dates belong to smaller clan-year groups. The 75 dates with photo data are a different set, with only 58 in the primary sample.
- The [corrected photo-ID workbook](SOURCES.md#gal-photo) matches 75 dates (7,602 codas), including 43 with photographic ranges. Selected social units match 28 dates (2,765 codas). Three dates have two labels. Unit coverage spans 1987, 1989, 1995 and 1999. Repeated observations of the same unit can create apparent persistence.
- [Social comparisons](social_pairs.csv) align exactly to the 338 [original pairs](../data/pairs.csv). Both dates have photo records in 274 pairs. Of 97 pairs with labels on both dates, 73 share a label and 24 do not. For 241 pairs overlap is unknown. All 24 unshared comparisons come from the Regular clan in 1987, which also has 12 shared comparisons. These 36 comparisons use only nine labelled dates. The other three years add 10, 6 and 45 shared pairs respectively. A random split of pairs would reuse recording days.
- [Surface temperature](SOURCES.md#gal-oisst), [monthly ocean profiles](SOURCES.md#gal-godas), [weather](SOURCES.md#gal-era5), [bathymetry](SOURCES.md#gal-etopo), [Niño indices](SOURCES.md#gal-nino) and [lunar estimates](SOURCES.md#gal-moon) cover all 103 dates. One coastal stencil lacks a slope. On eight dates the 1,193 m regional model level is deeper than the local seabed estimate.
- [Satellite colour](SOURCES.md#gal-cci) covers the era of 38 dates. Of these, 18 meet the same-day chlorophyll threshold and 36 meet the preceding-week threshold. Only five dates have both a unit label and usable same-day chlorophyll. All five are from 1999 and carry label T. The ten matches with preceding-week chlorophyll also all carry T. These data cannot separate a unit effect from ocean colour across years.

### Why the 1999 example still matters

On 13 March 1999, 72 of 79 codas had three clicks. On 6 April, none of 59 did. Both dates carry label T in the [corrected supplement](SOURCES.md#gal-photo), as do all ten linked days that year. The workbook reports 25 photo-identifications on the first date and just two on the second. The paper describes a three-member threshold in Fig. 5. We retain the workbook entry, flag the date and its nine pairs, and leave the discrepancy unresolved. Neither the acoustic nor the photographic data tie a specific animal to a coda. The example was selected after scoring and motivated this linkage.

## Join safely

Treat empty fields as unknown. Do not replace missing observations with zero. Use `date_a` and `date_b` together for pair joins and keep the original direction. Keep all records sharing a date together in validation. Select comparison blocks before looking at outcomes. Consider survey year, clan, recurring units, recording effort, location and missing observation conditions together.

This example counts dates with overlapping data, using only the standard library. Run at the repository root.

```python
import csv
from pathlib import Path

study = Path("experiments/galapagos-ocean")
def read(path):
    with path.open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))

rows = read(study / "context/daily.csv")
by_day = {row["date"]: row for row in rows}
counts = read(study / "data/codas.csv")
assert len(rows) == len(by_day) == len(counts) == 103
assert all(by_day[c["date"]]["codas"] == c["n"] for c in counts)
both = [row for row in rows if row["unit_labels"] and row["chl_mgm3"]]
assert len(both) == 5 and {row["unit_labels"] for row in both} == {"T"}
```

## How to read the fields

We retained the [parent cohort and its exclusions](../README.md#data-and-coverage). All joins use the recorded calendar date as written. The archive lacks call time and a verified time-zone conversion. UTC weather days may straddle a local field day. Daily and monthly products can include measurements made after a call. Even lagged estimates use later reprocessing and the recording location, which may be unknown in advance. These are retrospective descriptors. Do not assume real-time availability.

For point-based extraction we use the coordinate-wise median of distinct recording positions on a date. This location may fall between sites. The gridded surface temperature windows use all occupied cells. The code queries broad ocean grids and rounded weather and bathymetry positions. Raw positions stay outside this repository.

### Observation and social context

- `date`, `clan`, `codas`, `primary` come from [S02](SOURCES.md#s02) and the frozen comparison design. Clan assignment draws on vocal repertoires and can leak information about the outcome. `positions` counts distinct recording positions. `radius_km` gives the farthest from the median, using 111.2 km per degree with longitude scaled by cosine of median latitude. Nine dates exceed 25 km. `cells` counts occupied quarter-degree SST cells.
- `clan_days_prior7` counts earlier retained dates for this clan in the preceding seven calendar days of the same year. `clan_gap_days` measures time since its most recent earlier date that year. No previous record leaves a blank gap. These measure sampling continuity. Missing dates do not document silence or absence.
- `photo_match` indicates an exact calendar date in the [photo study](SOURCES.md#gal-photo). The two daily sheets have unique dates and identical non-history fields. `photo_n` is the recorded count of photo-identifications across quality scores 1–5. It cannot establish group size, individual identities or minutes of acoustic effort. `photo_q13_n` and `photo_q13_frac` count scores 1–3 and divide by the total. `range_median_m` and `range_mean_m` describe distances to photographed animals in metres. `season_day0` is elapsed days since the field season began, as supplied.
- `ppi`, `api`, `cpi` respectively describe the fraction of that day’s photographed animals previously identified, whether any were previously identified (0/1), and the sum of previous identification days across those animals. The suffix `_history` uses the sheet including prior years. `_season` uses only the study year, populated here in 1985 and 1987. All depend on who was photographed on the focal day. They describe earlier research-vessel exposure among the observed animals.
- `unit_labels` is the sorted set from the workbook’s selected social-unit sheet with outer spaces removed. A vertical bar separates labels. `A|B` means A and B were both listed. `AB` is a distinct source label. `unit_n` counts labels. `unit_day_lt3_photos` flags a labelled day with fewer than three total photo-identifications. Multiple unit rows repeat a day’s photo totals. We check those totals and count the day once.
- `photo_days_prior7` counts preceding-week photo dates in the full workbook in the same year. `photo_gap_days` is days since its last earlier date that year. `unit_prior_days` counts distinct earlier dates that year sharing at least one focal label. `unit_gap_days` gives days since the most recent. We use even photo dates without eligible codas. Counts are blank without focal coverage, and gaps are blank without an earlier match.
- [Pair flags](social_pairs.csv) use 1 for yes and 0 for no. `both_photo` and `both_unit` indicate coverage. `shared_unit` is a nonempty label intersection and `either_lt3_photos` flags low counts on either date. Both flags are blank unless both dates have labels. Zero overlap only means the lists have no recorded label in common. [Coverage](coverage.csv) counts dates with each measure, including preceding-week availability, and counts pairs by these flags. A zero pair count can mean there were no eligible comparisons.

### Ocean, weather and light

- [OISST](SOURCES.md#gal-oisst) fields are °C. `anom_c` and `anom_prior3_c` reuse the same-day and preceding three-day anomalies relative to 1971–2000. `sst_c` is absolute surface temperature. `sst_prior3_c` and `sst_prior7_c` average days −3 to −1 and −7 to −1. `sst_delta7_c` subtracts day −7 from the focal day. At the same positions throughout the window, average each distinct cell’s 3×3 neighbourhood over at least three wet pixels, then weight cells equally. `sst_spread_c` averages neighbourhood maximum minus minimum. `sst_error_c` averages the product’s estimated analysis error standard deviation on the same footprint. It does not propagate uncertainty for an animal or a spatial mean.
- [GODAS](SOURCES.md#gal-godas) fields beginning `mon_` apply to the **whole calendar month**. For each variable use its native nearest latitude and longitude independently (about ⅓° by 1° here, first index on a tie). Currents use a staggered grid. At 5, 105, 303, 459, 747, 949 and 1,193 m, `mon_theta_*m_c` is potential temperature (K minus 273.15), `mon_salt_*m_gkg` is salinity (kg/kg × 1,000), and `mon_east_*m_ms` and `mon_north_*m_ms` are signed currents in m/s. `mon_mixed_m` and `mon_isothermal_m` give layer depths. `mon_ssh_m` is sea surface height relative to the geoid. These levels describe a regional model cell. Exclude levels deeper than `local_level_limit_m` for local interpretations. Even shallower estimates cannot tell us the dive location or temperature a whale experienced.
- [ETOPO1](SOURCES.md#gal-etopo) gives estimated seabed depth `bottom_m` (positive down). Round the median point to 0.05° and bilinearly sample nine nodes spaced 0.05° apart. `wet_nodes` counts negative elevations. `relief_m` is their range if at least three are wet. `slope_m_km` uses the magnitude of the two central differences over 0.1° (11.12 km north–south, cosine-adjusted east–west) only if all nine are wet. `local_level_limit_m` gives the deepest listed model level strictly shallower than the central depth. It is only a screening aid.
- [ERA5](SOURCES.md#gal-era5) uses UTC days and the nearest 0.25° cell, with elevation adjustment disabled. Daily means include 2 m `air_c` (°C), 2 m `rh_pct`, mean sea-level `pressure_hpa`, 10 m `wind_ms` and `cloud_pct`. `wind_max_ms` and `wind_from_deg` give maximum wind speed and dominant direction from north, clockwise. `rain_total_mm` is total precipitation and `solar_mjm2` is daily shortwave energy (MJ/m²). `wind_prior3_ms` averages and `rain_prior3_mm` sums days −3 to −1. `pressure_delta1_hpa` is today minus yesterday. Wind and rain can affect observation conditions. Underwater noise and waves are unmeasured.
- [Niño](SOURCES.md#gal-nino) fields `prev_nino12_c`, `prev_nino3_c`, `prev_nino4_c` and `prev_nino34_c` give preceding complete calendar month SST anomalies for Niño 1+2, 3, 4 and 3.4 in °C, relative to 1991–2020. These are broad climate indices shared across dates.
- [Lunar phase](SOURCES.md#gal-moon) is estimated at 12:00 UT. `moon_cycle` interpolates linearly between consecutive USNO primary phases assigned cycle fractions 0, ¼, ½ and ¾ starting at new moon. `moon_lit_frac` approximates (1 − cos(2π × cycle))/2. Tide height and actual light at depth remain unknown.

### Satellite colour

[OC-CCI v6.0](SOURCES.md#gal-cci) provides daily surface estimates on a roughly 4 km grid. We read the time coordinate because the record has gaps. For each date we keep the median of finite positive pixels in a 25 km disk around the median recording position using the same local distance approximation as above. The threshold is five pixels. The preceding week uses the median of daily medians at that same point, requiring two or more usable dates from days −7 to −1. These pragmatic thresholds were chosen for data preparation. No smoothing across cloud gaps or substitutions from other years.

- In [daily.csv](daily.csv), `chl_mgm3` and `chl_prior7_mgm3` give chlorophyll-a in mg/m³. `chl_pixels` counts valid pixels on the focal date and `chl_prior7_days` counts usable preceding days. `chl_status` is `pre_sensor` for the 65 earlier dates, `masked` for no valid pixels, `sparse` for 1–4 and `usable` for ≥5. Cloud, land and sensor coverage can all affect availability. Masked water does not imply zero chlorophyll.
- [optics.csv](optics.csv) contains the 38 satellite-era dates. The prefixes `kd_490`, `aph_443`, `adg_443` and `bbp_443` respectively indicate attenuation of downwelling light at 490 nm, phytoplankton absorption, dissolved and detrital absorption, and particulate backscattering at 443 nm. Apply the same suffixes as for chlorophyll, using `_per_m` and `_prior7_per_m` for coefficients in m⁻¹. Each variable has its own support counts. They share satellite observations. They are unsuitable as independent confirmations of each other or direct measurements of squid, prey capture or communication.

## Reproduce

From the repository root, offline release checks need only Python 3.11+ and the tracked files. Expect eight passing tests.

```sh
P=experiments/galapagos-ocean
python3 -I "$P/context/test_context.py"
```

For a complete rebuild, use Python 3.12 (tested on 3.12.16), curl and an external directory. The free weather API is intended for non-commercial research. Check the [service terms](SOURCES.md#gal-era5). The network step sends only gridded or rounded locations and requests public data. It requires no credentials. Allow space for roughly 135 MiB of context data plus the parent cache and environment.

```sh
P=experiments/galapagos-ocean
CACHE="$HOME/whales2human-inputs/GAL-SST"
ENV="$HOME/whales2human-inputs/gal-context-env"
python3 -m venv "$ENV"
PY="$ENV/bin/python"
"$PY" -m pip install numpy==2.3.5 openpyxl==3.1.5
"$PY" -I "$P/build.py" "$CACHE" --fetch --check
"$PY" -I "$P/context/build_context.py" "$CACHE" --fetch --check
"$PY" -I "$P/context/test_context.py"
```

[Acquisition](acquire.py) checks the parent files and the [context manifest](inputs.sha256). The cache preserves workbook and OPeNDAP bytes. It serializes JSON in sorted compact form without API generation times and retains 1984–2014 Niño rows with normalized whitespace. [Builder](build_context.py) verifies grid axes, photo sheet agreement and joins before writing rounded values (up to five decimals, spatial radius two). Output precision does not establish accuracy.

Omit `--fetch` to replay cached files without network access. Omit `--check` from the context command only to regenerate the four derived CSVs and [output hashes](outputs.sha256). A successful check prints those files’ hashes and the manifest hash. An unavailable source or changed checksum stops the rebuild. Review provider revisions before replacing a pinned file. The [parent computations](../README.md#reproduce-the-result-and-the-independent-checks) remain separate.
