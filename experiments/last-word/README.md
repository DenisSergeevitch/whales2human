# T-1607 · The last call of an exchange

[Result](../../theories/failed/last-word.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. `check.py` needs only the standard library. Input: the retagged table of [S19A](../../SOURCES.md#s19a-retagged-deployment), outside the checkout. SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, checked by `score.py`.

```sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A.csv"
python3 -I experiments/last-word/score.py "$D/S19A.csv" --planted
python3 -I experiments/last-word/score.py "$D/S19A.csv" --real
python3 -I experiments/last-word/check.py "$D/S19A.csv"
```

A call counts as credited to two wearers if it is the wearer's own on two tags of one date, every gap agrees within 2 ms and the difference of clocks is within 1 s of the median of such pairs. That gives 51 calls: 37 on 119a/b, 8 on 090a/b and 6 on 091a/b. `results/first/` holds the output from before a call was left out of its own reference.

Expect 94 exchanges on 14 dates and p 0.2432, 0.9722 and 0.9637 for opener, switch and slowness. Each takes a few seconds.
