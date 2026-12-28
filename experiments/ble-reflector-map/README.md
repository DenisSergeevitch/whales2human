# Can the mapped seafloor supply the lateral reflection in the one-source example?

[Plan](plan.md) · [Code](run.py) · [Output](result.txt) · [Interpretation](../../theories/current/ble-reflector-map.md)

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3307](https://github.com/DenisSergeevitch/whales2human/pull/3307) · #3301, #3296, #3303 and #3305

Use both gridded products, EN626 and AR040 Table 2 and the T-3249 fixed 17 with T-3063 matched A elevations.

From the repository root follow the [T-3238 replay at 6cc3a11](https://github.com/eugeneasib/whales2human/blob/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/README.md) in the same shell through the detector step. Keep its directory `$d`, ten pinned T-3063 inputs, original audio and derived caches. Reuse verified caches if available. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, PyArrow 25.0.1, SoundFile 0.14.0. Read pinned code before running. The following downloads pin the grouping helper and the [T-3249](https://github.com/DenisSergeevitch/whales2human/pull/3249) locators. Hashes checked in code. Add Pillow 13 and Poppler pdftotext. No need to fetch the waveform files or run the detector for this study. Only the original tables, their manifests and the helper are needed. The diagram-free relief.csv profile reports 30° sectors clockwise from north, 500 m annuli (first starts at 100 m), shallow, median and deep positive depths and upper sight angles. Compare the generated profile in the output folder with the committed one. m4 is GMRT and m2 is NOAA. If a service revises the tile, the hash check stops the run. Treat a new release as a separate replication.

```sh
p=experiments/ble-reflector-map
u=https://raw.githubusercontent.com/eugeneasib/whales2human
curl -fsSL "$u/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/regroup.py" -o "$d/regroup.py"
v=$u/6bb92777fba8e7a6a6312f189dd4f974dc4624a2/experiments/ble-stable-pairs
curl -fsSL "$v/shortlist.csv" -o "$d/shortlist.csv"
grids=$(mktemp -d)
out=$(mktemp -d)
curl -fsSL 'https://www.gmrt.org/services/GridServer?minlongitude=-78.41&maxlongitude=-78.29&minlatitude=29.19&maxlatitude=29.31&format=geotiff&resolution=max&layer=topo-mask' -o "$grids/m4"
curl -fsSL 'https://gis.ngdc.noaa.gov/arcgis/rest/services/multibeam_mosaic/ImageServer/exportImage?bbox=-78.41,29.19,-78.29,29.31&bboxSR=4326&size=144,144&imageSR=4326&format=tiff&pixelType=F32&interpolation=RSP_NearestNeighbor&f=image' -o "$grids/m2"
curl -fsSL 'https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf' -o "$grids/EN626.pdf"
curl -fsSL 'https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf' -o "$grids/AR040.pdf"
python3 -I "$p/run.py" "$d" "$grids" "$out" | diff -u "$p/result.txt" -
```

Expect no difference. Checked separations by two distance formulae, mirror hits by summed ray lengths and all primary output before and after adding sector summaries and the stated sensitivity checks.

[Survey, map and deployment sources](../../SOURCES.md#s3307m-ble-relief-and-deployment-records). GMRT synthesis v4.5.1, Ryan et al., CC BY 4.0, and NOAA NCEI. See the source ledger for transformations and credits.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020, archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [presence and metadata v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. Derived via [@lemonleks T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @alitsvin T-1600 and @abarsegov T-2968, [our T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) and [@GusevV1987's check](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025). Same Blake Escarpment panel throughout, possible repeated animals even across dates. No raw audio or source click lists distributed.
