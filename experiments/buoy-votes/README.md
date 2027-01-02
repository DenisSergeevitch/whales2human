# Reproduce the two-witness test

T-4710 · [#4710](https://github.com/DenisSergeevitch/whales2human/pull/4710) · @raphaelorlev with OpenAI Codex · [Result](../../theories/failed/buoy-votes.md) · [First plan](https://github.com/raphaelorlev/whales2human/blob/32e42becce92a3ec4eff1ba0ab5704463c4ed1b0/experiments/buoy-votes/plan.md) · [Prediction commit](https://github.com/raphaelorlev/whales2human/tree/e23d291aa6efa9aad2b8616179282cac38bb5ddf/experiments/buoy-votes) · [Access and transmission notes](notes.md)

## Offline replay from this repository

Run from the repository root. [check_lock.py](check_lock.py) uses the Python standard library. [score.py](score.py) requires NumPy. Both check the [hashes of the prediction inputs](predictions.lock). They do not download anything.

```sh
E=experiments/buoy-votes
python3 -I "$E/check_lock.py"
python3 -I "$E/score.py"
python3 -I "$E/split.py"
```

Expect [the lock check](lock-check.txt) and [all comparisons](results.txt). The third command reproduces the [additional arithmetic](split.txt) using exact fractions from the standard library, following [the post-score plan](after.md). To rebuild [the figure](votes.png) from the same rows, run `python3 -I "$E/figure.py"` with NumPy and Matplotlib. We verified [the public prediction file](https://github.com/raphaelorlev/whales2human/blob/e23d291aa6efa9aad2b8616179282cac38bb5ddf/experiments/buoy-votes/predictions.csv) against our local file before decoding Top. The [predictions](predictions.csv), [counts by buoy](coverage.csv) and source array hashes were available at commit `e23d291aa6`. Only the side channels had been decoded for this study then. File times in all tables refer to UTC, pulse sample indices to the start of a selected section at 16 kHz.

* [sections.csv](sections.csv) is the roster. The two December 19 views share a date group because the first file crossed midnight. [emissions.csv](emissions.csv) counts named transmissions at file level and gives their starting seconds for intersecting sections.
* [predictions.csv](predictions.csv) has one row per target anchor. `u,v` describe in-plane delays at the fourth mark. `timing_links` is the number of temporal candidates before the distance veto. `tied_buoys` counts witness buoys left with multiple possibilities. Slots 1 and 2 are chosen in cyclic order from compatible histories. Blank fifth marks are refusals. `policy` records which time was used. `median,last,first,second,both,mirror` and `skip1,skip2` are sample indices of predictions. For the all-anchor fallback use the local median for every method if no pair is available. `alternative` is the competing-train policy with median fallback where the rival has no offer.
* [outcomes.csv](outcomes.csv) gives the first compatible four-channel detection in the time window. It can be too early to count. No compatible pulse means a miss for every policy. There is no identity label.
* [sides.csv](sides.csv) and [top.csv](top.csv) contain hashes, including for the 1 Hz Cartesian track triples used in screening. Native pressure hashes use the 100 kHz little-endian float32 samples in each selected channel. Array hashes refer to the 16 kHz, divided-by-512, float32 data bytes in C order. Positions use float64. No NumPy header enters a digest. No audio or position tracks are included.

## From ETH's recordings

Tested with Python 3.13.15, NumPy 2.3.5, SciPy 1.18.1, h5py 3.16.0 with HDF5 2.0.0 and curl. The archive is [WhaleSonic by Jörg Rychen and colleagues, ETH Zürich, 2026](https://doi.org/10.3929/ethz-b-000722140), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Data guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md). We computed timings and predictions from the recordings. The interval selection builds on @rskvazh's [T-2110](../s09-wideband-rows/README.md). Processing adapts the detection and timing principles of [T-4664](https://github.com/DenisSergeevitch/whales2human/pull/4664) and [the array method](../adeon/lander.py). For reuse and possible overlaps see [the plan](plan.md) and [S09](../../SOURCES.md#s09-whalesonic).

Use fresh paths outside the checkout. The 240 s sections begin exactly 300 s after the starts in T-2110. For one file this includes 9 s before midnight on 18 December. Define `DATA` for converted arrays, `CACHE` for HDF5 index pages and `OUT` for reproduced files. The 11 intervals use 10.67 GB of compressed audio blocks across 176 channels, plus transfer overhead. Allow at least 4 GB of working space for the converted arrays and index. With the original files already available, put their directory in `HDF` and replace `--cache "$CACHE"` by `--local "$HDF"` on the two `read_sections.py` calls and on `emissions.py`. The optional filter check always uses HTTP ranges. The conversion uses SciPy resample_poly with up 4, down 25. Use the pinned releases to compare byte hashes. A different numerical backend can change the last significant digits of direction fits.

```sh
set -eu
E=experiments/buoy-votes
mkdir -p "$DATA" "$CACHE" "$OUT"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
src=https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi
curl -fsSL "$src/SHA256SUMS.txt" -o "$CACHE/ETH.txt"
python3 -I "$E/test_synthetic.py"
python3 -I "$E/emissions.py" "$OUT/emissions.csv" --cache "$CACHE"
cmp "$E/emissions.csv" "$OUT/emissions.csv"
python3 -I "$E/read_sections.py" sides "$DATA" "$CACHE/ETH.txt" --cache "$CACHE"
python3 -I "$E/predict.py" "$DATA" "$OUT"
cmp "$E/coverage.csv" "$OUT/coverage.csv"
cmp "$E/predictions.csv" "$OUT/predictions.csv"
python3 -I "$E/read_sections.py" top "$DATA" "$CACHE/ETH.txt" --cache "$CACHE"
python3 -I "$E/outcomes.py" "$DATA" "$OUT/outcomes.csv"
cmp "$E/outcomes.csv" "$OUT/outcomes.csv"
python3 -I "$E/score.py" "$OUT" > "$OUT/results.txt"
cmp "$E/results.txt" "$OUT/results.txt"
```

[read_sections.py](read_sections.py) and [ranges.py](ranges.py) use libhdf5 and fetch only the relevant byte ranges. The official manifest hash is checked, as are its per-file entries. Whole recordings were not rehashed. Local arrays are reused after checking their contents, shape and dtype. Rerunning an interrupted command resumes at the channel level. The arrays can be removed after the check. [test_synthetic.py](test_synthetic.py) also covers the physical veto, alias handling, conflicts, refusals and detector conventions.

For a separate check of the decoder and resampling, run both commands below. They re-read the compressed second at offset 120 of each interval, verify Fletcher32, unshuffle the decompressed float bytes and sum the polyphase filter explicitly at 431 interior samples.

```sh
python3 -I "$E/check_filter.py" sides "$DATA" "$CACHE"
python3 -I "$E/check_filter.py" top "$DATA" "$CACHE"
```

Across 176 channels, all 75,856 float32 values checked this way were identical on the machine used for the analysis. This samples one second per channel. A separate implementation on the same converted arrays reproduced all 28,112 side and 24,780 four-channel mark times, all 3,871 target rows and all 31,029 scored hit indicators, including the rival where available. These checks address implementation errors. Both implementations share the waveforms, dates, physical assumptions and detection rules.
