# Wrong day, same pulse

This is an exploratory check on four-channel timing. We paired real
recordings made on different days. A pulse in the target can be genuine
even when it cannot be the witness's emission. All recordings were used
before. No caller labels, silent intervals or new encounters.

[Plan and decisions](plan.md) · [Source excerpts](views.csv) · [Pinned code and inputs](versions.sha256)

## Recount from the small tables

Run from the repository root with Python 3.10+ and NumPy. No downloads,
Git history or source audio are needed for this step. Keep assertions on
for every command.

```sh
python -I experiments/wrong-day/score.py
```

Expect 260/879 wrong-day hits vs 36 and 45 with the shifted searches.
The smooth delay check keeps 11/260 of those hits and 887/1,172
simultaneous gap hits. The constant delay check fails the retention
test. For the separate comparison with a replacement on the exact same
four marks expect `matched 1096 887 333 373 444 382 236`. Norway has
no wrong-day gaps under the main search. The dates printed above
each result give the deletion order. Output measures are percentages
and differences in percentage points. The intervals are descriptive.

### Locate the double hit without any packages

Filter [gaps.csv](gaps.csv) to `t=B048705`, `a=2446187`, `b=2461625`
and `keep=1`. The [split table](views.csv) supplies the UTC dates of
each witness. From the repository root the following prints both
witnesses, the delay decision, pulse decision and peak sample. The
last three values should be `1, 1, 2453907` in each tuple.

```sh
python -I -c "import csv; rows=csv.DictReader(open('experiments/wrong-day/gaps.csv',encoding='ascii')); print(*[(g['w'],int(g['drift']),int(g['q']),int(g['at_q'])+int(g['offset'])) for g in rows if (g['t'],g['a'],g['b'],g['keep'])==('B048705','2446187','2461625','1')])"
```

## Rebuild from the recordings

Tested with Python 3.12.10, NumPy 2.5.3, SciPy 1.18.1, Git and
libsndfile on a little-endian host. Set `SNDFILE_LIB` to the library
path if it is outside the loader's search path. No model, manual picks,
private index or network token. Use an empty directory **outside the
checkout**. The commands below call it `../wrong-cache`. Allow about
25 GB free for a fresh replay. Use a local filesystem.

