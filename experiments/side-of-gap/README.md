# T-4687 · Earlier drift and the side of a gap

[Result](../../theories/failed/side-of-gap.md) · [Plan](plan.md) · [#4687](https://github.com/DenisSergeevitch/whales2human/pull/4687) · @raphaelorlev with OpenAI Codex

## Recount locally

From the root of the repository, with NumPy for the first check and NumPy and SciPy for the second.

```sh
E=experiments/side-of-gap
python3 -I "$E/score.py"
python3 -I "$E/score_calls.py"
```

Expect [the timing check](link-results.txt), a signed advantage of −0.025669, and [the coda check](calls-result.txt), 72 versus 39 flags with no gain for the predicted side beyond background. To redraw [the plot](sides.png), use `python3 -I experiments/side-of-gap/figure.py` with Matplotlib 3.11.2.

* [linked.csv](linked.csv) counts time matches by link, including all abstentions. `minute` starts at zero within the 384 file. `slot` is the original order of eligible directions in 705. `waveforms` marks the 35 pairs in T-4683. `later` and `earlier` are time rotations of +4.37 and −4.37 s. `plus` and `minus` are bearing controls on 384. `swapN` uses the other 384 partner linked to 705 slot N. `left` and `right` are the two signs of the perpendicular check.
* [call-flags.csv](call-flags.csv) gives original row line (header is 1), slot, encounter, held-file indicator, zero trend and all flag decisions. [moves.csv.gz](moves.csv.gz) gives the number of eligible directions and sums within each encounter and placement, full and excluding the held files. Placement 0 is the actual time. Empty cells are omitted. `D` and `normal` are signed sums along and across the earlier drift.

## Recovery from the original tables

Tested with Python 3.13.15, NumPy 2.3.5, DuckDB 2.0.1 and SciPy 1.18.1. Use new directories outside the checkout. Get the four Parquet tables under `TABLES` and the four coda files under `STUDY` by [these commands](https://github.com/raphaelorlev/whales2human/blob/b1b8ce60fd77a3ad3505925091124ac9fbbfe19f/experiments/pace-flanks/README.md#rebuild-from-the-click-tables). Keep the folders for `READER` and `OUT` separate. Review [the direction code](https://github.com/raphaelorlev/whales2human/blob/255472e3ea5a2411b1b1efec79215c314d8b3556/experiments/coda-two-recorders/link.py), [the two-recorder reader](https://github.com/raphaelorlev/whales2human/blob/255472e3ea5a2411b1b1efec79215c314d8b3556/experiments/coda-two-recorders/replay.py) and [the four-file reader](https://github.com/raphaelorlev/whales2human/blob/b1b8ce60fd77a3ad3505925091124ac9fbbfe19f/experiments/pace-flanks/rebuild.py) before running. [motion.py](motion.py) verifies the [six reader pins](project-files.lock) before loading the modules. They check their own inputs.

These SHA-256 values identify files from earlier project revisions. The lock keeps the original checksums and is checked before importing the readers. Separate input manifests cover the source data.

```sh
set -eu
mkdir -p "$READER" "$OUT"
src=https://raw.githubusercontent.com/raphaelorlev/whales2human
for f in inputs.sha256 link.py replay.py links.csv
do
  curl -fLsS "$src/255472e3ea5a2411b1b1efec79215c314d8b3556/experiments/coda-two-recorders/$f" -o "$READER/$f"
done
curl -fLsS "$src/b1b8ce60fd77a3ad3505925091124ac9fbbfe19f/experiments/pace-flanks/rebuild.py" -o "$READER/rebuild.py"
curl -fLsS "$src/3bcacc3479e4e21beee8538427e4ddcfea54d2d9/experiments/gap-sound/cases.csv" -o "$READER/cases.csv"
E=experiments/side-of-gap
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$E/linked.py" "$READER" "$TABLES" "$STUDY" "$OUT/linked.csv"
python3 -I "$E/calls.py" "$READER" "$TABLES" "$STUDY" "$OUT"
python3 -I "$E/score.py" "$OUT/linked.csv" > "$OUT/link-results.txt"
python3 -I "$E/score_calls.py" "$OUT" > "$OUT/calls-result.txt"
for f in linked.csv call-flags.csv link-results.txt calls-result.txt
do
  cmp "$OUT/$f" "$E/$f"
done
gzip -dc "$OUT/moves.csv.gz" > "$OUT/moves.csv"
gzip -dc "$E/moves.csv.gz" | cmp - "$OUT/moves.csv"
python3 -I "$E/test_drift.py"
```

Expect all files equal after decompression and seven passing tests. Clock information remains at each recorder. The public [T-3198 plan](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/plan.md#data) describes the selection including the place-and-hour screen in 2018. All releases refer to the same dates and sensors as in the earlier studies.

## Independent checks and a discrepancy

A separate implementation of the two-recorder comparison matched all 2,077 rows, including the four controls and alternative partners. The implementation here also checks every source link against T-4679. We checked all 402 original directions against the published rows. All 27,000 core totals agree with T-3198, including zeros.

The first independent coda implementation agreed on all 402 actual decisions and differed in four shifted core counts, shifts 292, 529, 670 and 748 in the 20181129 encounter. At the cut, it restarted repeat removal using the last retained mark. The rule measures 120 ms from the preceding **original** cone mark, even when that mark is dropped. Gap duration starts at the last retained mark. The two can differ. See the synthetic case in [test_drift.py](test_drift.py). The correction changed the independent signed sum from 2,777 to 2,781 over 404,809 shifted directions. The main code already used the continuous rule. The corrected independent implementation matched all fields for both the full and restricted counts at all 1,000 placements. No input rule was changed.
