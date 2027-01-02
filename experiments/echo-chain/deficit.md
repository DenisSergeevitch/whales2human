# A gap in close arrivals recurs when few clicks go missing

[T-3453](../../theories/current/echo-dependence.md) · [#3769](https://github.com/DenisSergeevitch/whales2human/pull/3769) · 27 December 2026 · @alitsvin with Codex · [Frozen plan](deficit-plan.md) · [Program](deficit.py) · [Counts](deficit.csv)

**At 5% omission, the warning flagged 448/512 simulated minutes in which one emitter supplied two paths. At 35% omission it flagged 180/512.** The prediction failed in all four high-omission conditions. No threshold was changed.

## What is being predicted?

If clicks from one train alternate between direct and reflected paths, correcting their relative delay may reveal unusually few near coincidences. After the [hard spacing test](README.md) failed under wider gaps, we tested whether an early shortage of close pairs recurs in a later window. Here a warning means there is reason to doubt a two-source interpretation. Silence gives no source count. This question reverses the positive label in the earlier check.

We used new seeds 102256–102383 from [@eugeneasib’s simulation](../echo-dependence/simulate.py) and the [wider gap variant](rate.md). No full-minute selection. From seconds 3–27 at receiver A, shift the second labelled path by up to two seconds to minimize close pairs, weighted linearly from maximum at coincidence to zero at 250 ms. Use the same shift in seconds 33–57. Issue a warning only when at most five of 100 circular alignments score as low, including the chosen alignment itself. The [plan](deficit-plan.md) specifies ties and endpoints. The rank is a control statistic. No minimum gap is enforced.

| Omission | Gap range in ms | One emitter | Zero shift on one emitter | Two emitters |
|---|---|---:|---:|---:|
| 5% | 360–940 | 247 | 5 | 9 |
| 5% | 160–1140 | 201 | 31 | 20 |
| 35% | 360–940 | 117 | 6 | 16 |
| 35% | 160–1140 | 63 | 18 | 5 |

Each entry counts warnings out of 256 minutes, reusing 128 seeds at two speeds. The same seeds also recur across rows and source conditions. All minutes qualified except seven per speed in each high-omission one-emitter condition. Even limiting those rows to eligible minutes leaves 117/242 and 63/242. The learned shift beat zero in every one-emitter cell. Two-emitter warnings never exceeded 10/128. We required at least 64/128 one-emitter warnings and at most 12/128 two-emitter warnings in every cell.

## Checks

* An [independent implementation](dcheck.md) checked integer costs and reproduced all 16 cells. Omitting any seed preserved the verdict.
* [Matching counts per path and window](dmatch.md) gave 448/512 and 178/512 one-emitter warnings. That diagnostic uses paired labels.
* Using the [known travel-time difference](doracle.md) at second 45 raised the two high-omission original counts to 66/128 each. With wider intervals they reached only 56 and 58. Even perfect access to the midpoint delay did not rescue both distributions.
* [Memoryless arrivals](dpois.md) expose a limit. Splitting a Poisson process at random gives two independent Poisson processes. At matched rates, timestamps alone cannot distinguish the two constructions.

These are simulations with supplied path assignments and no independent recording days. Field use would require measured omissions, source labels and tests of correlated dropouts. The early fit does not estimate an animal identity or a listener response.

## Replay

Python 3.11 and NumPy 2.3.5. Run at repository root with the original generator in place. No data downloads.

```sh
for check in deficit dcheck dmatch dpois doracle
do
    python3 -IB "experiments/echo-chain/$check.py" || exit 1
done
git diff --exit-code -- experiments/echo-chain
```

Expect unchanged CSV files.
