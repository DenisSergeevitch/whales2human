# Pacific recording days

Use [samples.csv](pacific/samples.csv) as the acoustic index. Join to the union of [galapagos.csv](pacific/galapagos.csv) and [pacific.csv](pacific/pacific.csv) on **both `region` and `date`**. Left join [optics.csv](pacific/optics.csv) on the same key. Two regions share a date. Appending the original Galápagos files would double-count the earlier release.

## Selection and support

[Hersh and colleagues, S02](SOURCES.md#pacific) report 24,237 codas. The [collector](collect.py) keeps a complete calendar date that agrees with the year field. It omits 36 year-only NZL_S rows and one GAL year conflict. The 24,200 retained records span 256 region-days in 23 regions from 1978 through 2017. Every retained key has a single `grpvar` and one value for `clan_name` including the missing marker. No clan, unit, position or date is inferred from acoustic similarity.

The `cohort` field distinguishes the original 103 GAL dates (10,598 codas), 28 February 1978 (`pre_sst`, 54 codas), 92 other Pacific dates by region with a clan (`assigned`, 12,866 codas), and dates without one (`unassigned`, 306 GAL codas on 18 dates and 376 other codas on 42 dates). The 1978 SST and ocean-profile values remain blank. Three of the four codas on 4 December 2009 in NZL_S lack coordinates. One positioned coda supplies all geographic support for that row. Restrict to `positioned_codas == codas` for complete support.

[Coverage](pacific/coverage.csv) groups by region, year and clan, retaining blanks as a missing-label category. `dates` and `codas` count records and codas. The remaining fields count days. `days_20` requires at least 20 codas. `screened_days` also requires an assigned clan, a complete previous three-day anomaly and at least five such dates in that region, year and clan. `sst_prior3` counts available prior anomalies. `regional_949m` counts regional potential-temperature values. `depth_supported_949m` additionally requires the estimated local bottom to be deeper than 949 m. `radius_gt25km` flags extended survey footprints. `photo_days` and `unit_days` apply only to GAL.

`primary` in GAL retains the exact 75 dates and 7,927 codas in the [original experiment](../README.md). `screened` reproduces that selection and applies the same size rules separately elsewhere. Two external groups pass.

- JPN_Ku, Kumano, 2007, RI has six days, 601 codas and 15 pairs.
- JPN_Og, Ogasawara, 2008, SH has five days, 377 codas and 10 pairs.

[Japan pairs](pacific/japan_pairs.csv) contain elapsed days and absolute differences of mean prior three-day anomalies in °C, computed before rounding. Both dates have the same supplied coordinates in each pair. The [survey supplement](SOURCES.md#pacific) documents spatial uncertainty. A repeated position cannot establish that animals occupied the same location. Region, year and clan vary together across these two groups. Their 25 observations reuse days, so they cannot be treated as independent trials or a replication of the seven-year forecast.

### Why the Japan comparison requires extrapolation

As [@weals-theater pointed out in review](https://github.com/DenisSergeevitch/whales2human/pull/686#issuecomment-7917358228), the two surveys pass the sample-size screen but differ from Galápagos in how distance and time vary together.

- All 25 [Japanese pairs](pacific/japan_pairs.csv) have zero reported separation and span 1–27 days.
- Of 338 [Galápagos pairs](../data/pairs.csv), only one has zero reported separation. Its dates are 31 days apart. It is also the only such pair among the 274 pairs recorded before 2007, the training set in the reviewer's comparison.

Distances are nonnegative, so any average of Galápagos pairs using nonnegative weights can reach zero separation only by giving all the weight to that 31-day pair. It cannot represent a shorter interval at zero separation. All 25 Japanese pairs therefore lie outside the convex hull of the Galápagos distances and time gaps. Treat predictions for Kumano and Ogasawara as extrapolations. The original seven-year GAL-SST result is unchanged.

Check the two tables offline from the repository root with `python3 -I experiments/galapagos-ocean/extensions/test_extensions.py Pacific.test_japan_extrapolation`.

## Acoustic and social fields

[Processing code](pacific.py) counts reported lengths from two through nine clicks and groups longer codas in `n10plus`. `distinct_vectors` counts unique ordered sequences of active inter-click intervals. Rounding or identical calls can create repeats. `classified_codas` and `reported_types` count rows and distinct source type labels excluding `#N/A`. The four medians in seconds summarize the per-coda sum, first, last and median of active intervals. These fields describe outcomes. Using them or repertoire-derived labels to predict the same vocal properties risks leakage.

The [original context dictionary](../context/README.md#how-to-read-the-fields) defines the common fields and units. The 103 original day rows and 38 original optical rows are copied from hash-checked releases, with extra keys or flags. Clan history counts prior retained dates in the same region, year and assigned clan. Unassigned records receive no clan history. The [corrected photo workbook](SOURCES.md#pacific) is matched solely by exact GAL calendar date. Counts and earlier days use all 215 workbook dates, with quality and history measures drawn from the two daily sheets. Selected labels from the unit sheet are combined once per date. A missing label cannot establish absence.

[Unit pairs](pacific/unit_pairs.csv) include all 173 same-year combinations of GAL dates with selected labels on both sides. `shared_unit` is set if label sets intersect. `same_clan` is blank when either label is unknown. `both_20` records sampling support. `either_lt3_photos` flags a sparse day. `original_pair` selects exactly the 97 labeled comparisons in [the earlier release](../context/social_pairs.csv). Only 1987 offers both overlap states in that fixed within-clan subset.

The extension adds eight unit dates, covering 153 codas. In 1989, 3 and 6 May contribute 37 and 25 codas and list only unit O. Three E-only dates give six disjoint pairs against those O dates. Both O dates lack a clan. The seven labeled dates in 1989 yield 15 shared and six disjoint pairs. A photograph on a date cannot identify the speaker or prove that labeled whales were together during a coda.

## Environmental alignment

The [source register](SOURCES.md#pacific) and [shared dictionary](../context/README.md#ocean-weather-and-light) specify products and field units. The S02 calendar date lacks a verified clock alignment. Daily estimates can straddle the local field day. Same-day products and monthly reanalyses can use future information. Even prior windows describe retrospectively selected recording sites.

- **Sea surface.** Across 255 region-days, calculate NOAA OISST means for each occupied quarter-degree cell and its eight neighbors. Require at least three wet pixels in every window, then weight occupied cells equally. Use the same positions across time. Windows crossing 1 January use both annual files. Daily anomaly, absolute SST, local range and analysis error are in °C. Prior means end on day −1, with no interpolation. The ±7 day requests validate coverage. Positive lags do not enter the output.
- **Depth and circulation.** For other gridded products use the coordinate-wise median of distinct positions. Extract GODAS monthly values at the nearest native cell on each grid, with temperature in °C, salinity in g/kg, east and north currents in m/s at 5, 105, 303, 459, 747, 949 and 1,193 m. Layer depths and sea surface height are in metres. Leave masked cells blank. At 949 m, 235 dates have regional temperatures but only 219 pass the ETOPO1 local-depth check. Require `local_level_limit_m` at least as large as the level of interest before using it as a local proxy.
- **Survey environment.** Reuse UTC ERA5 weather, the ETOPO1 3×3 stencil at 0.05° spacing, previous complete month Niño anomalies and interpolated lunar phase at noon UT. All 256 rows have weather. Two central terrain nodes lack a wet depth. The 1 m estimate at the 1978 survey location warns against reading regional products as actual dive conditions.
- **Ocean colour.** Of 143 rows in the sensor era, 64 support same-day chlorophyll and 122 support a preceding-week estimate. Within 25 km, take a median over at least five positive valid pixels per variable per day. Use the median of at least two such days from −7 to −1. `pre_sensor`, `masked`, `sparse` and `usable` separate causes of coverage. The optical table repeats this rule for diffuse attenuation, phytoplankton absorption, dissolved and detrital absorption and particle backscatter, all in inverse metres. Thirteen survey footprints extend beyond 25 km. Cloud selection and patchy survey effort matter. Surface colour is an indirect productivity measure and cannot establish deep prey abundance.

A day is a sampling unit. Several rows may concern the same animals. Block by survey or year where possible and keep every pair involving a held-out date out of training. Missing dates do not document silence.
