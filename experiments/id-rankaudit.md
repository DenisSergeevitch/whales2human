# Independent replay finds four groups with scored ranks

[Plan](id-rankaudit-plan.md) · [Code](id_rankaudit.py) · [Group counts](id-rankaudit.csv)

Of 205 catalogue links outside sw090, 191 had unique endpoints and
156 supplied both masked medians. Four of 25 groups contributed any
forward tests. Both implementations gave the same group counts and
ordered rank and stability digest,
`54cb5789c6c3cfc9204e73d74273750edcf8a416398d201cb8f745c1c5f2b91d`.

| Date code | Scored | Disagreements | Both stable | Disagreements retained |
|---|---:|---:|---:|---:|
| sw078 | 0 | 0 | 0 | 0 |
| sw091 | 3 | 0 | 3 | 0 |
| sw119 | 18 | 5 | 7 | 1 |
| sw133 | 0 | 0 | 0 | 0 |

Only sw119 reaches ten scored series. The [transfer criterion](id-ranktransfer-plan.md)
therefore lacks a second qualifying date. On sw119 the gate also
retained fewer than half, including one discrepancy in group 22.
It withheld all five tests in group 20. This confirms the calculation
on shared records. It cannot validate the original timing links, resolve
[known timing faults](../tools/known-faults.csv) or assign callers.

The replay reads both pinned tables directly, reconstructs global
endpoint counts, collision masks, elapsed matches, medians and
histories, and reuses the [independent integer rank solver](id_rankind.py).
Credit Assayag et al. and DSWP for [S19A](../SOURCES.md#s19a-retagged-deployment),
@lemonleks for [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
and @weals-theater for [#3321](paired-profiles/README.md).
Keep the S19A deployment file in the S19A subdirectory and
coda-pairs-62225543.csv in the input root.

```sh
python3 -IB experiments/id_rankaudit.py "$INPUTS"
```
