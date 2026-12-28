# The AR40 multibeam survey ended nearly seven days before release

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory instrument audit

[First commit with plan](https://github.com/eugeneasib/whales2human/blob/5b7de1eeb97cf6e369ece944c2228ee577f86d82/experiments/survey-repeats/plan.md) · [Code](check.py) · [Full counts and file limits](result.txt)

**All 3,939 multibeam survey records in the five EM710 files date to 21 October 2019.** The last was at 17:20:27.464 UTC, 596,252.536 seconds before the 28 October 14:58 UTC minute used by [T-3418](https://github.com/DenisSergeevitch/whales2human/pull/3418). The EK80 inventory contains 55 starts in the preceding hour and 54 in the next. There is no post-release EM710 record here to check an apparent new EK80 target against.

[T-3314](https://github.com/DenisSergeevitch/whales2human/pull/3314) left the bottom return uncertain. We asked whether repeat observations with both instruments on the same cruise might distinguish a persistent object from a new one. The necessary time coverage failed. We stopped before any examination of targets, line overlap, position or imaging resolution.

## Timing comparison

The counts are of file starts from the [EM710](https://www.rvdata.us/search/fileset/file-manifest/136186) and [EK80](https://www.rvdata.us/search/fileset/file-manifest/136461) manifests. The two windows are [13:58, 14:58) and [14:58, 15:58) assuming UTC each day. The sensitivity check removes [14:57, 14:59) while retaining both outer edges. The nearest times shown use the original split.

| October 2019 | EM710 before / after | EK80 before / after | EK80 without inner minutes | Nearest EK80 starts |
|---|---:|---:|---:|---|
| 27 | 0 / 0 | 50 / 50 | 49 / 49 | 14:57:29 and 14:58:40 |
| 28 | 0 / 0 | 55 / 54 | 54 / 53 | 14:57:41 and 14:58:47 |
| 29 | 0 / 0 | 105 / 105 | 103 / 103 | 14:57:47 and 14:58:21 |

Both inventories had zero auxiliary rows, duplicate names, repeated start times or repeated MD5 entries within instrument. We included the EM710 temporary file numbered 9999 with a two-digit year. The latest EM710 filename time was 21 October at 17:19:31. A file could run across the boundary and its first ping could precede its filename time. We therefore checked every XYZ 88 timestamp in each decompressed EM710 file, including the temporary file. All matched the raw range and angle header times in order. The EK80 evidence is limited to 27,231 filenames. Starts alone cannot demonstrate continuous bottom coverage, target visibility or even usable pings.

The same ship and cruise supply all three clock windows. These counts exhaust the two pinned inventories. There is no sampling interval to extrapolate to other cruises. Unarchived data and records with grossly wrong dates remain possible. This result places no constraint on the actual position of a lander or on an animal. A useful next check would establish whether the EK80 by itself repeated the same footprint with sufficient resolution and independent bottom references. A protocol for false returns on shifted lines should precede any target search.

## Replay

From the repository root with a POSIX shell, curl and Python 3.12, keep the downloads outside the checkout. The program pins each manifest by SHA-256 of sorted row arrays serialized as compact JSON and compares uncompressed file sizes and MD5s to those manifests. A replay update on 27 December 2026 adds [SHA-256 checksums for the five NOAA downloads](noaa.sha256), including the temporary file 9999. These digests cover the compressed bytes as served, before decompression. `check.py` requires exactly one digest per EM710 file and checks it before unpacking the file. Recompression can change this digest even if the survey itself stays the same.

```sh
set -eu
d=$(mktemp -d)
p=experiments/survey-repeats
u=https://data.ngdc.noaa.gov/platforms/ocean/ships/neil_armstrong/AR40/multibeam/data/version1/MB/em710
for stem in 0000_20191021_161630_Armstrong 0001_20191021_161931_Armstrong 0002_20191021_164930_Armstrong 0003_20191021_171931_Armstrong 9999_191021161917_tmp
do
    f=$stem.all.mb58.gz
    curl -fsSL --retry 3 "$u/$f" -o "$d/$f"
done
python3 -I "$p/check.py" "$d" --em710-only > "$d/em710"
sed -n '/^EM710 XYZ88 sequence/,$p' "$p/result.txt" > "$d/expected"
diff -u "$d/expected" "$d/em710"
```

This block checks the five compressed files, the 3,939 XYZ timestamps against their range-angle counterparts and the survey endpoints. It runs even if the R2R site is offline. To add the two R2R inventory checks, the file-size and MD5 comparison after decompression, and all EK80 counts, continue in the same shell. Both diffs should be empty.

```sh
for id in 136186 136461
do
    curl -fsSL --retry 3 "https://www.rvdata.us/search/fileset/file-manifest/$id" -o "$d/files$id.html"
done
python3 -I "$p/check.py" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

To check the five downloads separately on a system with GNU coreutils, run `pins=$(pwd)/$p/noaa.sha256` and then `(cd "$d" && sha256sum -c "$pins")` from the same shell. Expect five OK lines.

Codex implemented the comparison and checked synthetic edge times. Early download attempts failed or left incomplete streams. In the original 26 December run, all five complete files passed the manifest checks. A separate local implementation read EK80 names by regular expression and counted integer seconds from the boundary. It reproduced all 12 window counts. Searching independently for framed EM710 seabed image headers (Y) and reading only their dates and times recovered the same counts and endpoints for each file and 3,939 distinct times in total. The [NOAA inventory](https://service.rvdata.us/data/cruise/AR40/fileset/136186) likewise reports 3,939 records. These checks share the original survey.

## Sources

[SAR40SONAR](../../SOURCES.md#sar40sonar-ar40-ship-sonars) · Jennifer Miksis-Olds (2019), Kongsberg [EM710 multibeam](https://doi.org/10.7284/136186) and [EK80 splitbeam](https://doi.org/10.7284/136461) sonar data for [AR40](https://www.rvdata.us/search/cruise/AR40), Rolling Deck to Repository. Thanks to Joseph Warren and the ADEON team, Woods Hole Oceanographic Institution, R/V Neil Armstrong and NOAA NCEI. R2R raw releases 12 and 11 August 2020 respectively, accessed 26 December 2026. [Kongsberg EM output datagrams](https://www.kongsberg.com/contentassets/6d061f7b492a401da8cdfd0a30faa8f2/160692_em_datagram_formats.pdf#page=45), 850-160692/W, Table 24 for header conventions. Archive and publisher terms retained. No source files, positions or survey images redistributed.
