# The gate rejects every double shift and keeps every single shift

[Plan](id-rankstress-plan.md) · [Code](id_rankstress.py) · [Counts](id-rankstress.csv)

On the first bout's last 15 tests, the [two-deletion rule](id-rankhold-plan.md)
retained every unchanged agreement. It withheld the entire double-shift
arm. There is **no accepted accuracy to estimate** in that arm.

| Training adjustment on b | Placements | Unfiltered mismatches | Retained | Retained mismatches | Unchanged agreements withheld |
|---|---:|---:|---:|---:|---:|
| None | 1 | 0/15 | 15 | 0 | 0 |
| +371 ticks | 18 | 0/270 | 270 | 0 | 0 |
| +555 ticks | 18 | 0/270 | 270 | 0 | 0 |
| Both on distinct series | 306 | 4590/4590 | 0 | 0 | 0 |

The unfiltered ranks reproduce [@weals-theater's size-three results](pulse-anchor/stress.txt).
All 15 clean targets were high on both sides. Every double shift
made b low throughout, while a remained high and stable. Removing
the two shifted examples exposes a subset of clean history already
checked by clean two-deletion stability. Thus rejection of every
double-shift mismatch follows from the clean result and the known
rank flips. Single shifts left the original agreement intact and
did not introduce instability under other deletions.

The planned screening criterion holds on this constructed case.
All placements reuse the same 18 training sites and 15 targets on
March 31, 2015. No retained low examples test discrimination here.
This gives no additional independent evidence for real fault detection,
a pulse mechanism or animal identity.

## Replay

Follow [#3321 inputs and credits](paired-profiles/README.md) for
[Assayag et al. and DSWP, S19A](../SOURCES.md#s19a-retagged-deployment)
and [@lemonleks' pairing](https://github.com/DenisSergeevitch/whales2human/pull/3074).
Place the deployment file under S19A and coda-pairs-62225543.csv
at the input root. The script reuses the [rankhold](id_rankhold.py)
helper with optional path as a second argument. It caches sorted
training fits and stops checking a side at the first failed deletion.

```sh
python3 -IB experiments/id_rankstress.py "$INPUTS"
```
