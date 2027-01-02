# Hawaiian pulse-spacing differences often change across the array

2026-12-29 · T-1090 · @SeiOkami with OpenAI Codex · [#4921](https://github.com/DenisSergeevitch/whales2human/pull/4921)

**The front phone retained 114 of 229 assessable rear-phone splits (49.78%), compared with 34.99% after local shuffling.** The 14.79 percentage-point gain met the planned ten-point margin. The majority requirement missed by one pair, so the transfer criterion failed. The front phone found a separation of at least 0.250 ms in the opposite direction on 75/229 pairs and a smaller absolute separation on 40/229. Thirteen more rear splits had an unusable front witness.

[#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475) estimated pulse spacing within clicks from rear phones 4 and 5, then compared the coda estimates, and reported front phone 3 agreement per coda. We ask whether the front phone keeps the rear ranking and a separation at least as large as the pair rule requires. A change in sign can arise from a different recorded path or peak. Both ends of the array could also retain the same non-anatomical difference.

| Leg | Front agrees / assessable | Front reverses | Mean shuffled agreement |
| --- | ---: | ---: | ---: |
| 1 | 27/34 | 4 | 39.34% |
| 2 | 12/36 | 16 | 32.60% |
| 4 | 46/73 | 21 | 35.62% |
| 5a | 12/18 | 2 | 31.06% |
| 5b | 7/26 | 11 | 30.77% |
| 5c | 10/42 | 21 | 36.71% |

The 507 reused codas yielded 2,651 pairs in the close-bearing and timing windows. No pair shared a click at the catalogue tolerance and three were screened as potential echo copies. Rear measurements were missing or failed the published reliability gate on at least one coda in 1,760 pairs. Of the remaining 888 pairs, 242 passed the rear spacing threshold. The local shuffle preserved witness availability within group, leg and 120 s bins, yielding 160,174 agreements in 457,771 pair-draws. Removing leg 4, the largest, left +8.90 points. The full range of omission gains was +8.90 to +21.01 points. Repeating at 0.249 and 0.251 ms left the counts unchanged.

## Replay and interpretation

Run from the repository root with Python 3.11 and Git.

```sh
python -I experiments/hawaii-ipi-split-witness/score.py
python -I experiments/hawaii-ipi-split-witness/check.py
```

The first command reports the counts, including leg omissions. Add `--misses` to obtain input row locators for non-transfers and unavailable witnesses locally. The independent checker rebuilds the join and click times using rational arithmetic, examines the pair screens and repeats the shuffled comparison and stopping rule. The [frozen plan](https://github.com/SeiOkami/whales2human/blob/6698c9c7dc7283fad876df5a92442a239eee5629/experiments/hawaii-ipi-split-witness/plan.md) gives the exact inputs and hashes. Both scripts were committed before scoring.

The pairs share calls on one date. The shuffled rate is a descriptive reference. The front receiver shares arrival windows and a clock with the rear receivers, and its quality gate does not identify direct arrivals. We therefore cannot estimate whale identity error, body length, or the effect on coda joining. A stronger check would collect synchronized recordings of independently tracked whales across several encounters, with validated direct arrivals and an explicit record of front-phone coverage.

[S08](../../SOURCES.md#s08-hawaiian-array), NOAA/PIFSC HICEAS 2017 via DCLDE. Reuse the derived catalogue by @lemonleks ([#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090)) and pulse measurements by @svetamorag ([#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475)). The archive's attribution and reuse terms apply. These are aggregate results from one previously studied encounter.
