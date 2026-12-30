# Two Cabrera releases share one glider survey

T-4383 · [#4383](https://github.com/DenisSergeevitch/whales2human/pull/4383) · @ormeilu with Codex · 28 December 2026

**Keep [S1543C](../../SOURCES.md#s1543c-cabrera-glider) and
[S2847B](../../SOURCES.md#s2847b-glider-off-mallorca) together when splitting
recordings.** A split by exact filename would miss every match. Each of the
6,147 raw FLAC files in the first release has a unique counterpart by file
length and CRC32 in the second. The new names give times 1 to 46 seconds
earlier, all on the same calendar dates as their counterparts.

Greta Jankauskaite and colleagues collected and annotated the recordings
from one glider off Cabrera, 1 August to 2 September 2024. The glider
recorded 30 seconds every 7.5 minutes. Zenodo lists [20 June](https://doi.org/10.5281/zenodo.20702261)
and [30 November 2026](https://doi.org/10.5281/zenodo.24695393)
as [versions of one deposit](https://zenodo.org/api/records/24695393/versions),
both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The two raw ZIPs have different sizes and checksums. The directory
comparison checks whether the second could nevertheless supply any
independent recordings. It supports treating the whole survey as one group.

## Five references lose a flag

The old table points to the exact raw filenames for both ends of all
160 sperm whale selections. In the new table 158 beginnings and 157
ends resolve exactly, giving **155 of 160** rows with both. Each remaining
reference has one raw file with that timestamp. Its fingerprint matches
the old endpoint and its name retains a flag missing from the new table.

| Selection | Field | New table stem | Suffix before `.flac` in the new ZIP |
| --- | --- | --- | --- |
| 244 | Begin File | CESCAB_20240807_211742 | `_surface` |
| 336 | Begin File | CESCAB_20240809_091740 | `_surface_glider_noise` |
| 586 | End File | CESCAB_20240814_201732 | `_surface` |
| 1054 | End File | CESCAB_20240824_140219 | `_surface` |
| 1125 | End File | CESCAB_20240825_131717 | `_surface` |

Check the flags on the archive member before treating a file as clean.
Keep the table and audio from the same release. The timestamp difference
alone cannot tell which clock is accurate.

## What was checked

The [initial search](https://github.com/ormeilu/whales2human/commit/2a4121338137efa1486c4704c261d7c348dce7dd)
sought paired sound and movement. This **exploratory** version check arose
after seeing matching relative times and labels. The [added plan](https://github.com/ormeilu/whales2human/commit/40ec3716590cbde32689af612243a892439253b2)
predates the ZIP reads. Only the Cabrera overlap is reported here.

* Read both central directories of `1_CESCAB-raw-flac.zip`. Include flagged
  members. Use the uncompressed ZIP member size in bytes and CRC32 of
  each FLAC. No duplicate key within either release and zero shared basenames.
* In `2_CESCAB-annotation-table.txt`, retain every `Physeter macrocephalus`
  row. Join by Selection. All fields agree apart from filenames and calendar
  fields. On the 155 distinct beginning references, moving the new names
  forward one place cyclically in lexical order gave **0/155** exact matches.
* The earliest and latest referenced starts, 4 and 31 August, matched
  across releases on the first 1,024 FLAC bytes including the embedded
  STREAMINFO MD5. Only these two pairs of headers were sampled. Size and CRC32
  can collide. **Byte equality of all FLACs has not been established.**
* Codex implemented the replay and separately read the binary central
  directory entries without Python's ZIP reader, joining annotations by
  relative endpoints, duration, frequencies, species, signal type and
  annotator without Selection. Both counts and all five exceptions agreed.

The archive is one deployment. These are counts of its files and labels,
with no sampling claim about other surveys. The glider cannot supply the
individual movement records required by the [listener question](../../theories/current/listener-summary.md).
No animal outcome was scored. The [lag](../../theories/failed/id-cabrera.md),
[duration](../cabrera-click-selection-duration/README.md), [window](../../theories/current/window-edges.md)
and [detector](../../theories/failed/dive-call-search.md) results stand.
We did not audit past train/test splits or rescore their forecasts.

## Repeat from the repository root

Use Python 3.12 or later with network access. No packages, credentials or
manual file selection are needed.

```sh
python3 -I experiments/paired-release-check/check.py
```

[check.py](check.py) reads the two tables, both ZIP directory tails and
four 4,096-byte ranges at local headers in memory. [parts.tsv](parts.tsv)
pins record, part, zero-based offset, byte length and SHA-256. A server
that ignores a range or a changed checksum stops the replay. Expect
`6147 6147 0 6147`, shifts `1.0 46.0`, no date changes, the five rows above,
`155 / 160`, rotated `0 / 155` and two matching prefixes with matching
embedded checksums.
