# T-3340 · 33 codas stand twice in the Mediterranean tables

## Repeat it

```sh
E=experiments/mediterranean-repeats
python3 -I $E/repeats.py find "$D/data_MedSpermWhales_RawCodas.csv"             # repeats.csv without its three last columns, seconds
python3 -I $E/repeats.py write "$D/data_MedSpermWhales_AnalysedCodas.csv" "$D/once.csv"
```

Ten programs with no command in a page. We took these from their first lines:

```sh
python3 -I experiments/dive-call-islands/count.py "$D/S28V.xlsx" "$D/S02.csv" "$D/S782M.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/endings.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/noise.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/types.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/why.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv" --real
python3 -I experiments/recheck-weber-timestamp-bounds/check.py "$D/S782M.csv"
python3 -I experiments/recheck-weber-timestamp-bounds/score.py "$D/S782M.csv"
python3 -I experiments/rhythm-universals/after.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv"
python3 -I experiments/rhythm-universals/by_length.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv"
python3 -I experiments/rhythm-universals/profile.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv"
python3 -I experiments/topic-words/mediterranean.py "$D/S782M.csv" --real
```
