# Both BLE recorders ran earlier, while the ship was inside 400 m

[T-3418](https://github.com/DenisSergeevitch/whales2human/pull/3418) · @eugeneasib with OpenAI Codex · 26 December 2026 · exploratory recording coverage audit

[Plan before calculation](https://github.com/eugeneasib/whales2human/blob/c8d0972cef064e319bf90a7de791f6879425802f/experiments/ble-ship-coverage/plan.md) · [Program](check.py) · [Output](result.txt) · [What could be checked next](../../theories/current/ble-ship-coverage.md)

**Only one file pair qualified even after searching the full four-channel inventory.** The prediction required three qualifying pairs with at least 90° between two representative bearings. The [NOAA archive](https://doi.org/10.25921/0ysj-0c90) adds an earlier pair missing from the [selected minutes](https://github.com/DenisSergeevitch/whales2human/pull/3063). All 208 navigation fixes during the extra overlap put the ship inside the 500 m exclusion radius around the estimated bottom point.

## What the headers add

On 28 October 2019, A (AMAR384) had 72 files and B (AMAR705) had 29 in the specified four-channel streams. All reported 16 kHz and 24 bits. File lengths were 298.992–538.996 s at A and 296.994–538.996 s at B. The search starts at the reported deployment minute and ends at 16:00 UTC. It assumes no file begun the previous day reaches the deployment. The intervals below use A stamps shifted by −51 s and unchanged B stamps. Precision here reflects sample counts. Actual clock offsets remain uncertain.

| UTC interval | A seconds | B seconds | Both | Neither | Both outside T-3063 |
|---|---:|---:|---:|---:|---:|
| 14:58:00–15:45:27 | 837.988 | 1168.990 | 207.996 | 1048.018 | 207.996 |
| 15:45:27–16:00:00 | 538.992 | 211.992 | 207.992 | 330.008 | 27.992 |
| All 62 minutes | 1376.980 | 1380.982 | 415.988 | 1378.026 | 235.988 |

Of three A and four B files intersecting the search, [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) lists all except B at 14:59:56. Each of the six matching durations agrees with the header to within one second. The missing row explains why a search confined to those tables could miss the earlier pair. The cause of the omission is unknown.

| Raw A / B stamps in UTC | Shared interval in UTC | Horizontal ship range | Fixes at 500–5000 m | Bearing spread there |
|---|---|---:|---:|---:|
| 15:06:18 / 14:59:56 | 15:05:27–15:08:54.996 | 76.8–393.0 m | 0/208 | — |
| 15:46:18 / 15:39:56 | 15:45:27–15:48:54.992 | 986.1–2110.6 m | 208/208 | 17.97° |

Both intervals had a valid fix in every occupied UTC second. We added the distance extrema after the first run to show why the earlier pair failed. All three selected minutes in these 62 minutes fit inside the later pair. Their starts at 15:45:27, 15:46:27 and 15:47:27 reproduce [T-3417](https://github.com/DenisSergeevitch/whales2human/pull/3417). The 27.992 s tail is too short to supply another whole minute outside that panel.

## Where the bearings went

We searched every whole second for a full minute and used only the first qualifying start per pair or single file. Navigation comes from [R/V Neil Armstrong, AR40](https://doi.org/10.7284/908555). Bearings run clockwise from north at the [BLE bottom estimate](https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf#page=6). Eligibility depends on distance at the midpoint. The full [rules](plan.md#test) include coverage and tie handling.

| Stream | Earliest qualifying start per file or pair | Midpoint range | Representative bearing |
|---|---|---:|---:|
| A | 15:25:27 | 545.9 m | 16.24° |
| A | 15:45:27 | 1127.6 m | 168.36° |
| B | 15:39:56 | 547.1 m | 126.03° |
| A and B | 15:45:27 | 1127.6 m | 168.36° |

A alone sampled two directions 152.12° apart. B's only qualifying file spanned 56.46° among individual fixes, beginning before the final A file. It contributes on both sides of the split. The available paired segment covers only the end of that sweep. No additional qualifying minute lies wholly outside the original panel. Removing this single departure leaves no evidence for the screen. Zero spread in the output for fewer than two representatives denotes no comparison.

The nearest fix in the release control was 33.37 m from the reported drop. Changing to that centre, changing A's adjustment to −52, −50 or 0 s, or shifting both clocks by ±60 s kept exactly the same single qualifying pair. Joint duration ranged from 313.988 to 417.988 s. The result applies only to these streams and this departure. We have no measured acoustic bearing or evidence that both instruments had reached bottom during the earlier overlap.

## Reproduce

Use a POSIX shell, Python 3.12 and curl with HTTP range support. Tested with Python 3.12.14, pypdf 6.21.4 and curl 8.23.0. Run from the project root. Keep the new data directory outside the checkout.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-ship-coverage
u=https://raw.githubusercontent.com/lemonleks/whales2human/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/experiments/whale-minutes/recordings
for id in BLE2018-384 BLE2019-705
do
    curl -fsSL "$u/$id.csv.gz" -o "$d/$id.csv.gz"
done
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/611086 -o "$d/AR40_nav.tar.gz"
curl -fsSL https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf -o "$d/AR040.pdf"
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/audit/windows.csv -o "$d/windows.csv"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install pypdf==6.21.4
"$d/env/bin/python" -I "$p/check.py" "$d" "$d" > "$d/result.txt"
diff -u "$p/result.txt" "$d/result.txt"
```

The two arguments are the NOAA and T-2986 cache, then the directory with navigation, report and windows. They may coincide. The program verifies the [source digests](plan.md#frozen-inputs), obtains two NOAA lists and requests only bytes 0–41 from each object. It requires HTTP 206 and exactly 42 bytes per header on download. It checks the combined SHA-256 of object name, null byte and header, concatenated in name order for A then B. A complete cache permits offline replay.

Codex wrote and ran the checker. It compared direct overlap with an endpoint sweep and tested touching intervals, a one-sample shortfall and bearings across north. A separate local recount used millisecond occupancy arrays, full UTC seconds of navigation and haversine distances. It confirmed the 415.988 s of overlap, first qualifying starts and the 17.97° spread. These are numerical checks on the same observations.

## Credit and overlap

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. Catalogue and FLAC metadata only, following [T-3313](https://github.com/DenisSergeevitch/whales2human/pull/3313). No waveform data acquired.
- [S3417N](https://github.com/eugeneasib/whales2human/blob/5a02bd88c47b101fc35260241f303e02adaf531e/SOURCES.md#s3417n-ar40-navigation-and-soundings) · Rolling Deck to Repository and Woods Hole Oceanographic Institution, AR40, 2019, Jennifer Miksis-Olds, Joseph Warren and the ADEON team. Chris Olson processed the [C-Nav 3050 navigation](https://doi.org/10.7284/136175) in 2020, Public Domain Mark 1.0. Used for evaluation. The program adapts T-3417's report and navigation reading.
- [S3314R](https://github.com/eugeneasib/whales2human/blob/2d8c3108c916e8cf113c7acaf8f4da8c835ac830/SOURCES.md#s3314r-adeon-lander-reports) · Joseph Warren, Jennifer Miksis-Olds, Carmen Lawrence and the ADEON team. We used the AR040 report for the reference centres and reported release minute.
- @lemonleks supplied the [T-2986 tables](https://github.com/lemonleks/whales2human/tree/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/experiments/whale-minutes/recordings). Credit @alitsvin T-1600 and @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) for file alignment and calibration and @eugeneasib for T-3063 and T-3417. The selected panel traces to [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), Bruce Martin and Jennifer Miksis-Olds, [hourly worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. No new biological encounter, caller assignment or recipient forecast.
