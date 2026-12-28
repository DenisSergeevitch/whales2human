# The median offset had lower pooled error in both directions

[Plan](id-rankoffset-plan.md) · [Code](id_rankoffset.py) · [Groups, dates and omissions](id-rankoffset.csv)

**Insufficient date coverage.** Only sw119 reached ten forward
comparisons. No date reached ten after the stability screen.
Outside sw090, 205 catalogue links in 25 groups left 191 unique
links and 21 forward comparisons in four groups. Ten passed both
two-deletion screens. Neither sw078 nor sw133 supplied a comparison.

| Date code | Panel | Series | Two groups a → b | Two groups b → a | Median offset either way |
|---|---|---:|---:|---:|---:|
| sw091 | All and stable | 3 | 1.17 | 1.50 | 1.17 |
| sw119 | All | 18 | 5.81 | 5.06 | 4.42 |
| sw119 | Stable | 7 | 9.21 | 6.93 | 3.21 |
| Pooled | All | 21 | 5.14 | 4.55 | 3.95 |
| Pooled | Stable | 10 | 6.80 | 5.30 | 2.60 |

Errors are mean absolute deviations in ticks of 1/120 ms. Here a
is the alphabetically earlier tag, b the other. The offset adds the
median of earlier paired differences to the current predictor.
Reversing the tags negates both the difference and its median, so
absolute offset errors coincide. Each series enters both directions.

Group 17 on sw119 supplied four stable comparisons. The offset won
all four in both directions. Omitting that group reversed the b → a
result on sw119, with two-group error 4.17 against 6.78 on nine
comparisons and 3.67 against 5.50 on three stable comparisons.
The offset still won a → b. Removing the only contributing sw091
group left no score on that date.

These are [forward fits](id-ranktransfer-plan.md) within matched
recording and bout groups. The stable panel uses both current
measurements to decide inclusion. Its errors cannot estimate a
screen applied before observing the target. Shared timing masks,
prior examples and sparse dates limit interpretation. These ranks
do not establish caller identity. A stronger check needs new
paired recordings with enough earlier measurements per bout.

## Replay

Follow [#3321 inputs and credits](paired-profiles/README.md) for
S19A from Assayag, Gero, Paradise and Diamant and the #3074 pairing
by @lemonleks. The [loader](id_ranktransfer.py) expects S19A and
coda-pairs-62225543.csv under the input root. The scorer reconstructs
both predictions and verifies each against [#3321](paired-profiles/models.py).
In the table gain is offset error minus two-group error. Wins favor
two groups. Empty panels retain counts and blank scores.

```sh
python3 -IB experiments/id_rankoffset.py "$INPUTS"
git diff --exit-code -- experiments/id-rankoffset.csv
```