The pinned [Blake](https://github.com/Serouce/whales2human/tree/595c455abd7e090590280ac80424a20b46466756/experiments/across-the-gap)
and [Norway](https://github.com/Serouce/whales2human/tree/3050db16298255f133a99ce334b471f1ad053875/experiments/third-buoy)
snapshots are needed even if the main branch later changes. If absent,
fetch the two parent PR histories into the local object store. This
does not check out either branch. For partial clones Git may also need
network access to read the 32 listed blobs.

```sh
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/4624/head refs/pull/4664/head
git cat-file -e '595c455abd7e090590280ac80424a20b46466756^{commit}'
git cat-file -e '3050db16298255f133a99ce334b471f1ad053875^{commit}'
python -I experiments/wrong-day/test.py ../wrong-cache
```

[prepare.py](prepare.py) checks the SHA-256 of each helper, input and
parent result against [versions.sha256](versions.sha256) before import.
[test.py](test.py) compares 600 constructed searches to the parent
and makes an unrelated rhythm pass both delay checks. Seeds are fixed.
The indexed and direct searches must agree, including 113 with candidates.

If starting without the parents' caches, run this step **once**. The
archive readers request only the ranges needed for the listed cuts,
check receipts and keep working files outside Git. The sources retain
their original terms.

```sh
python -I experiments/wrong-day/prepare.py ../wrong-cache fetch
```

Then run these commands. With existing caches skip the fetch step and
append three paths in order to each of the first three lines, after
`../wrong-cache`. They point to the directory of Blake `.clip` files,
the main Norway `.npy` files and the supplementary Norway `.npy` files.
Never mix the two Norway caches. Six dates occur in both.

```sh
python -I experiments/wrong-day/prepare.py ../wrong-cache
python -I experiments/wrong-day/run.py ../wrong-cache
python -I experiments/wrong-day/verify.py ../wrong-cache
python -I experiments/wrong-day/score.py ../wrong-cache
```

1. `prepare` checks the panel, filenames, origins and UTC spans.
   It checks decoded Blake slices and converted Norway arrays and
   stores the ordinary marks and trains. On restart it can reuse its
   own mark files. Start empty for a clean reconstruction.
2. [run.py](run.py) uses [match.py](match.py) to enumerate target
   brackets and search a three-dimensional index of witness intervals.
   The simultaneous check requires all 313 sets of stage and visible
   timing counts and all 1,492 retained gaps to agree with the two
   parents. The three small CSVs go into the work directory.
3. [verify.py](verify.py) rereads each slice, repeats the ordinary
   detector and checks cached marks. It builds the five-mark trains
   again, scans a time-sorted bank of witnesses and counts candidates
   by lookup on the target timeline. It checks predictions by rational
   arithmetic, waveform tests by direct interpolation and sums, and
   replacement trains by exhaustive search. Every output row must be
   accounted for. The last line should confirm that the trains, candidates,
   retained links, visible times, waveform hits and donors agree.
   This second implementation shares the slices, the detector and
   the parent's independent waveform check. One agent wrote both.
4. Compare the regenerated tables with the published files. This
   optional direct comparison ignores line endings and row order.

```sh
python -I -c "from pathlib import Path as P; files=['flow.csv','gaps.csv','twins.csv']; assert all(sorted((P('experiments/wrong-day')/f).read_text().splitlines())==sorted((P('../wrong-cache')/f).read_text().splitlines()) for f in files)"
```

We ran the original Blake decodes and used the previously verified
Norway conversions, checking their digests again. We exercised the
fetch command with populated caches. A fresh network transfer of the
two archives was not repeated. On a cold Norway fetch, the parent
reader also checks the archive listing, native samples, overlaps and
converted arrays. Stop on a version mismatch.

## How to read the files

* [views.csv](views.csv) gives the immutable split and source hashes.
  Join `window` and `device` without a separator to get `t` (target)
  or `w` (witness). `B` is Blake. `N01`–`N11` are the main Norway
  excerpts and `N12`–`N19` the supplementary ones. `prior` records
  the parent and related subset. `start` and `seconds` are in source
  seconds. `origin` is the first sample on that pair's 16 kHz grid.
  For a sample `k` use `start + (k − origin)/16000` seconds into the
  named file. `header_or_file` refers to the first 42 FLAC bytes or the
  archive's HDF5 file digest. The slice digest columns use the exact
  sample formats in the [plan](plan.md#data-known-before-scoring).
* [flow.csv](flow.csv) has 3,045 target × witness-date rows, including
  zero yields. Matching dates mean the original pairing only. `trains`
  counts five-mark opportunities per file direction. `trials` counts
  four-flank matches and `unique` counts those surviving both uniqueness
  checks. The latter splits into `duplicate`, `crowded`, `visible` and
  `gaps`. The six `time_` columns through `time_late` count visible marks
  within 64 samples. `time_drift` and `time_flat` count the subset of
  `time_q` passing the respective screen.
* [gaps.csv](gaps.csv) lists all 2,476 gap links before collapsing.
  Use `keep=1` once per `(t,a,b)` in each arm. The `wP` through `wN`
  samples give the five witness times, `p,a,b,n` the four target times.
  See [the formulas](plan.md#matching-and-measurement). `drift` and
  `flat` are flags before checking the middle. `q` through `reverse`
  are hit flags. Add `offset` to `at_q` to get the selected peak, even
  on misses. `clear` means no ordinary mark in **any** direction in
  the union of q, halfway, linear and mirror searches. `below` means
  the entire q search stayed at or below the ordinary power gate.
  `power` is the steered ratio, `side` the lowest side correlation,
  `fourth` the held channel correlation and `clip` the saturation veto
  at that peak. Flags use unrounded values.
* [twins.csv](twins.csv) has 1,098 simultaneous gaps with at least one
  alternative witness on the same witness device from another date.
  Join `(t,a,b)` only to kept simultaneous gaps. Here `w` and `wP`
  through `wN` identify the nearest replacement. `donors` includes all
  candidates. `at_nearest` and `at_median` give search centers,
  `nearest` and `median` give hit flags, `off_` gives peak offsets.
  No row means no qualifying donor.

## Sources and credit

* [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
  University of New Hampshire and JASCO Applied Sciences (2020),
  Jennifer Miksis-Olds and the ADEON team, NOAA NCEI,
  [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90).
  [Access and citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
  Blake Escarpment, October–November 2019. Use only the two 16 kHz
  four-channel arrays. [#4624](https://github.com/DenisSergeevitch/whales2human/pull/4624)
  supplies the roster, detector, calibration and pulse test.
* [S09](../../SOURCES.md#s09-whalesonic). Jörg Rychen et al.,
  ETH Zürich (2026), [WhaleSonic](https://doi.org/10.3929/ethz-b-000722140),
  CC BY 4.0. Norway, December 2023–January 2024. Reorder and resample
  buoys A, B, C only using [#4664](https://github.com/DenisSergeevitch/whales2human/pull/4664).
  The [plan](plan.md) credits the original selection, prior uses,
  calibration and detector work. The present contribution adds the
  different-date pairings, delay checks, donor comparison and audit.
  Only derived measurements, source offsets and receipts are included.
