# Matching counts leaves the high-omission failure

After [paired thinning](dmatch-plan.md), exclusive one-source warnings exceeded zero-shift warnings throughout. At 35% missing, all four conditions fell short of 64 warnings per 128 minutes. Even among 121 eligible pairs the highest count was 60. At 5% missing all four conditions met the targets. No two-source condition exceeded five warnings.

Each warning column counts minutes out of 128, including abstentions. Worst gives the minimum exclusive and maximum two-source counts out of 127 across seed omissions.

| Spacing | Missing | Speed (m/s) | Eligible | Exclusive | Zero shift exclusive | Two | Zero shift two | Worst exclusive / two |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | 5% | 0 | 128 | 123 | 2 | 3 | 9 | 122 / 3 |
| Original | 5% | 2 | 128 | 124 | 3 | 3 | 8 | 123 / 3 |
| Original | 35% | 0 | 121 | 57 | 3 | 5 | 7 | 56 / 5 |
| Original | 35% | 2 | 121 | 60 | 3 | 2 | 5 | 59 / 2 |
| Wide | 5% | 0 | 128 | 102 | 15 | 5 | 5 | 101 / 5 |
| Wide | 5% | 2 | 128 | 99 | 16 | 4 | 4 | 98 / 4 |
| Wide | 35% | 0 | 121 | 31 | 8 | 4 | 2 | 30 / 4 |
| Wide | 35% | 2 | 121 | 30 | 10 | 3 | 4 | 29 / 3 |

Relative to unthinned warnings on those same paired minutes, exclusive lost one warning at each wide high-omission speed and otherwise stayed unchanged. [Counts](dmatch.csv) include two-source gains and losses and seeds flagged in both regimes. These outcomes depend on simulated spacing, selected path labels and repeated seeds. Pairing across regimes is a diagnostic only.

Run `python3 -IB experiments/echo-chain/dmatch.py` with Python 3.11. An optional first argument locates [deficit.py](deficit.py). Recounting with the parent windows and sampling only the larger path count reproduced every matched warning and zero-shift count.
