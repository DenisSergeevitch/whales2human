# Nineteen training deployments have possible overlap. PmBoat event reuse is unknown

@eugeneasib with OpenAI Codex · [Committed plan](https://github.com/eugeneasib/whales2human/blob/5682e63365002510212253b53f3aa41d40477043/experiments/pmboat-overlap/plan.md) · [Program](check.py) · [Station results](result.txt)

**We cannot estimate the fraction of new PmBoat events.** [Dryad version 4](https://datadryad.org/api/v2/versions/298990/files) lists eleven ZIP archives and a readme. It identifies PmBoat.zip by size and SHA-256. The public listing gives no member or event index. No authorized copy or complete event manifest was available. [Dryad requires a login for downloads](https://blog.datadryad.org/2026/12/18/bots-force-dryad-to-require-log-in-to-download-open-data/). We used public metadata only for this collection.

The [training deployment table](https://doi.org/10.1371/journal.pone.0304744.s001) covers all classes. Below 20 kHz the mixed PmBoat label can include vessels and sperm whales. We cannot assign a particular fragment to any row or infer its source. **No groups are cleared for independent review.** Both the total number of qualifying groups and the event denominator are unknown.

## Where reuse is possible

We screened all 25 training rows, excluding seven case-study rows. A station name and a shared calendar day triggered a check of the reported locations. Nineteen rows had a candidate, unchanged by a one-day buffer. Six without a candidate are still unresolved. Different studies can give the same deployment different numbers or reuse one number across deployments.

| Reference | Training rows with candidates | What we can check |
|---|---:|---|
| Cohen, western Atlantic | 5 | Four exact calendar spans and one nested span. Two location discrepancies below. |
| Gulf calendar | 10 | Seven matching outer date pairs. Some deployments have internal gaps. |
| DCLDE files in T-2873 | 3 | Heezen Canyon, Nantucket Canyon and Jacksonville. |
| Onslow in T-3556 | 1 | One known recording during the earlier Onslow deployment. |

The numbers count rows in the training table once each. The [full map](result.txt) shows the union of matching days, including boundary-only matches. Padded columns count training days close to a reference date, so several isolated file dates can produce more candidate days. No clock shift was estimated without an event list.

**Coverage differs sharply by source.** Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3910#issuecomment-8122751415), we summed unpadded days in the published map, counting both calendar endpoints and keeping each training deployment separate. Across 15 rows with deployment calendars, references cover 3,335/3,382 days (98.6%). In the four rows supported by individual files (HZ1, NC1, ONB1 and JAX1), they cover 28/803 days (3.5%). Across all 25 rows the total is 3,363/5,180 deployment-days (64.9%). The split is post hoc. These proportions describe calendar coverage only.

The unchanged count with one day of padding is a weak check. Five unmatched rows (BR1, BM1, BM2, BM3 and HH1) have no corresponding station name in the references. ONB2 begins 266 days after the one Onslow date.

### Western Atlantic

| Training row | [Cohen Table 1](https://doi.org/10.1371/journal.pone.0264988.t001) | Calendar relation | Distance between published positions | Days inside the five-minute table |
|---|---|---|---:|---:|
| Norfolk Canyon NFC2 | NFC1 | Exact endpoints | 11.81 km | 424 |
| Norfolk Canyon NFC3 | NFC2 | Exact endpoints | 7 m | 338 |
| Hatteras HAT1 | HAT1 | Training span inside | 33.66 km | 62 |
| Blake Spur BS1 | BS1 | Exact endpoints | 7 m | 422 |
| Jacksonville JAX2 | JAX3 | Exact endpoints | 11 m | 308 |

These distances are spherical estimates from printed coordinates. The first Norfolk longitude and the Hatteras latitude disagree materially. Instrument and disk identifiers are needed to resolve these candidates. Blake Spur is distinct from Blake Escarpment. The last day of NFC3 and of BS1 also touches a neighbouring Cohen deployment. Each day enters the union once.

Within the calendar intersection from 1 May 2016 through 30 April 2019, [S2802W](../../SOURCES.md#s2802w-eleven-atlantic-recorders-of-scripps) has 447,552 station and time cells. Of 447,457 finite values, 422,458 are zeros. There are 95 missing cells and no infinities inside these windows. A finite label documents a table entry. It cannot establish recording effort for every second or a common click. [T-2808](../../theories/current/table-clocks.md) supports the UTC interpretation indirectly. We used nominal calendar dates.

### Gulf, workshop and Onslow

- In [the authors' Gulf effort calendar](https://github.com/MarineBioAcousticsRC/2010-2021_timeseries_analysis/blob/26a0571303a9dd200a26f085c4fc8efdf6efe0c5/gofmx_dates4.m), all ten candidate spans also fall within the published dates of [S397G](../../SOURCES.md#s397g-gulf-click-classes). Six single intervals match exactly. GC01 supplies the seventh outer match across eight pieces. It touches 84 of 89 dates, missing 21–25 September 2010. DT09 has an invalid end date and is excluded. The calendar is a proxy. We read no Gulf detections. [S2164F](../../SOURCES.md#s2164f-gulf-clicks-one-by-one) also reports repeated GC detections in 2013, outside the candidate GC windows.
- [T-2873](../peak-spacing/files.csv) includes 94 files in all roles. WAT-HZ, WAT-NC and JAX-D contribute 24, 18 and 12 candidate files on 12, 9 and 6 dates respectively. Their station coordinates agree to within a metre at printed precision. For 58 files the dated directory differs from the date in the filename. The latter agrees with the manifest. All 22 workshop metadata records have an empty instrument ID. No file is established as a PmBoat duplicate.
- In [DOCC10 training](https://challengedata.ens.fr/challenges/32), keep the PM class together as [one Sphyrna encounter](https://sabiod.lis-lab.fr/pub/pub/docc10/DOCC10_refpaper_FerrariGlotinetalIJCNN2020.pdf#page=2). Nine other classes may share DCLDE ancestry. Clip IDs supply no recording clocks.
- [The Onslow recording](../ipi-bandlimit/plan.md) rechecked in [#3892](https://github.com/DenisSergeevitch/whales2human/pull/3892) has 30 HARP sectors in eight separate intervals on 22 October 2011. NOAA's USWTR06-E deployment and ONB1 have matching calendar endpoints and positions about 4 m apart. Gaps separate the intervals.

## Reproduce

Use Python 3.12 and pdfplumber 0.11.9 from the repository root. Put the original T-3556 Onslow FLAC in `$TRACKS` and keep an external directory `$CACHE`. The [fetcher](fetch.py) downloads public tables and metadata only. Skip it for an offline replay.

```sh
p=experiments/pmboat-overlap
python -I -B "$p/fetch.py" "$CACHE"
python -I -B "$p/check.py" "$CACHE" "$TRACKS/USWTR06E_DL08_111022_205115.x.flac" > "$CACHE/out"
diff -u "$p/result.txt" "$CACHE/out"
```

The script checks unions against explicit day enumeration. We visually checked the training table and re-extracted its 25 date pairs using pypdf. Independent indexing with pandas reproduced every Cohen window total and the workshop candidate file counts. The NOAA digest uses local filenames in sorted order, each followed by a zero byte and its binary SHA-256.

**Sources and terms.** Solsona Berga and colleagues, [HARP North Atlantic](https://doi.org/10.5061/dryad.gf1vhhmw0), CC0, and [training table](https://doi.org/10.1371/journal.pone.0304744.s001), CC BY. Cohen and colleagues, [deployment table](https://doi.org/10.1371/journal.pone.0264988.t001), CC BY, and [detection table](https://zenodo.org/records/10017459), CC0. Marine Bioacoustics Research Collaborative and Frasier and colleagues for the Gulf calendar, Hildebrand for the [GRIIDC catalogue](https://doi.org/10.7266/n7-qbmn-tq98), Scripps and NOAA NCEI for [DCLDE](../../SOURCES.md#s2873d-dclde-2018-recordings) and [Onslow](https://doi.org/10.25921/14f0-7752), archive terms. Credit @AlexandrYZ for the workshop manifest and @rskvazh for the original HARP work. No event data, PDFs or audio redistributed.
