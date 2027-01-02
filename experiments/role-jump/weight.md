# The gain depends on which observations receive equal weight

The [post hoc check](weight-plan.md) uses 1,582 of 3,933 S19A rows (40.2%). The [parent roster](../tempo-merge/run.py) retains 2,789 valid linked rows before group selection. Its one selected group per date must include both roles. Thus the results describe 1,569 consecutive pairs in selected subsequences. Many pairs share a call.

| Training | Held average | Baseline | Extended | Gain (nats) | Positive after refitting | Refit gain range |
|---|---|---:|---:|---:|---:|---:|
| Pair | Unit | 0.604951 | 0.598670 | +0.006281 | 9/12 | −0.019554 to +0.063374 |
| Pair | Pair | 0.633808 | 0.689343 | −0.055535 | 1/12 | −0.081787 to +0.071444 |
| Unit | Unit | 0.617413 | 0.585697 | +0.031716 | 12/12 | +0.021274 to +0.061820 |
| Unit | Pair | 0.679715 | 0.742819 | −0.063104 | 1/12 | −0.104200 to +0.081880 |

Removing one scored unit leaves the original unit gain positive each time. Removing it from training as well reverses the sign for March 26, March 31 together with April 1, and April 7, 2015. Under both training rules only removing March 2, 2015 makes the pair average positive. That date supplies 715 pairs and loses 0.153196 nats under ordinary training, 0.230776 under balanced training.

Ordinary training improves 8/13 dates and 8/12 units. Balanced training improves 11/13 dates and 10/12 units, losing on March 2, 2015 and April 12, 2016. Its larger unit gain is exploratory. The pair average addresses performance across the observed calls and the unit average gives each recording unit equal influence. Neither establishes transfer to new encounters.

[Counts and losses](weight.csv) give positive date and unit counts for the whole retained panel, repeated on date rows. An omitted March 31 includes April 1. Run `python -IB experiments/role-jump/weight.py s19a.csv DominicaCodas.csv` with the [parent inputs and credits](../tempo-merge/README.md) for S19A, S01 and #3074. An optional third argument supplies [model.py](model.py).
