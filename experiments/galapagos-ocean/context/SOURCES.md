# Sources for the Galápagos recording days

[T-686](https://github.com/DenisSergeevitch/whales2human/pull/686) · [Study methods](README.md) · [Project ledger](../../../SOURCES.md#t-686-context-sources)

Retrieved 21 December 2026. @yes-i-like-pina-coladas with Codex made the date matches, spatial and temporal summaries, flags and checks. The original researchers collected or released the underlying observations and estimates. None is responsible for this linkage or endorses its interpretation.

The [request code](acquire.py) specifies the URLs, bounds, date indices, variable names and API settings. [SHA-256 manifest](inputs.sha256) identifies the 170 files in the external context cache, in addition to the [11 parent inputs](../inputs.sha256). Only derived summaries are here. The project license covers original project work. Retain the source credits, license links and description of changes when reusing the tables. Consult the providers before redistributing any of their originals.

## S02

Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and the [Pacific field teams and coauthors](https://doi.org/10.1073/pnas.2201692119), 2022. [Pacific codas v2](https://osf.io/download/9hwmj/?version=2) and [dictionary](https://osf.io/download/2jhd4/). See [S02](../../../SOURCES.md#s02-pacific-codas) for version hash and unresolved separate dataset terms. We reuse the parent study’s [inclusion rules](../README.md#data-and-coverage), aggregate counts, clan assignments, days and recording locations for local extraction. Obtain the table directly from OSF. We share no raw timing vectors, coordinates or paths of individual animals.

## GAL-PHOTO

Hal Whitehead, Christine M. K. Clarke and Ana Eguiguren (2026), [Sperm whales habituate to research vessels engaged in photoidentification](https://doi.org/10.1371/journal.pone.0348681), PLOS ONE. Use the **[7 July correction](https://doi.org/10.1371/journal.pone.0353342)** and its [S1 spreadsheet](https://doi.org/10.1371/journal.pone.0353342.s001) (`social.xlsx`). The original supplement was uploaded incorrectly. Credit the Galápagos field and photo-matching teams acknowledged in the paper. Article and corrected supplement published under PLOS [Creative Commons Attribution](https://creativecommons.org/licenses/by/4.0/).

We matched aggregate records on calendar date, calculated quality fractions, prior survey coverage and gaps, and intersected selected unit labels in existing pairs. Both daily sheets cover 215 dates. The unit sheet has 58 rows, with repeated day-level photo counts when multiple labels occur. We never sum those repeated counts. The paper excludes mature males and calves from its photographic analysis. Its [Fig. 5](https://doi.org/10.1371/journal.pone.0348681.g005) describes a minimum of three identified members and explains the AB label. We retained the corrected workbook’s unit rows verbatim as labels after trimming spaces. The low-count flag is a check on the total recorded for a date, which cannot verify membership or reproduce that figure’s selection.

## GAL-OISST

NOAA NCEI, B. Huang and colleagues (2021), [Daily Optimum Interpolation Sea Surface Temperature v2.1](https://doi.org/10.1175/JCLI-D-20-0166.1), via [NOAA Physical Sciences Laboratory](https://psl.noaa.gov/data/gridded/data.noaa.oisst.v2.highres.html), Boulder, Colorado, USA. See [GAL-OISST](../../../SOURCES.md#gal-oisst) for credits and usage. In addition to the parent anomaly extracts we retrieved 20 SST and error subsets (`sst-*`, `err-*`) for the same grid, including a previous-year boundary. We calculated daily spatial means, ranges and historical windows. Product error describes the gridded analysis.

## GAL-GODAS

NOAA National Centers for Environmental Prediction, [Global Ocean Data Assimilation System](https://psl.noaa.gov/data/gridded/data.godas.html), [data catalogue](https://psl.noaa.gov/thredds/catalog/Datasets/godas/catalog.html). Monthly analyses distributed by NOAA PSL, Boulder, Colorado, USA. [Program background](https://www.cpc.ncep.noaa.gov/products/GODAS/). Each survey year contributes seven OPeNDAP subsets covering January through June. The [temperature](https://psl.noaa.gov/thredds/dodsC/Datasets/godas/pottmp.1985.nc.das) and [current](https://psl.noaa.gov/thredds/dodsC/Datasets/godas/ucur.1985.nc.das) grids differ. We sampled each on its native axes, converted units and selected seven levels. See also the [mixed](https://psl.noaa.gov/thredds/dodsC/Datasets/godas/dbss_obml.1985.nc.das) and [isothermal](https://psl.noaa.gov/thredds/dodsC/Datasets/godas/dbss_obil.1985.nc.das) definitions. Public federal product. PSL requests acknowledgement. No separate license identified on the subset files.

## GAL-ERA5

Contains modified Copernicus Climate Change Service information (2026). European Centre for Medium-Range Weather Forecasts, [ERA5 single levels](https://doi.org/10.24381/cds.adbb2d47), H. Hersbach and colleagues, [reanalysis methods](https://doi.org/10.1002/qj.3803) (2020). Weather data by [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api), [API license](https://open-meteo.com/en/license), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The European Commission and ECMWF bear no responsibility for use of these summaries.

We selected 23 batches of daily ERA5 values (`era-*`), converted wind through the API, aligned dates and added lags and changes. The public free endpoint is for non-commercial use subject to its [service terms](https://open-meteo.com/en/terms). Observe separate service and data terms when downloading.

## GAL-ETOPO

C. Amante and B. W. Eakins (2009), [ETOPO1 1 Arc-Minute Global Relief Model](https://doi.org/10.7289/V5C8276M), NOAA National Geophysical Data Center. We queried the ice-surface grid via the [Open Topo Data service](https://www.opentopodata.org/datasets/etopo1/). Public-domain NOAA relief data fetched in 11 bilinear batches (`etopo-*`). We sampled a coarse stencil for estimated depth, relief, slope and a screening threshold. The service’s rate limits apply. This historical model cannot support navigation.

## GAL-NINO

NOAA Climate Prediction Center, [monthly climate indices](https://www.cpc.ncep.noaa.gov/data/indices/index.shtml), [ERSSTv5 Niño series, 1991–2020 reference](https://www.cpc.ncep.noaa.gov/data/indices/ersst5.nino.mth.91-20.ascii). B. Huang and colleagues, [ERSSTv5](https://doi.org/10.1175/JCLI-D-16-0836.1) (2017). We took the four anomaly columns for the previous calendar month from a historical slice (`enso.txt`). Public NOAA series. No separate license identified on the text file.

## GAL-MOON

U.S. Naval Observatory, Astronomical Applications Department, [Phases of the Moon API](https://aa.usno.navy.mil/data/api), version 4.0.1 in the retrieved responses. Ten annual sets of UT primary phases (`moon-*`) include bracketing years. We interpolated lunar phase and estimated the illuminated fraction for each date. Public government ephemeris. No separate license identified on the API responses.

## GAL-CCI

Ocean Colour Climate Change Initiative dataset, Version 6.0, European Space Agency, available online at [ESA Ocean Colour CCI](https://climate.esa.int/en/projects/ocean-colour/). S. Sathyendranath, T. Jackson and [coauthors](https://catalogue.ceda.ac.uk/uuid/0875b4675f1e46ebadb526e0b95505c5/) (2023), [v6.0 4 km collection](https://doi.org/10.5285/5011d22aae5a4671b0cbc7d05c56c4f0), [methods](https://doi.org/10.3390/s19194285). We acknowledge Plymouth Marine Laboratory and the Ocean Colour CCI project, ESA CCI, Copernicus Climate Change Service, UK EOCIS and the NERC EO Data Analysis and AI Service (NEODAAS) for production, funding and resources. [Access instructions](https://climate.esa.int/en/projects/ocean-colour/data/) · [product and license metadata](https://www.oceancolour.org/thredds/dodsC/CCI_ALL-v6.0-DAILY.das). Free and open access under the provider’s CCI, EOCIS and C3S data policy. Retain attribution and dataset DOI under the [CCI terms](https://artefacts.ceda.ac.uk/licences/specific_licences/esacci_oc_terms_and_conditions.pdf). The providers welcome notice of publications.

The 41 files comprise the time axis and eight daily slices for each of five variables in `CCI_ALL-v6.0-DAILY`. We aligned dates by the actual time coordinate, masked invalid pixels, and calculated local medians and coverage counts for chlorophyll-a, diffuse attenuation, phytoplankton absorption, dissolved and detrital absorption and particle backscatter. No additional quality retrieval or cloud correction was applied. All five share remote-sensing limitations.
