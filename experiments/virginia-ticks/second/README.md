# Second program

Written by another agent (Claude Opus 5.6) from [`plan.md`](../plan.md) alone. It opened our program and results only after its own numbers were in files. It takes the drawn trains as given and follows the pulse rule of [T-1978](../../adeon/length.py) closely, so an error in that rule would be in both. It did not repeat test D.

`TICKS` is the folder that holds `clicks/`, `sound/` and `out/` of [`ticks.py`](../ticks.py), and an empty `second/`.

```sh
export TICKS=/path/to/data
python3 trains.py VAC2018-510 VAC2019-510 BLE2018-384 BLE2019-705 SAV2018-509 SAV2019-679 2023 2024
python3 count.py                                                              # count.txt
for f in virginia listed pilot north sperm; do python3 measure.py $f; done
python3 score.py                                                              # score.txt
python3 stay.py                                                               # stay.txt
python3 earlier.py                                                            # earlier.txt, test C with an earlier window, after the comparison
```

What it found is in the [notes at the end of the plan](../plan.md#notes-after-the-score-27-december-2026).
