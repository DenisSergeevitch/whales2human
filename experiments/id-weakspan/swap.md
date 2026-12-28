# Side B has 37 of 40 candidate-supported opportunities

[Plan](swap-plan.md) · [Per-side counts](swap.txt) · [#3645 inputs and credits](../weaker-arrivals/README.md)

All 18 recent-direction restorations occurred on B, where nearly all the opportunities were. A had more eligible histories overall, yet only three could pass the guarded candidate screen. All three are in mixture 4. The level rule actually recovered one of them.

| Original side | Eligible | Initially unclean | Of these, strong gaps clear | Optimistic ceiling | Recent restored | Level restored |
|---|---:|---:|---:|---:|---:|---:|
| A | 390 | 121 | 100 | 3 | 0 | 1 |
| B | 359 | 162 | 145 | 37 | 18 | 6 |

Mixture 4 alone contributes 25 of the 37 B opportunities and nine of its 18 recent restorations. Neither side has an opportunity in mixtures 2 or 6. The ceiling ignores the additions budget and new interruptions, and multiple histories may use a single candidate. These ratios cannot establish a preference for a side or an emitter.

Replay uses [trace.py](trace.py) and captures the candidate pool without modifying selection. Every restored history lies inside the ceiling. Totals for eligible, initially clean and restored histories match the held results for every mixture. Run from repository root with the held replay dependencies.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B experiments/id-weakspan/swap.py TABLES AUDIO > experiments/id-weakspan/swap.txt
```
