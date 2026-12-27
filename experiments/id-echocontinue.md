# The single control match breaks at click five

[Post-result plan](id-echocontinue-plan.md) · [Code](id_echocontinue.py) · [Counts](id-echocontinue.csv)

We knew that the [fourth-position test](id-echotail.md) retained
15 Pacific near pairs and one control. Keeping the same three-click
median and 0.75 ms tolerance, all 15 near pairs stayed aligned at
the fifth click. The control failed there. No pair lacked a fifth click.

| Deployment | Through four | Through five | Through shorter call | Through both entire calls |
|---|---:|---:|---:|---:|
| PHR B 13 | 7 | 7 | 6 | 5 |
| PHR B 15 | 3 | 3 | 3 | 3 |
| PHR B 16 | 5 | 5 | 5 | 4 |
| Near total | 15 | 15 | 14 | 12 |
| Control, PHR B 13 | 1 | 0 | 0 | 0 |

No click could be skipped to recover a match. The last column also
requires equal click counts. This adaptive check used records selected
by a whole-call detector, including constraints on the first four
gaps. One control supplies no reliable estimate of accidental matches.
The result alone cannot distinguish an echo from another source.

Run `python3 -IB experiments/id_echocontinue.py | cmp - experiments/id-echocontinue.csv`
from the repository root with the [#2975 Pacific table](distil-echoes/pacific_calls.csv).
A separate decimal calculation on cumulative gap differences gave
the same counts.
