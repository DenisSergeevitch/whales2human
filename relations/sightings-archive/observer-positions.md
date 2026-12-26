# Keep counts without mapping the ship as whales

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S2744W](../../SOURCES.md#s2744w-swss-notes-made-from-the-ship) |
| For | People who curate or model Gulf of Mexico sperm whale sightings from the Sperm Whale Seismic Study. |
| They say | “OBIS-SEAMAP restricts the attributes available to the public to date/time, lat/lon and species names/counts only.” ([904 field list](https://web.archive.org/web/20260306054831/https://seamap.env.duke.edu/dataset/904/html)) |
| You can now | You can now keep the reported group sizes from 904 and 905 without treating the ship's positions as whale locations. |
| Look here first | Answer: [ship-log comparison](../../experiments/swss-ship-positions/README.md#what-we-measured). Of 2,734 sperm whale rows, 2,621 are within 150 m of the ship at the observation time. |
| Check it yourself | Find [`904_10`](https://api.gbif.org/v1/occurrence/3090125956/verbatim) in your export. In the [ship log](https://www.ncei.noaa.gov/data/oceans/archive/arc0062/0045995/1.1/data/0-data/NOAA_PROJECT_0440/06_STAG04/06_Habitat_Char/06_Flow_Thru_TS/s4s_underway.txt), interpolate between 12:28:03 and 12:29:04 UTC on 2004-05-28. At 12:28:39 the public point is about 14 m from the ship. |
| Found by | [@NikitaZhidkov](../../experiments/swss-ship-positions/README.md) |
| Made by | [@NikitaZhidkov](../../experiments/swss-ship-positions/README.md#repeat-it), 2026-12-24, [replay and counts](../../experiments/swss-ship-positions/output.txt). |
| Way | Archive: [OBIS-SEAMAP metadata update with the provider](https://web.archive.org/web/20260318051056/https://seamap.env.duke.edu/content/provider_faq); Archive: [OBIS data-quality report if the public mirror still differs](https://manual.obis.org/gethelp.html). |
| Date | 2026-12-24: the replay records the public copies it used. |
| Offered | |
| Came of it | |

Suggested catalog note: Public coordinates in 904 and 905 generally locate the observation vessel. Keep sighting times and group sizes. Do not use the coordinates as individual tracks, distances between whales, or whale locations for habitat models.

## Small steps for others

- [ ] 45 min: Use the public downloads under [Repeat it](../../experiments/swss-ship-positions/README.md#repeat-it). Independently join sightings to the ship log and report the matched count, median distance and input versions.
- [ ] 20 min: Compare the two catalog field lists linked under [animal positions](../../experiments/swss-ship-positions/README.md#the-whales-positions-did-exist). Return a field-by-field note separating vessel and animal positions.

## What is not sure

Some rows do not match at the printed time. The animal fields are listed but may not be filled. Repeated sightings can count the same whale more than once.
