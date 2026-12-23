# Ocean conditions and Galápagos sperm whale codas

**Completed on 21 December 2026.** [Read the result](../../theories/failed/galapagos-sst.md) · Adding three-day temperature anomalies raised held-out mean squared error by 3.90%. [Open the research prompt](PROMPT.md) or inspect the [three derived datasets](data/). [Initial plan](https://github.com/yes-i-like-pina-coladas/whales2human/commit/a034838a7877f6ef74103b90bbfbfebf196ae3fb) by @yes-i-like-pina-coladas with Codex, 21 December 2026.

Do recordings from the same vocal clan in the same year have a more similar mix of short and long click sequences when local sea temperature departs from normal by a similar amount? The test asks whether that extra information improves prediction on omitted years beyond distance, calendar timing and sampling. It does not test replies. No data here identify a listener or show what any whale heard.

![Year-by-year change in prediction error. Three of seven years improved.](results/gains.svg)

## Linked context for reuse

[T-686 data and methods](context/) · [#686](https://github.com/DenisSergeevitch/whales2human/pull/686) · [Daily CSV](context/daily.csv) · [Coverage by clan and year](context/coverage.csv) · [Social overlap for pairs](context/social_pairs.csv) · [Satellite optics](context/optics.csv)

After scoring, we aligned photo-identification records, selected social units and environmental estimates to the same 103 dates. Only 1987 has comparable within-clan pairs with both shared and unshared unit labels. The [1999 example](../../theories/failed/galapagos-sst.md#a-counterexample-from-1999) now includes the observation limits. These tables did not enter the original comparison. Use the separate [reproduction instructions](context/#reproduce) for this extension.

## Related work

[Hersh and colleagues](https://doi.org/10.1073/pnas.2201692119) compared clan repertoires and geographic distance. [Whitehead and Rendell](https://doi.org/10.1111/j.1365-2656.2004.00798.x) examined clan differences in habitat use and feeding under contrasting ocean conditions. [Cantor and colleagues](https://pubmed.ncbi.nlm.nih.gov/27853582/) documented turnover of Galápagos clans. Pooling decades could turn that turnover into an apparent temperature signal.

[Upstream #201](https://github.com/DenisSergeevitch/whales2human/pull/201) already counts short Galápagos codas. Its 5,008 of 10,959 rows at five clicks or fewer reproduce here before exclusions. [#623](https://github.com/DenisSergeevitch/whales2human/pull/623) and [#625](https://github.com/DenisSergeevitch/whales2human/pull/625) consider timing. Our narrower question adds lagged local anomalies to a geographic and temporal comparison within clan and year, with whole-year validation. A targeted search for coda length, repertoire, climate, ENSO, SST, temperature and Galápagos studies and upstream PRs found no exact match on 21 December 2026. This is a candidate gap, not a priority claim.

## Data and coverage

- [Daily coda histograms](data/codas.csv) from [S02](../../SOURCES.md#s02-pacific-codas). Each date has one assigned clan and one repertoire in this subset. The 103 dates have 103 distinct repertoire IDs. The column `n` counts codas. Columns `n2` through `n9` and `n10plus` count sequences by length. The corresponding `unique` columns count distinct vectors of positive inter-click intervals on that date. Seven rows repeat vectors. Exact repeats may be real. Keep them in the primary analysis. Clan abbreviations follow the [dictionary](https://osf.io/download/2jhd4/).
- [Daily ocean context](data/ocean.csv) from [NOAA](../../SOURCES.md#gal-oisst). Join one-to-one on ISO date. All temperature fields are anomalies in °C relative to 1971–2000. For each distinct occupied 0.25° cell, average its 3×3 neighbourhood over valid ocean cells, requiring at least three. Average these estimates equally across occupied cells, whose number is `cells`. Neighbourhoods can overlap. Boundaries go north or east. The local window spans roughly 83 km at the equator. `prior3_c` averages days −3 through −1 before rounding. Other fields represent individual day offsets evaluated at the same sites. Future offsets are sensitivity checks only. The site is a recording position. Depth, animal tracks, prey and conditions experienced by a specific whale are unknown.
- [Comparison design](data/pairs.csv). Join the two dates to the two daily tables separately. Both dates belong to the same year and clan. The columns `days` and `km` give elapsed days and great-circle distance between the coordinate-wise medians of distinct recording positions. `dlat` and `dlon` are absolute differences in degrees. Midpoint day of year is the average of both one-based days of year. No raw tracks or exact positions are distributed.

Of 24,237 Pacific rows, 10,959 are from the Galápagos. Exclude one conflicting year (1986-06-03 labelled 1987), 54 rows from 1978 before daily coverage, and 306 with no clan assignment. This leaves 10,598 linked codas over 103 dates. All 103 have at least 25 codas and valid ocean estimates. Requiring at least five dates per clan-year leaves **7,927 codas on 75 days in eight blocks across seven survey years**. The blocks contain 14, 9, 12, 7, 6, 10, 8 and 9 days in chronological order, with Plus-One before Regular in 1987. The 338 pairs reuse days. Only 1987 has two qualifying clans. Five clans qualify overall. Regular contributes four blocks. Recurring individuals, observation effort, hardware, recording position and behavioural context can confound associations. Clan assignment itself uses acoustic repertoires.

## Reproduce from the repository root

Use Python 3.11+ and curl. The tests use only the committed CSVs. The second command downloads the original OSF table and ten small annual NOAA subsets to an external directory, verifies [input hashes](inputs.sha256), rebuilds in a temporary directory and compares [outputs](outputs.sha256) byte for byte.

```sh
P=experiments/galapagos-ocean
python3 -I "$P/test_data.py"
python3 -I "$P/build.py" "$HOME/whales2human-inputs/GAL-SST" --fetch --check
```

Omit `--fetch` to use an existing cache. Omit `--check` to regenerate the tracked CSVs. A provider reformat can change a checksum. Investigate it before changing the pinned sources. The 1986 grid supplies preceding days in January 1987. The grid request includes dates without a clan label. Only assigned dates appear in the outputs.

## Reproduce the result and the independent checks

Run the following from the repository root with the external cache from the previous command. Python 3.12.16 and NumPy 2.3.5 were used here. NumPy is the only third-party dependency. Only the raw-data audit and the earlier rebuild need the external download. The analysis and plots read the tracked CSVs.

```sh
P=experiments/galapagos-ocean
python3 -m venv "$HOME/whales2human-inputs/gal-sst-env"
PY="$HOME/whales2human-inputs/gal-sst-env/bin/python"
"$PY" -m pip install numpy==2.3.5
"$PY" -I "$P/audit.py" "$HOME/whales2human-inputs/GAL-SST"
"$PY" -I "$P/analysis.py"
"$PY" -I "$P/test_analysis.py"
"$PY" -I "$P/verify.py"
"$PY" -I "$P/plot.py"
```

- [audit.py](audit.py) recounts lengths from nonzero inter-click intervals, reads NOAA dates directly from the grid axes and reconstructs pair distances from spherical chords. All 103 daily summaries and 338 pair records matched the source checks.
- [analysis.py](analysis.py) fits both frozen models, runs all 1,999 rotations and writes [scores](results/scores.csv), [pair predictions](results/predictions.csv), [diagnostics](results/diagnostics.json), [sensitivity summaries](results/comparisons.csv) and [refitted folds](results/sensitivity_folds.csv). The results use the [pre-scoring choices](METHOD.md). A positive gain means lower error after adding the temperature feature. Overall gain is based on the two equally weighted averages of annual losses.
- [test_data.py](test_data.py) and [test_analysis.py](test_analysis.py) check data integrity, weights, separation of test and training dates, the standardisation and penalty, shifts, decisions and sensitivity replay. Nine tests passed.
- [verify.py](verify.py) uses a separate raw-scale augmented least-squares solution with an explicit intercept, another formula for squared Hellinger distance and modular indexing for rotations. It verifies pair predictions, annual errors, slopes and shift ranks. The observed gain was −0.0003722261. The control gains ranged from −0.0002995508 to +0.0006261596. This is a calculation check on the same recordings.
- [plot.py](plot.py) writes the [year comparison](results/gains.svg) and [1999 example](results/example.svg) as standalone SVGs. They illustrate this fixed sample.

The full analysis has now used all seven years. The [report](../../theories/failed/galapagos-sst.md) distinguishes the failed prediction from further questions that would require independent encounters.

## Other options checked

- [S01](../../SOURCES.md#s01-dominica-dialogues) contains 3,840 dialogue annotations over 13 dates with tag-local roles. Its separate 8,719-row file has 101 distinct date strings. Neither table provides recording coordinates for this local join. The larger file is not a set of 8,719 exchanges.
- [S03](../../SOURCES.md#s03-galapagos-codas) has 687 annotations on 23 dates and no coordinate or clan columns. It cannot provide an equivalent validation sample. Do not assign arbitrary island coordinates.
- [Humpback calves](https://doi.org/10.5061/dryad.kh18932hb) (Ratsimbazafindranahaka et al. 2024) have observed activity and relative times. Their published analysis already classified concurrent behaviour. [Humpback caller data](https://doi.org/10.5061/dryad.w9ghx3fw2) (Zeh et al. 2024) concern another species too. Dryad metadata and inventories were accessible, downloads were blocked here. [New Zealand](https://doi.org/10.6084/m9.figshare.21836733.v2) (Barlow and Torres 2023) and [Monterey](https://doi.org/10.6084/m9.figshare.24977925.v1) (Ryan 2024) baleen whale projects already study environmental associations. Figshare downloads were blocked here. None of these were treated as row-verified inputs.
- A stronger communication test needs simultaneous identified callers, independently tracked recipients, movement before the cue, local prey measurements and independent encounters. The day-level archive cannot substitute for them.
