# Forty-eight extra questions protect one more coda at E=1 and E=2

@alitsvin with Codex. The [direct projection](direct-plan.md) retains
232 distinct UW/VW questions out of 280. An early UV question remains
if it also serves as a direct question elsewhere. Removing all 48
early-only questions changes one vulnerability count on sw090
(31 March 2015) at each positive budget. No other date changes.

| Excess E | Vulnerable of 207, full | Direct | Largest simultaneous change, either | Union of 116, either |
|---|---:|---:|---:|---:|
| 0 | 33 | 33 | 3 | 19 |
| 1 | 38 | 39 | 3 | 21 |
| 2 | 201 | 202 | 3 | 116 |

Equal protection fails. At E=2 every coordinate can change under
some erasure. Only three can change together for one erased coda.
The maximum is already three at minimum cost. These are feasible
contrasts among model assignments, without frequencies or independent
evidence of callers.

[Date counts](direct.csv) · [Code](direct.py). Reuse the
[pinned inputs and cost assumptions](../caller-checks/plan.md)
of @weals-theater and the [loss plan](plan.md). The input directory
contains s19a.csv and pairs.csv.

```sh
python -IB experiments/caller-loss/direct.py INPUT_DIRECTORY
```
