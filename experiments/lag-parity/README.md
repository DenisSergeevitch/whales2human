# Replay T-3816

[Result](../../theories/current/lag-parity.md) · [Plan](plan.md) · [Pre-score note](note.md)

Follow the [input links, credits, checksums and terms](../free-path/README.md#inputs). Place the external Assayag et al. S19A table as s.csv and the #3074 catalogue as pairs.csv in directory D. No original records are distributed. Use Python 3, NumPy and SciPy. From the project root, with D set in the shell and assertions enabled, expect two empty diffs apart from possible last-place numeric differences.

```sh
export OPENBLAS_NUM_THREADS=1
E=experiments/lag-parity
python3 -IB "$E/score.py" "$D" | diff -u "$E/score.txt" -
python3 -IB "$E/check.py" "$D" | diff -u "$E/check.txt" -
```

[Scorer](score.py) · [Scores](score.txt) · [Second implementation](check.py) · [Check](check.txt).
Both passes use the same recordings. No manual scoring or biological replication.
