# One BLE file pair overlapped the ship’s departure window

[T-3417](https://github.com/DenisSergeevitch/whales2human/pull/3417) · 26 December 2026 · @eugeneasib with OpenAI Codex · exploratory coverage audit

**Three adjacent minutes in one file pair qualified.** The [prediction](https://github.com/eugeneasib/whales2human/blob/18a5f63ec3e75ed4e16638e5c9bf47cd22fc67d1/experiments/ble-cruise-track/plan.md) required three distinct pairs on a date with at least 90° between two representative bearings. It failed in the available [T-3063 panel](https://github.com/DenisSergeevitch/whales2human/pull/3063). The [R/V Neil Armstrong track](../../SOURCES.md#s3417n-ar40-navigation-and-soundings) alone passed the analogous test using ten-minute blocks. No audio was used. Whether a ship signal reached both recorders remains open.

## What overlapped

We compared all selected starts against [AR40 navigation](https://doi.org/10.7284/908555) around the BLE bottom estimate in [AR040 Table 2](https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf#page=6). Following the [plan](plan.md), a minute needs at least 50 distinct seconds of valid navigation and a fix within one second of its midpoint. A candidate starts at or after the reported release minute and has a horizontal midpoint range of 0.5–5 km. Each pair contributes its first qualifying bearing per UTC date.

| Panel | Minutes | Covered | Unknown | Qualifying | Nearest covered midpoint |
|---|---:|---:|---:|---:|---:|
| T-3063 | 570 | 405 | 165 | 3 | 1,127.6 m |
| [T-3317](https://github.com/DenisSergeevitch/whales2human/pull/3317) subset with `d_ms` | 141 | 122 | 19 | 0 | 30,368.4 m |
| All clock minutes in the first 24 h from release | 1,440 | 602 | 838 | 29 | 16.3 m |

The three starts on 28 October 2019 were 15:45:27, 15:46:27 and 15:47:27 UTC. All belong to A `20191028T154618Z` and B `20191028T153956Z`. A single representative gives no between-pair angular comparison. Removing that date leaves zero qualifying pairs. The [dated counts](result.txt) show that 117 panel minutes on 29 and 31 October lack adequate navigation. Another 48 fall after the navigation record ended on 6 November. Counting these as distant would overstate the evidence. In the contrast subset the 19 unknowns are 14 on 31 October and five on 11 November.

The 29 qualifying ship-only minutes all fell on 28 October, with whole-minute starts 15:17–15:19, 15:25–15:29 and 15:36–15:56 UTC inclusive. They span five fixed ten-minute blocks with 169.56° maximum separation between first bearings. These blocks share one departure. They show what could have been sampled. No recording coverage is assumed. The comparison measures the loss of opportunities from timing and grouping, with no sampling model for other voyages.

## Controls and limits

The nearest fix in the release control interval was 33.37 m from the printed release point. The ship spent much of the preceding day close to the site. Counts below require just one fix inside each radius per clock minute. The depth column uses singlebeam readings within 500 m of the bottom estimate.

| Time from 14:58 UTC on 28 October | Minutes within 5 km | Within 1 km | Soundings | Median in m (range) |
|---|---:|---:|---:|---:|
| Previous 24 h | 1,242 | 904 | 721 | 870.08 (850.25–871.77) |
| First 24 h | 59 | 48 | 27 | 870.68 (870.20–871.19) |
| Remainder of available track | 0 | 0 | 0 | — |

The last observed fix within 5 km after release was at 15:56:49 UTC that day. A sounding records operations, and its position can share the ship's GNSS. Receiver depths and the locations of the two different receivers remain unresolved, as discussed in [T-3314](https://github.com/DenisSergeevitch/whales2human/pull/3314). An antenna position also leaves source offsets, propagation delays, clock drift and direct arrivals unmeasured.

None of the four single changes passed. Substituting the release point or shifting starts by −60 s or +60 s retained three eligible windows each. A 10 km outer radius gave six. [Full output](result.txt) reports coverage and exclusions. The column `other` counts covered but ineligible minutes, `groups` counts qualifying pairs or blocks, and `span_deg` defaults to zero with fewer than two representatives. All thresholds and denominators follow the preserved plan.

## Reproduce

From the repository root with Python 3.12, curl and a POSIX shell, use a fresh directory outside the checkout. The script verifies the [four SHA-256 values](plan.md#inputs), reading only the named GeoCSV members from the compressed archives. No manual transcription is needed.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-cruise-track
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/611086 -o "$d/AR40_nav.tar.gz"
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/609422 -o "$d/AR40_bath.tar.gz"
curl -fsSL https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf -o "$d/AR040.pdf"
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/audit/windows.csv -o "$d/windows.csv"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 pypdf==6.21.4
"$d/env/bin/python" -I "$p/check.py" "$d" > "$d/result.txt"
diff -u "$p/result.txt" "$d/result.txt"
```

Codex wrote and ran the [checker](check.py). It reconstructs every start from A, checks against `start_utc`, assigns fixes to minutes in both directions, verifies the radius decisions by haversine and checks synthetic passes and failures. An additional recount from stored UTC strings using a dictionary of POSIX seconds and great-circle distances reproduced both panel counts, nearest distances at the displayed precision and the sole qualifying pair. These are checks of the same inputs. No dates were set aside for confirmation.

## Sources and overlap

- [S3417N](../../SOURCES.md#s3417n-ar40-navigation-and-soundings) · Rolling Deck to Repository, Woods Hole Oceanographic Institution, [R/V Neil Armstrong AR40](https://doi.org/10.7284/908555), 2019. Jennifer Miksis-Olds, Joseph Warren and the ADEON team, award M16PC00003. Chris Olson processed [C-Nav 3050](https://doi.org/10.7284/136175) navigation in 2020 and Suzanne O’Hara processed [Knudsen 3260](https://doi.org/10.7284/136173) singlebeam data in 2020. Both archives carry Public Domain Mark 1.0. We use them for evaluation only.
- [S3314R](https://github.com/eugeneasib/whales2human/blob/2d8c3108c916e8cf113c7acaf8f4da8c835ac830/SOURCES.md#s3314r-adeon-lander-reports) · Joseph Warren, Jennifer Miksis-Olds, Carmen Lawrence and the ADEON team, AR040 cruise report. We used the drop minute and reference points only.
- The [570 windows](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/audit/windows.csv) reuse @eugeneasib's T-3063 selection. Credit for earlier timing and catalogue work goes to @alitsvin, @abarsegov ([T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968)) and @lemonleks ([T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)). Only the pair IDs, minute numbers, UTC starts and presence of `d_ms` were read for this comparison. The underlying [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) recordings are from UNH and JASCO, archived by NOAA NCEI. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) credits Bruce Martin and Jennifer Miksis-Olds for the [hourly worksheets](https://doi.org/10.6084/m9.figshare.16595684.v2) (CC BY 4.0). No new animal observation or forecast follows from this reuse.

[Next test](../../theories/current/ble-cruise-track.md) · Look for simultaneous earlier files before attempting any acoustic calibration.
