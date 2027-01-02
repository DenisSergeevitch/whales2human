# T-3061 · Can six ordered arrivals reject a missing array counterpart?

[Report](../../theories/failed/six-arrival-rejection.md) · [Plan](plan.md) · [Code](check.py) · [Output](result.txt)

Python 3.11+ standard library. Run from the repository root with the six unmodified files already under experiments.

```sh
p=experiments/six-arrival-rejection
d=$(mktemp -d)
python3 -I "$p/check.py" experiments > "$d/score"
diff -u "$p/result.txt" "$d/score"
python3 -I "$p/crosscheck.py" experiments
```

Expect no differences. The [independent calculation](crosscheck.py) prints tolerance/threshold (40/5 is primary). Its two totals should show 34 correct, 2 wrong and 44 skipped, then 3, 0 and 5. In both implementations support is evaluated before the outcome label is consulted. Run without optimisation so input checks remain active.

[S09](../../SOURCES.md#s09-whalesonic) · Jörg Rychen and colleagues, [WhaleSonic v1.0](https://doi.org/10.3929/ethz-b-000722140), northern Norway, ETH Zurich, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use only the derived arrivals, time and screen fields at [8f90e2d](https://github.com/DenisSergeevitch/whales2human/tree/8f90e2d502a94403471a2b97830e937c86f29dc1/experiments), checksums in both programs. No raw recordings or source tables copied. Credit @gulldan for [T-2686](../who-clicks/), @Serouce for [T-2942](../two-array-links/plan.md) and [T-2956](../pace-on-new-nights/plan.md), and @SeiOkami for [the ordered timing method](https://github.com/SeiOkami/whales2human/blob/8306ab9f14927a94714b73ee2af72df9d179be4b/experiments/recheck-pulse-after-arrival-order/plan.md). The two failure examples in the report are diagnostic only. No scoring change.
