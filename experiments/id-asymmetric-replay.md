# Replay on detector disagreement

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90)
and #1060, #1152, #1435, #1570. No audio distributed.
Use the [#1648 checkout](https://github.com/alitsvin/whales2human/blob/7506bb6f15ebdb99881c0d9826477fc2c54c9492/experiments/id-delayfusion.md#replay)
and its pinned siblings. Follow those instructions through fusion.npz
and the second receiver waveform step yielding receiver1648.npy.
Only training rows from the original #1648 transfer pairs and #1641
SAV enter the models. The extra rows are ignored. Download the
[hourly ZIP](https://ndownloader.figshare.com/files/30718901) to
../inputs/hourly.zip. Use Python 3.11, NumPy 2.3.5, SciPy 1.17.1,
SoundFile and curl. From this repository root run

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
src=../research-id-twoarrays/experiments
mono=../research-id-crossmono/experiments
lag=../research-id-lagtag/experiments
anchor=../research-id-oneanchor/experiments
gap=../research-id-longgap/experiments
python3 -IB experiments/id_asymmetric_verify.py "$src" ../inputs/hourly.zip
python3 -IB experiments/id_asymmetric_data.py "$src" ../inputs fetch
for option in '' --reverse; do
  python3 -IB experiments/id_asymmetric_data.py "$src" ../inputs 0 1 $option
done
python3 -IB experiments/id_asymmetric.py "$src" "$mono" "$lag" "$anchor" "$gap" ../inputs > ../inputs/forward.txt
python3 -IB experiments/id_asymmetric.py "$src" "$mono" "$lag" "$anchor" "$gap" ../inputs --reverse > ../inputs/reverse.txt
cmp ../inputs/forward.txt experiments/id-asymmetric-counts.txt
cmp ../inputs/reverse.txt experiments/id-asymmetric-reverse.txt
```

The selection verifier rebuilds [30 ordered pairs](id-asymmetric.csv)
with hourly flags, worksheet line numbers, nominal durations and
offsets. Fetch verifies SHA-256 for all 60 recordings. Extraction uses
the fixed #1600 extra geometry for each instrument. The numbers 0 1
request one batch. To reproduce a sharded run, replace with each of
0 3, 1 3, 2 3 for forward and 0 2, 1 2 for reverse. This changes
only the order of per-file extraction. Use every shard before scoring.

For each pair the 384 file starts the clock. Subtract the filename
difference minus 51 seconds from 705 times in both directions. Use
the original #1638 sparse candidates, #1641 first-receiver acoustic
logits and #1648 residual calibration with training-score cutoffs.
Reverse uses a different set of seeds under the same calibration.
Only the supplied anchor recorder's tracks enter each evaluation.
No output can be interpreted as a named animal. Labels may reflect
recording conditions and the directional grouping algorithm.

## Check support without audio

The [mark table](id-asymmetric-marks.csv) includes all 4,979 inferred
SW marks from both instruments across the full recordings. Seconds
are relative to each file start, before alignment. Track indices are
local to a file. One row with empty seconds and track fields represents
each of the 27 files with zero such marks. The table derives from the
UNH and JASCO recordings in the [manifest](id-asymmetric.csv) using
the #1600 extraction described above. No audio or identities are included.

Run this separate support check from the repository root with Python
3.11 and the standard library. The script aligns the two clocks from
the manifest, takes nine 20 s blocks per direction, counts each label
in [2,7) and requires at least five marks for a seed. In seeded blocks
it counts represented and outside marks in [12.02,16).

```sh
python3 -IB experiments/id_asymmetric_marks.py > recount.txt
cmp recount.txt experiments/id-asymmetric-recount.txt
```

[Expected output](id-asymmetric-recount.txt) uses first for AMAR384
and second for AMAR705. This checks support only. Waveform extraction
and the three classifiers still require the recordings. After the
full extraction above, regenerate the table with NumPy installed.

```sh
python3 -IB experiments/id_asymmetric_marks.py ../inputs > ../inputs/marks.csv
cmp ../inputs/marks.csv experiments/id-asymmetric-marks.csv
```
