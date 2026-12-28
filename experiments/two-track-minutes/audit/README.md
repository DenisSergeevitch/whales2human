# T-3063 · From a minute to the original recordings

Follow-up to the [maintainer's request](https://github.com/DenisSergeevitch/whales2human/pull/3063#pullrequestreview-6510071758), 26 December 2026. No change to the [primary plan](../plan.md), its programs, or any of the [follow-up rules](../followup/README.md).

## Recount without downloading data

From the repository root, Python 3.12, standard library only.

```sh
a=experiments/two-track-minutes/audit
python3 -I "$a/recount.py" | diff -u "$a/counts.txt" -
```

[windows.csv](windows.csv) contains all 570 derived decisions, including abstentions and failures. This export is the unaltered follow-up output with LF line endings. After the [full replay](../followup/README.md), verify it with

```sh
tr -d '\r' < "$d/recheck/windows.csv" | diff -u "$a/windows.csv" -
```

- A, B are original UTC file stamps for AMAR384 and AMAR705. Minute is zero-based in A. Corrected UTC start is A minus 51 s plus 60 s per minute. Day is the corrected date. A and B track IDs are local to their files.
- Blank means unscored or unavailable. Some intersection flags are false when prerequisites were absent. Count successes using explicit True. Use cand for the 228 denominator, full for the 143 successes, early for 114, late for 94. The three early-link controls are swap, plus and minus. The original whole-window rotations are in [the primary replay](../README.md).
- group and early_group hold the selected (A1,B1,A2,B2). same requires late success with the same quartet. triple also requires delta and cone5. triple10 substitutes cone10. multi and multiEarly mark non-unique choices. priority and outlier280 index the [review cases](../followup/cases.csv).
- local_x, local_y and d_ms are the per-minute geometry inputs. The recount refits the two coefficients including each date omission from those columns. It does not need the stored predictions. The 259.4 m result is an effective spacing under a model.
- [Recount](recount.py) checks the identifiers, intersections, fit and file coverage. To audit the click grouping itself, replay the calibrated times and bearings from the [pinned input files](../plan.md#immutable-inputs-sha-256) or make a separate measurement from the audio.

## Original recordings

[noaa.sha256](noaa.sha256) covers the 83 recording pairs behind all 228 candidates, including all 85 unresolved minutes. It does not cover the other 107 pairs with no A candidate. Credit @GusevV1987 for the [published file keys and digests](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025). The candidate and full window keys in that list agree exactly with these rows. Its confirmed column records our original selection. The alternative detector's 153 decisions are only reported in aggregate.

The original files are four-channel, 16 kHz FLAC. To verify all 166 files against the manifest, allow about 5 GB. Use a fresh directory. The path uses the original stamp without the clock correction.

```sh
set -eu
a=experiments/two-track-minutes/audit
audio=$(mktemp -d)
root=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
while read -r hash file
do
    device=${file%%.*}
    id=${device#AMAR}
    curl -fsSL --retry 2 "$root/adeon_ble_amar$id.1-2-3-4.16/audio/$file" -o "$audio/$file"
done < "$a/noaa.sha256"
python3 -I "$a/recount.py" "$audio"
```

The last line should read `verified original files 166`. We fetched all 166 from the NOAA mirror and verified the digests against the published list. Checking file identity does not validate a track assignment. No waveforms, click tables or source rows are included.

[SADEON](../../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI, [2020 archive](https://doi.org/10.25921/0ysj-0c90). See the archive for terms. [Other inputs and credits](../README.md).
