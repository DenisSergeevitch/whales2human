# T-4679 · A second recorder at the time of a coda

[Result and limitations](../../theories/current/coda-two-recorders.md) · [Plan](plan.md) · [#4679](https://github.com/DenisSergeevitch/whales2human/pull/4679) · @raphaelorlev with OpenAI Codex

## Recount from the repository

Run `python3 -I experiments/coda-two-recorders/score.py` at the repository root with Python 3.11 or newer. It needs only the standard library and [links.csv](links.csv). Compare [results.txt](results.txt). The coda result is inconclusive on seven links where eight were required. The minute check gives 178 continuing directions of 545 against at most two at any control. Use `--groups PATH` to rebuild [groups.csv](groups.csv).

* A row is a direction at a coda or at a fixed point of a minute. Slot 0 marks a window without an eligible direction. `index` is the physical line in T-3198's rows.csv including its header, or the minute number on 384 beginning at zero. Times are in seconds. Angles are degrees local to each instrument. `echoes=1` retains echo marks. Angles and lag in the table are rounded for display only.
* `state` explains abstention. `few` means too few coincidences and `short` too few marks to try. `rival` is an alternative lag, `span` too short a match, `no_axis` no comparison sector, `several` multiple partners and `contested` the other direction had several partners. When no candidate passed, report the most advanced failure in order of decreasing progress (span, rival, few, short).
* `early` and `after` are the fixed tests. The six controls are +4.37 s and −4.37 s in the test window only, +15° and −15° in 384 bearing, then +5.37 s and −5.37 s in both fit and test with a new lag search. Suffixes `p` and `m` name the two signs. Blank means no test. `at384` denotes a triplet during an apparent 705 gap and `at384_n` counts marks regardless of interval. Repeats are removed in the four-second gap window before discarding the first 120 ms.
* The 522 minute windows are for calibration. The gap columns there are supplementary. In the first-eligible-row check keep every eligible direction at the first start in the file pair. Dates use UTC at the event, including the one case across midnight. The omission table covers every date and file pair with eligible directions.

## Rebuild from published detections

Use Python 3.13.15, NumPy 2.3.5, DuckDB 2.0.1. Set `TABLES`, `STUDY` and `OUT` to fresh directories outside the repository. The array team already estimated the times and directions. This code does not need the source waveforms or execute a downloaded program.

```sh
set -eu
mkdir -p "$TABLES" "$STUDY/scored" "$OUT"
src=https://raw.githubusercontent.com/sergey-nechaev/whales2human/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer
for f in rows.csv scored/score-listeners.csv
do
  curl -fLsS "$src/$f" -o "$STUDY/$f"
done
release=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for device in BLE2018-384 BLE2019-705
do
  curl -fLsS "$release/$device.parquet" -o "$TABLES/$device.parquet"
done
E=experiments/coda-two-recorders
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$E/replay.py" "$TABLES" "$STUDY" "$OUT/links.csv"
python3 -I "$E/score.py" "$OUT/links.csv" --groups "$OUT/groups.csv" > "$OUT/results.txt"
for f in links.csv groups.csv results.txt
do
  cmp "$OUT/$f" "$E/$f"
done
python3 -I "$E/test_link.py"
```

Expect all three files identical and eight tests passing. [replay.py](replay.py) verifies [eight hashes](inputs.sha256) and reproduces the coda eligibility and gap flags in [the published list](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/scored/score-listeners.csv). [link.py](link.py) fits and tests timing. To redraw [the two examples](gaps.png) add Matplotlib 3.11.2 and run `python3 -I experiments/coda-two-recorders/figure.py "$TABLES" "$STUDY"`.

A second implementation from the plan using the same tables independently reproduced the inventory. We compared order, direction, pace, link, delay, fit count, earlier and later match counts, primary decisions, the controls and gap flags across all 564 eligible directions without labelled echoes and 591 including them. All decisions matched, as did all 330 omission rows. An alternative reset at the 120 ms boundary changed neither of the two actual gap decisions. The comparison measures correspondence between lists on reused recordings. It gives no independent biological confirmation.
