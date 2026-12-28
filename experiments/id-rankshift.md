# The nine retained agreements are fixed by the rank counts

[Plan](id-rankshift-plan.md) · [Code](id_rankshift.py) · [Exact counts](id-rankshift.csv) · [Membership](id-rankshift-overlap.csv)

Both-stable and equal-count minimum margin kept **the same ten series**,
including the disagreement in group 22. In every retained group all
b ranks are identical. Preserving each group's high count therefore
leaves exactly one b allocation. The nine agreements are inevitable
under that conditioning.

| Panel | Observed agreements | Expected | Possible | Distinct b allocations |
|---|---:|---:|---:|---:|
| All 21 | 16 | 16.8 | 16–18 | 5 |
| Both stable, 10 | 9 | 9 | 9 | 1 |

Only group 20 on sw119 allows b labels to move. Its five evaluations
share one quarter. Three allocations give two agreements and two give
four, versus two observed. Both screens discard this entire group.
Further conditioning on the original quarters leaves the distributions
unchanged. Neither panel exceeds expectation. The minimum-margin
benchmark uses retrospective quotas, so identical membership here
does not guarantee an equivalent prospective rule.

The script verifies the [independent replay digest](id-rankaudit.md),
enumerates each stratum's distinct assignments and checks the mean
against the two high counts before convolving. The fraction at least
observed is descriptive. Overlapping histories and selection make
exchangeability uncertain. The result cannot identify callers.

## Replay

Follow [transfer](id-ranktransfer-plan.md) using the [#3321 inputs](paired-profiles/README.md)
from Assayag et al. and DSWP [S19A](../SOURCES.md#s19a-retagged-deployment)
and [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074).
Use the same input directory as the transfer script. Its path may
optionally be supplied as a second argument.

```sh
python3 -IB experiments/id_rankshift.py "$INPUTS"
```
