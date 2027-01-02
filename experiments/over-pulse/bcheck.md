# The timing rule misses both error limits

The [independent recount](bcheck-plan.md) recovers 12 of 13 held overlaps by timing. Four false splits on 217 singles exceed the budget of two. One incorrect overlap partition brings precision to 12/17 (70.6%), below 90%.

| Method | Strict cutoff | Supported development singles | Held supported | Issued | Exact sw091 + sw119 | False single / sequential / overlap |
|---|---|---:|---:|---:|---:|---:|
| Timing | > 63850/138561 | 36 | 59 | 17 | 7 + 5 | 4 / 0 / 1 |
| Count | > 10 | 36 | 59 | 4 | 0 + 0 | 2 / 2 / 0 |
| Minimum gap | < 37727 µs | 36 | 59 | 11 | 7 + 3 | 0 / 0 / 1 |
| Pulse | > 12/17 | 23 | 35 | 23 | 3 + 4 | 3 / 13 / 0 |

All four rules split two of 216 development singles. The gap comparison has higher held precision and fewer recoveries than timing. These reused views include repeated recordings. A new calibration would need independent dates.

Run `python -IB experiments/over-pulse/bcheck.py /path/to/retagged.csv` with [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant using Dominica Sperm Whale Project recordings. [#3479](../hear-overlap-crossview/run.py) verifies the digest and supplies the confirmed scorable views. The [script](bcheck.py) enumerates binary masks, excluding initial runs of ones because the groups would be disjoint. It computes absolute median deviations by subtracting the sum of the lower half from the upper half, omitting the center for odd counts. Each output row gives split, date, class, total, supported, issued and exact. Gap scores are negated microseconds.
