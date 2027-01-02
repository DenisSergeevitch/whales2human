# Replaying the advance warning test

T-4908 · [#4908](https://github.com/DenisSergeevitch/whales2human/pull/4908) · @raphaelorlev with OpenAI Codex · [First plan](https://github.com/raphaelorlev/whales2human/blob/2f00d9d8e9450b660e3dbbac00df70e1cd436b72/experiments/pulse-warning/plan.md) · [Exact roster](sections.csv) · [Decisions before Top](https://github.com/raphaelorlev/whales2human/blob/69c7c585fa2d88905b127c349b9316cb907c59fe/experiments/pulse-warning/warnings.csv) · [What was known at the time](before.md)

[Result and limitations](../../theories/current/pulse-warning.md)

## Without sound

Run from the repository root with NumPy. [score.py](score.py) checks [warning.lock](warning.lock), joins [warnings.csv](warnings.csv) to [outcomes.csv](outcomes.csv) by day, target and sample, then counts hits, refusals and sensitivity checks. Expect [results.txt](results.txt).

```sh
python3 -I experiments/pulse-warning/score.py
```

The plan and file list were public at `2f00d9d8e9`. We retrieved the published forecasts, coverage and lock from commit `69c7c585fa` and verified their bytes at **10:00:30 UTC on 29 December 2026**, before decoding any test Top waveform. The SHA-256 of the [public warnings file](https://github.com/raphaelorlev/whales2human/blob/69c7c585fa2d88905b127c349b9316cb907c59fe/experiments/pulse-warning/warnings.csv) is `17fc38a2d7a184b39880078271c859ea3363f0db7fb961e268aac4435083c4e3`. The outcome detector and scorer are in the same lock.

* [coverage.csv](coverage.csv) covers all 26 target stations across eight dates, including dates with no eligible histories. There are two rows per station, one with travel checks and one using time alone. A side-only witness on 3 December has no target row. `marks` counts side detections before the history screen.
* [warnings.csv](warnings.csv) has two rows per query, `positions` and `time`. All times are 16 kHz samples since the selected section began. `a1,a2,a3,anchor` are the four target marks. `x,y` are projected coordinates of the local fit. `nominated` counts matching histories before the physical checks. `beyond` counts vetoes. `ambiguous` counts stations retaining multiple histories. `station,w4,w3,rhythm` record the chosen witness, its last two earlier marks and its three-gap median. `fifth` is the first candidate, even when disqualified. The forecast, issue and reflected forecast are blank on refusal. The preceding witness interval supplies `previous`. `median` and `last` are local estimates.
* [outcomes.csv](outcomes.csv) contains a single outcome per query. `four` is the first compatible four-channel detection, including an early one if present. `top` is the corresponding Top-only peak when eligible and found. Absence of a matching peak has no biological interpretation.
* In [sides.csv](sides.csv) and [top.csv](top.csv), native pressure hashes are of 100 kHz little-endian float32 samples in each section. Converted hashes use 16 kHz float32 samples reduced by a factor of 512. The 1 Hz position triples use little-endian float64. Hash contiguous data bytes in C order without NumPy headers.

## From recordings

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) by Jörg Rychen and colleagues, ETH Zürich (2026), [dataset](https://doi.org/10.3929/ethz-b-000722140), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We derived the timing tables. The [archive guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md) describes the instruments. The [plan](plan.md) describes overlaps and credits. The detector follows the [T-4710 implementation](https://github.com/raphaelorlev/whales2human/blob/d1c2e9ead61bdd3ad6c70cd4efcf63c72f80fdd7/experiments/buoy-votes/README.md) after @Serouce in [#4664](https://github.com/DenisSergeevitch/whales2human/pull/4664) and @abarsegov's [array work](../adeon/lander.py). We also use the byte-range approach of @rskvazh's [T-2110](../s09-wideband-hear-plan.md).

Use the specified input versions. We tested Python 3.13.15, NumPy 2.3.5, SciPy 1.18.1, h5py 3.16.0, HDF5 2.0.0 and curl. Exact floating-point digests or the last digits of projections may vary across numerical backends. Use fresh external directories `READER` for [the four verified programs](fixed.py), `CACHE` for index pages, `DATA` for converted arrays and `OUT` for reproduced tables. No pressure data or tracks go in the checkout. Inspect the programs before use.

```sh
set -eu
E=experiments/pulse-warning
mkdir -p "$READER" "$CACHE" "$DATA" "$OUT"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
base=https://raw.githubusercontent.com/raphaelorlev/whales2human/d1c2e9ead61bdd3ad6c70cd4efcf63c72f80fdd7/experiments/buoy-votes
for f in detect.py predict.py ranges.py read_sections.py
do
    curl -fsSL "$base/$f" -o "$READER/$f"
done
src=https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi
curl -fsSL "$src/SHA256SUMS.txt" -o "$CACHE/ETH.txt"
python3 -I "$E/test_warning.py" "$READER"
python3 -I "$E/sections.py" sides "$READER" "$DATA" "$CACHE/ETH.txt" --cache "$CACHE"
python3 -I "$E/warn.py" "$READER" "$DATA" "$OUT"
python3 -I "$E/prefix.py" "$READER" "$DATA" "$OUT/warnings.csv" > "$OUT/prefix.txt"
for f in warnings.csv coverage.csv prefix.txt
do
    cmp "$E/$f" "$OUT/$f"
done
python3 -I "$E/sections.py" top "$READER" "$DATA" "$CACHE/ETH.txt" --cache "$CACHE"
python3 -I "$E/open_top.py" "$READER" "$DATA" "$OUT/outcomes.csv"
cmp "$E/outcomes.csv" "$OUT/outcomes.csv"
python3 -I "$E/score.py" "$OUT/outcomes.csv" > "$OUT/results.txt"
cmp "$E/results.txt" "$OUT/results.txt"
```

[sections.py](sections.py) checks the official manifest, names and declared full-file hashes. It reads selected blocks through HDF5 and verifies section digests. We did not download and hash the entire recordings. The sections occupy 3.33 GB of compressed blocks, plus request and indexing overhead. Allow roughly 1.5 GB on disk for the converted arrays and indexes. For existing originals replace `--cache "$CACHE"` by `--local "$HDF"` where `HDF` holds the eight HDF5 files. If interrupted, rerun the command. Converted channels are reused after validating the array hashes.

[warn.py](warn.py) uses only the three sides of each eligible buoy. [prefix.py](prefix.py) replays each decision with a shortened list of marks and truncated position tracks. On selected examples it rebuilds the detector from converted signals with future samples removed or changed. [prefix.txt](prefix.txt) lists the counts. It also checks truncation of the native 100 kHz input on synthetic waveforms. [open_top.py](open_top.py) gives the four-channel and Top-only readings. Only the fourth channel was withheld from prediction. The target detector uses all four.

## Checks beyond the primary counts

A second implementation on the same converted channels matched all 1,738 decisions across the two position policies. Every outcome time and all 10,428 hit flags agreed. It also checked availability using physically cropped side arrays at both partner selection and issue on the first warning of each contributing day. These checks cover implementation and timing on a shared archive. They cannot establish external replication.

The [delay calculation](delay-plan.md) was planned after the primary score. [delay.py](delay.py) uses exact date weights. For delay d in samples, a correctly placed warning remains timely up to and including `min(observed, proposed) − max(fourth target, fifth witness) − 800`. We also count the two timing inequalities directly on every sample from the original 10 ms assumption until no more hits are possible. Hold each comparison at its original issue time, reselecting the strongest after each date deletion. The first failure listed under insufficient lead would also have missed the timing tolerance. We assign one reason per warning, checking lead first.

```sh
python3 -I experiments/pulse-warning/delay.py
python3 -I experiments/pulse-warning/figure.py
```

Expect [delay.txt](delay.txt) using just the standard library for the first command. [figure.py](figure.py) also requires Matplotlib and writes [the delay plot](delay.png).
