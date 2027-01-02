# Three measurements of hunting pace around a coda

[T-4666 result](../../theories/current/pace-flanks.md) · [#4666](https://github.com/DenisSergeevitch/whales2human/pull/4666) · [Primary plan](plan.md) · [Later check of the shifted reference](control-plan.md) · @raphaelorlev with OpenAI Codex

[After review](history.md) · [Matching plan](history-plan.md) · [Independent count of feasible control times](history.md#reproduce). The full search can support 24 of 53 starts at most.

## Check the result offline

From the repository root with Python 3.11 or newer, standard library only.

```sh
python3 -I experiments/pace-flanks/recount.py
```

Expect [recount.txt](recount.txt). Of 69 starts on each side, 56 coincide and 53 have at least one shared direction. The outer change relative to moved times is +0.028587 [−0.012590, +0.069765]. The recount reads two small derived tables.

* [support.csv](support.csv) has one row per direction at the start of a bout. `row_line` counts the header of the [original list](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/rows.csv) as line 1. `direction` is the order accepted within that row. `edge` means the earlier window ran off the recording, `sparse` fewer than eight regular gaps, `jump` an absolute log change above 0.3. X and Y are the earlier and later log changes when usable.
* [outer.csv.gz](outer.csv.gz) gives paired bout counts and sums of within-bout means of X and Y. Shift zero is the actual timing. The remaining 999 are the moves in T-3198. Omitted encounter cells have zero cases. Of 26,973 shifted cells 13,991 were empty. Six of 27 encounters never contribute a pair. Every contributing encounter has controls. Each placement has cases.
* [controls.csv](controls.csv) lists every supported start, its two changes and the corresponding means and counts for each reference in [control.txt](control.txt). It is used for checking the supplementary comparison.

## Rebuild from the click tables

Tested with Python 3.13.15, DuckDB 2.0.1, NumPy 2.3.5 and SciPy 1.18.1. Use three directories outside the checkout. Set `STUDY` to the parent experiment folder, `TABLES` to your download directory and `WORK` to a fresh output location. Use a new empty `STUDY` if downloading as follows. The four files of T-3198 and the four Parquet files are checked against SHA-256 before scoring. No parent program runs.

```sh
set -eu
mkdir -p "$STUDY/scored" "$TABLES" "$WORK"
src=https://raw.githubusercontent.com/sergey-nechaev/whales2human/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer
for f in rows.csv inputs.csv scored/encounters.csv.gz scored/score-listeners.csv
do
  curl -fLsS "$src/$f" -o "$STUDY/$f"
done
releases=https://github.com/lemonleks/whales2human/releases/download
for site in BLE2018-384 BLE2018-508 BLE2019-705
do
  curl -fLsS "$releases/whale-minutes/$site.parquet" -o "$TABLES/$site.parquet"
done
curl -fLsS "$releases/coda-clicks-2/blake-codas-clicks.parquet" -o "$TABLES/blake-codas-clicks.parquet"
```

The local intermediate arrays are regenerated from these files. Use an output directory you control. The script reads the parent selection flags and times as published. It does not reselect codas from raw audio. See [T-3198's source definitions](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/plan.md#data) and [input manifest](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/inputs.csv). Sampling and data rights follow the [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) records.

```sh
E=experiments/pace-flanks
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$E/rebuild.py" "$TABLES" "$STUDY" "$WORK"
python3 -I "$E/estimate.py" "$WORK" --export "$WORK" > "$WORK/results.txt"
python3 -I "$E/control.py" "$WORK" --export "$WORK/controls.csv" > "$WORK/control.txt"
for f in results.txt control.txt support.csv controls.csv
do
  cmp "$WORK/$f" "$E/$f"
done
gzip -dc "$WORK/outer.csv.gz" > "$WORK/outer.csv"
gzip -dc "$E/outer.csv.gz" | cmp - "$WORK/outer.csv"
python3 -I "$E/test_windows.py"
```

Compare the uncompressed tables if gzip versions differ. Expect [results.txt](results.txt), [control.txt](control.txt) and nine passing tests. Redraw [the figure](windows.png) with `python3 -I experiments/pace-flanks/figure.py` using Matplotlib 3.11.2 and the saved tables alone.

## Independent checks

* The fresh implementation in [rebuild.py](rebuild.py) uses the four Parquet files. It matched all 402 actual direction rows for time key, order, bearing, elevation, pace and both changes to the published precision. It also checked the original later counts and sums for all 27 encounters at 1,000 placements before the [paired analysis](estimate.py). Both sets of original estimates, limits and shift ranks matched.
* A separate count on the rounded listener list found the same memberships. There were no ties printed at ±0.3000. Its raw A → C mean of +0.002074 is within 0.0001 of the full calculation. Its estimate of the original Y including controls differs by 0.0000012, within 0.00005.
* A separate implementation using the direction and pace functions from [the second scorer](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/scored/second.py) with new selection, shifting and grouping gave identical matched counts in all 27,000 cells and a maximum absolute error below 10⁻¹⁴ in the outer sums. [recount.py](recount.py) also reconstructs the primary interval and rank without the numerical libraries. All these checks reuse the same data.
